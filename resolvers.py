from vendor.agentprovenance import native


METHODS = ('native', 'native_event_order', 'exact_scalar', 'latest_path', 'version_control', 'inspector')


def resolve(calls, method):
    edges, decisions = set(), []
    if method in ('native', 'native_event_order'):
        if method == 'native_event_order':
            calls = sorted(calls, key=lambda call: call['completed'])
        summaries = native.summarize(native.normalize_tool_calls(calls))
        for index, target in enumerate(summaries):
            for source in summaries[:index]:
                if native.args_use_output(target, source):
                    edges.add((source['call']['id'], target['call']['id']))
        graph = native.build_graph(summaries, native.exact_artifact_edges(summaries))
        collisions = len([s for s in summaries if s['output']]) - len([
            node for node in graph['nodes'] if node['kind'] == 'Entity'])
        return {'edges': sorted(edges), 'decisions': decisions,
                'entity_collisions': collisions, 'native_graph': graph}
    for target in calls:
        prior = [source for source in calls
                 if source['completed'] < target['started']]
        for ref in target['args']['inputs']:
            candidates = [source for source in prior
                          if source['response']['path'] == ref['path']]
            rule = 'path'
            if method == 'exact_scalar':
                # Match metadata fields that the native routine actually recognizes.
                values = set(ref.values())
                candidates = [source for source in prior if values & {
                    source['response']['path'], source['response']['name']}]
            elif method == 'latest_path':
                candidates = sorted(candidates, key=lambda s: s['completed'])[-1:]
            elif method in ('version_control', 'inspector'):
                if 'version' in ref:
                    rule = 'version'
                    candidates = [s for s in candidates
                                  if s['response'].get('version') == ref['version']]
                elif 'digest' in ref:
                    rule = 'path_and_digest'
                    candidates = [s for s in candidates
                                  if s['response'].get('digest') == ref['digest']]
            else:
                raise ValueError(method)
            accepted = candidates if method == 'exact_scalar' or len(candidates) == 1 else []
            edges.update((s['id'], target['id']) for s in accepted)
            decisions.append({'target': target['id'], 'path': ref['path'], 'rule': rule,
                              'candidates': [s['id'] for s in candidates],
                              'accepted': [s['id'] for s in accepted],
                              'status': 'accepted' if accepted else 'ambiguous' if candidates else 'unresolved'})
    return {'edges': sorted(edges), 'decisions': decisions, 'entity_collisions': 0}
