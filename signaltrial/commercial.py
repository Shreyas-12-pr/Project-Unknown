"""Offline INR scenarios. Inputs are decimal strings. Results never authorize a cut."""
import re

from .contracts import AssessmentError


def check(condition, code="commercial_input"):
    if not condition:
        raise AssessmentError(code)


def amount(value):
    """Convert whole rupees or up to two decimal places to paise, without floats."""
    check(isinstance(value, str) and re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,2})?", value))
    whole, _, part = value.partition(".")
    return 100 * int(whole) + int(part.ljust(2, "0"))


def whole(value, *, positive=False):
    check(isinstance(value, str) and re.fullmatch(r"[0-9]{1,9}", value))
    check(not positive or int(value) > 0)
    return int(value)


def money(paise):
    return f"{'-' if paise < 0 else ''}{abs(paise)//100}.{abs(paise)%100:02d}"


def ratio(numerator, denominator):
    """Round a display ratio to hundredths, half away from zero."""
    check(denominator > 0)
    scaled = (200 * abs(numerator) + denominator) // (2 * denominator)
    return money(-scaled if numerator < 0 else scaled)


def label(value):
    check(isinstance(value, str) and value.isprintable() and 0 < len(value.strip()) <= 160)
    return value.strip()


def billing(data, *, demo=False):
    """One monthly meter shared by two explicitly mapped policies. No weight inputs."""
    check(isinstance(data, dict))
    shape = data.get("shape", "Unknown")
    check(shape in ("Unknown", "Monthly", "Tiered", "Commitment", "Mixed currencies",
                    "Different units", "Other"))
    reason = None
    if shape != "Monthly":
        reason = shape + " · requires a reviewed monthly single-rate mapping"
    elif data.get("currency") != "INR":
        reason = "Only a single INR contract is supported"
    elif data.get("confirmed") is not True:
        reason = "Both quantities and shared terms require confirmation"
    if reason:
        return dict(state="Unmodeled", reason=reason, shape=shape)
    source = data.get("source")
    check(source in ("Illustrative", "Customer-confirmed", "Invoice evidence"))
    check(not demo or source == "Illustrative", "demo_terms")
    terms = dict(shape=shape, currency="INR", source=source, confirmed=True)
    for key in ("meter", "provenance", "reviewer", "mapping"):
        terms[key] = label(data.get(key))
    base, proposed = (whole(data.get(k)) for k in ("baseline", "candidate"))
    months = whole(data.get("months"), positive=True)
    terms.update(baseline=str(base), candidate=str(proposed), months=str(months))
    costs = ("fixed", "minimum", "rate", "monthly", "setup", "fee", "other")
    values = [amount(data.get(k)) for k in costs]
    fixed, minimum, rate, monthly, setup, fee, other = values
    terms.update({k: money(v) for k, v in zip(costs, values)})
    before = max(minimum, fixed + base * rate)
    after = max(minimum, fixed + proposed * rate)
    gross = before - after
    recurring = gross - monthly
    upfront = setup + fee + other
    return dict(state="Modeled", terms=terms, before=money(before), after=money(after),
                gross=money(gross), recurring=money(recurring), upfront=money(upfront),
                net=money(months * recurring - upfront),
                floor=after == minimum, payback=ratio(upfront, recurring) if recurring > 0 else None)


def economics(data):
    """One month's identical, completed pilots. Capacity limits delivery."""
    check(isinstance(data, dict))
    fee, hourly, support, sales, charges, overhead = (
        amount(data.get(k)) for k in ("fee", "hourly", "support", "sales", "charges", "overhead"))
    hours = whole(data.get("hours"), positive=True)
    available, demand = (whole(data.get(k)) for k in ("available", "demand"))
    check(fee > 0 and hourly > 0)
    labor = hourly * hours
    nonlabor = support + sales + charges
    direct = labor + nonlabor
    contribution = fee - direct
    capacity = available // hours
    delivered = min(capacity, demand)
    return dict(labor=money(labor), direct=money(direct), contribution=money(contribution),
                margin=ratio(100 * contribution, fee),
                breakHours=ratio(fee - nonlabor, hourly) if fee >= nonlabor else None,
                breakCount=(overhead + contribution - 1) // contribution if contribution > 0 else None,
                capacity=capacity, delivered=delivered, unscheduled=demand - delivered,
                revenue=money(delivered * fee), costs=money(delivered * direct + overhead),
                profit=money(delivered * contribution - overhead))
