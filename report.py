from html import escape
def e(x):return escape(str(x))

STYLE="""*{box-sizing:border-box}body{margin:0;background:#f4f3ec;color:#1c322e;font:16px/1.55 system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:30px 5% 70px}header{display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid #bfcac1;padding-bottom:18px}header,small{font:600 12px/1.6 monospace;letter-spacing:1px;text-transform:uppercase}h1,h2{font-family:Georgia,serif;font-weight:500;line-height:1.1;letter-spacing:-.035em}h1{font-size:clamp(36px,5vw,60px);max-width:750px;margin:38px 0 16px}h2{font-size:31px;margin:38px 0 16px}section,details{background:white;padding:18px;border-radius:12px;margin:10px 0;break-inside:avoid}section{background:#143f38;color:#fff;padding:24px}strong{color:#baffbe;font-size:32px}p{max-width:74ch}summary{font-weight:650;cursor:pointer}em{font-style:normal;color:#a53b1d}b{color:#066850}code{overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:12px 6px;border-bottom:1px solid #c9d3ca}td:first-child,th:first-child{text-align:left}article{overflow:auto}footer{margin-top:32px;font-size:13px}a{color:inherit}progress{accent-color:#247861} @media(max-width:600px){td,th{font-size:13px}main{padding:18px 4%}}"""
def render(r):
    parts=[];table=[]
    for p in r['policies']:
        state=e(p['status'])
        state='<em>Blocked</em>' if state=='Blocked' else '<b>'+state+'</b>'
        cells=''.join(f"<td>{a['failures']} / {a['checked']}</td>" for a in p['audits'])
        table.append(f"<tr><td>{e(p['title'])}</td><td>{p['cost']}</td>{cells}<td>{state}</td></tr>")
        lines=[]
        for label,a in zip(['Train','Holdout','Challenge'],p['audits']):
            for ex in a['examples']:
                why='even before an outage' if ex['outage'] is None else 'when '+e(ex['outage'])+' is lost'
                lines.append(f"<li>{label} · {e(' and '.join(ex['pair']))} match {why}.</li>")
        parts.append(f"""<details><summary>{e(p['title'])} · {p['cost']} units</summary>
        <p>Fit data — {e(p['fit'])}<br>Signals — {e(', '.join(p['selected']))}</p>
        <ul>{''.join(lines)}</ul><p>{e(p['question'])}</p></details>""")
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>SignalTrial | Replay report</title><style>{STYLE}</style><main>
    <header><span>UNKNOWN / SignalTrial</span><span>Offline replay</span></header>
    <h1>Which incidents become indistinguishable?</h1>
    <p>Each comparison uses two records with different diagnoses. A failure means their readings match either immediately or after a single source disappears. One pair counts once even if several outages cause a match.</p>
    <section><small>Policy search</small><br><strong>{r['tried']} combinations</strong><br>
    {r['coverage'][0]} distinguish known cases without an outage. {r['coverage'][1]} tolerate one lost source and {r['coverage'][2]} tolerate two. The search uses training and holdout records only.</section>
    <h2>Replay results</h2><p>Failed pairs / total pairs. All columns use the same single-source loss test. Refit titles describe the optimization target. Costs use the input weights.</p>
    <article><table><tr><th>Policy</th><th>Cost</th><th>Train</th><th>Holdout</th><th>Challenge</th><th>Result</th></tr>{''.join(table)}</table></article>
    <h2>Inspect a policy</h2><p>Expand a row to see up to five conflicting pairs per split. Records used to fit a policy cannot independently validate it.</p>{''.join(parts)}
    <footer>Generated {e(r['time'])} · Required fields — {e(', '.join(r['required']) or 'none')}<p>Review only means the supplied records passed. No production changes are made. Verify against independent incidents and real billing terms. The bundled example is synthetic.</p>Input SHA-256<br><code>{e(r['inputs'][0])}</code></footer></main></html>"""
