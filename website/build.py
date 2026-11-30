import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'website'
OUT = WEB / 'dist'


def build():
    raw = (ROOT / 'results/study.json').read_bytes()
    study = json.loads(raw)
    checked = json.loads((ROOT / 'results/validation.json').read_text())
    assert checked['passed'] and checked['study_sha256'] == hashlib.sha256(raw).hexdigest()
    frozen = json.loads((ROOT / 'results/freeze.json').read_text())
    for name, sha in frozen['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha
    data = {'schema': 'artifact-versions-web-v1', 'study_sha256': checked['study_sha256'],
            'cases': [{key: case[key] for key in ['id', 'family', 'seed', 'split', 'calls', 'oracle']}
                      for case in study['cases']],
            'rows': [{k: v for k, v in row.items() if k not in ('native_graph', 'elapsed_ns')}
                     for row in study['rows']],
            'held_out_summary': study['held_out_summary']}
    OUT.mkdir(exist_ok=True)
    (OUT / 'data.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')
    page = (WEB / 'template.html').read_text().replace('@@CSS@@', (WEB / 'style.css').read_text()).replace('@@EDITOR@@', (WEB / 'editor.html').read_text())
    assert '@@' not in page
    (OUT / 'index.html').write_text(page)
    for name in ['app.js', 'icon.svg']:
        shutil.copyfile(WEB / name, OUT / name)
    for name in ['PROTOCOL.md', 'FINDINGS.md', 'QUALITY.md', 'THIRD_PARTY_NOTICES.md']:
        if (ROOT / name).exists():
            shutil.copyfile(ROOT / name, OUT / name)
    shutil.copyfile(ROOT / 'results/study.json', OUT / 'results.json')
    (OUT / '404.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Artifact Versions — page not found</title><style id="ui-page-styles">' + (WEB / 'style.css').read_text() + '</style></head><body><main id="ui-content" class="wrap section"><h1>This path has no recorded version</h1><p>The experiment and saved workflows are in the inspector.</p><a class="primary" href="/artifact-versions/">Open the version inspector</a></main>' + (WEB / 'editor.html').read_text() + '</body></html>')
    print('Built 96 cases and 1728 saved comparisons;', (OUT / 'data.json').stat().st_size, 'browser data bytes')


if __name__ == '__main__':
    build()
