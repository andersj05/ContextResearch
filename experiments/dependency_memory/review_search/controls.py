"""Verify the two historical revisions and the outside-file counterfactual offline."""
import ast
import shutil
from pathlib import Path
from .capture import OUT, WORK, save
from .cases import rows
from ..trace_repair.runtime import run


def anchor(root, row):
    path, lineno = row['path'], row['line']
    tree = ast.parse((root/path).read_bytes())
    spans = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        start = min([node.lineno] + [d.lineno for d in node.decorator_list])
        if start <= lineno <= node.end_lineno:
            spans.append((node.end_lineno-start, node.lineno, node.name, node.end_lineno))
    if not spans:
        raise ValueError((path, lineno, 'no enclosing reviewed function'))
    _, first, name, last = min(spans)
    return [path,first,name,last]


def get_root(row, rev='before'):
    return WORK/'trees'/row[rev]


def controls():
    results = {}
    for case,row in rows().items():
        base, after = get_root(row), get_root(row,'after')
        hybrid = WORK/'controls'/case
        shutil.copytree(base,hybrid,dirs_exist_ok=True)
        # Replay only in-diff changes over the incumbent, with deletions respected.
        for rel in set(row['diff']).intersection(row['next']):
            if (after/rel).is_file():
                (hybrid/rel).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(after/rel, hybrid/rel)
            elif (hybrid/rel).is_file():
                (hybrid/rel).unlink()
        result = {name: {k: run(row, root, 'example', check=row[k],timeout=18) for k in ('public','hidden','reference') if k in row}
                  for name,root in [('before',base),('after',after),('inside_only',hybrid)]}
        result['anchor'] = anchor(base,row)
        results[case] = result
        print(case, result['anchor'], [(name,[(k,v['status'],v['detail'][-170:]) for k,v in grade.items()]) for name,grade in result.items() if name!='anchor'],flush=True)
    save(WORK/'controls.json',results)
    return results


if __name__ == '__main__':
    controls()
