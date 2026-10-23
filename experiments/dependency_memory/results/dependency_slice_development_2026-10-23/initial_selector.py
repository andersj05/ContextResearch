"""Syntactic source selection with explicit fallbacks, not a Python soundness proof."""
import ast
import builtins
import hashlib
import json
import time

VERSION='source-context-v1'
DYNAMIC={'globals','locals','vars','eval','exec','getattr','setattr','delattr','__import__','compile'}


def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()


def index(source):
    start=time.perf_counter();nodes={};imports=[];constants=[];reason=None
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
                if isinstance(node,ast.ImportFrom) and (node.level or any(a.name=='*' for a in node.names)):
                    reason='relative_or_star_import';break
                imports.append([node.lineno,node.end_lineno])
            elif isinstance(node,(ast.Assign,ast.AnnAssign)):
                try:ast.literal_eval(node.value)
                except (ValueError,TypeError,RecursionError):reason='module_initialization';break
                constants.append([node.lineno,node.end_lineno])
            elif isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str):
                constants.append([node.lineno,node.end_lineno])
            else:reason='unsupported_module_statement';break
    result={'version':VERSION,'source_sha256':sha(source),'source_bytes':len(source.encode('utf-8')),
        'definitions':nodes,'imports':imports,'constants':constants,'fallback_reason':reason}
    # This time is telemetry, excluded from the deterministic index identity.
    result['index_seconds']=time.perf_counter()-start
    return result


def select(saved,source,roots):
    start=time.perf_counter();roots=list(roots);chosen=set();reason=saved['fallback_reason']
    if not roots or any(type(r) is not str for r in roots):raise ValueError('Named roots required')
    if saved['version']!=VERSION:reason='index_version'
    if saved['source_sha256']!=sha(source):reason='source_revision_changed'
    if not reason:
        pending=list(roots)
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
        ranges=saved['imports']+saved['constants']+[[saved['definitions'][n]['start'],saved['definitions'][n]['end']] for n in chosen]
        keep={line for a,b in ranges for line in range(a,b+1)}
        text=''.join(line for number,line in enumerate(source.splitlines(keepends=True),1) if number in keep)
    return {'text':text,'selected_names':sorted(chosen),'fallback_reason':reason,'roots':roots,
        'source_sha256':sha(source),'source_bytes_read':len(source.encode('utf-8')),
        'selected_bytes':len(text.encode('utf-8')),'selection_seconds':time.perf_counter()-start,
        'scope':'Syntactic supported subset only; no general Python semantic or security guarantee. Full current file on declared uncertainty.'}


def retained_bytes(saved):
    return len(json.dumps({k:v for k,v in saved.items() if k!='index_seconds'},sort_keys=True,separators=(',',':')).encode('utf-8'))
