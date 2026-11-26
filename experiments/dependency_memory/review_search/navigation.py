"""Bounded source exchange. All three editors search the same incumbent tree."""
import ast
import builtins
import re
from pathlib import Path

TEXT = {'.py', '.pyi', '.rst', '.md', '.toml', '.cfg', '.yaml', '.yml', '.txt', '.ini'}


class Repository:
    def __init__(self, root):
        self.root = root
        self.files = {p.relative_to(root).as_posix(): p for p in sorted(root.rglob('*'))
                      if p.is_file() and p.suffix in TEXT and p.stat().st_size <= 2_000_000}
        self.cache = {}

    def lines(self, path):
        if path not in self.cache:
            self.cache[path] = self.files[path].read_text(encoding='utf8', errors='replace').splitlines()
        return self.cache[path]

    def read(self, path, first, last):
        if path not in self.files:
            return 'Unknown text file.', []
        src = self.lines(path)
        first = max(1,first)
        last = min(first+139, last or first+49, len(src))
        rows = [f'{i}: {src[i-1]}' for i in range(first,last+1)]
        if not rows:
            return f'{path} has {len(src)} lines.', []
        return path+'\n'+'\n'.join(rows), [path]

    def search(self, query, prefix):
        files = [p for p in self.files if p.startswith(prefix)]
        if not query:
            return '\n'.join(files[:45]) or 'No paths.', files[:45]
        needle = query.casefold()
        matches = {p: [(i, s) for i,s in enumerate(self.lines(p),1) if needle in s.casefold()][:5] for p in files}
        hits = [(p,i,s) for j in range(5) for p,items in matches.items() for i,s in items[j:j+1]][:22]
        return render(hits)

    def neighbors(self, seeds):
        # Include the definition, repository-wide uses and definitions of non-builtin callees.
        names = {s[2].rsplit('.',1)[-1] for s in seeds}
        callees = set()
        frames = [(p,first,self.lines(p)[first-1]) for p,first,_,_ in seeds if p in self.files]
        for path,first,_,_ in seeds:
            if path not in self.files:
                continue
            tree = ast.parse('\n'.join(self.lines(path)))
            node = next((n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.lineno==first), None)
            if node:
                for n in ast.walk(node):
                    if isinstance(n,ast.Call) and isinstance(n.func,(ast.Name,ast.Attribute)):
                        name = n.func.id if isinstance(n.func,ast.Name) else n.func.attr
                        if name not in vars(builtins):
                            callees.add(name)
        uses = re.compile(r'\b(?:'+'|'.join(map(re.escape,sorted(names)))+r')\b') if names else None
        defs = re.compile(r'^\s*(?:async\s+)?def\s+('+'|'.join(map(re.escape,sorted(callees)))+r')\(') if callees else None
        groups = {}
        for p in self.files:
            direct, dependencies = [], []
            for i,line in enumerate(self.lines(p),1):
                if uses and uses.search(line): direct.append((p,i,line))
                elif defs and defs.search(line): dependencies.append((p,i,line))
            if direct or dependencies: groups[p] = direct + dependencies
        ranked = [h for j in range(5) for members in groups.values() for h in members[j:j+1]]
        return render(list(dict.fromkeys(frames+ranked))[:22])


def render(hits):
    rows = [(p,f'{p}:{i}: {s.strip()[:170]}') for p,i,s in hits]
    return '\n'.join(line for _,line in rows) or 'No matches.', [p for p,_ in rows]


def bounded(text, limit=7500):
    return text if len(text.encode())<=limit else text.encode()[:limit-55].decode('utf8','ignore')+'\n[Output clipped. Request a narrower range.]'
