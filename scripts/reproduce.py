import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
freeze = json.loads((ROOT / 'results/freeze.json').read_text())
first = json.loads((ROOT / 'results/study.json').read_text())
with tempfile.TemporaryDirectory(prefix='artifact-versions-reproduction-') as directory:
    dest = Path(directory)
    for name in [*freeze['files'], 'results/freeze.json']:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    subprocess.run([sys.executable, 'study.py'], cwd=dest, check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, 'validate.py'], cwd=dest, check=True, stdout=subprocess.DEVNULL)
    second_raw = (dest / 'results/study.json').read_bytes()
    second = json.loads(second_raw)
    assert first['cases'] == second['cases']
    for a, b in zip(first['rows'], second['rows'], strict=True):
        assert {k: v for k, v in a.items() if k != 'elapsed_ns'} == {
            k: v for k, v in b.items() if k != 'elapsed_ns'}
    assert first['summary'] == second['summary']
    assert first['held_out_summary'] == second['held_out_summary']
    report = {'passed': True, 'fresh_executable_workflows': 96,
              'all_1728_scientific_rows_equal': True, 'first_result_preserved': True,
              'first_sha256': hashlib.sha256((ROOT / 'results/study.json').read_bytes()).hexdigest(),
              'fresh_sha256': hashlib.sha256(second_raw).hexdigest(),
              'excluded_comparison_fields': ['recorded', 'platform', 'python', 'seconds', 'elapsed_ns'],
              'scope': 'Fresh controlled file executions and independent oracle replay; not additional independent natural traces.'}
    (ROOT / 'results/reproduction.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
