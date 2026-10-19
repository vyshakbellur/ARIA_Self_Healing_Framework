"""Structural observations about flat trace records; never repairs or infers edges."""
from collections import defaultdict


def audit_trace_links(records):
    if not isinstance(records, list) or any(not isinstance(r, dict) for r in records):
        raise ValueError('Expected a list of trace records')
    by_key, by_span = defaultdict(list), defaultdict(list)
    def identifier(value):
        return isinstance(value, str) and bool(value.strip())
    for i, row in enumerate(records):
        if identifier(row.get('span_id')):
            by_span[row['span_id']].append(i)
            if identifier(row.get('trace_id')):
                by_key[(row['trace_id'], row['span_id'])].append(i)
    output = []
    edges = {}
    for i, row in enumerate(records):
        trace, span, parent = row.get('trace_id'), row.get('span_id'), row.get('parent_id')
        same, other = [], []
        duplicate = identifier(trace) and identifier(span) and len(by_key[(trace, span)]) > 1
        if not identifier(trace) or not identifier(span):
            status = 'missing_identity'
        elif 'parent_id' not in row:
            status = 'parent_unspecified'
        elif parent is None:
            status = 'declared_root'
        elif not identifier(parent):
            status = 'invalid_parent_identity'
        else:
            same = by_key.get((trace, parent), [])
            other = [j for j in by_span.get(parent, []) if records[j].get('trace_id') != trace]
            if parent == span:
                status = 'self_parent'
            elif len(same) > 1:
                status = 'ambiguous_parent'
            elif len(same) == 1 and not duplicate:
                status = 'same_trace_parent_observed'
                edges[i] = same[0]
            elif duplicate:
                status = 'duplicate_child_identity'
            else:
                status = 'cross_trace_candidates_only' if other else 'parent_not_observed'
        output.append(dict(source_pointer=f'/records/{i}', trace_id=trace, span_id=span, parent_id=parent,
            status=status, duplicate_identity=bool(duplicate), same_trace_candidates=[f'/records/{j}' for j in same],
            cross_trace_candidates=[f'/records/{j}' for j in other]))
    # Only mark actual cycle members, not descendants that merely reach a cycle.
    for origin in edges:
        path, positions = [], {}
        node = origin
        while node in edges and node not in positions:
            positions[node] = len(path)
            path.append(node)
            node = edges[node]
        if node in positions:
            for member in path[positions[node]:]:
                output[member]['status'] = 'parent_cycle'
    return {'records': output, 'limitations': [
        'Identity/link structure only; no causal or temporal validation.',
        'Missing parents can result from sampling or incomplete export.',
        'Opaque identifiers preserved; no W3C encoding requirement imposed on this benchmark.',
        'Cross-trace candidates are not edges and are never automatically repaired.',
        'Same-trace linkage does not establish error propagation or a responsible commit.']}
