"""Find methods coupled through directly referenced instance fields.

Source is parsed, never imported. These are syntactic candidates, not alias
analysis, verified invariants, reachability or complete side-effect summaries.
"""
import argparse
import ast
from collections import defaultdict
import json
import sys
from ..code_navigation import nav

MUTATORS = {'append', 'extend', 'insert', 'pop', 'remove', 'clear', 'update',
            'setdefault', 'sort', 'reverse', 'add', 'discard', 'difference_update',
            'intersection_update', '__setitem__', '__delitem__', '__iadd__'}


def decorators(node):
    return {nav.dotted(n.func if isinstance(n, ast.Call) else n) for n in node.decorator_list}


def events(index, symbol, method_names):
    node = symbol.node
    parameters = node.args.posonlyargs + node.args.args
    warnings, found, inherited = [], [], []
    if not parameters or 'staticmethod' in decorators(node) or 'classmethod' in decorators(node):
        return {'events': [], 'inherited_operations': [], 'warnings': ['non_instance_method_omitted']}
    receiver = parameters[0].arg
    nodes = list(nav.own_nodes(node))
    if any(isinstance(n, ast.Name) and n.id == receiver and isinstance(n.ctx, (ast.Store, ast.Del)) for n in nodes):
        return {'events': [], 'inherited_operations': [], 'warnings': ['receiver_reassigned_state_unresolved']}
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    lines = index.files[symbol.path]['lines']
    seen = set()

    def add(field, kind, item, operation=None):
        key = (field, kind, item.lineno, operation)
        if key in seen:
            return
        seen.add(key)
        found.append({'field': field, 'kind': kind, 'line': item.lineno,
                      'operation': operation, 'text': lines[item.lineno - 1]})

    for item in nodes:
        if isinstance(item, ast.Call):
            expression = nav.dotted(item.func)
            if expression in {'getattr', 'setattr', 'delattr'} and item.args and isinstance(item.args[0], ast.Name) and item.args[0].id == receiver:
                warnings.append('dynamic_attribute_access_unresolved')
            # Record base/super operations as evidence, not resolved inherited state.
            if isinstance(item.func, ast.Attribute):
                owner = item.func.value
                super_call = isinstance(owner, ast.Call) and isinstance(owner.func, ast.Name) and owner.func.id == 'super'
                explicit_receiver = item.args and isinstance(item.args[0], ast.Name) and item.args[0].id == receiver
                if super_call or (explicit_receiver and nav.dotted(owner) not in {receiver, None}):
                    inherited.append({'line': item.lineno, 'expression': ast.unparse(item.func),
                                      'text': lines[item.lineno - 1], 'status': 'unresolved_base_or_external_operation'})
        if not isinstance(item, ast.Attribute) or not isinstance(item.value, ast.Name) or item.value.id != receiver:
            continue
        if item.attr in method_names:
            continue
        kind = 'read'
        if isinstance(item.ctx, ast.Store):
            kind = 'assign'
        elif isinstance(item.ctx, ast.Del):
            kind = 'delete'
        parent = parents.get(item)
        if isinstance(parent, ast.AugAssign) and parent.target is item:
            kind = 'read_and_assign'
        add(item.attr, kind, item)
        cursor = item
        while isinstance(parents.get(cursor), (ast.Subscript, ast.Attribute)) and parents[cursor].value is cursor:
            cursor = parents[cursor]
            if isinstance(cursor.ctx, (ast.Store, ast.Del)):
                add(item.attr, 'contained_state_write_candidate', cursor)
        call = parents.get(cursor)
        if isinstance(cursor, ast.Attribute) and isinstance(call, ast.Call) and call.func is cursor:
            add(item.attr, 'mutation_call_candidate' if cursor.attr in MUTATORS else 'receiver_call_unresolved', call, cursor.attr)
        if isinstance(parent, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and getattr(parent, 'value', None) is item:
            warnings.append('field_alias_or_escape_unresolved')
        if isinstance(parent, (ast.Return, ast.Call)):
            warnings.append('field_alias_or_escape_unresolved')
    return {'events': sorted(found, key=lambda x: (x['line'], x['field'], x['kind'])),
            'inherited_operations': inherited, 'warnings': sorted(set(warnings))}


def inspect(index, target, *, offset=0, max_bytes=12000):
    if offset < 0 or not 1200 <= max_bytes <= 2_000_000:
        raise ValueError('Invalid offset or byte allowance')
    identifier = index.select(target)
    selected = index.symbols[identifier]
    owner = selected if isinstance(selected.node, ast.ClassDef) else index.symbols.get(selected.parent)
    if owner is None or not isinstance(owner.node, ast.ClassDef):
        raise ValueError('Select a class or one of its directly defined instance methods')
    methods = sorted((s for s in index.symbols.values() if s.parent == owner.id
                      and isinstance(s.node, (ast.FunctionDef, ast.AsyncFunctionDef))), key=lambda s: s.start)
    # Property access is state-like; ordinary bound method references are not fields.
    method_names = {s.node.name for s in methods if 'property' not in decorators(s.node)}
    analyzed = {s.id: events(index, s, method_names) for s in methods}
    by_field = defaultdict(dict)
    for symbol, data in analyzed.items():
        for event in data['events']:
            by_field[event['field']].setdefault(symbol, []).append(event)
    fields = sorted(by_field if selected is owner else
                    {event['field'] for event in analyzed[identifier]['events']})
    rows = []
    for field in fields:
        for other, references in sorted(by_field[field].items(), key=lambda x: index.symbols[x[0]].start):
            if selected is not owner and other == identifier:
                continue
            rows.append({'field': field, 'symbol': index.brief(other),
                         'accesses': references[:8], 'omitted_accesses': max(0, len(references) - 8),
                         'relationship': 'same_class_direct_field_reference_candidate',
                         'warnings': analyzed[other]['warnings']})
    packet = index.envelope('state_map')
    packet.update(version='shared-state-v1', target=index.brief(identifier),
        owner={'id': owner.id, 'signature': owner.signature, 'bases': [ast.unparse(b) for b in owner.node.bases]},
        target_accesses=analyzed[identifier]['events'][:16] if selected is not owner else [],
        omitted_target_accesses=max(0, len(analyzed[identifier]['events']) - 16) if selected is not owner else 0,
        inherited_operations=analyzed[identifier]['inherited_operations'][:8] if selected is not owner else [],
        omitted_inherited_operations=max(0, len(analyzed[identifier]['inherited_operations']) - 8) if selected is not owner else 0,
        warnings=analyzed[identifier]['warnings'] if selected is not owner else sorted({w for data in analyzed.values() for w in data['warnings']}),
        scope='Direct instance-field references within one lexical class. No alias, subclass, inheritance, descriptor, concurrency or runtime reachability proof. Mutation names are heuristic candidates. Exact access lines are not complete method bodies.',
        fields=fields[:40], omitted_fields=max(0, len(fields) - 40), total_relationships=len(rows),
        offset=offset, items=rows[offset:offset + 24], next_offset=offset + min(24, max(0, len(rows) - offset)),
        follow_up='Read the exact symbol with the ordinary source reader for its full definition. Re-run this view after edits; source hashes identify the revision.')
    packet.update(budget_bytes=max_bytes, response_bytes=0)
    while True:
        packet['next_offset'] = offset + len(packet['items']) if offset + len(packet['items']) < len(rows) else None
        packet['omitted_items'] = max(0, len(rows) - offset - len(packet['items']))
        packet['truncated'] = bool(packet['omitted_items'] or packet['omitted_target_accesses']
            or packet['omitted_fields'] or packet['omitted_inherited_operations']
            or any(x['omitted_accesses'] for x in packet['items']))
        for _ in range(12):
            size = len(nav.encode(packet))
            if packet['response_bytes'] == size:
                break
            packet['response_bytes'] = size
        if size <= max_bytes and (packet['items'] or offset >= len(rows)):
            return packet
        if packet['items']:
            packet['items'].pop()
            continue
        error = {'version': 'shared-state-v1', 'error': 'Metadata or one relationship does not fit; increase --max-bytes.',
                 'snapshot_sha256': index.snapshot, 'items': [], 'truncated': True,
                 'offset': offset, 'next_offset': offset, 'budget_bytes': max_bytes, 'response_bytes': 0}
        for _ in range(12):
            size = len(nav.encode(error))
            if error['response_bytes'] == size:
                return error
            error['response_bytes'] = size
        raise AssertionError('Response length failed to stabilize')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--max-bytes', type=int, default=12000)
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--expected-snapshot')
    parser.add_argument('target')
    args = parser.parse_args(argv)
    try:
        index = nav.Index(args.root)
        if args.expected_snapshot and args.expected_snapshot != index.snapshot:
            raise ValueError('Source changed; refresh the state view')
        sys.stdout.buffer.write(nav.encode(inspect(index, args.target, offset=args.offset, max_bytes=args.max_bytes)))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(json.dumps({'error': str(exc), 'version': 'shared-state-v1'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
