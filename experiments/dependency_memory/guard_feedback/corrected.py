"""Finish preflight on actual callable behavior before issuing final feedback."""
import argparse
import ast
from . import amended, analysis, controls, design, persistent, replication, time_checks
from .common import OUT, PACKAGE, read, save

native=amended.observations


def normalize(source):
    if '__import__' not in source:
        return source
    try:
        tree=ast.parse(source)
    except SyntaxError:
        return source
    used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}
    prefix='_review_grader_module_'
    if any(n.startswith(prefix) for n in used) or any(isinstance(n,ast.Name) and n.id=='__import__' and isinstance(n.ctx,ast.Store) for n in ast.walk(tree)):
        return source
    mods=set()
    class Transform(ast.NodeTransformer):
        def visit_Call(self,node):
            if (isinstance(node.func,ast.Name) and node.func.id=='__import__' and len(node.args)==1 and not node.keywords and
                    isinstance(node.args[0],ast.Constant) and node.args[0].value in ('json','sys')):
                name=node.args[0].value
                mods.add(name)
                return ast.copy_location(ast.Name(prefix+name,ast.Load()),node)
            return self.generic_visit(node)
    tree=Transform().visit(tree)
    if not mods:
        return source
    pos=0
    for i,node in enumerate(tree.body):
        if (i==0 and isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str)) or (isinstance(node,ast.ImportFrom) and node.module=='__future__'):
            pos=i+1
        else:
            break
    tree.body[pos:pos]=[ast.Import([ast.alias(k,prefix+k)]) for k in sorted(mods)]
    return ast.unparse(ast.fix_missing_locations(tree))+'\n'


def observations(case,source,probe_ids=None,refresh=False):
    return native(case,normalize(source),probe_ids,refresh)


def setup():
    amended.setup()
    amended.observations=design.observations=analysis.observations=controls.observations=observations
    design.FILES=design.FILES+[PACKAGE/'corrected.py',PACKAGE/'IMPORTS.md']


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('act',choices=('pool','final','persistent','control','replication-final','time','grade','verify-authored'))
    act=p.parse_args().act
    setup()
    if act=='pool':
        design.transition(['first','extension'])
        rows=read(OUT/'panel-pooled.json.gz')['rows']
        assert not {k:r['error'] for k,r in rows.items() if 'error' in r}
    elif act=='final':
        design.final()
    elif act=='persistent':
        persistent.prepare()
    elif act=='control':
        controls.main()
        design.final('control')
    elif act=='replication-final':
        replication.prepare('replacement-final')
    elif act=='time':
        time_checks.measure()
    elif act=='verify-authored':
        from .authored import main
        main()
    else:
        main={'natural':analysis.rollup(analysis.analyze('final')),'cost':analysis.timing()}
        if (OUT/'allocations/control.json').exists():
            main['control']=analysis.rollup(analysis.analyze('control'))
        save(OUT/'results.json',main)
        persistent.analyze()
        replication.grade()
