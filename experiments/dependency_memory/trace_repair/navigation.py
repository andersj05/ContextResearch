"""Two initial lookups and the shared, repository-wide search/read interface."""
import ast
from collections import Counter
from functools import lru_cache
from pathlib import Path
import re

from ..repair_check_pilot.actors import STOP
from .frame import tests


def cut(text, limit, tail=False):
    data = text.encode()
    if len(data) <= limit:
        return text
    return (data[-limit:] if tail else data[:limit]).decode("utf8", "ignore") if limit > 0 else ""


@lru_cache(maxsize=64)
def inventory(root, package):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.py")
                  if (p.relative_to(root).as_posix().startswith((package + "/", "src/" + package + "/"))
                      or tests(p.relative_to(root).as_posix())))


def lines(root, rel):
    return (root / rel).read_text(encoding="utf-8-sig", errors="replace").splitlines()


def numbered(contents, start, end):
    return "\n".join(f"{i}: {contents[i-1]}" for i in range(max(1, start), min(end, len(contents)) + 1))


def lexical(task, check, root, files):
    tree = ast.parse(check)
    weights = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)):
            key = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
            weights[key.casefold()] += 10
        elif isinstance(node, ast.ImportFrom):
            for symbol in node.names:
                weights[symbol.name.casefold()] += 4
    for word in re.findall(r"[A-Za-z][\w]{2,}", task["title"]):
        weights[word.casefold()] += 5
    for word in re.findall(r"[A-Za-z][\w]{2,}", task["body"]):
        weights.setdefault(word.casefold(), 1)
    for word in STOP | {"assert", "list", "set", "tuple", "print", "repr", "dict", "len", task["package"]}:
        weights.pop(word, None)
    definitions = []
    fallback = []
    keywords = [w for w, _ in weights.most_common(3)]
    definition = re.compile(r"^\s*(?:class|(?:async )?def)\s+(\w+)")
    for path in files:
        if tests(path):
            continue
        content = lines(root, path)
        stem = Path(path).stem.casefold()
        if weights.get(stem):
            definitions.append((-weights[stem], path, 1, stem))
        for i, line in enumerate(content, 1):
            match = definition.match(line)
            if match and (name := match[1].casefold()) in weights:
                definitions.append((-weights[name], path, i, name))
            elif not definitions and len(fallback) < 8 and any(w in line.casefold() for w in keywords):
                fallback.append((0, path, i, "match"))
    return [[p, i, name, i] for _, p, i, name in sorted(definitions or fallback)[:8]]


def snippets(root, frames):
    parts = []
    allocation = (8000-2*max(0,len(frames)-1)) // max(1,len(frames))
    for path, first, name, last in frames:
        src = lines(root, path)
        header = f"{path} ({name})"
        remaining = allocation-len(header.encode())
        candidates = set(range(max(1,first-2),min(len(src),first+21)+1))
        candidates.update(range(max(1,last-6),min(len(src),last+6)+1))
        chosen = {}
        for i in sorted(candidates,key=lambda i:(min(abs(i-first),abs(i-last)),i)):
            line = cut(f"{i}: {src[i-1]}", min(350, allocation//3))
            if len(line.encode())+1 <= remaining:
                chosen[i] = line
                remaining -= len(line.encode())+1
        parts.append("\n".join([header]+[chosen[i] for i in sorted(chosen)]))
    return "\n\n".join(parts)


def listing(files, prefix):
    return "\n".join(p for p in files if p.casefold().startswith(prefix.casefold()))


def search(root, files, prefix, query):
    if not query:
        return listing(files, prefix)
    needle = query.casefold()
    hits = []
    for path in files:
        if not path.casefold().startswith(prefix.casefold()):
            continue
        for i, line in enumerate(lines(root, path), 1):
            if needle in line.casefold():
                hits.append(f"{path}:{i}: {line[:240]}")
                if len(hits) == 70:
                    return "\n".join(hits)
    return "\n".join(hits) or "No literal matches."
