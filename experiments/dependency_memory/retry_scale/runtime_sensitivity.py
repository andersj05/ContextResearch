"""Repeat only unsupported standard-library RNG imports in a separate offline interpreter."""
import ast
import subprocess
import sys
from . import actor_grade
from .common import OUT,WORK,read,save


def source(ident):
    return read(OUT/'actors/episodes'/(ident+'.json'))['answer']


def main():
    tasks={r['slug']:r for r in read(OUT/'actor-freeze.json')['frame']}
    scores=read(OUT/'editors-grades.json.gz')
    if len(sys.argv)>1:
        ident=sys.argv[1]
        item=source(ident)
        tree=ast.parse(item)
        imports={n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)}
        imports.update(x.name for n in ast.walk(tree) if isinstance(n,ast.Import) for x in n.names)
        assert imports-actor_grade.MODULES=={'secrets'}
        actor_grade.MODULES=actor_grade.MODULES|{'secrets'}
        slug=next(r['slug'] for r in read(OUT/'actor-freeze.json')['schedule'] if r['id']==ident)
        g=actor_grade.grade(slug,item,tasks[slug]['public'])
        save(WORK/'rng-replay'/(ident+'.json'),g)
        return
    output={}
    for ident,g in scores.items():
        if g.get('reason')=='unavailable module':
            try:
                proc=subprocess.run([sys.executable,'-m',__package__+'.runtime_sensitivity',ident],capture_output=True,timeout=105)
            except subprocess.TimeoutExpired:
                output[ident]=dict(status='timeout');continue
            output[ident]=read(WORK/'rng-replay'/(ident+'.json')) if proc.returncode==0 else dict(status='unavailable')
    save(OUT/'rng-sensitivity.json.gz',output)
    print([(k,v.get('official_public'),v.get('heldout'),v.get('literal_public')) for k,v in output.items()])


if __name__=='__main__':
    main()
