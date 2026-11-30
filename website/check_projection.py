import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / 'results/study.json').read_bytes()
study = json.loads(raw)
web = json.loads((ROOT / 'website/dist/data.json').read_text())
assert web['study_sha256'] == hashlib.sha256(raw).hexdigest()
assert len(web['cases']) == len(study['cases']) == 96
assert len(web['rows']) == len(study['rows']) == 1728
for a, b in zip(web['cases'], study['cases'], strict=True):
    assert set(a) == {'id', 'family', 'seed', 'split', 'calls', 'oracle'}
    for key in a:
        assert a[key] == b[key]
for a, b in zip(web['rows'], study['rows'], strict=True):
    assert set(a) == set(b) - {'native_graph', 'elapsed_ns'}
    for key in a:
        assert a[key] == b[key]
assert web['held_out_summary'] == study['held_out_summary']
assert (ROOT / 'website/dist/results.json').read_bytes() == raw
print('Every projected case, edge, decision, impact set and held-out metric matches the validated study')
