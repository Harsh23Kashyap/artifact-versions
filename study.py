import datetime
import hashlib
import json
import platform
import time
from pathlib import Path

from resolvers import METHODS, resolve
from workflows import CONDITIONS, FAMILIES, execute, observe

ROOT = Path(__file__).resolve().parent


def counts(predicted, gold):
    predicted, gold = set(map(tuple, predicted)), set(map(tuple, gold))
    return {'tp': len(predicted & gold), 'fp': len(predicted - gold),
            'fn': len(gold - predicted)}


def descendants(edges, root):
    reached = set()
    while True:
        new = {b for a, b in edges if a == root or a in reached} - reached
        if not new:
            return sorted(reached)
        reached.update(new)


def summarize(rows):
    result = {}
    for condition in CONDITIONS:
        result[condition] = {}
        for method in METHODS:
            selected = [r for r in rows if r['condition'] == condition and r['method'] == method]
            totals = {key: sum(r['metrics'][key] for r in selected) for key in ('tp', 'fp', 'fn')}
            tp, fp, fn = (totals[key] for key in ('tp', 'fp', 'fn'))
            totals.update(precision=tp / (tp + fp) if tp + fp else None,
                          recall=tp / (tp + fn) if tp + fn else None,
                          f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
                          decisions=sum(len(r['decisions']) for r in selected),
                          accepted=sum(d['status'] == 'accepted' for r in selected for d in r['decisions']),
                          abstentions=sum(d['status'] != 'accepted' for r in selected for d in r['decisions']))
            result[condition][method] = totals
    return result


def run():
    freeze = json.loads((ROOT / 'results/freeze.json').read_text())
    for name, sha in freeze['files'].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise RuntimeError(f'Frozen input changed: {name}')
    if (ROOT / 'results/study.json').exists():
        raise RuntimeError('First result exists; use a separate reproduction directory')
    start = time.perf_counter()
    cases, rows = [], []
    for family in FAMILIES:
        for seed in range(2026113000, 2026113012):
            case = execute(family, seed)
            cases.append(case)
            for condition in CONDITIONS:
                calls = observe(case['calls'], condition)
                for method in METHODS:
                    tick = time.perf_counter_ns()
                    result = resolve(calls, method)
                    elapsed = time.perf_counter_ns() - tick
                    changes = []
                    for source in case['calls']:
                        predicted = descendants(result['edges'], source['id'])
                        gold = descendants(case['oracle'], source['id'])
                        changes.append({'source': source['id'], 'predicted': predicted, 'oracle': gold,
                                        'extra': sorted(set(predicted) - set(gold)),
                                        'omitted': sorted(set(gold) - set(predicted))})
                    rows.append({'case': case['id'], 'family': family, 'split': case['split'],
                                 'condition': condition, 'method': method, **result,
                                 'metrics': counts(result['edges'], case['oracle']),
                                 'impact': changes, 'elapsed_ns': elapsed})
    report = {'schema': 'artifact-versions/study-v1',
              'recorded': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'freeze_sha256': hashlib.sha256((ROOT / 'results/freeze.json').read_bytes()).hexdigest(),
              'platform': platform.platform(), 'python': platform.python_version(),
              'seconds': time.perf_counter() - start, 'cases': cases, 'rows': rows,
              'summary': summarize(rows),
              'held_out_summary': summarize([r for r in rows if r['split'] == 'held_out'])}
    (ROOT / 'results/study.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'cases': len(cases), 'rows': len(rows), 'seconds': report['seconds'],
                      'held_out_summary': report['held_out_summary']}, indent=2))


if __name__ == '__main__':
    run()
