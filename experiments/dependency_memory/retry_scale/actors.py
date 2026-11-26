"""Select whole exercise modules and generate the same public packet for each fresh replicate."""
import ast
from collections import Counter
import json
from .common import OUT,WORK,PACKAGE,ROOT,rank,read,save,sha

REPRESENTATION={'reverse','rotate','case','space','ulp','reverse_map'}
BASE='Implement or repair the supplied Python module. Use only the supplied statement, starter and public tests. Return the complete module as the JSON answer string. Tools are disabled.'
CAP=22000


def eligibility():
    results=read(OUT/'track-observations.json.gz')
    frame=[]
    for r in results:
        name=r['slug']; row=dict(slug=name);frame.append(row)
        if r['status']!='completed':row['reason']=r['status'];continue
        spec=read(WORK/'track'/name/'spec.json'); methods=r['methods']
        if not all(t['baseline']=='pass' for t in methods):row['reason']='nonpassing reference suite';continue
        stable=[t for t in methods if t.get('eligibility')=='stable']
        if len(stable)<3 or len(methods)<4:row['reason']='insufficient distinct public and held-out tests';continue
        stable.sort(key=lambda t:rank('actor-public',name+'/'+t['method']))
        public=[t['method'] for t in stable[:min(3,len(methods)-1)]]
        tests=ast.parse(spec['tests'])
        examples=[ast.get_source_segment(spec['tests'],m) for c in tests.body if isinstance(c,ast.ClassDef)
                  for m in c.body if isinstance(m,ast.FunctionDef) and c.name+'.'+m.name in public]
        packet='\n\n'.join(['Implement the exercise in Python. Preserve the public names and interfaces in the starter. Return a complete Python module in the JSON answer string without Markdown fences.',
            'Exercise instructions\n'+spec['docs'],'Starter module\n'+spec['starter'],
            'Public examples from the upstream test suite\n'+'\n\n'.join(examples)])+'\n'
        if len(packet.encode())>CAP:row['reason']='packet above byte cap';continue
        opportunity=any(k in REPRESENTATION and not v['literal_equal'] and v['upstream']=='pass'
                        for t in stable for k,v in t['mutants'].items())
        row.update(reason='eligible',observed_tolerance=opportunity,public=public,
                   private=[t['method'] for t in methods if t['method'] not in public],prompt=packet)
    return frame


def main():
    frame=eligibility()
    eligible=sorted((r for r in frame if r['reason']=='eligible'),key=lambda r:rank('editor-task',r['slug']))
    yes=[r for r in eligible if r['observed_tolerance']];no=[r for r in eligible if not r['observed_tolerance']]
    chosen=yes[:16];chosen+=(no+yes[16:])[:32-len(chosen)]
    by_name={r['slug']:r for r in chosen};packets={}
    for r in frame:
        packet=r.pop('prompt',None)
        if r['slug'] in by_name:
            data=packet.encode()
            path=OUT/'actor-packets'/(r['slug']+'.txt');path.parent.mkdir(exist_ok=True)
            path.write_bytes(data);packets[r['slug']]=dict(bytes=len(data),sha256=sha(data))
    rows=[dict(id=f"edit-{r['slug']}-{i}",slug=r['slug'],rep=i) for r in chosen for i in range(1,5)]
    rows.sort(key=lambda r:rank('editor-dispatch',r['id']))
    deps=[PACKAGE/n for n in ('actors.py','actor_grade.py','fresh.py','track.py','PROTOCOL.md','LAUNCH.md')]
    deps += [OUT/'track-sources.json.gz',OUT/'track-observations.json.gz',OUT/'track-frame.json',
             PACKAGE.parent/'repair_feasibility/live.py',PACKAGE.parent/'review_editors/live.py',PACKAGE.parent/'handoff_reuse/model_session.py']
    save(OUT/'actor-freeze.json',dict(frame=frame,tasks=list(by_name),schedule=rows,packets=packets,
        sha256={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},budget=1000000,wave=4,cap=CAP))
    print('native allocation',len(chosen),len(rows),'frame',Counter(r['reason'] for r in frame),
          'selected previously tolerant',sum(r['observed_tolerance'] for r in chosen))


if __name__=='__main__':main()
