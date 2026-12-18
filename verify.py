"""Compare the latest synthetic reproduction with the checked-in reference."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def verify():
    with closing(sqlite3.connect('file:runs/memory.sqlite?mode=ro', uri=True)) as db:
        number, payload = db.execute(
            'SELECT id, report FROM runs ORDER BY id DESC LIMIT 1'
        ).fetchone()
    for stem in ('stress', 'commercial', 'run-0001'):
        name = f'run-{number:04}' if stem == 'run-0001' else stem
        expected = json.loads(Path('evidence', stem + '.json').read_text(encoding='utf8'))
        actual = json.loads(Path('runs', name + '.json').read_text(encoding='utf8'))
        if stem == 'run-0001':
            if actual != json.loads(payload):
                raise ValueError('Report does not match the SQLite record')
            for record in (actual, expected):
                record.pop('time')
        if actual != expected:
            raise ValueError(f'{stem} differs from the reference. Check the inputs and code.')
    for folder in ('runs', 'evidence'):
        if not Path(folder, 'shadows.txt').read_text(encoding='utf8').strip():
            raise ValueError('Missing geometry result')
    if Path('runs/shadows.txt').read_text() != Path('evidence/shadows.txt').read_text():
        raise ValueError('Geometry result changed')
    print('Verified geometry, replay, ledger, stress grid and commercial model.')


if __name__ == '__main__':
    verify()
