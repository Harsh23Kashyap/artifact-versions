import hashlib
import json
import random
import tempfile
from pathlib import Path


FAMILIES = (
    'chain', 'fork_join', 'basename_collision', 'overwrite',
    'stale_version', 'identical_writers', 'delayed_log', 'compound',
)
CONDITIONS = ('paths', 'digests', 'versions')


def digest(content):
    return hashlib.sha256(content).hexdigest()


class Executor:
    def __init__(self, root):
        self.root = root
        self.current = {}
        self.versions = {}
        self.calls = []
        self.oracle = []
        self.audit = []
        self.writes = []

    def step(self, output, content=None, inputs=()):
        event = f'event-{len(self.calls):02d}'
        observations, parents, contents = [], [], []
        for path, version in inputs:
            producer = version or self.current[path]
            snapshot, expected_path = self.versions[producer]
            if path != expected_path:
                raise ValueError('Version belongs to another logical path')
            physical = snapshot if version else self.root / path
            with physical.open('rb') as handle:
                body = handle.read()
            if body != snapshot.read_bytes():
                raise ValueError('Read disagrees with recorded writer snapshot')
            observations.append({'path': path, 'digest': digest(body), 'version': producer})
            parents.append(producer)
            contents.append(body)
            self.audit.append({'reader': event, 'writer': producer, 'path': path,
                               'read_sha256': digest(body), 'explicit_version': bool(version)})
        body = content if content is not None else b'\n'.join(contents) + b'\nprocessed'
        target = self.root / output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        snapshot = self.root / '.versions' / event
        snapshot.parent.mkdir(exist_ok=True)
        snapshot.write_bytes(body)
        self.writes.append({'writer': event, 'path': output, 'body_hex': body.hex(),
                            'sha256': digest(body)})
        self.versions[event] = snapshot, output
        self.current[output] = event
        self.calls.append({'id': event, 'name': 'transform' if inputs else 'write',
                           'completed': len(self.calls) * 2 + 1,
                           'started': len(self.calls) * 2,
                           'args': {'inputs': observations},
                           'response': {'path': output, 'name': Path(output).name,
                                        'digest': digest(body), 'version': event}})
        self.oracle.extend([[parent, event] for parent in sorted(set(parents))])
        return event


def execute(family, seed):
    rng = random.Random(seed)
    stem = f'run-{rng.randrange(100000, 999999)}'
    a, b, c, out = [f'{stem}/{name}.csv' for name in ('source', 'middle', 'branch', 'report')]
    body = f'value\n{rng.randrange(1000)}\n'.encode()
    with tempfile.TemporaryDirectory(prefix='artifact-workflow-') as directory:
        e = Executor(Path(directory))
        first = e.step(a, body)
        if family == 'chain':
            e.step(b, inputs=[(a, None)])
            e.step(out, inputs=[(b, None)])
        elif family == 'fork_join':
            e.step(b, inputs=[(a, None)])
            e.step(c, inputs=[(a, None)])
            e.step(out, inputs=[(b, None), (c, None)])
        elif family == 'basename_collision':
            other = f'archive/{a}'
            e.step(other, body + b'other')
            e.step(out, inputs=[(other, None)])
        elif family == 'overwrite':
            e.step(a, body + b'new')
            e.step(out, inputs=[(a, None)])
        elif family == 'stale_version':
            e.step(a, body + b'new')
            e.step(out, inputs=[(a, first)])
        elif family == 'identical_writers':
            e.step(a, body)
            e.step(out, inputs=[(a, None)])
        elif family == 'delayed_log':
            e.step(b, inputs=[(a, None)])
            e.step(out, inputs=[(b, None)])
            e.calls = [e.calls[2], e.calls[0], e.calls[1]]
        elif family == 'compound':
            e.step(b, inputs=[(a, None)])
            e.step(a, body + b'new')
            e.step(out, inputs=[(a, first), (b, None)])
        else:
            raise ValueError(family)
        return {'id': f'{family}-{seed}', 'family': family, 'seed': seed,
                'split': 'development' if FAMILIES.index(family) < 4 else 'held_out',
                'calls': e.calls, 'oracle': e.oracle, 'read_audit': e.audit,
                'write_audit': e.writes}


def observe(calls, condition):
    observed = json.loads(json.dumps(calls))
    for call in observed:
        for ref in [call['response'], *call['args']['inputs']]:
            if condition == 'paths':
                ref.pop('digest')
            if condition != 'versions':
                ref.pop('version')
    return observed
