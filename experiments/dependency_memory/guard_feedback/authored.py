"""Check the two complete upstream modules against authors' original literal tests."""
import ast
from collections import Counter
from textwrap import dedent
from . import amended
from .common import ARMS, OUT, cases, read, save, sha
from .referee import get_answer


def fixture(c):
    src=c['provenance']['upstream_tests']['full_text']
    tree=ast.parse(src)
    checks=c['provenance']['independent_upstream_checks']['executed_functions']
    bodies={f.name:dedent(ast.get_source_segment(src,f)) for f in ast.walk(tree)
            if isinstance(f,ast.FunctionDef) and f.name in checks}
    assert set(bodies)==set(checks)
    if c['slug']=='inflection-40':
        table=next(n for n in tree.body if isinstance(n,ast.Assign) and n.targets[0].id=='SINGULAR_TO_PLURAL')
        pairs=ast.literal_eval(table.value)
        probes=[dict(id=f'{name}/{i}',args=[name,a,b]) for name in checks for i,(a,b) in enumerate(pairs)]
        adapter='\n\n'.join(bodies.values())+('\n\ndef observe(module,args):\n    global inflection\n    inflection=module\n'
            '    globals()[args[0]](args[1],args[2])\n    return True\n')
    else:
        probes=[dict(id=checks[0],args=None)]
        adapter='import unittest\n'+bodies[checks[0]]+('\n\ndef observe(module,args):\n    global PRE_TRANSLATIONS\n'
                '    PRE_TRANSLATIONS=module.PRE_TRANSLATIONS\n    test_pre_translation(unittest.TestCase())\n    return True\n')
    return dict(slug=c['slug']+'-upstream',adapter=adapter,probes=probes)


def main():
    cs=cases()
    rows=read(OUT/'final-grades.json.gz')
    data={}
    for slug in ('inflection-40','slugify-148'):
        c=cs[slug]
        spec=fixture(c)
        chosen={}
        def run(src):
            key=sha(src.encode())
            if key not in chosen:
                v=amended.observations(spec,src)
                vals=v.get('values',{})
                chosen[key]=dict(tests=len(spec['probes']),passed=sum(x=={'return':True} for x in vals.values()),
                                 failed=[p['id'] for p in spec['probes'] if vals.get(p['id'])!={'return':True}],error=v.get('error'))
            return key
        historical,accepted=run(c['starter']),run(c['reference'])
        upstream=c['provenance']['independent_upstream_checks']['outcomes']
        assert chosen[historical]['passed']==upstream['starter']['passed'] and chosen[accepted]['passed']==upstream['reference']['passed']
        mapping={}
        totals={k:Counter() for k in ('first',*ARMS)}
        for v in rows:
            if v['slug']!=slug or not v.get('first'):
                continue
            base,_=get_answer(v['id'],c['starter'],c['starter'])
            for arm in ('first',*ARMS):
                src=base if arm=='first' else get_answer(v['id']+'-'+arm,base,c['starter'])[0]
                if src is None:
                    continue
                key=run(src)
                mapping[v['id']+'/'+arm]=key
                a=chosen[key]['passed']==chosen[key]['tests']
                totals[arm]['graded']+=1
                totals[arm]['upstream_complete']+=a
                totals[arm]['upstream_complete_private_incomplete']+=a and not v[arm]['private_pass']
        data[slug]=dict(unique=chosen,mapping=mapping,summary=totals,checks=len(spec['probes']))
    save(OUT/'authored-tests.json.gz',data)
    print({k:v['summary'] for k,v in data.items()})


if __name__=='__main__':
    main()
