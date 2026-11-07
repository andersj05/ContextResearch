"""Select exact source slices using reading cost and a declared evidence-loss proxy.

No source execution, model calls, hidden tests or repair references. Standalone
installation requires the unchanged navigation index beside this file as nav.py.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import time

try:
    import nav
except ImportError:
    from experiments.dependency_memory.code_navigation import nav

VERSION = 'context-controller-v2'
QUALITY_WEIGHT = 1800
ROUND_TRIP_BYTES = 350
BEAM_WIDTH = 80
MAX_SUPPORT = 8
STOP_WORDS = {'a', 'an', 'the', 'and', 'or', 'to', 'of', 'in', 'for', 'is', 'it',
              'this', 'that', 'with', 'when', 'from', 'be', 'as', 'on', 'by',
              'function', 'method', 'code', 'fix', 'return', 'self', 'none', 'true', 'false'}


def terms(text):
    return nav.words(text) - STOP_WORDS


def merge_ranges(ranges, gap=0):
    result = []
    for start, end in sorted(set(ranges)):
        if end < start:
            continue
        if result and start <= result[-1][1] + gap + 1:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def line_set(ranges):
    return {line for start, end in ranges for line in range(start, end + 1)}


def source(index, path, start, end):
    return ''.join(index.files[path]['lines'][start - 1:end])


@dataclass
class Evidence:
    start: int
    end: int
    kind: str
    weight: float
    overlap: int


def evidence_units(index, identifier, question):
    """Exact statement/header witnesses, not a proof of semantic completeness."""
    symbol = index.symbols[identifier]
    query = terms(question)
    units = {}

    def add(start, end, kind, weight):
        start, end = max(symbol.start, start), min(symbol.end, end)
        if end < start:
            return
        overlap = len(query & terms(source(index, symbol.path, start, end)))
        item = Evidence(start, end, kind, weight * (1 + .8 * min(2, overlap)), overlap)
        previous = units.get((start, end))
        if previous is None or item.weight > previous.weight:
            units[(start, end)] = item

    def visit(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            add(start, node.body[0].lineno - 1, 'interface', 3)
            for child in node.body:
                visit(child)
            return
        if isinstance(node, ast.ExceptHandler):
            add(node.lineno, node.body[0].lineno - 1, 'guard', 5)
            for child in node.body:
                visit(child)
            return
        if not isinstance(node, ast.stmt):
            return
        bodies = []
        for name in ('body', 'orelse', 'finalbody'):
            children = getattr(node, name, [])
            if children:
                bodies.append((name, children))
        if bodies:
            first = min(children[0].lineno for _, children in bodies)
            add(node.lineno, first - 1, 'guard', 4)
            for name, children in bodies:
                # Else/finally keywords have no separate AST node.
                if name != 'body' and children[0].lineno > node.lineno:
                    add(children[0].lineno - 1, children[0].lineno - 1, 'guard', 4)
                for child in children:
                    visit(child)
            for handler in getattr(node, 'handlers', []):
                visit(handler)
            return
        if isinstance(node, ast.Match):
            add(node.lineno, node.lineno, 'guard', 4)
            for case in node.cases:
                add(case.pattern.lineno, case.body[0].lineno - 1, 'guard', 4)
                for child in case.body:
                    visit(child)
            return
        kind, weight = 'statement', 1
        if isinstance(node, ast.Assert):
            kind, weight = 'assertion', 6
        elif isinstance(node, (ast.Return, ast.Raise)):
            kind, weight = 'outcome', 5
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Delete)):
            kind, weight = 'state', 3
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            kind, weight = 'docstring', .15
        add(node.lineno, node.end_lineno, kind, weight)

    visit(symbol.node)
    # A one-line definition can put its first statement on the header line.
    add(symbol.start, symbol.node.lineno, 'interface', 3)
    return sorted(units.values(), key=lambda u: (u.start, u.end, u.kind))


def view_ranges(index, identifier, question):
    s = index.symbols[identifier]
    units = evidence_units(index, identifier, question)
    header_end = max(s.node.lineno, s.node.body[0].lineno - 1)
    header = (s.start, header_end)
    ranked = sorted(units, key=lambda u: (-u.overlap, -u.weight, u.end - u.start, u.start))
    control = [u for u in units if u.kind in {'guard', 'interface'} or
               (u.kind in {'outcome', 'assertion'} and u.end - u.start <= 1)]
    control = sorted(control, key=lambda u: (-u.overlap, -u.weight, u.start))[:16]
    options = [
        ('signature', [header]),
        ('outline', [header] + [(u.start, u.end) for u in control]),
        ('focus', [header] + [(u.start, u.end) for u in control + ranked[:12]]),
        ('full', [(s.start, s.end)]),
    ]
    variants, seen = [], set()
    # Full wins the label if two variants have identical source.
    for label, ranges in reversed(options):
        ranges = tuple(merge_ranges(ranges, gap=2))
        if ranges not in seen:
            seen.add(ranges)
            variants.append({'name': label, 'ranges': ranges})
    variants.reverse()
    return units, variants


def support_candidates(index, roots, question):
    rows = {}

    def add(identifier, role, root, strength):
        if identifier in roots:
            return
        s = index.symbols[identifier]
        if any(index.symbols[r].path == s.path and index.symbols[r].start <= s.start
               and s.end <= index.symbols[r].end for r in roots):
            return
        overlap = len(terms(question) & terms(s.qualname + ' ' + s.doc))
        priority = min(1.2, strength + .12 * min(3, overlap))
        row = rows.setdefault(identifier, {'id': identifier, 'role': role,
                                          'priority': priority, 'roots': set(), 'overlap': overlap})
        row['roots'].add(root)
        if priority > row['priority']:
            row.update(priority=priority, role=role)

    for root in roots:
        for identifier in index.walk([root], depth=1):
            if identifier != root:
                add(identifier, 'callee', root, .65)
        incoming = index.walk([root], depth=1, reverse=True)
        for identifier in incoming:
            if identifier != root and not nav.test_path(index.symbols[identifier].path):
                add(identifier, 'caller', root, .5)
        for test in index.test_candidates(root, depth=2)[:3]:
            add(test['id'], 'public_test', root, .8 if test['confidence'] == 'static_reference_path' else .5)
    ordered = sorted(rows.values(), key=lambda r: (-r['priority'], -len(r['roots']), r['id']))
    chosen = []
    quotas = {'callee': 4, 'caller': 2, 'public_test': 2}
    for row in ordered:
        if sum(r['role'] == row['role'] for r in chosen) < quotas[row['role']]:
            chosen.append(row)
    for row in ordered:
        if len(chosen) >= MAX_SUPPORT:
            break
        if row not in chosen:
            chosen.append(row)
    return [{**r, 'roots': sorted(r['roots'])} for r in chosen[:MAX_SUPPORT]], len(ordered) > MAX_SUPPORT


def valid_seen(index, state):
    result, invalidated = {}, []
    for path, record in state.get('files', {}).items():
        unit = index.files.get(path)
        if not isinstance(record, dict):
            invalidated.append(path)
            continue
        if unit and record.get('sha256') == unit['sha256']:
            ranges = record.get('ranges', [])
            if isinstance(ranges, (list, tuple)) and all(isinstance(r, (list, tuple)) and len(r) == 2 and
                   all(isinstance(n, int) for n in r) and
                   1 <= r[0] <= r[1] <= len(unit['lines']) for r in ranges):
                result[path] = line_set(ranges)
        else:
            invalidated.append(path)
    return result, invalidated


def components(index, roots, question, seen):
    support, limited = support_candidates(index, roots, question)
    rows = [{'id': r, 'role': 'requested', 'priority': 1.5, 'roots': []} for r in roots] + support
    groups = []
    for row in rows:
        identifier = row['id']
        s = index.symbols[identifier]
        units, variants = view_ranges(index, identifier, question)
        if row['role'] != 'requested':
            variants.insert(0, {'name': 'deferred', 'ranges': ()})
        total = sum(u.weight for u in units) or 1
        for v in variants:
            covered = line_set(v['ranges']) | seen.get(s.path, set())
            v['coverage'] = sum(u.weight for u in units if set(range(u.start, u.end + 1)) <= covered) / total
        groups.append({**row, 'path': s.path, 'units': units, 'variants': variants,
                       'contracts': contract_ranges(index, [identifier]),
                       'full_bytes': len(source(index, s.path, s.start, s.end).encode('utf-8'))})
    return groups, limited


def contract_ranges(index, roots):
    """Retain directly referenced module bindings and enclosing class headers."""
    rows = []
    packet = index.context(roots, depth=0, limit=12)
    for item in packet['items']:
        if item.get('role') in {'module_binding', 'class_header'}:
            rows.append((item['path'], item['start_line'], item['end_line']))
    for root in roots:
        s = index.symbols[root]
        used = {n.id for n in ast.walk(s.node) if isinstance(n, ast.Name)}
        for node in index.files[s.path]['tree'].body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                aliases = {a.asname or (a.name.split('.')[0] if isinstance(node, ast.Import) else a.name)
                           for a in node.names}
                if used & aliases or '*' in aliases:
                    rows.append((s.path, node.lineno, node.end_lineno))
    return rows


def losses(groups, choices):
    coverage = {g['id']: g['variants'][choices[i]]['coverage'] for i, g in enumerate(groups[:len(choices)])}
    risk, future = 0., 0.
    for i, g in enumerate(groups[:len(choices)]):
        missing = 1 - coverage[g['id']]
        risk += g['priority'] * missing
        future += min(.95, g['priority'] / 2) * missing * (ROUND_TRIP_BYTES + g['full_bytes'])
        for root in g['roots']:
            # A joint contract is not fully represented when one endpoint is absent.
            risk += .3 * g['priority'] * (1 - min(coverage.get(root, 0), coverage[g['id']]))
    return risk, future


def render(index, roots, groups, choices, contracts, max_bytes, risk, state_count, limited):
    ranges = {}
    for path, start, end in contracts:
        ranges.setdefault(path, []).append((start, end))
    descriptions = []
    for i, g in enumerate(groups):
        variant = g['variants'][choices[i]] if i < len(choices) else {'name': 'pending', 'ranges': ()}
        descriptions.append({'symbol': g['id'], 'role': g['role'], 'view': variant['name']})
        ranges.setdefault(g['path'], []).extend(variant['ranges'])
        if variant['ranges']:
            for path, start, end in g['contracts']:
                ranges.setdefault(path, []).append((start, end))
    items = []
    for path in sorted(ranges):
        for start, end in merge_ranges(ranges[path]):
            items.append({'path': path, 'start_line': start, 'end_line': end,
                          'source_sha256': index.files[path]['sha256'],
                          'text': source(index, path, start, end)})
    packet = {'version': VERSION, 'command': 'context', 'snapshot_sha256': index.snapshot,
              'roots': roots, 'views': descriptions, 'items': items,
              'budget_bytes': max_bytes, 'response_bytes': 0,
              'selection': {'uncovered_evidence_score': round(risk, 6), 'known_source_lines': state_count,
                            'candidate_limit_hit': limited},
              'note': 'Exact source slices; gaps and deferred views are omitted evidence. Quality score is a static proxy, not repair confidence. Use --detail full or --start-line for more source.',
              'unresolved': [{'symbol': r, 'references': index.unresolved[r][:4]} for r in roots if index.unresolved[r]],
              'index_limits': {'files': len(index.files), 'bytes': index.source_bytes, 'limit_hit': index.limit_hit,
                               'skipped_files': len(index.skipped)},
              'truncated': any(v['view'] not in {'full', 'deferred'} for v in descriptions),
              'omitted_items': sum(v['view'] == 'deferred' for v in descriptions)}
    for _ in range(6):
        size = len(nav.encode(packet))
        if packet['response_bytes'] == size:
            break
        packet['response_bytes'] = size
    return packet


def select(index, selectors, question='', mode='quality', max_bytes=12000,
           state=None, start_line=None, detail='auto', quality_weight=QUALITY_WEIGHT):
    if mode not in {'reader', 'quality', 'cost'} or not 1200 <= max_bytes <= 2_000_000:
        raise ValueError('Invalid mode or byte budget (1200..2000000)')
    roots = list(dict.fromkeys(index.select(s) for s in selectors))
    if not 1 <= len(roots) <= 12:
        raise ValueError('Request one to twelve symbols')
    if detail not in {'auto', 'full'} or quality_weight < 0:
        raise ValueError('Invalid detail or quality weight')
    seen, invalidated = valid_seen(index, state or {})
    audit = {'mode': mode, 'roots': roots, 'state_invalidated_files': invalidated,
             'known_source_lines': sum(map(len, seen.values())), 'quality_weight': quality_weight,
             'snapshot_sha256': index.snapshot}
    if mode == 'reader' or start_line is not None or detail == 'full':
        depth = 1 if mode == 'reader' and detail == 'auto' and start_line is None else 0
        packet = nav.bounded(index.context(roots, depth=depth, start_line=start_line, limit=12), max_bytes)
        audit.update(view='continuation' if start_line is not None else 'explicit_full' if detail == 'full' else 'default_depth1',
                     candidates=[], optimizer_states=0)
        return packet, audit
    groups, limited = components(index, roots, question, seen)
    contracts = contract_ranges(index, roots)
    weight = 0 if mode == 'cost' else quality_weight
    beam = [((), 0., 0)]
    states = 0
    state_count = sum(map(len, seen.values()))
    for position, group in enumerate(groups):
        next_beam = []
        for choices, _, _ in beam:
            for option in range(len(group['variants'])):
                candidate = choices + (option,)
                risk, future = losses(groups, candidate)
                packet = render(index, roots, groups, candidate, contracts, max_bytes, risk, state_count, limited)
                size = len(nav.encode(packet))
                states += 1
                if size <= max_bytes:
                    objective = size + future + weight * risk
                    next_beam.append((candidate, objective, size))
        if not next_beam:
            packet = nav.bounded(index.context(roots, depth=0, limit=12), max_bytes)
            audit.update(view='budget_fallback', candidates=[g['id'] for g in groups], optimizer_states=states,
                         fallback_reason='No feasible exact signature/contract packet; original bounded continuation remains available.')
            return packet, audit
        beam = sorted(next_beam, key=lambda row: (row[1], row[2], row[0]))[:BEAM_WIDTH]
    choices, objective, _ = beam[0]
    risk, future = losses(groups, choices)
    packet = render(index, roots, groups, choices, contracts, max_bytes, risk, state_count, limited)
    assert len(nav.encode(packet)) <= max_bytes
    audit.update(view='fine_views', candidates=[{'id': g['id'], 'role': g['role'], 'priority': g['priority'],
                 'available_views': [v['name'] for v in g['variants']]} for g in groups],
                 selected_views=packet['views'], optimizer_states=states, beam_width=BEAM_WIDTH,
                 objective=objective, predicted_future_bytes=future, uncovered_evidence_score=risk,
                 candidate_limit_hit=limited, quality_weight=weight)
    return packet, audit


def update_state(index, state, packet):
    known, _ = valid_seen(index, state)
    ranges = {path: [(n, n) for n in lines] for path, lines in known.items()}
    for item in packet.get('items', []):
        if item.get('text') and 'start_line' in item and item['end_line'] >= item['start_line']:
            ranges.setdefault(item['path'], []).append((item['start_line'], item['end_line']))
    return {'version': 1, 'files': {path: {'sha256': index.files[path]['sha256'], 'ranges': merge_ranges(rows)}
                                   for path, rows in sorted(ranges.items())}}


def normalize_args(argv):
    global_names = {'--root', '--mode', '--max-bytes'}
    values = global_names | {'--query', '--offset', '--question', '--start-line', '--detail'}
    front, rest, i = [], [], 0
    while i < len(argv):
        token = argv[i]
        if token == '--':
            rest.extend(argv[i:])
            break
        name, equals, _ = token.partition('=')
        target = front if name in global_names else rest
        target.append(token)
        if name in values and not equals and i + 1 < len(argv):
            i += 1
            target.append(argv[i])
        i += 1
    return front + rest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--mode', choices=['reader', 'quality', 'cost'])
    parser.add_argument('--max-bytes', type=int, default=12000)
    sub = parser.add_subparsers(dest='command', required=True)
    mapping = sub.add_parser('map')
    mapping.add_argument('--query', default='')
    mapping.add_argument('--offset', type=int, default=0)
    reading = sub.add_parser('read')
    reading.add_argument('targets', nargs='+')
    reading.add_argument('--question', default='')
    reading.add_argument('--start-line', type=int)
    reading.add_argument('--detail', choices=['auto', 'full'], default='auto')
    args = parser.parse_args(normalize_args(list(sys.argv[1:] if argv is None else argv)))
    tool_dir = Path(__file__).resolve().parent
    config_path = tool_dir / 'config.json'
    config = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    mode = args.mode or config.get('mode', 'quality')
    state_path = tool_dir / 'state.json'
    state = {}
    state_error = None
    if config.get('telemetry') and state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding='utf-8'))
            if not isinstance(state, dict) or not isinstance(state.get('files', {}), dict):
                raise ValueError('Invalid state shape')
        except (ValueError, OSError) as exc:
            state, state_error = {}, type(exc).__name__
    started = time.perf_counter()
    try:
        index = nav.Index(args.root)
        if args.command == 'map':
            packet = nav.bounded(index.map(args.query, offset=args.offset), args.max_bytes)
            audit = {'mode': mode, 'view': 'map', 'query': args.query}
        else:
            packet, audit = select(index, args.targets, args.question, mode, args.max_bytes,
                                   state, args.start_line, args.detail)
        data = nav.encode(packet)
        after = update_state(index, state, packet)
        audit.update(command=args.command, response_bytes=len(data), response_sha256=nav.digest(data),
                     source_bytes=sum(len(x.get('text', '').encode('utf-8')) for x in packet['items']),
                     index_seconds=index.index_seconds, total_seconds=time.perf_counter() - started,
                     truncated=packet.get('truncated', False), omitted_items=packet.get('omitted_items', 0),
                     state_before=state, state_after=after, state_parse_error=state_error)
        if config.get('telemetry'):
            state_path.write_bytes(nav.encode(after))
            with (tool_dir / 'calls.jsonl').open('a', encoding='utf-8') as log:
                log.write(json.dumps(audit, sort_keys=True) + '\n')
        sys.stdout.buffer.write(data)
        return 0
    except (ValueError, OSError) as exc:
        print(json.dumps({'error': str(exc), 'command': args.command}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
