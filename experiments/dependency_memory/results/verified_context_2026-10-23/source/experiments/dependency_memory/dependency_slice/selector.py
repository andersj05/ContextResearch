"""Syntactic source selection with explicit fallbacks, not a Python soundness proof."""
import ast
import builtins
import hashlib
import json
import time

VERSION='source-context-v2'
DYNAMIC={'globals','locals','vars','eval','exec','getattr','setattr','delattr','__import__','compile'}


def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()


def index(source):
    start=time.perf_counter();nodes={};imports=[];initializers=[];initial_refs=set();reason=None;imported=set()
    try:tree=ast.parse(source)
    except (SyntaxError,ValueError,RecursionError):tree=None;reason='unparsed_source'
    if tree:
        for node in tree.body:
            if isinstance(node,ast.FunctionDef) and not node.decorator_list:
                if node.name in nodes:reason='duplicate_definition';break
                nodes[node.name]={'start':node.lineno,'end':node.end_lineno,
                    'references':sorted({n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}),
                    'dynamic':sorted({n.id for n in ast.walk(node) if isinstance(n,ast.Name) and n.id in DYNAMIC})}
            elif isinstance(node,(ast.Import,ast.ImportFrom)):
                if any(a.name=='*' for a in node.names):reason='star_import';break
                imports.append([node.lineno,node.end_lineno])
                imported.update(a.asname or a.name.split('.')[0] for a in node.names)
            elif isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                reason='decorated_or_async_definition';break
            else:
                initializers.append([node.lineno,node.end_lineno])
                initial_refs.update(n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load))
                if any(isinstance(n,ast.Name) and n.id in DYNAMIC for n in ast.walk(node)):
                    reason='dynamic_module_initialization';break
        if not reason:
            # All imports and all initialization statements are retained. Local
            # definitions referenced by that retained code join every closure.
            # This is a file-local context policy, not an import resolver or
            # proof about arbitrary Python reflection/side effects.
            for node in tree.body:
                if isinstance(node,(ast.Assign,ast.AnnAssign)):
                    calls={n.func.id for n in ast.walk(node.value) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
                    if calls-set(nodes)-imported-set(dir(builtins)):
                        reason='unknown_initializer_call';break
    result={'version':VERSION,'source_sha256':sha(source),'source_bytes':len(source.encode('utf-8')),
        'definitions':nodes,'imports':imports,'initializers':initializers,
        'initial_references':sorted(initial_refs),'fallback_reason':reason}
    # This time is telemetry, excluded from the deterministic index identity.
    result['index_seconds']=time.perf_counter()-start
    return result


def select(saved,source,roots):
    start=time.perf_counter();roots=list(roots);chosen=set();reason=saved['fallback_reason']
    if not roots or any(type(r) is not str for r in roots):raise ValueError('Named roots required')
    if saved['version']!=VERSION:reason='index_version'
    if saved['source_sha256']!=sha(source):reason='source_revision_changed'
    if not reason:
        pending=list(roots)+[r for r in saved['initial_references'] if r in saved['definitions']]
        while pending:
            name=pending.pop()
            if name in chosen:continue
            node=saved['definitions'].get(name)
            if node is None:reason='unknown_root';break
            if node['dynamic']:reason='dynamic_lookup';break
            chosen.add(name)
            pending.extend(r for r in node['references'] if r in saved['definitions'])
    if reason:text=source;chosen=set(saved['definitions'])
    else:
        ranges=saved['imports']+saved['initializers']+[[saved['definitions'][n]['start'],saved['definitions'][n]['end']] for n in chosen]
        keep={line for a,b in ranges for line in range(a,b+1)}
        text=''.join(line for number,line in enumerate(source.splitlines(keepends=True),1) if number in keep)
    return {'text':text,'selected_names':sorted(chosen),'fallback_reason':reason,'roots':roots,
        'source_sha256':sha(source),'source_bytes_read':len(source.encode('utf-8')),
        'selected_bytes':len(text.encode('utf-8')),'selection_seconds':time.perf_counter()-start,
        'scope':'File-local syntactic context selection; imports and initialization retained, imported implementations not retrieved. No general Python semantic or security guarantee. Full current file on declared uncertainty.'}


def retained_bytes(saved):
    return len(json.dumps({k:v for k,v in saved.items() if k!='index_seconds'},sort_keys=True,separators=(',',':')).encode('utf-8'))
