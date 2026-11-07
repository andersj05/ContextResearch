"""Choose bounded source bundles using a declared future-read cost heuristic.

Standalone deployment: put the unchanged code_navigation/nav.py next to this
file as nav.py. Repository imports use the same implementation. No model calls,
source execution, persistent source cache, reference patches or evaluator inputs.
"""
import argparse
import ast
import copy
import json
from pathlib import Path
import sys
import time

try:
    from . import pinned_nav as nav
except ImportError:
    try:
        import nav
    except ImportError:
        from experiments.dependency_memory.code_navigation import nav

VERSION = 'context-controller-v1'
MAX_CANDIDATES = 8
DEFAULT_OVERHEAD = 1000
MODES = ('reader', 'batch', 'adaptive')


def _conditional_lines(node):
    """Branch/loop/exception bodies are weaker evidence of future need."""
    result = set()
    kinds = (ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While, ast.Try,
             ast.Match, ast.comprehension)
    for child in ast.walk(node):
        if isinstance(child, kinds):
            for descendant in ast.walk(child):
                if hasattr(descendant, 'lineno'):
                    result.add(descendant.lineno)
    return result


def candidates(index, roots, question):
    paths = [index.walk([r], depth=2) for r in roots]
    terms = nav.words(question)
    found = set().union(*(set(p) for p in paths)) - set(roots)
    rows = []
    for target in found:
        symbol = index.symbols[target]
        if any(index.symbols[r].path == symbol.path and
               index.symbols[r].start <= symbol.start <= symbol.end <= index.symbols[r].end
               for r in roots):
            continue  # Already inside an explicitly requested source range.
        routes = [p[target] for p in paths if target in p]
        distance = min(map(len, routes))
        # This is an uncalibrated need score used as a probability proxy.
        scores = []
        for route in routes:
            first = route[0]
            parent = index.symbols[first['from']]
            conditional = first['line'] in _conditional_lines(parent.node)
            scores.append((0.20 if conditional else 0.60) * (0.55 ** (len(route)-1)))
        overlap = len(terms & (nav.words(symbol.qualname) | nav.words(symbol.doc)))
        score = min(0.95, max(scores) + min(2, overlap) * 0.12 + (0.12 if len(routes)>1 else 0))
        rows.append({'id': target, 'distance': distance, 'need_score': round(score, 6),
                     'term_overlap': overlap, 'reachable_from_roots': len(routes)})
    rows.sort(key=lambda x: (x['distance'], -x['need_score'], x['id']))
    return rows[:MAX_CANDIDATES], len(rows) > MAX_CANDIDATES


def _packet(index, roots, selected, deferred, mode, pool_truncated, start_line=None):
    packet = index.context(roots + selected, depth=0, start_line=start_line,
                           limit=max(12, len(roots) + len(selected)))
    packet['roots'] = roots
    for item in packet['items']:
        if item.get('id') in selected:
            item['role'] = 'dependency'
    packet['selection'] = {
        'version': VERSION, 'mode': mode,
        'view': 'batch' if selected else 'narrow',
        'included_support': selected, 'deferred_support': deferred,
        'candidate_limit_hit': pool_truncated,
        'basis': 'static relationships and uncalibrated need scores; no semantic completeness guarantee',
    }
    return packet


def _price(packet):
    """Stable UTF-8 length proxy; measured response size is reported separately."""
    value = copy.deepcopy(packet)
    value['index']['seconds'] = 0
    return len(nav.encode(value)) + 90  # Common bounded-envelope fields.


def select(index, selectors, question='', mode='adaptive', max_bytes=12000,
           overhead=DEFAULT_OVERHEAD, start_line=None):
    if mode not in MODES or overhead < 0:
        raise ValueError('Unknown mode or negative overhead')
    roots = list(dict.fromkeys(index.select(x) for x in selectors))
    if not roots or len(roots) > 12:
        raise ValueError('Request between one and twelve roots')
    if start_line is not None:
        # Continuations always honor the requested symbol and position.
        packet = nav.bounded(index.context(roots, depth=0, start_line=start_line, limit=12), max_bytes)
        return packet, {'mode': mode, 'view': 'continuation', 'roots': roots, 'candidates': []}
    if mode == 'reader':
        packet = nav.bounded(index.context(roots, depth=1, limit=12), max_bytes)
        return packet, {'mode': mode, 'view': 'default_depth1', 'roots': roots, 'candidates': []}
    pool, pool_truncated = candidates(index, roots, question)
    identifiers = [r['id'] for r in pool]
    later = {r['id']: overhead + _price(index.context([r['id']], depth=0, limit=12)) for r in pool}
    options = []
    # Exact enumeration of a small heuristic objective, not exact task value.
    for mask in range(1 << len(pool)):
        chosen = [r['id'] for i, r in enumerate(pool) if mask & (1 << i)]
        deferred = [r['id'] for i, r in enumerate(pool) if not mask & (1 << i)]
        raw = _packet(index, roots, chosen, deferred, mode, pool_truncated)
        size = _price(raw)
        if chosen and size > max_bytes:
            continue  # Never gain by deliberately truncating added support.
        if chosen:
            preview = nav.bounded(copy.deepcopy(raw), max_bytes)
            complete = {item['id'] for item in preview['items']
                        if item.get('next_start_line') is None}
            if not set(chosen) <= complete:
                continue  # The reader also imposes per-definition allowances.
        objective = overhead + size + sum(r['need_score']*later[r['id']] for r in pool if r['id'] in deferred)
        options.append((objective, size, chosen, deferred, raw))
    if mode == 'adaptive':
        best = min(options, key=lambda x: (x[0], x[1], x[2]))
    else:
        # Fixed batch: largest fitting count, then stable pool order. Same pool.
        best = min(options, key=lambda x: (-len(x[2]), [identifiers.index(i) for i in x[2]], x[1]))
    objective, predicted_bytes, chosen, deferred, raw = best
    packet = nav.bounded(raw, max_bytes)
    audit = {'mode': mode, 'view': 'batch' if chosen else 'narrow', 'roots': roots,
             'candidates': pool, 'included_support': chosen, 'deferred_support': deferred,
             'candidate_limit_hit': pool_truncated, 'overhead_byte_equivalent': overhead,
             'predicted_packet_bytes': predicted_bytes, 'heuristic_objective': objective,
             'options_considered': len(options), 'snapshot_sha256': index.snapshot}
    return packet, audit


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--mode', choices=MODES)
    parser.add_argument('--max-bytes', type=int, default=12000)
    parser.add_argument('--overhead', type=int, default=DEFAULT_OVERHEAD)
    sub = parser.add_subparsers(dest='command', required=True)
    mapping = sub.add_parser('map')
    mapping.add_argument('--query', default='')
    mapping.add_argument('--offset', type=int, default=0)
    reading = sub.add_parser('read')
    reading.add_argument('targets', nargs='+')
    reading.add_argument('--question', default='')
    reading.add_argument('--start-line', type=int)
    args = parser.parse_args(argv)
    config_path = Path(__file__).with_name('config.json')
    config = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    mode = args.mode or config.get('mode', 'adaptive')
    started = time.perf_counter()
    try:
        index = nav.Index(args.root)
        if args.command == 'map':
            packet = nav.bounded(index.map(args.query, offset=args.offset), args.max_bytes)
            audit = {'mode': mode, 'view': 'map', 'query': args.query}
        else:
            packet, audit = select(index, args.targets, args.question, mode, args.max_bytes,
                                   args.overhead, args.start_line)
        data = nav.encode(packet)
        audit.update(command=args.command, response_bytes=len(data),
                     source_bytes=sum(len(x.get('text','').encode('utf-8')) for x in packet['items']),
                     index_seconds=index.index_seconds, total_seconds=time.perf_counter()-started,
                     truncated=packet.get('truncated',False), omitted_items=packet.get('omitted_items',0),
                     response_sha256=nav.digest(data))
        if config.get('telemetry', False):
            with Path(__file__).with_name('calls.jsonl').open('a', encoding='utf-8') as log:
                log.write(json.dumps(audit, sort_keys=True)+'\n')
        sys.stdout.buffer.write(data)
        return 0
    except (ValueError, OSError) as exc:
        print(json.dumps({'error': str(exc), 'command': args.command}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
