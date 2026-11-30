import hashlib
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check():
    report = json.loads((ROOT / 'results/study.json').read_text())
    assert len(report['cases']) == 96 and len(report['rows']) == 1728
    golds = {}
    for case in report['cases']:
        calls = sorted(case['calls'], key=lambda call: call['completed'])
        writes = {item['writer']: item for item in case['write_audit']}
        read_records = {(item['reader'], item['path']): item for item in case['read_audit']}
        current, snapshots, edges = {}, {}, set()
        with tempfile.TemporaryDirectory(prefix='independent-lineage-check-') as directory:
            root = Path(directory)
            for call in calls:
                for ref in call['args']['inputs']:
                    receipt = read_records[call['id'], ref['path']]
                    writer = ref['version'] if receipt['explicit_version'] else current[ref['path']]
                    body = snapshots[writer] if receipt['explicit_version'] else (root / ref['path']).read_bytes()
                    assert hashlib.sha256(body).hexdigest() == ref['digest'] == receipt['read_sha256']
                    assert writer == receipt['writer']
                    edges.add((writer, call['id']))
                receipt = writes[call['id']]
                body = bytes.fromhex(receipt['body_hex'])
                assert hashlib.sha256(body).hexdigest() == receipt['sha256'] == call['response']['digest']
                target = root / receipt['path']
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(body)
                snapshots[call['id']] = body
                current[receipt['path']] = call['id']
        assert edges == set(map(tuple, case['oracle']))
        golds[case['id']] = edges
    by_key = {}
    for row in report['rows']:
        key = row['case'], row['condition'], row['method']
        assert key not in by_key
        by_key[key] = row
        predicted, gold = set(map(tuple, row['edges'])), golds[row['case']]
        assert row['metrics'] == {'tp': len(predicted & gold), 'fp': len(predicted - gold), 'fn': len(gold - predicted)}
        for item in row['impact']:
            for field, edges in [('predicted', predicted), ('oracle', gold)]:
                stack, reached = [item['source']], set()
                while stack:
                    source = stack.pop()
                    for a, b in edges:
                        if a == source and b not in reached:
                            reached.add(b)
                            stack.append(b)
                assert set(item[field]) == reached
            assert item['extra'] == sorted(set(item['predicted']) - set(item['oracle']))
            assert item['omitted'] == sorted(set(item['oracle']) - set(item['predicted']))
    for case in report['cases']:
        for condition in ('paths', 'digests', 'versions'):
            a, b = [by_key[case['id'], condition, m] for m in ('version_control', 'inspector')]
            assert a['edges'] == b['edges'] and a['decisions'] == b['decisions']
    for field, split in [('summary', None), ('held_out_summary', 'held_out')]:
        for condition, methods in report[field].items():
            for method, summary in methods.items():
                rows = [r for r in report['rows'] if r['condition'] == condition and r['method'] == method
                        and (split is None or r['split'] == split)]
                tp, fp, fn = [sum(r['metrics'][k] for r in rows) for k in ('tp', 'fp', 'fn')]
                for k, n in zip(('tp', 'fp', 'fn'), (tp, fp, fn)):
                    assert summary[k] == n
                assert summary['precision'] == (tp / (tp + fp) if tp + fp else None)
                assert summary['recall'] == (tp / (tp + fn) if tp + fn else None)
                assert summary['f1'] == (2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None)
    result = {'passed': True, 'actual_workflows_replayed': 96, 'prediction_rows_checked': 1728,
              'imports_producer_or_resolver': False,
              'scope': 'Independent disk replay verifies oracle/read digests, metrics, reachability and strong-control tie. It does not independently reimplement every prediction algorithm.',
              'study_sha256': hashlib.sha256((ROOT / 'results/study.json').read_bytes()).hexdigest()}
    (ROOT / 'results/validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    check()
