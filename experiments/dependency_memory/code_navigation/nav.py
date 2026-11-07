"""Five read-only navigation tools for Python repositories (standard library).

python nav.py --root REPO map --query 'backward seek'
python nav.py --root REPO context path.py:Class.method --max-bytes 12000
python nav.py --root REPO impact path.py:function
python nav.py --root REPO tests path.py:function
python nav.py --root REPO batch path.py:first path.py:second

The graph contains static candidates, not complete runtime dependencies.
Repository source is parsed, never imported or executed. No network or model use.
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict, deque
from dataclasses import dataclass, field
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tokenize

VERSION = 'code-navigation-v1'
IGNORED = {'.git', '.hg', '.svn', '.venv', 'venv', 'env', 'node_modules',
           '__pycache__', '.pytest_cache', '.mypy_cache', '.tox', 'build', 'dist',
           'tmp', '.context-tool', '.code-nav'}
DYNAMIC = {'eval', 'exec', 'globals', 'locals', 'getattr', 'setattr', '__import__'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')


def words(text):
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    return set(re.findall(r'[a-z0-9]+', text.lower()))


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return base + '.' + node.attr if base else None
    return None


def own_nodes(node):
    """Visit a scope, excluding nested definitions and their bodies."""
    yield node
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            # Decorators/defaults/bases are evaluated in the enclosing scope.
            for deco in getattr(child, 'decorator_list', []):
                yield from own_nodes(deco)
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for default in child.args.defaults + child.args.kw_defaults:
                    if default is not None:
                        yield from own_nodes(default)
            if isinstance(child, ast.ClassDef):
                for base in child.bases:
                    yield from own_nodes(base)
            continue
        yield from own_nodes(child)


def test_path(path):
    p = Path(path)
    return (p.name.startswith('test_') or p.name.endswith('_test.py')
            or any(x in {'tests', 'test', 'testing'} for x in p.parts))


@dataclass
class Symbol:
    id: str
    path: str
    qualname: str
    node: ast.AST
    start: int
    end: int
    parent: str | None
    conditional: bool
    signature: str
    doc: str
    local_names: set = field(default_factory=set)
    globals: set = field(default_factory=set)
    global_writes: set = field(default_factory=set)
    warnings: list = field(default_factory=list)


class Index:
    def __init__(self, root, max_files=2000, max_file_bytes=2_000_000, max_total_bytes=50_000_000):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError('Repository root must be a directory')
        self.files, self.symbols = {}, {}
        self.by_name, self.by_module = defaultdict(list), defaultdict(list)
        self.outgoing, self.incoming = defaultdict(list), defaultdict(list)
        self.unresolved = defaultdict(list)
        self.skipped, self.enumeration = [], 'filesystem defaults (Git ignore rules unavailable)'
        self.limit_hit = False
        started = time.perf_counter()
        total = 0
        for relative in self._paths():
            if len(self.files) >= max_files:
                self.limit_hit = True
                self.skipped.append({'reason': 'file_count_limit', 'limit': max_files})
                break
            path = self.root / relative
            try:
                if path.is_symlink() or any(p.is_symlink() for p in path.parents if p != self.root and p.is_relative_to(self.root)):
                    self.skipped.append({'path': relative, 'reason': 'symlink'})
                    continue
                if not path.resolve().is_relative_to(self.root):
                    raise ValueError('outside_root')
                size = path.stat().st_size
                if size > max_file_bytes:
                    self.skipped.append({'path': relative, 'reason': 'file_size_limit'})
                    continue
                if total + size > max_total_bytes:
                    self.limit_hit = True
                    self.skipped.append({'path': relative, 'reason': 'total_size_limit'})
                    break
                raw = path.read_bytes()
                encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
                source = raw.decode(encoding)
                tree = ast.parse(source, filename=relative)
            except (OSError, SyntaxError, UnicodeError, ValueError, RecursionError) as exc:
                self.skipped.append({'path': relative, 'reason': type(exc).__name__})
                continue
            total += len(raw)
            module = relative[:-3].replace('/', '.')
            if module.endswith('.__init__'):
                module = module[:-9]
            elif module == '__init__':
                module = ''
            aliases = [module]
            if module.startswith('src.'):
                aliases.append(module[4:])
            unit = {'source': source, 'lines': source.splitlines(keepends=True),
                    'sha256': digest(raw), 'bytes': len(raw), 'tree': tree,
                    'module': aliases[-1], 'imports': {}, 'import_lines': [],
                    'bindings': defaultdict(list), 'assignments': defaultdict(list),
                    'rebound': set(), 'warnings': []}
            self.files[relative] = unit
            for alias in aliases:
                self.by_module[alias].append(relative)
            self._definitions(relative, tree.body)
            self._imports(relative, tree)
        for symbol in self.symbols.values():
            self._references(symbol)
        self.snapshot = digest(encode([(p, self.files[p]['sha256']) for p in sorted(self.files)]))
        self.source_bytes = total
        self.index_seconds = time.perf_counter() - started

    def _paths(self):
        paths = None
        try:
            probe = subprocess.run(['git', '-C', str(self.root), 'rev-parse', '--show-toplevel'],
                                   capture_output=True, timeout=10, check=False)
            if probe.returncode == 0 and Path(os.fsdecode(probe.stdout).strip()).resolve() == self.root:
                p = subprocess.run(['git', '-C', str(self.root), 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                                   capture_output=True, timeout=10, check=False)
                if p.returncode == 0:
                    paths = [os.fsdecode(x) for x in p.stdout.split(b'\0') if x]
                    self.enumeration = 'git tracked and untracked nonignored files'
        except (OSError, subprocess.TimeoutExpired):
            pass
        if paths is None:
            paths = []
            for folder, dirs, files in os.walk(self.root, followlinks=False):
                dirs[:] = sorted(d for d in dirs if d not in IGNORED and not d.startswith('.')
                                 and not (Path(folder) / d).is_symlink())
                paths.extend((Path(folder) / name).relative_to(self.root).as_posix() for name in sorted(files))
        for relative in sorted(set(paths)):
            p = Path(relative)
            if p.suffix != '.py' or any(x in IGNORED or x.startswith('.') for x in p.parts):
                continue
            if p.is_absolute() or '..' in p.parts:
                continue
            yield p.as_posix()

    def _definitions(self, path, body, prefix='', parent=None, conditional=False):
        unit = self.files[path]
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qual = prefix + node.name
                start = min([node.lineno] + [x.lineno for x in node.decorator_list])
                identifier = f'{path}:{qual}@{start}'
                if isinstance(node, ast.ClassDef):
                    signature = 'class ' + node.name + '(' + ', '.join(ast.unparse(b) for b in node.bases) + ')'
                else:
                    signature = ('async ' if isinstance(node, ast.AsyncFunctionDef) else '') + 'def ' + node.name + '(' + ast.unparse(node.args) + ')'
                symbol = Symbol(identifier, path, qual, node, start, node.end_lineno,
                                parent, conditional, signature[:260], (ast.get_docstring(node) or '')[:400])
                scope = list(own_nodes(node))
                symbol.globals = {name for x in scope if isinstance(x, ast.Global) for name in x.names}
                symbol.local_names = {x.id for x in scope if isinstance(x, ast.Name) and isinstance(x.ctx, (ast.Store, ast.Del))}
                for binding in scope:
                    if isinstance(binding, (ast.Import, ast.ImportFrom)):
                        symbol.local_names.update(alias.asname or (alias.name.split('.')[0] if isinstance(binding, ast.Import) else alias.name)
                                                  for alias in binding.names)
                    if isinstance(binding, ast.ExceptHandler) and binding.name:
                        symbol.local_names.add(binding.name)
                if not isinstance(node, ast.ClassDef):
                    symbol.local_names.update(x.arg for x in ast.walk(node.args) if isinstance(x, ast.arg))
                symbol.global_writes = symbol.local_names & symbol.globals
                symbol.local_names -= symbol.globals
                if conditional:
                    symbol.warnings.append('conditional_definition')
                if node.decorator_list:
                    symbol.warnings.append('decorated_definition')
                if any(isinstance(x, ast.Call) and dotted(x.func) in DYNAMIC for x in scope):
                    symbol.warnings.append('dynamic_lookup_or_execution')
                if any(isinstance(x, ast.Nonlocal) for x in scope):
                    symbol.warnings.append('nonlocal_state')
                self.symbols[identifier] = symbol
                self.by_name[(path, qual)].append(identifier)
                if not prefix:
                    unit['bindings'][node.name].append(identifier)
                self._definitions(path, node.body, qual + '.', identifier, conditional)
            else:
                # Conditional definitions remain navigable, with explicit uncertainty.
                for _, value in ast.iter_fields(node):
                    if isinstance(value, list):
                        stmts = [x for x in value if isinstance(x, ast.stmt)]
                        self._definitions(path, stmts, prefix, parent, True)
                    elif isinstance(value, ast.ExceptHandler):
                        self._definitions(path, value.body, prefix, parent, True)
                if isinstance(node, (ast.Try, ast.TryStar)):
                    for handler in node.handlers:
                        self._definitions(path, handler.body, prefix, parent, True)

    def _imports(self, path, tree):
        unit = self.files[path]
        package = unit['module'] if path.endswith('/__init__.py') or path == '__init__.py' else unit['module'].rpartition('.')[0]
        for node in own_nodes(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    for name in ast.walk(target):
                        if isinstance(name, ast.Name) and isinstance(name.ctx, ast.Store):
                            unit['assignments'][name.id].append(node)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                unit['import_lines'].append((node.lineno, node.end_lineno))
                for alias in node.names:
                    if alias.name == '*':
                        unit['warnings'].append('star_import_unresolved')
                        continue
                    if isinstance(node, ast.Import):
                        local = alias.asname or alias.name.split('.')[0]
                        target = alias.name if alias.asname else local
                    else:
                        base = node.module or ''
                        if node.level:
                            segments = package.split('.') if package else []
                            keep = len(segments) - node.level + 1
                            base = '.'.join(segments[:max(0, keep)] + ([base] if base else []))
                        target = '.'.join(x for x in [base, alias.name] if x)
                        local = alias.asname or alias.name
                    previous = unit['imports'].get(local)
                    if previous and previous != target:
                        unit['rebound'].add(local)
                    unit['imports'][local] = target
            elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                unit['rebound'].add(node.id)

    def _global_target(self, name, seen=None):
        seen = set() if seen is None else seen
        if name in seen or len(seen) > 12:
            return []
        seen.add(name)
        parts = name.split('.')
        for n in range(len(parts) - 1, 0, -1):
            module, qual = '.'.join(parts[:n]), '.'.join(parts[n:])
            matches = self.by_module.get(module, [])
            if len(matches) != 1:
                continue
            path = matches[0]
            unit = self.files[path]
            first, _, rest = qual.partition('.')
            if first in unit['rebound']:
                return []
            direct = self.by_name.get((path, qual), [])
            if direct:
                return direct
            imported = unit['imports'].get(first)
            if imported:
                return self._global_target(imported + ('.' + rest if rest else ''), seen)
        return []

    def resolve_reference(self, symbol, expression):
        first, _, rest = expression.partition('.')
        unit = self.files[symbol.path]
        parent = self.symbols.get(symbol.parent)
        if first in {'self', 'cls'} and rest and parent and isinstance(parent.node, ast.ClassDef):
            return self.by_name.get((symbol.path, parent.qualname + '.' + rest), [])
        if first in symbol.local_names or first in symbol.global_writes:
            return []
        cursor = symbol
        while cursor:
            if not isinstance(cursor.node, ast.ClassDef):
                local = self.by_name.get((symbol.path, cursor.qualname + '.' + expression), [])
                if local:
                    return local
                if cursor is not symbol and first in cursor.local_names:
                    return []
            cursor = self.symbols.get(cursor.parent)
        if first in unit['rebound']:
            return []
        direct = self.by_name.get((symbol.path, expression), [])
        if direct:
            return direct
        if first in unit['imports']:
            return self._global_target(unit['imports'][first] + ('.' + rest if rest else ''))
        return []

    def _references(self, symbol):
        scope = list(own_nodes(symbol.node))
        parent = {child: node for node in scope for child in ast.iter_child_nodes(node)}
        seen = set()
        for node in scope:
            if not isinstance(node, (ast.Name, ast.Attribute)) or not isinstance(node.ctx, ast.Load):
                continue
            owner = parent.get(node)
            if isinstance(owner, ast.Attribute) and owner.value is node:
                continue
            expression = dotted(node)
            if not expression:
                continue
            kind = 'call' if isinstance(owner, ast.Call) and owner.func is node else 'reference'
            targets = self.resolve_reference(symbol, expression)
            if len(targets) != 1:
                if kind == 'call':
                    self.unresolved[symbol.id].append({'expression': expression, 'line': node.lineno,
                                                      'reason': 'ambiguous' if targets else 'not_statically_resolved'})
                continue
            target = targets[0]
            key = (target, node.lineno, kind)
            if key in seen:
                continue
            seen.add(key)
            edge = {'from': symbol.id, 'to': target, 'line': node.lineno,
                    'expression': expression, 'kind': kind, 'confidence': 'static_candidate'}
            self.outgoing[symbol.id].append(edge)
            self.incoming[target].append(edge)

    def select(self, selector):
        if selector in self.symbols:
            return selector
        matches = [s.id for s in self.symbols.values()
                   if selector in {s.qualname, s.node.name, s.path + ':' + s.qualname}]
        if not matches:
            raise ValueError('Unknown symbol; use map to obtain an exact symbol ID: ' + selector)
        if len(matches) != 1:
            raise ValueError('Ambiguous symbol; use a map ID: ' + selector + '; ' + ', '.join(matches[:8]))
        return matches[0]

    def brief(self, identifier):
        s = self.symbols[identifier]
        return {'id': identifier, 'path': s.path, 'name': s.qualname,
                'lines': [s.start, s.end], 'signature': s.signature,
                'source_sha256': self.files[s.path]['sha256'],
                'warnings': sorted(set(s.warnings + self.files[s.path]['warnings']))}

    def walk(self, roots, reverse=False, depth=2):
        seen = {r: [] for r in roots}
        queue = deque((r, 0) for r in roots)
        graph = self.incoming if reverse else self.outgoing
        while queue:
            current, level = queue.popleft()
            if level >= depth:
                continue
            for edge in graph[current]:
                nxt = edge['from'] if reverse else edge['to']
                if nxt not in seen:
                    seen[nxt] = seen[current] + [edge]
                    queue.append((nxt, level + 1))
        return seen

    def envelope(self, command):
        return {'version': VERSION, 'command': command, 'snapshot_sha256': self.snapshot,
                'index': {'python_files': len(self.files), 'symbols': len(self.symbols),
                          'source_bytes': self.source_bytes, 'seconds': round(self.index_seconds, 6),
                          'enumeration': self.enumeration, 'limit_hit': self.limit_hit,
                          'skipped_count': len(self.skipped), 'skipped': self.skipped[:8]},
                'scope': 'Python static navigation candidates. Dynamic dispatch, aliases, runtime imports and external packages can be unresolved. Source is not executed.',
                'items': [], 'omitted_items': 0}

    def map(self, query='', limit=12, offset=0, include_tests=False):
        result = self.envelope('map')
        tokens = words(query)
        ranked = []
        for s in self.symbols.values():
            if not include_tests and test_path(s.path):
                continue
            name, path, doc = words(s.qualname), words(s.path), words(s.doc)
            partial = {t for t in tokens if any(t in n for n in name)} - name
            body = ''.join(self.files[s.path]['lines'][s.start-1:s.end])
            score = (20 * len(tokens & name) + 8 * len(partial) + 5 * len(tokens & path)
                     + 3 * len(tokens & doc) + len(tokens & words(body)))
            if query and query.lower() == s.node.name.lower():
                score += 100
            if tokens and not score:
                continue
            ranked.append((-score, s.path, s.start, s))
        ranked.sort(key=lambda r: r[:3])
        for negative, _, _, s in ranked[offset:offset+limit]:
            item = self.brief(s.id)
            partial_matches = {t for t in tokens if any(t in n for n in words(s.qualname))}
            item.update(score=-negative, doc=s.doc[:220],
                        matched_terms=sorted((tokens & (words(s.qualname) | words(s.path) | words(s.doc))) | partial_matches))
            result['items'].append(item)
        result.update(query=query, ranking='lexical name/path/doc/body matches; not semantic search',
                      total_matches=len(ranked), offset=offset,
                      next_offset=offset+len(result['items']) if offset+len(result['items']) < len(ranked) else None)
        return result

    def context(self, selectors, depth=1, start_line=None, limit=30):
        roots = list(dict.fromkeys(self.select(x) for x in selectors))
        if start_line is not None and len(roots) != 1:
            raise ValueError('--start-line requires exactly one target')
        result = self.envelope('context')
        result.update(roots=roots, depth=depth,
                      note='Reading packet, not executable code. Truncated lines and omitted definitions require follow-up reads.',
                      unresolved_calls={r: self.unresolved[r][:8] for r in roots})
        closure = self.walk(roots, depth=depth)
        chosen = roots + sorted(set(closure) - set(roots), key=lambda r: (len(closure[r]), r))
        seen_ranges = set()
        for identifier in chosen[:limit]:
            s = self.symbols[identifier]
            lo = start_line if identifier in roots and start_line is not None else s.start
            if lo < s.start or lo > s.end:
                raise ValueError('--start-line must lie inside the requested definition')
            item = self.brief(identifier)
            item.update(role='requested' if identifier in roots else 'dependency',
                        start_line=lo, end_line=s.end,
                        text=''.join(self.files[s.path]['lines'][lo-1:s.end]),
                        next_start_line=None)
            result['items'].append(item)
            seen_ranges.add((s.path, lo, s.end))
        # Imports and class headers aid interpretation, but never expand to a whole module.
        for identifier in chosen[:limit]:
            s = self.symbols[identifier]
            ranges = [(lo, hi, 'import') for lo, hi in self.files[s.path]['import_lines']]
            unit = self.files[s.path]
            pending = [x.id for x in own_nodes(s.node) if isinstance(x, ast.Name)
                       and isinstance(x.ctx, ast.Load) and x.id not in s.local_names]
            seen_names = set()
            while pending:
                name = pending.pop()
                if name in seen_names:
                    continue
                seen_names.add(name)
                for assignment in unit['assignments'].get(name, []):
                    ranges.append((assignment.lineno, assignment.end_lineno, 'module_binding'))
                    pending.extend(x.id for x in ast.walk(assignment) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load))
            parent = self.symbols.get(s.parent)
            if parent and isinstance(parent.node, ast.ClassDef):
                ranges.append((parent.start, parent.node.body[0].lineno - 1, 'class_header'))
            for lo, hi, role in ranges:
                key = (s.path, lo, hi)
                if key in seen_ranges or hi < lo:
                    continue
                seen_ranges.add(key)
                result['items'].append({'id': f'{s.path}:{role}@{lo}', 'path': s.path,
                    'source_sha256': self.files[s.path]['sha256'], 'role': role,
                    'start_line': lo, 'end_line': hi, 'text': ''.join(self.files[s.path]['lines'][lo-1:hi]),
                    'next_start_line': None})
        result['omitted_items'] = max(0, len(chosen) - limit)
        return result

    def impact(self, selector, depth=2, limit=20):
        root = self.select(selector)
        result = self.envelope('impact')
        result.update(target=self.brief(root), depth=depth, unresolved_calls=self.unresolved[root][:12])
        candidates = []
        for reverse, direction in ((True, 'incoming'), (False, 'outgoing')):
            for target, route in self.walk([root], reverse=reverse, depth=depth).items():
                if target == root:
                    continue
                item = self.brief(target)
                item.update(direction=direction, distance=len(route), evidence=route)
                candidates.append(item)
        candidates.sort(key=lambda r: (r['distance'], r['direction'], r['id']))
        result['items'] = candidates[:limit]
        result.update(total_matches=len(candidates), omitted_items=max(0, len(candidates)-limit))
        return result

    def test_candidates(self, root, depth=3):
        s = self.symbols[root]
        routes = self.walk([root], reverse=True, depth=depth)
        candidates = []
        for t in self.symbols.values():
            if not test_path(t.path) or not t.node.name.startswith('test') or isinstance(t.node, ast.ClassDef):
                continue
            parent = self.symbols.get(t.parent)
            if parent and not isinstance(parent.node, ast.ClassDef):
                continue
            body = ''.join(self.files[t.path]['lines'][t.start-1:t.end])
            if t.id in routes and t.id != root:
                route = routes[t.id]
                confidence, score = 'static_reference_path', 100 - len(route)
                reason = f'{len(route)} static reference edge(s) reach target'
            elif re.search(r'\b' + re.escape(s.node.name) + r'\b', body):
                route, confidence, score = [], 'text_match_only', 20
                reason = 'Target name occurs in test source; may be a different binding or a string'
            else:
                continue
            item = self.brief(t.id)
            probable_class = not parent or parent.node.name.startswith('Test') or any(
                (dotted(base) or '').endswith('TestCase') for base in parent.node.bases)
            candidate = t.path + '::' + t.qualname.replace('.', '::') if probable_class else t.path
            item.update(candidate_pytest_nodeid=candidate,
                        selection_scope='definition candidate' if probable_class else 'file; inherited test class collection is unresolved',
                        confidence=confidence, reason=reason, score=score, evidence=route)
            candidates.append(item)
        return sorted(candidates, key=lambda r: (-r['score'], r['id']))

    def tests(self, selector, depth=3, limit=12):
        root = self.select(selector)
        result = self.envelope('tests')
        candidates = self.test_candidates(root, depth)
        result.update(target=self.brief(root), items=candidates[:limit], total_matches=len(candidates),
                      omitted_items=max(0, len(candidates)-limit),
                      note='Candidates are not collected or executed. Confirm node IDs with pytest collection; fixture, parameterization and runtime links can be missing. Keep the normal regression suite.')
        return result

    def batch(self, selectors, max_batch_size=4, depth=3):
        roots = list(dict.fromkeys(self.select(x) for x in selectors))
        if len(roots) > 20:
            raise ValueError('At most 20 requested edits per batch proposal')
        reach = {r: self.walk([r], depth=depth) for r in roots}
        parent = {r: r for r in roots}
        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        links = []
        for i, a in enumerate(roots):
            for b in roots[i+1:]:
                sa, sb = self.symbols[a], self.symbols[b]
                reasons = []
                if b in reach[a] or a in reach[b]:
                    reasons.append('requested definitions reference one another')
                if sa.path == sb.path and sa.global_writes & sb.global_writes:
                    reasons.append('both write a named global')
                if sa.path == sb.path and max(sa.start, sb.start) <= min(sa.end, sb.end):
                    reasons.append('source ranges overlap')
                if reasons:
                    parent[find(b)] = find(a)
                shared = sorted((set(reach[a]) & set(reach[b])) - {a, b})
                if reasons or shared or sa.path == sb.path:
                    links.append({'first': a, 'second': b, 'coordination_reasons': reasons,
                                  'shared_dependencies': shared[:12], 'same_file': sa.path == sb.path})
        groups = defaultdict(list)
        for r in roots:
            groups[find(r)].append(r)
        units = sorted(groups.values(), key=lambda g: (-len(g), g))
        batches = []
        for unit in units:
            fitting = [b for b in batches if len(b) + len(unit) <= max_batch_size]
            def overlap(batch):
                existing = set().union(*(set(reach[r]) for r in batch))
                incoming = set().union(*(set(reach[r]) for r in unit))
                files = {self.symbols[r].path for r in batch} & {self.symbols[r].path for r in unit}
                return len(existing & incoming) + len(files)
            if fitting:
                max(fitting, key=overlap).extend(unit)
            else:
                batches.append(list(unit))
        result = self.envelope('batch')
        result.update(roots=roots, coordination_groups=list(groups.values()), links=links,
                      note='Advisory review and edit batches. No edits or parallel jobs are executed. Missing edges do not establish independence; same-file edits can conflict.')
        for batch in batches:
            members = set().union(*(set(reach[r]) for r in batch))
            ranges = defaultdict(set)
            individual = 0
            for r in batch:
                per_root = defaultdict(set)
                for identifier in reach[r]:
                    s = self.symbols[identifier]
                    per_root[s.path].update(range(s.start, s.end+1))
                    ranges[s.path].update(range(s.start, s.end+1))
                individual += sum(len(self.files[p]['lines'][n-1].encode('utf-8')) for p, ns in per_root.items() for n in ns)
            union_bytes = sum(len(self.files[p]['lines'][n-1].encode('utf-8')) for p, ns in ranges.items() for n in ns)
            result['items'].append({'targets': batch, 'context_symbols': len(members),
                                    'selected_source_bytes_read_separately': individual,
                                    'selected_source_bytes_shared': union_bytes,
                                    'exceeds_requested_batch_size': len(batch) > max_batch_size,
                                    'measurement': 'Static source union only; excludes imports, tool JSON, model reasoning, tests and retries. Not token savings.'})
        return result


def bounded(result, max_bytes):
    """Bound the complete serialized response, keeping truncation recoverable."""
    if max_bytes < 1200:
        raise ValueError('--max-bytes must be at least 1200')
    result['budget_bytes'] = max_bytes
    result['response_bytes'] = 0
    result['truncated'] = False
    # Reserve metadata and a fair source allowance for each requested symbol.
    if result['command'] == 'context':
        requested = [x for x in result['items'] if x.get('role') == 'requested']
        allowance = max(80, (max_bytes - 2000 - 500 * len(requested)) // max(1, len(requested)))
        for item in result['items']:
            lines = item['text'].splitlines(keepends=True)
            kept, used = [], 0
            cap = allowance if item.get('role') == 'requested' else max(80, allowance // 2)
            for line in lines:
                if used + len(encode(line)) > cap:
                    break
                kept.append(line)
                used += len(encode(line))
            if len(kept) < len(lines):
                item['text'] = ''.join(kept)
                item['next_start_line'] = item['start_line'] + len(kept)
                item['end_line'] = item['next_start_line'] - 1
                item['continuation'] = 'Repeat context for this symbol with --start-line set to next_start_line; increase --max-bytes if one line does not fit.'
                result['truncated'] = True
    while len(encode(result)) + 8 > max_bytes:
        result['truncated'] = True
        if result['items']:
            removed = result['items'].pop()
            result['omitted_items'] += 1
            if result['command'] == 'map':
                result['next_offset'] = result.get('offset', 0) + len(result['items'])
            continue
        # Very long target IDs or metadata are still bounded and explicitly refused.
        result = {'version': VERSION, 'command': result['command'], 'snapshot_sha256': result['snapshot_sha256'],
                  'error': 'Response metadata exceeds budget; increase --max-bytes or request fewer targets.',
                  'truncated': True, 'budget_bytes': max_bytes, 'response_bytes': 0, 'items': []}
    for _ in range(5):
        actual = len(encode(result))
        if result['response_bytes'] == actual:
            break
        result['response_bytes'] = actual
    assert len(encode(result)) <= max_bytes
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--max-files', type=int, default=2000)
    parser.add_argument('--expected-snapshot', help='Refuse a result if indexed source has changed')
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('map', 'context', 'impact', 'tests', 'batch'):
        p = sub.add_parser(name)
        p.add_argument('--max-bytes', type=int, default=12000)
        if name == 'map':
            p.add_argument('--query', default='')
            p.add_argument('--offset', type=int, default=0)
            p.add_argument('--include-tests', action='store_true')
        else:
            p.add_argument('targets', nargs='+' if name in {'context', 'batch'} else 1)
            p.add_argument('--depth', type=int, default=1 if name == 'context' else 3)
        if name not in {'batch'}:
            p.add_argument('--limit', type=int, default=12)
        if name == 'context':
            p.add_argument('--start-line', type=int)
        if name == 'batch':
            p.add_argument('--batch-size', type=int, default=4)
    args = parser.parse_args(argv)
    try:
        if args.max_files < 1 or args.max_files > 10000:
            raise ValueError('--max-files must lie between 1 and 10000')
        if args.max_bytes < 1200 or args.max_bytes > 2_000_000:
            raise ValueError('--max-bytes must lie between 1200 and 2000000')
        if getattr(args, 'depth', 0) not in range(0, 9):
            raise ValueError('--depth must lie between 0 and 8')
        if not 1 <= getattr(args, 'limit', 1) <= 100:
            raise ValueError('--limit must lie between 1 and 100')
        if getattr(args, 'offset', 0) < 0 or not 1 <= getattr(args, 'batch_size', 1) <= 20:
            raise ValueError('Invalid offset or batch size')
        index = Index(args.root, max_files=args.max_files)
        if args.expected_snapshot and args.expected_snapshot != index.snapshot:
            raise ValueError('Source changed since the supplied snapshot; refresh the map')
        if args.command == 'map':
            result = index.map(args.query, args.limit, args.offset, args.include_tests)
        elif args.command == 'context':
            result = index.context(args.targets, args.depth, args.start_line, args.limit)
        elif args.command == 'impact':
            result = index.impact(args.targets[0], args.depth, args.limit)
        elif args.command == 'tests':
            result = index.tests(args.targets[0], args.depth, args.limit)
        else:
            result = index.batch(args.targets, args.batch_size, args.depth)
        sys.stdout.buffer.write(encode(bounded(result, args.max_bytes)))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        sys.stderr.write(json.dumps({'error': str(exc), 'version': VERSION}) + '\n')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
