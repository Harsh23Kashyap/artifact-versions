import ast
import json
import unittest
from pathlib import Path

from resolvers import resolve
from workflows import Executor, observe
import tempfile
import urllib.request
import hashlib


class Contracts(unittest.TestCase):
    def calls(self):
        with tempfile.TemporaryDirectory() as root:
            executor = Executor(Path(root))
            executor.step('a.csv', b'old')
            executor.step('a.csv', b'new')
            executor.step('b.csv', inputs=[('a.csv', None)])
            return executor

    def test_read_boundary_tracks_actual_latest_writer(self):
        e = self.calls()
        self.assertEqual(e.oracle, [['event-01', 'event-02']])
        self.assertEqual(e.audit[0]['read_sha256'], e.writes[1]['sha256'])

    def test_digest_resolves_distinct_versions(self):
        calls = observe(self.calls().calls, 'digests')
        self.assertEqual(resolve(calls, 'inspector')['edges'], [('event-01', 'event-02')])

    def test_paths_abstain_when_two_versions_remain(self):
        result = resolve(observe(self.calls().calls, 'paths'), 'inspector')
        self.assertEqual(result['edges'], [])
        self.assertEqual(result['decisions'][0]['status'], 'ambiguous')

    def test_inspector_ties_strong_control(self):
        calls = observe(self.calls().calls, 'versions')
        self.assertEqual(resolve(calls, 'inspector'), resolve(calls, 'version_control'))

    def test_missing_version_never_selects_a_different_writer(self):
        calls = observe(self.calls().calls, 'versions')
        calls[-1]['args']['inputs'][0]['version'] = 'missing'
        self.assertEqual(resolve(calls, 'inspector')['edges'], [])

    def test_native_collision_is_retained(self):
        result = resolve(observe(self.calls().calls, 'paths'), 'native')
        self.assertEqual(result['entity_collisions'], 1)
        self.assertEqual(len(result['edges']), 2)

    def test_ablations_do_not_mutate_full_observations(self):
        calls = self.calls().calls
        observe(calls, 'paths')
        self.assertIn('digest', calls[0]['response'])
        self.assertIn('version', calls[0]['response'])

    def test_exact_upstream_function_ast(self):
        root = Path(__file__).resolve().parents[1]
        origin = json.loads((root / 'vendor/agentprovenance/ORIGIN.json').read_text())
        source_path = root / 'sources/AgentProvenance' / origin['source']
        raw = source_path.read_bytes() if source_path.exists() else urllib.request.urlopen(
            f"https://raw.githubusercontent.com/EdenWuyifan/AgentProvenance/{origin['commit']}/{origin['source']}",
            timeout=30).read()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), origin['source_sha256'])
        original = ast.parse(raw.decode())
        selected = ast.parse((root / 'vendor/agentprovenance/native.py').read_text())
        a = {n.name: ast.dump(n) for n in original.body if isinstance(n, ast.FunctionDef)}
        b = {n.name: ast.dump(n) for n in selected.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(b), set(origin['functions']))
        for name in b:
            self.assertEqual(a[name], b[name])


if __name__ == '__main__':
    unittest.main()
