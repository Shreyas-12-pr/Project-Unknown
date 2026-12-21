"""Portable, script-free reports. Only allowlisted data enters an export."""
import io
import json
import zipfile
from html import escape
from uuid import uuid4

from signaltrial.contracts import digest
from signaltrial.workspace import _utc
from .analysis import WINDOWS


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")


def public_model(entry):
    fields = ("revision", "policy", "status", "baseline_status", "state", "reason",
              "before", "after", "gross", "recurring", "upfront", "net", "payback", "floor")
    model = {k: entry[k] for k in fields if k in entry}
    if "terms" in entry:
        model["terms"] = {k: entry["terms"][k] for k in (
            "currency", "source", "baseline", "candidate", "fixed", "minimum", "rate",
            "months", "setup", "fee", "monthly", "other")}
    return model


def render_model(model):
    if not model:
        return ""
    title = (f"<h2>Billing revision {model['revision']} · {escape(model['policy'])}</h2>"
             f"<p>Baseline · {escape(model['baseline_status'])}. Candidate · {escape(model['status'])}.</p>")
    if model["state"] == "Unmodeled":
        return title + f"<p>Unmodeled · {escape(model['reason'])}</p>"
    t = model["terms"]
    payback = model["payback"] + " months" if model["payback"] else "No positive payback"
    return title + (
        f"<p>Modeled INR only · {escape(t['source'])} inputs. Realized savings unknown.</p>"
        f"<p>Monthly units {t['baseline']} → {t['candidate']}. Fixed {t['fixed']}, minimum "
        f"{t['minimum']}, rate {t['rate']}. Bill {model['before']} → {model['after']}. "
        f"Gross difference {model['gross']}, extra cost {t['monthly']}, monthly net {model['recurring']}.</p>"
        f"<p>Setup {t['setup']}, assessment {t['fee']}, other {t['other']}. "
        f"Net over {t['months']} months {model['net']}. Payback · {payback}.</p>"
        + ("<p>Invoice minimum reached. Further cuts add no savings.</p>" if model["floor"] else ""))


def render(report):
    run = report["receipt"]
    synthetic = report["synthetic"]
    label = "Synthetic example" if synthetic else "Local assessment"
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>SignalTrial | Assessment report</title>
<style>body{max-width:54rem;margin:4% auto;padding:1rem;font:1rem/1.6 system-ui;color:#122925;
overflow-wrap:anywhere}h2{border-top:1px solid #8aaca1;padding-top:1rem}
nav{display:flex;flex-wrap:wrap;gap:1rem}a{color:#11563c;padding:.4rem 0}
:focus-visible{outline:3px solid #13674a;outline-offset:3px}
article{break-inside:avoid}strong{color:#146343}li{margin:.4rem 0}</style><body><main>""",
             f"<strong>SignalTrial · {label} · {report['redaction']}</strong>",
             "<h1>Telemetry assessment</h1>",
             '<nav aria-label="Report sections"><a href="#policies">Policy results</a>'
             + ('<a href="#diagnosis">Supervised review</a>' if "validation" in report else "")
             + '</nav>',
             f"<p>Run {run['run']} · {run['created']} · Engine {run['engine']}</p>",
             f"<p>Input · {escape(report['source'])} · Search · {escape(run.get('profile', 'standard'))}</p>",
             f"<p>Evidence status — {report['evidence']}. Decision — {report['decision']}.</p>",
             f"<p>{escape(report['limitations'])}</p>",
             render_model(report.get("billing")),
             "<p>Field numbers refer to the original input order. The failure counts below "
             "use no outage and one missing source, regardless of the fit target.</p>"]
    if "validation" in report:
        v = report["validation"]
        parts.append(f"<h2 id='diagnosis' tabindex='-1'>Supervised review · {escape(v['status'])}</h2>"
                     f"<p>{v['count']} cases per reviewer. Correctness minimum {v['plan']['accuracy']}%. "
                     f"Median time ceiling {v['plan']['time']}% of baseline. "
                     f"Alert and audit checks confirmed · {v['alerts']}.</p>")
        for arm in ("baseline", "candidate"):
            a = v[arm]
            parts.append(f"<p>{arm.title()} · {a['correct']} correct, {a['unknown']} unsure, "
                         f"median {a['median_ms']/1000:g} s.</p>")
        parts.extend(f"<p>{escape(reason)}</p>" for reason in v["reasons"])
        parts.append("<p>Operator-attested session. No identity verification or production approval.</p>")
    parts.append('<h2 id="policies" tabindex="-1">Policy results</h2>')
    for p in run["analysis"]["policies"]:
        parts.append(f"<article><h3>{escape(p['title'])} · {p['status']}</h3>"
                     f"<p>{p['cost']} units · {escape(p['fit'])} · Fields "
                     f"{', '.join(map(str, p['fields']))}</p><ul>")
        if run.get("max_weight") is not None:
            outcome = "Within limit" if p["within_limit"] else "Over limit"
            parts.append(f"<li>{outcome} · cap {run['max_weight']} units · headroom {p['headroom']}</li>")
        for name, a in zip(WINDOWS, p["audits"]):
            ratio = f"{a['failures']} of {a['checked']} failed" if a["checked"] else "No eligible pairs"
            parts.append(f"<li>{name} — {ratio} ({a['new']} new, {a['inherited']} inherited)</li>")
        parts.append("</ul>")
        for item in report.get("examples", {}).get(p["id"], []):
            pair = " / ".join(escape(x) for x in item["pair"])
            cause = "Lost " + escape(item["outage"]) if item["outage"] else "Already identical"
            parts.append(f"<p>{item['window']} · {item['kind']} · {pair} · {cause}</p>")
        parts.append("</article>")
    return ("".join(parts) + "</main></body></html>").encode("utf-8")


def package(record, examples, share=False, include_scores=False):
    run = record["receipt"]
    decision = record["decision"] or "Review pending"
    # Keep permission metadata, private notes and even internal scope IDs out of packages.
    public = {k: v for k, v in run.items() if k not in ("scope", "request", "declaration_hash")}
    manifest = dict(schema=1, source=record["declaration"].get("source", "native"),
                    package=uuid4().hex, generated=_utc().isoformat(), run=run["run"],
                    revision=len(record["reviews"]), synthetic=record["mode"] == "demo",
                    billing_revision=len(record["billing"]), includes_billing=share,
                    includes_scores=include_scores,
                    redaction="Summary" if examples is None else "Detailed",
                    limitations="No production change is authorized. Weights are not invoices. "
                    "Pair comparisons share incidents. Readings and private notes are omitted. " +
                    ("Incident aliases are omitted." if examples is None else
                     "Includes up to five alias pairs per window and policy, prioritizing new failures."))
    report = dict(manifest, receipt=public, decision=decision, evidence=record["declaration"]["evidence"])
    if include_scores:
        report["validation"] = {k: record["validation"][k] for k in (
            "plan", "count", "baseline", "candidate", "reasons", "alerts", "status", "created",
            "independent") if k in record["validation"]}
    if share:
        report["billing"] = public_model(record["billing"][-1])
    if examples is not None:
        report["examples"] = examples
    files = {"report.json": encode(report), "report.html": render(report)}
    manifest["sha256"] = {k: digest(v) for k, v in files.items()}
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, blob in files.items():
            z.writestr(name, blob)
        z.writestr("manifest.json", encode(manifest))
    return out.getvalue()
