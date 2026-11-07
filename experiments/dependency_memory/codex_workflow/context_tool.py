"""Optional, file-local source views for a coding agent. Standard library only.

Usage: python context_tool.py symbols path.py [--match text]
       python context_tool.py select path.py symbol [symbol ...]
       python context_tool.py group path.py symbol [symbol ...]

This selects source for reading, never rewrites the file. Ordinary file reads
remain available. Grouping is advisory syntactic analysis, not a proof that
edits have independent behavior. Imported implementations are not resolved.
"""
import argparse
import ast
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import time

VERSION = 'codex-workflow-context-v1'
DYNAMIC = {'eval', 'exec', 'globals', 'locals', 'vars', '__import__'}


def span(node):
    start = min([node.lineno] + [d.lineno for d in getattr(node, 'decorator_list', [])])
    return start, node.end_lineno


def references(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def analyze(source):
    tree = ast.parse(source)
    definitions, literals, retained, reason = {}, {}, [], None
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name in definitions or node.name in literals:
                reason = 'duplicate_binding'
            definitions[node.name] = node
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id.isupper():
            try:
                ast.literal_eval(node.value)
            except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
                retained.append(node)
            else:
                name = node.targets[0].id
                if name in definitions or name in literals:
                    reason = 'duplicate_binding'
                literals[name] = node
        else:
            retained.append(node)
            if not isinstance(node, (ast.Import, ast.ImportFrom)) and any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for n in ast.walk(node)):
                reason = 'conditional_definition'
        if isinstance(node, ast.ImportFrom) and any(a.name == '*' for a in node.names):
            reason = 'star_import'
    initial_refs = set()
    for node in retained:
        # Includes stores/deletes to keep literal bindings used by A += ... etc.
        initial_refs.update(n.id for n in ast.walk(node) if isinstance(n, ast.Name))
    if initial_refs & DYNAMIC:
        reason = 'dynamic_initialization'
    return definitions, literals, retained, initial_refs, reason


def source_view(source, roots):
    start = time.perf_counter()
    try:
        definitions, literals, retained, initial_refs, reason = analyze(source)
    except (SyntaxError, ValueError, RecursionError):
        definitions, literals, retained, initial_refs, reason = {}, {}, [], set(), 'parse_failure'
    roots = sorted(set(roots))
    if not roots or any(root not in definitions for root in roots):
        reason = reason or 'unknown_symbol'
    chosen, constants = set(), set()
    pending = roots + sorted(initial_refs & (definitions.keys() | literals.keys()))
    while pending and reason is None:
        name = pending.pop()
        if name in chosen or name in constants:
            continue
        if name in definitions:
            chosen.add(name)
            refs = references(definitions[name])
            if refs & DYNAMIC:
                reason = 'dynamic_selected_code'
                break
            pending.extend(sorted(refs & (definitions.keys() | literals.keys())))
        elif name in literals:
            constants.add(name)
    if reason:
        ranges = [[1, len(source.splitlines())]]
        chosen, constants = set(definitions), set(literals)
    else:
        nodes = retained + [definitions[n] for n in chosen] + [literals[n] for n in constants]
        raw = sorted(span(n) for n in nodes)
        ranges = []
        for lo, hi in raw:
            if ranges and lo <= ranges[-1][1] + 1:
                ranges[-1][1] = max(hi, ranges[-1][1])
            else:
                ranges.append([lo, hi])
    lines = source.splitlines(keepends=True)
    excerpts = [{'start_line': lo, 'end_line': hi, 'text': ''.join(lines[lo-1:hi])} for lo, hi in ranges]
    return {'version': VERSION, 'roots': roots, 'selected_symbols': sorted(chosen),
            'source_sha256': hashlib.sha256(source.encode()).hexdigest(),
            'source_bytes': len(source.encode()), 'selected_bytes': sum(len(x['text'].encode()) for x in excerpts),
            'fallback_reason': reason, 'excerpts': excerpts,
            'selection_seconds': time.perf_counter() - start,
            'scope': 'File-local syntactic view. Imports and other module initialization retained; imported implementations unresolved. Full-file reads remain available.'}


def groups(source, roots):
    roots = sorted(set(roots))
    views = {r: source_view(source, [r]) for r in roots}
    if len(roots) > 16 or any(v['fallback_reason'] for v in views.values()):
        return {'groups': [[r] for r in roots], 'reason': 'uncertainty_or_size_limit'}
    compatible = {(i, j): roots[i] not in views[roots[j]]['selected_symbols'] and roots[j] not in views[roots[i]]['selected_symbols'] for i in range(len(roots)) for j in range(i+1, len(roots))}
    @lru_cache(None)
    def solve(mask):
        if not mask:
            return ()
        i = next(i for i in range(len(roots)) if mask & (1 << i))
        rest = mask ^ (1 << i)
        options = [((i,),) + solve(rest)]
        for j in range(i+1, len(roots)):
            if rest & (1 << j) and compatible[i, j]:
                options.append(((i, j),) + solve(rest ^ (1 << j)))
        return min(options, key=lambda x: (len(x), x))
    return {'groups': [[roots[i] for i in group] for group in solve((1 << len(roots))-1)],
            'reason': None, 'scope': 'Advisory pairs under local closure only; shared state, imports and dynamic behavior can still couple edits.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['symbols', 'select', 'group'])
    p.add_argument('path', type=Path)
    p.add_argument('symbols', nargs='*')
    p.add_argument('--match', default='')
    a = p.parse_args()
    root = Path.cwd().resolve()
    path = a.path.resolve()
    if not path.is_relative_to(root) or path.is_symlink() or not path.is_file():
        p.error('Source must be a regular file inside the current repository')
    if path.stat().st_size > 2_000_000:
        p.error('Source exceeds the 2 MB helper bound; use an ordinary file read')
    source = path.read_text(encoding='utf-8')
    if a.command == 'symbols':
        defs, _, _, _, reason = analyze(source)
        result = {'path': path.relative_to(root).as_posix(), 'fallback_reason': reason,
                  'symbols': [{'name': n, 'kind': type(node).__name__, 'lines': list(span(node))}
                              for n, node in defs.items() if a.match.lower() in n.lower()]}
    else:
        if not a.symbols:
            p.error('At least one symbol is required')
        result = source_view(source, a.symbols) if a.command == 'select' else groups(source, a.symbols)
        result['path'] = path.relative_to(root).as_posix()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
