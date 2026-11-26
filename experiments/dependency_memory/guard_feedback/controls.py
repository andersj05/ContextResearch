"""Select one controlled hidden-input-blind regression opportunity per review."""
import ast
from .common import OUT, PACKAGE, cases, literal, rank, read, sealed, sha
from .referee import failed, get_answer, observations


def variants(source):
    lines = source.splitlines(keepends=True)
    tree = ast.parse(source)
    edits = []
    # Offsets on AST nodes count bytes. Preserve comments, formatting and unmodified sections.
    starts = [0]
    for line in lines:
        starts.append(starts[-1]+len(line.encode()))
    raw = source.encode()
    def edit(n,text,label):
        a = starts[n.lineno-1]+n.col_offset
        b = starts[n.end_lineno-1]+n.end_col_offset
        new = raw[:a]+text.encode()+raw[b:]
        if new!=raw:
            edits.append((f'line {n.lineno} {label}',new.decode()))
    for n in ast.walk(tree):
        if isinstance(n,(ast.If,ast.IfExp)):
            for constant in ('True','False'):
                edit(n.test,constant,'make branch '+constant)
        if isinstance(n,ast.BoolOp) and len(n.values)>1:
            for idx,x in enumerate((n.values[0],n.values[-1])):
                edit(n,ast.unparse(x),'retain condition '+str(idx))
        if isinstance(n,ast.Compare) and len(n.ops)==1:
            flip={ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,
                  ast.NotEq:ast.Eq,ast.In:ast.NotIn,ast.NotIn:ast.In,ast.Is:ast.IsNot,ast.IsNot:ast.Is}
            op=flip.get(type(n.ops[0]))
            if op:
                edit(n,ast.unparse(ast.Compare(n.left,[op()],n.comparators)),'alter comparison')
        if isinstance(n,ast.Call):
            if isinstance(n.func,ast.Attribute):
                choices={'lower':'upper','upper':'lower','capitalize':'upper','casefold':'lower',
                         'lstrip':'strip','rstrip':'strip','startswith':'endswith','endswith':'startswith'}
                if n.func.attr in choices:
                    edit(n.func,ast.unparse(n.func.value)+'.'+choices[n.func.attr],'change string operation')
            if isinstance(n.func,ast.Name) and n.func.id in ('max','min','reversed','sorted'):
                other={'max':'min','min':'max','reversed':'sorted','sorted':'reversed'}[n.func.id]
                edit(n.func,other,'replace '+n.func.id+' with '+other)
        if isinstance(n,(ast.List,ast.Tuple)) and len(n.elts)>=3:
            for idx in (0,1,-1):
                vals=n.elts.copy()
                vals.pop(idx)
                edit(n,ast.unparse(type(n)(vals,ast.Load())),'drop rule '+str(idx))
    unique = {}
    for label,src in edits:
        unique.setdefault(src,label)
    return [(label,src) for src,label in unique.items()]


def main():
    refs,mem = read(OUT/'references.json.gz'),read(OUT/'memories.json')
    pat=OUT/'panel-pooled.json.gz'
    natural=read(pat if pat.exists() else OUT/'panel-first.json.gz')
    if not natural['scarce']:
        raise ValueError('Diagnostic controls were not triggered')
    chosen,screen={},{}
    for slug,c in cases().items():
        r=refs[slug]
        panel=r['splits']['panel']
        k=mem[slug]['id']
        old=set(panel)&set(r['historical_errors'])
        taken={v.get('source_sha256') for v in natural['rows'].values() if v['slug']==slug}
        screen[slug]=[]
        hist=[(v['description'],v['source']) for v in c.get('intermediate_sources',[])]
        if slug=='pdfplumber-table-order':
            src=(PACKAGE/'intermediate/pdfplumber-f26adfa.py.txt').read_bytes()
            if sha(src)!='fb27c4fa6044590c23b29bc561b887e2cac6c4a6108c1c5d1298a91a143defd2':
                raise ValueError('Historical source differs')
            hist.append(('PR 338 intermediate f26adfa, extracted cells_to_tables',src.decode()))
        acq=[]
        for i in (1,2):
            name=f'{slug}-a{i}'
            src,_=get_answer(name,c['starter'],c['starter'])
            if src is not None:
                acq.append((name,src))
        stages=[('historical',hist),('acquisition',acq),('constructed',variants(c['reference']))]
        for group,options in stages:
            elig=[]
            for label,src in sorted(options,key=lambda v:rank('control/'+slug,v[0]+sha(v[1].encode())))[:80]:
                digest=sha(src.encode())
                row=dict(origin=group,change=label,sha256=digest)
                screen[slug].append(row)
                if digest in taken:
                    row['duplicate_natural_source']=True
                    continue
                result=observations(c,src,{k,*panel})
                vals=result.get('values',{})
                if k not in vals or literal(vals[k])!=literal(r['reference'][k]):
                    row['fixes_memory']=False
                    continue
                bad=failed(vals,{p:r['reference'][p] for p in panel})
                lost=len(bad-old)
                row.update(fixes_memory=True,lost=lost,new_errors=len(bad),old_errors=len(old))
                if lost:
                    elig.append((len(bad)>len(old),lost,rank('tie/'+slug,label),dict(
                        slug=slug,origin=group,change=label,source=src,sha256=digest)))
                if len(elig)==8:
                    break
            if elig:
                chosen[slug+'-c1']=min(elig,key=lambda v:v[:3])[3]
                break
    sealed(OUT/'controls.json.gz',chosen)
    sealed(OUT/'control-screen.json.gz',screen)
    print('Control selection:',{k:v['origin'] for k,v in chosen.items()})


if __name__=='__main__':
    main()
