"""Generate deterministic engine comparisons for the browser workspace tests."""
import json
from pathlib import Path
from random import Random

from demo_reference import reference
from signaltrial.commercial import billing
from signaltrial.optimizer import fit
from test_commercial import F4


def masks(data):
    signals = data["signals"]
    for mask in range(1 << len(signals)):
        required = [key for i, key in enumerate(signals) if mask & (1 << i)]
        winners = fit(signals, data["train"], data["holdout"], required)[2]
        names = next(names for title, names, _ in winners if title == "Refit for 1 source losses")
        yield sum(1 << i for i, key in enumerate(signals) if key in names)


def invoices():
    rng = Random(7)
    keys = "baseline candidate fixed rate minimum setup fee".split()
    for index in range(512):
        terms = {k: F4[k] if not index else str(rng.choice((0, 1, 9999999, rng.randrange(100000))))
                 for k in keys}
        result = billing(dict(F4, **terms))
        view = {k: int(result[k].split('.')[0]) for k in ('before', 'after', 'gross', 'net')}
        view['monthly'] = view.pop('gross')
        view['floor'] = result['floor']
        view['payback'] = float(result['payback']) if result['payback'] else None
        yield [terms, view]


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('sample.json').read_text(encoding='utf8'))
    print(json.dumps([list(reference()), list(masks(data)), list(invoices())]))
