"""Static context refinement; retained effects and explicit uncertainty fallback."""
import ast
import time
from ..dependency_slice import selector as previous

VERSION='literal-context-v1'
sha=previous.sha


def literal(node):
    if isinstance(node,ast.Constant):return True
    if isinstance(node,(ast.List,ast.Tuple,ast.Set)):return all(literal(v) for v in node.elts)
    if isinstance(node,ast.Dict):return all(k is not None and literal(k) and literal(v) for k,v in zip(node.keys,node.values))
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.USub,ast.UAdd,ast.Invert)):
        return isinstance(node.operand,ast.Constant) and type(node.operand.value) in (int,float,complex)
    return False


def index(source):
    start=time.perf_counter();saved=previous.index(source);bindings={};retained=[];refs=set()
    if not saved['fallback_reason']:
        for node in ast.parse(source).body:
            if isinstance(node,(ast.FunctionDef,ast.Import,ast.ImportFrom)):continue
            if isinstance(node,ast.Assign) and len(node.targets)==1 and all(isinstance(n,ast.Name) and n.id.isupper() for n in node.targets) and literal(node.value):
                for target in node.targets:
                    if target.id in bindings or target.id in saved['definitions']:saved['fallback_reason']='duplicate_literal_binding'
                    bindings[target.id]={'start':node.lineno,'end':node.end_lineno}
            else:
                retained.append([node.lineno,node.end_lineno])
                # Stores/deletes in retained initialization may read/mutate an
                # earlier binding (notably A+=1 and del A). Keep conservatively.
                refs.update(n.id for n in ast.walk(node) if isinstance(n,ast.Name))
    saved.update(version=VERSION,literal_bindings=bindings,initializers=retained,
        initial_references=sorted(refs),index_seconds=time.perf_counter()-start)
    return saved


def select(saved,source,roots):
    start=time.perf_counter();roots=list(roots);defs=saved['definitions'];bindings=saved['literal_bindings'];chosen=set();constants=set();reason=saved['fallback_reason']
    if not roots or any(type(n) is not str for n in roots):raise ValueError('Named roots required')
    if saved['version']!=VERSION:reason='index_version'
    if saved['source_sha256']!=sha(source):reason='source_revision_changed'
    if not reason and any(name not in defs for name in roots):reason='unknown_root'
    pending=roots+[name for name in saved['initial_references'] if name in defs or name in bindings]
    while pending and not reason:
        name=pending.pop()
        if name in chosen or name in constants:continue
        if name in defs:
            node=defs[name]
            if node['dynamic']:reason='dynamic_lookup';break
            chosen.add(name)
            pending.extend(ref for ref in node['references'] if ref in defs or ref in bindings)
        elif name in bindings:constants.add(name)
    if reason:
        text=source;chosen=set(defs);constants=set(bindings)
    else:
        ranges=saved['imports']+saved['initializers']+[[defs[n]['start'],defs[n]['end']] for n in chosen]+[[bindings[n]['start'],bindings[n]['end']] for n in constants]
        keep={i for a,b in ranges for i in range(a,b+1)}
        text=''.join(line for i,line in enumerate(source.splitlines(keepends=True),1) if i in keep)
    return {'text':text,'selected_names':sorted(chosen),'selected_literal_bindings':sorted(constants),
        'omitted_literal_bindings':sorted(set(bindings)-constants),'fallback_reason':reason,'roots':roots,
        'source_sha256':sha(source),'source_bytes_read':len(source.encode()),'selected_bytes':len(text.encode()),
        'selection_seconds':time.perf_counter()-start,
        'scope':'File-local context only: omit unused uppercase literal assignments, retain imports and all other initialization plus their local dependencies. Full source on declared uncertainty. No arbitrary-Python soundness or storage-saving claim.'}
