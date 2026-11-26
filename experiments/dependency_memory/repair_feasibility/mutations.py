"""Fixed candidate order and an independent structural matcher for editor submissions."""
import ast
import copy

from .runtime import names, safe_expression, sites

COMPARE = (ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE)


def dump(node):
    return ast.dump(node, include_attributes=False)


def scope(original, replacement):
    if not safe_expression(replacement):
        return 'unsupported'
    if isinstance(replacement,ast.Constant) and type(replacement.value) is bool:
        return 'truth'
    if (isinstance(replacement, ast.UnaryOp) and isinstance(replacement.op,ast.Not)
            and dump(replacement.operand)==dump(original)):
        return 'truth'
    if safe_expression(original) and set(names(replacement)) <= set(names(original)):
        return 'operands'
    return 'any'


def candidates(original):
    yield ast.Constant(False)
    yield ast.Constant(True)
    yield ast.UnaryOp(ast.Not(), copy.deepcopy(original))
    for index, node in enumerate(ast.walk(original)):
        if isinstance(node, ast.Compare):
            for pos, old in enumerate(node.ops):
                for op in COMPARE:
                    if type(old) is op:
                        continue
                    edited=copy.deepcopy(original)
                    list(ast.walk(edited))[index].ops[pos]=op()
                    yield edited
        if isinstance(node, ast.BoolOp):
            edited=copy.deepcopy(original)
            list(ast.walk(edited))[index].op = ast.Or() if isinstance(node.op,ast.And) else ast.And()
            yield edited


def proposals(original):
    seen={dump(original)}
    for expr in candidates(original):
        key=dump(expr)
        if key not in seen:
            seen.add(key)
            yield expr


def replaced(tree, line, expr):
    result=copy.deepcopy(tree)
    target=sites(result)[line]
    target.test=ast.copy_location(copy.deepcopy(expr),target.test)
    return ast.fix_missing_locations(result)


def semantics(tree):
    tree=copy.deepcopy(tree)
    # Sources include trailing module prose. A standalone literal has no effect in this runtime.
    for node in ast.walk(tree):
        if isinstance(node,(ast.Module,ast.FunctionDef)):
            node.body=[n for n in node.body if not (isinstance(n,ast.Expr)
                       and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str))]
    return tree


def match(tree, candidate):
    original, changed = semantics(tree), semantics(candidate)
    if dump(original) == dump(changed):
        return {'kind':'unchanged'}
    old, new = list(sites(original).values()), list(sites(changed).values())
    if len(old)==len(new):
        for left,right in zip(old,new):
            if dump(left.test)==dump(right.test):
                continue
            if dump(replaced(original,left.lineno,right.test))==dump(changed):
                klass=scope(left.test,right.test)
                return dict(kind='predicate',line=left.lineno,scope=klass,
                            old=ast.unparse(left.test),new=ast.unparse(right.test))
    return {'kind':'other edit'}
