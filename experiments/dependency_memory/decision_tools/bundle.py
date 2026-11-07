"""Keep complete requested definitions while choosing supporting source evidence.

The frozen v2 source-view library is reused unchanged. Full detail constrains
the requested definitions; it no longer disables selection of callers, callees
and public tests. No source execution or model call is performed here.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

try:
    import source_views as views
except ImportError:
    from experiments.dependency_memory.context_controller_v2 import controller as views

nav = views.nav
VERSION = 'decision-bundle-v1'
MODES = ('bundle', 'reader', 'cost', 'full_only')


def serialize(packet):
    """Account for the response length field itself, including UTF-8 bytes."""
    packet['response_bytes'] = 0
    for _ in range(12):
        data = nav.encode(packet)
        if packet['response_bytes'] == len(data):
            return data
        packet['response_bytes'] = len(data)
    raise ValueError('Response length did not stabilize')


def render(index, roots, groups, choices, max_bytes, limited):
    ranges, selected, deferred = {}, [], []
    for group, choice in zip(groups, choices):
        variant = group['variants'][choice]
        if not variant['ranges']:
            deferred.append(group['id'])
            continue
        selected.append({'symbol': group['id'], 'role': group['role'], 'view': variant['name']})
        ranges.setdefault(group['path'], []).extend(variant['ranges'])
        for path, start, end in group['contracts']:
            ranges.setdefault(path, []).append((start, end))
    items = []
    for path in sorted(ranges):
        for start, end in views.merge_ranges(ranges[path]):
            items.append({'path': path, 'start_line': start, 'end_line': end,
                          'source_sha256': index.files[path]['sha256'],
                          'text': views.source(index, path, start, end)})
    packet = {
        'version': VERSION, 'command': 'context', 'snapshot_sha256': index.snapshot,
        'roots': roots, 'views': selected, 'items': items,
        'deferred': deferred, 'budget_bytes': max_bytes, 'response_bytes': 0,
        'root_complete': True, 'support_complete': not deferred and all(
            row['view'] == 'full' for row in selected),
        'note': 'Requested definitions are complete. Supporting slices may omit gaps. Static links and evidence scores are fallible. Read a deferred symbol directly for its full source.',
        'unresolved': [{'symbol': r, 'references': index.unresolved[r][:4]}
                       for r in roots if index.unresolved[r]],
        'limits': {'candidate_limit_hit': limited, 'index_limit_hit': index.limit_hit,
                   'skipped_files': len(index.skipped)},
    }
    serialize(packet)
    return packet


def select(index, selectors, question='', mode='bundle', max_bytes=12000,
           state=None, start_line=None, detail='auto', quality_weight=views.QUALITY_WEIGHT,
           beam_width=views.BEAM_WIDTH, support=True):
    if mode not in MODES or type(max_bytes) is not int or not 1200 <= max_bytes <= 2_000_000:
        raise ValueError('Invalid mode or byte budget (1200..2000000)')
    if detail not in ('auto', 'full') or type(beam_width) is not int or not 1 <= beam_width <= 256:
        raise ValueError('Invalid detail or beam width (1..256)')
    if isinstance(quality_weight, bool) or not isinstance(quality_weight, (int, float)):
        raise ValueError('Invalid quality weight')
    import math
    if not math.isfinite(quality_weight) or quality_weight < 0:
        raise ValueError('Quality weight must be finite and nonnegative')
    roots = list(dict.fromkeys(index.select(s) for s in selectors))
    if not 1 <= len(roots) <= 12:
        raise ValueError('Request one to twelve symbols')
    state = {} if state is None else state
    if not isinstance(state, dict) or not isinstance(state.get('files', {}), dict):
        raise ValueError('Invalid source-state shape')
    seen, invalidated = views.valid_seen(index, state)
    audit = {'mode': mode, 'roots': roots, 'detail': detail,
             'state_invalidated_files': invalidated,
             'known_source_lines': sum(map(len, seen.values())),
             'snapshot_sha256': index.snapshot, 'quality_weight': quality_weight,
             'optimizer_states': 0, 'support_selected': 0, 'root_complete': None}
    if mode == 'reader':
        effective_detail = detail if support else 'full'
        packet, old_audit = views.select(index, selectors, question, 'reader', max_bytes,
                                         state, start_line, effective_detail)
        return packet, {**old_audit, 'version': VERSION, 'baseline_unchanged': True,
                        'explicit_support_disabled': not support}
    if start_line is not None or mode == 'full_only' or not support:
        packet = nav.bounded(index.context(roots, depth=0, start_line=start_line, limit=12), max_bytes)
        audit.update(view='continuation' if start_line is not None else 'explicit_support_disabled',
                     support_selection_enabled=False, candidates=[])
        return packet, audit

    groups, limited = views.components(index, roots, question, seen)
    for group in groups[:len(roots)]:
        group['variants'] = [v for v in group['variants'] if v['name'] == 'full']
        if len(group['variants']) != 1:
            raise ValueError('Requested definition lacks an exact full view')
    choices = tuple(0 for _ in groups)  # Requested full views; all support deferred.
    packet = render(index, roots, groups, choices, max_bytes, limited)
    if len(nav.encode(packet)) > max_bytes:
        packet = nav.bounded(index.context(roots, depth=0, limit=12), max_bytes)
        audit.update(view='root_budget_fallback', support_selection_enabled=True,
                     root_complete=False, candidates=[g['id'] for g in groups],
                     fallback_reason='Complete requested roots and their bindings do not fit; continue or increase the budget.')
        return packet, audit

    weight = 0 if mode == 'cost' else quality_weight

    def score(selected):
        risk, future = views.losses(groups, selected)
        candidate = render(index, roots, groups, selected, max_bytes, limited)
        size = len(nav.encode(candidate))
        return size + future + weight * risk, size

    objective, size = score(choices)
    beam = [(choices, objective, size)]
    states = 0
    for position in range(len(roots), len(groups)):
        expanded = []
        for prior, _, _ in beam:
            for option in range(len(groups[position]['variants'])):
                candidate = prior[:position] + (option,) + prior[position + 1:]
                objective, size = score(candidate)
                states += 1
                if size <= max_bytes:
                    expanded.append((candidate, objective, size))
        # Deferral remains feasible because all unprocessed groups were already
        # represented as deferred in the preceding serialized packet.
        if not expanded:
            raise AssertionError('A previously feasible deferral disappeared')
        beam = sorted(expanded, key=lambda row: (row[1], row[2], row[0]))[:beam_width]
    choices, objective, size = beam[0]
    risk, future = views.losses(groups, choices)
    packet = render(index, roots, groups, choices, max_bytes, limited)
    assert len(nav.encode(packet)) == size <= max_bytes
    audit.update(view='full_roots_selected_support', support_selection_enabled=True,
                 root_complete=True, optimizer_states=states, beam_width=beam_width,
                 candidates=[{'id': g['id'], 'role': g['role'], 'priority': g['priority'],
                              'available_views': [v['name'] for v in g['variants']]} for g in groups],
                 selected_views=packet['views'],
                 support_selected=sum(v['role'] != 'requested' for v in packet['views']),
                 selected_public_tests=sum(v['role'] == 'public_test' for v in packet['views']),
                 objective=objective, predicted_future_bytes=future,
                 uncovered_evidence_score=risk, quality_weight=weight,
                 candidate_limit_hit=limited)
    return packet, audit


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--mode', choices=MODES)
    parser.add_argument('--max-bytes', type=int, default=12000)
    sub = parser.add_subparsers(dest='command', required=True)
    mapping = sub.add_parser('map')
    mapping.add_argument('--query', default='')
    mapping.add_argument('--offset', type=int, default=0)
    reading = sub.add_parser('read')
    reading.add_argument('targets', nargs='+')
    reading.add_argument('--question', default='')
    reading.add_argument('--start-line', type=int)
    reading.add_argument('--detail', choices=('auto', 'full'), default='auto')
    reading.add_argument('--support', choices=('auto', 'none'), default='auto')
    args = parser.parse_args(views.normalize_args(list(sys.argv[1:] if argv is None else argv)))
    tool_dir = Path(__file__).resolve().parent
    config_path = tool_dir / 'config.json'
    config = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    mode = args.mode or config.get('mode', 'bundle')
    state_path = tool_dir / 'state.json'
    state, state_error = {}, None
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
                                   state, args.start_line, args.detail, support=args.support == 'auto')
        data = nav.encode(packet)
        after = views.update_state(index, state, packet)
        audit.update(command=args.command, response_bytes=len(data), response_sha256=nav.digest(data),
                     source_bytes=sum(len(x.get('text', '').encode('utf-8')) for x in packet['items']),
                     index_seconds=index.index_seconds, total_seconds=time.perf_counter() - started,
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
