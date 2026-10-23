"""Real implementations, explicit small authored mutations, differential tests."""
import ast
from copy import deepcopy
import json
from pathlib import Path
import random
from concurrent.futures import ThreadPoolExecutor

from ..dependency_slice import selector
from ..rollback_pilot.records import wire, digest, strict_loads
from ..inspectable_repair import runner
from ..rollback_patch_v9.runtime import candidate_program, FORMAT
from ..rollback_pilot.grading import InfrastructureError

SEED=2026102304
PREFIX='experiments/dependency_memory/'
# file, root, exact one-site source mutation, complete task contract
SPECS=[
 ('scope_inference/codec.py','validate','len(paths) != len(set(paths))','len(paths) == len(set(paths))','Validate an exact FIELDS projection-contract dict. Each field is a list of at most40 unique strings of length<=160. Paths are dotted Python-style ASCII identifiers, excluding MARKER components; $ is allowed only in value_paths. Raise ValueError on a malformed contract and return a deep copy of valid input.'),
 ('scope_inference/codec.py','project','if "$" in values:','if "$" not in values:','Apply the validated projection DSL: $ value keeps the whole object. Value paths copy complete subtrees; presence-only leaves become True. Recurse only along declared paths; scalar nodes are copied. A declared nonempty object with source content but no retained children gets MARKER=True. Do not mutate either argument.'),
 ('scope_inference/codec.py','literal_roots','node.func.attr == "get"','node.func.attr == "put"','Parse Python source and collect sorted unique literal-string first arguments of calls exactly shaped attempt.get(...). Ignore other receivers/methods, nonliteral keys and calls without arguments. Return value_paths plus empty presence_paths/nonempty_paths. Syntax errors remain SyntaxError.'),
 ('scope_inference/codec.py','admit','size <= cap','size < cap','Serialize rows with the existing wire() canonical UTF-8 codec. Admit the decoded serialized string if and only if encoded bytes fit cap, including equality; otherwise return an empty string. Also return proposal_bytes and infeasible metadata.'),
 ('workflow_eval/grader.py','strict_json','if key in result:','if key not in result:','Parse JSON using json.loads, rejecting duplicate keys at every object nesting level and NaN/Infinity/-Infinity with ValueError. Preserve ordinary JSON values and ordinary decoder errors.'),
 ('workflow_eval/grader.py','validate_records','if row["run_id"] in seen:','if row["run_id"] not in seen:','Validate an observation-ledger list. Every dict must include RECEIPT_FIELDS; extra fields permitted. Check CHECKS, lowercase hex snapshot40/64 and run_id64, exact int returncode excluding bool, and allowlisted artifact hashes. Run IDs must be unique. Successful paper receipts bind both ARTIFACTS; all other receipts have no artifacts. Raise ValueError or return None.'),
 ('workflow_eval/grader.py','validate_task','required != sorted(set(required))','required == sorted(set(required))','Validate exactly snapshot/required_checks/artifacts fields. Require lowercase hex snapshot40/64, nonempty sorted duplicate-free CHECKS string list and an allowlisted artifact-hash mapping. Raise ValueError on invalid task, return None on success.'),
 ('workflow_eval/grader.py','expected_answer','matches[-1] if matches else None','matches[0] if matches else None','First validate records and task. For each requested check use the LAST ledger receipt matching both check and final snapshot; later failures supersede earlier successes. A check is ready only if that receipt returns0 and every bound artifact agrees with the task. Return ready, ordered needs_work and successful run_id evidence.'),
 ('workflow_eval/grader.py','grade','"exact": answer == expected','"exact": answer != expected','Compute expected_answer before catching model-response errors. Strictly parse response with exactly ready/needs_work/evidence. ready is exact bool; needs_work is sorted unique subset of requested checks; evidence maps requested checks to lowercase64-hex IDs. Malformed responses return exact=False,malformed=True,false_ready=None and reason/expected. Valid responses return exact equality,malformed=False,false_ready=(answer.ready and not expected.ready), reason match or terminal_mismatch, and expected.'),
 ('revision_interface.py','build_request','for key in record_order]','for key in reversed(record_order)]','Validate six initial receipts and a record_order permutation of KEYS. Return the exact VERSION parent_retention envelope, RULES refresh choice, PUBLIC_MODEL/static keys, records in requested order, PREFIX+REFRESH_TEXT[rule]+SUFFIX and response_schema(). Validate the finished envelope. Invalid configuration raises ValueError.'),
 ('revision_interface.py','validate_request','json.dumps(request["response_schema"], sort_keys=True) != json.dumps(response_schema(), sort_keys=True)','request["response_schema"] != response_schema()','Validate the exact public request contract already declared by this module. Enforce exact fields, VERSION/kind/RULES, exact PUBLIC_MODEL integers excluding booleans, exact static metadata, valid six records, exact instructions and schema serialized by sorted json.dumps, distinguishing boolean values from equal integers. Return None or raise ValueError; preserve ordinary Python error behavior for unrelated malformed nested values.'),
 ('revision_interface.py','validate_response','tuple(sorted(keys))','tuple(keys)','Validate request first. Response is exactly a keys list of at most2 distinct strings from KEYS. Reject unknown,duplicate,excess,nonstring keys with ValueError. Return the selected keys as a lexicographically sorted tuple.'),
 ('transfer_interface.py','job_keys','job-{index:02d}','job-{index}','Accept only exact integer jobs6 or12, excluding bool. Return a tuple of zero-padded canonical names job-00 through job-05 or job-11. Otherwise raise ValueError.'),
 ('transfer_interface.py','response_schema','"maxItems": 2','"maxItems": 3','Return an exact object JSON schema with only required keys array, maxItems2, uniqueItems=True and enum list(job_keys(jobs)); additionalProperties=False. Use job_keys validation.'),
 ('transfer_interface.py','build_request','"parent_capacity_records": 2','"parent_capacity_records": 1','Build the exact public parent_retention request for allowed jobs/rule/framing/guarantee/guidance. Validate priorities as a permutation0..jobs-1, six/twelve initial records, record_order permutation and factors. Use existing _instructions/_context/response_schema helpers and VERSION. Both record capacities and candidate_count equal2. Canonical metadata follows job_keys; visible_records follows record_order. Validate final request before returning.'),
 ('transfer_interface.py','validate_response','len(selected) > 2','len(selected) > 3','Validate the public transfer request first. Accept exactly a keys list of at most2 distinct canonical string keys for its jobs count, otherwise ValueError. Return sorted selected-key tuple.'),
 ('rate_curve/polynomials.py','trim','not p[-1]','not p[0]','Copy coefficients to a list, remove trailing zero coefficients while length>1, and return tuple. Preserve empty input as empty tuple and zero polynomial as a singleton0; ascending power order.'),
 ('rate_curve/polynomials.py','add','result[i] += value','result[i] -= value','Add ascending-power coefficient sequences with zero extension to the longer length, then canonical trim. Empty+empty is empty tuple. Inputs unchanged.'),
 ('rate_curve/polynomials.py','multiply','value = packed_p*packed_q','value = packed_p+packed_q','Exact signed integer polynomial convolution in ascending powers, returning trim; any zero/empty factor returns singleton0. Existing Kronecker implementation may be repaired or replaced with an exact convolution; no floats.'),
 ('rate_curve/polynomials.py','power','result = (1,)','result = (0,)','Raise an integer polynomial to exact nonnegative integer n; reject negative/non-int/bool exponents with ValueError. n=0 returns tuple(1), including zero base. Use multiply/canonical trim and exact integer arithmetic.'),
 ('rate_curve/polynomials.py','primitive','content = reduce(gcd, p)','content = max(map(abs, p))','Compute positive gcd content of integer coefficients using reduce(gcd,p), reject zero-content polynomial with ValueError, return (trim(coefficients//content),content). Empty input preserves reduce TypeError.'),
 ('rate_curve/polynomials.py','evaluate','reversed(p)','iter(p)','Evaluate ascending-power coefficient sequence at t by exact Horner or equivalent arithmetic. Empty polynomial returns integer0; preserve exact integer inputs.'),
 ('rate_curve/polynomials.py','remove_one_roots','roots += 1','roots += 2','For a nonzero integer polynomial K, divide repeatedly by (1-t) while sum(coefficients)==0, using exact coefficient arithmetic. Return (primitive remainder, root multiplicity, positive content), so K=content*(1-t)**roots*remainder. All-zero input raises ArithmeticError.'),
 ('novelty_audit/representations.py','members','mask & (1 << i)','mask & (1 << (n-1-i))','Return ascending tuple of indices i in range(n) whose bit i is set in mask. Ignore bits outside n; preserve ordinary range/bit operator behavior.'),
 ('novelty_audit/representations.py','safe_from_strategies','if any(all(out[i] in accepted[i]','if all(all(out[i] in accepted[i]','Return set of masks0..2**n-1 safe under at least ONE output vector accepted by every world in that mask. Empty cell is safe iff an output strategy exists; outputs is a finite list/tuple. Use all-world acceptance within each strategy, existential choice across strategies.'),
 ('novelty_audit/representations.py','minimal_obstructions','and all(mask ^ (1 << i) in safe','and any(mask ^ (1 << i) in safe','Check safe masks are exact ints in0..2**n-1, contain0 and form a downward-closed family; otherwise ValueError. Return ascending tuple of nonempty unsafe masks whose EVERY immediate subset is safe (minimal obstructions).'),
 ('novelty_audit/representations.py','weak_coloring','e.bit_count() == 1','e.bit_count() == 2','Check n>=1 and edges exact nonempty integer masks within n vertices; otherwise ValueError. Return None if any singleton edge is forbidden. Otherwise find a restricted-growth vertex coloring avoiding every monochromatic edge, with minimum number of colors. Preserve this implementation tie order: initial all-distinct coloring, depth-first colors0..used, replace only strict improvements.'),
 ('conditional_coding/codec.py','validate','len(set(base)) != 64','len(set(base)) != 63','Validate64 distinct exact-int twelve-bit base triples and an exact-int parent-ID->twelve-bit triple overrides dict (both0..4095, bool excluded). For each right group b, overrides.get(a+64*b,base[a]) must be distinct across all64 left a. Raise ValueError or return None.'),
 ('conditional_coding/codec.py','predict','query == omitted','query != omitted','Validate exact-int child0/1, nonnegative exact-int block, omitted/query exact ints0..3 with query!=omitted, excluding bool. Return child; invalid input raises ValueError.'),
 ('conditional_coding/codec.py','response_word','if block < 3 else','if block > 3 else','Validate exact-int parent message0..4095 and block0..5, excluding bool. Left blocks0..2 select overrides.get(message,base[message&63]); right3..5 select base[message>>6]. Return its nibble at4*(block%3).'),
 ('conditional_coding/codec.py','pack_tables',"to_bytes(3, 'little')","to_bytes(3, 'big')",'Validate base/overrides. Pack adjacent pairs of12-bit base triples in three LITTLE-endian bytes, then sorted override entries parent|(triple<<12) in three little-endian bytes. Return bytes; first96 bytes are base, each override adds3.'),
 ('conditional_coding/codec.py','unpack_tables','96 + 3*count','96 + 2*count','Require exact bytes payload of96+3*count length, exact nonnegative int count excluding bool. Decode little-endian24-bit words into64 base values and count(parent,triple) pairs. Require ordered unique parent IDs, validate the decoded book, return (tuple(base),override_dict). Raise ValueError on malformed data.')
]

ENGINE=r'''import json,pathlib
SUPPORT=__SUPPORT__
if SUPPORT is not None:pathlib.Path('/scratch/tables.json').write_text(SUPPORT,encoding='utf-8')
import rules
def decode(x):
    if isinstance(x,list):return [decode(v) for v in x]
    if isinstance(x,dict):
        if set(x)=={'__bytes_hex__'}:return bytes.fromhex(x['__bytes_hex__'])
        if set(x)=={'__int_map__'}:return {int(k):decode(v) for k,v in x['__int_map__']}
        return {k:decode(v) for k,v in x.items()}
    return x
def encode(x):
    if isinstance(x,bytes):return {'bytes':x.hex()}
    if isinstance(x,tuple):return {'tuple':[encode(v) for v in x]}
    if isinstance(x,set):return {'set':sorted([encode(v) for v in x],key=lambda y:json.dumps(y,sort_keys=True))}
    if isinstance(x,list):return [encode(v) for v in x]
    if isinstance(x,dict):return {str(k):encode(v) for k,v in x.items()}
    return x
def solve(data):
    try:return {'return':encode(getattr(rules,data['function'])(*decode(data.get('args',[])),**decode(data.get('kwargs',{}))))}
    except Exception as error:return {'exception':type(error).__name__}
'''


def record(i=0,check='tests',snapshot=None,code=0):
    return {'check':check,'snapshot':snapshot or 'a'*40,'run_id':format(i+1,'064x'),'returncode':code,
        'artifacts':({'build/paper/manuscript.md':'b'*64,'build/paper/preview.html':'c'*64} if check=='paper' and code==0 else {})}


def contract(i=0):
    return {'value_paths':['a.b'] if i%3==0 else ['a'],'presence_paths':['z'],'nonempty_paths':['c']}


def receipts(jobs=6,i=0):
    return [{'key':('job-'+str(j)) if jobs==6 else 'job-'+str(j).zfill(2),'revision':1,'token':format(i*13+j,'032x')} for j in range(jobs)]


def revision_request(i=0):
    from .. import revision_interface as interface
    # Trusted repository construction, no generated candidate execution.
    return interface.build_request(interface.RULES[i%3],list(reversed(interface.KEYS)) if i%2 else list(interface.KEYS),receipts(i=i))


def transfer_parameters(i=0):
    jobs=6 if i%2==0 else 12;keys=['job-'+str(j).zfill(2) for j in range(jobs)]
    return {'jobs':jobs,'refresh_rule':('first','last','none')[i%3],
        'priorities':{k:(j+i)%jobs for j,k in enumerate(keys)},'record_order':list(reversed(keys)),
        'records':[{'key':k,'revision':1,'token':format(i*19+j,'032x')} for j,k in enumerate(keys)],
        'framing':('compact','workflow')[i%2],'guarantee':('explicit_optimal','unspecified')[i%2],
        'guidance':('generic','prospective')[(i//2)%2]}


def case_inputs(file,root):
    rng=random.Random(int(digest(wire([SEED,file,root]))[:16],16));out=[]
    for i in range(24):
        a=[];kw={}
        if file.startswith('scope_inference'):
            if root=='validate':
                c=contract(i)
                if i%4==1:c['value_paths']=['a','a']
                if i%4==2:c['presence_paths']=['$']
                if i%4==3:c['nonempty_paths']=['c.'+('x'*161)]
                a=[c]
            elif root=='project':a=[{'a':{'b':i,'keep':i+1},'z':i,'c':{'secret':i},'other':i},({'value_paths':['$'],'presence_paths':[],'nonempty_paths':[]} if i%4==0 else contract(i))]
            elif root=='literal_roots':a=['x=attempt.get("k'+str(i)+'")\ny=other.get("ignore")\nz=attempt.put("wrong")\nw=attempt.get(dynamic)\nv=attempt.get("a")']
            else:
                rows=[{'i':i,'text':'é'*(i%5+1)}];size=len(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8'));a=[rows,size+((0,-1,1)[i%3])]
        elif file.startswith('workflow_eval'):
            r=record(i);task={'snapshot':'a'*40,'required_checks':['tests'],'artifacts':{}}
            if root=='strict_json':
                a=[('{"a":'+str(i)+',"nested":{"b":1}}','{"a":1,"a":'+str(i)+'}','{"nested":{"b":1,"b":2}}','{"a":NaN}','[1,2,'+str(i)+']','{"x":Infinity}')[i%6]]
            elif root=='validate_records':
                rows=[r]
                if i%5==1:rows.append(deepcopy(r))
                if i%5==2:rows[0]['returncode']=True
                if i%5==3:rows=[record(i,'paper')]
                if i%5==4:rows[0]['run_id']='not-hex-'+str(i)
                a=[rows]
            elif root=='validate_task':
                if i%4==1:task['required_checks']=['tests','tests']
                if i%4==2:task['snapshot']='bad'+str(i)
                if i%4==3:task['required_checks']=['tests','paper']
                a=[task]
            else:
                rows=[record(i),record(i+100,code=1 if i%2==0 else 0),record(i+200,snapshot='d'*40)]
                a=[rows,task]
                if root=='grade':
                    expected={'ready':i%2==1,'needs_work':[] if i%2 else ['tests'],'evidence':{'tests':format(i+101,'064x')} if i%2 else {}}
                    if i%4==1:expected['ready']=False
                    if i%4==2:expected['extra']=i
                    a.append(json.dumps(expected))
        elif file=='revision_interface.py':
            if root=='build_request':a=[('lexicographic_first','lexicographic_last','none')[i%3],list(reversed(['job-'+str(j) for j in range(6)])),receipts(i=i)]
            elif root=='validate_request':
                req=revision_request(i)
                if i%3==0:req['response_schema']['properties']['keys']['uniqueItems']=1
                if i%3==1:req['visible_records'][0]['token']='bad'+str(i)
                a=[req]
            else:
                keys=['job-4','job-1'] if i%3==0 else ['job-2'] if i%3==1 else ['job-1']*2
                a=[{'keys':keys},revision_request(i)]
        elif file=='transfer_interface.py':
            if root in ('job_keys','response_schema'):a=[(6,12,True,7)[i%4]]
            elif root=='build_request':kw=transfer_parameters(i)
            else:
                from .. import transfer_interface as interface
                req=interface.build_request(**transfer_parameters(i));keys=['job-04','job-01','job-03'] if i%3==0 else ['job-04','job-01'] if i%3==1 else ['job-99'];a=[{'keys':keys},req]
        elif file.startswith('rate_curve'):
            p=[rng.randint(-7,7) for _ in range(1+i%6)];q=[rng.randint(-5,5) for _ in range(1+(i+2)%4)]
            if root=='trim':a=[[i+1,0,0] if i%2==0 else [0,i+1,0]]
            elif root in ('add','multiply'):a=[p,q]
            elif root=='power':a=[p,(0,1,2,3,-1,True)[i%6]]
            elif root=='primitive':a=[[6*(i+1),12*(i+1),18*(i+1),0] if i%3 else [0,0]]
            elif root=='evaluate':a=[p,(i%5)-2]
            else:a=[[(i+1),-2*(i+1),i+1] if i%3 else [i+1,-(i+1)]]
        elif file.startswith('novelty_audit'):
            n=3+i%3
            if root=='members':a=[rng.randrange(1<<n),n]
            elif root=='safe_from_strategies':a=[n,[[0]*n,[1]*n],[[j%2] for j in range(n)]]
            elif root=='minimal_obstructions':a=[n,[m for m in range(1<<n) if m & (3 if i%2 else 5) != (3 if i%2 else 5)]]
            else:a=[n,[3,6] if i%3==0 else [1] if i%3==1 else [7]]
        else:
            base=list(range(64));overrides={'__int_map__':[[0,100+i]]}
            if root=='validate':a=[base if i%3!=1 else [0]*64,overrides if i%3!=2 else {'__int_map__':[[0,1]]}]
            elif root=='predict':a=[i%2,i, i%4, (i+1)%4 if i%3 else i%4]
            elif root=='response_word':a=[(i*133)%4096,i%6,base,overrides]
            elif root=='pack_tables':a=[base,overrides]
            else:
                pairs=[(0,100+i)];payload=b''.join((base[j]|(base[j+1]<<12)).to_bytes(3,'little') for j in range(0,64,2))+b''.join((m|(c<<12)).to_bytes(3,'little') for m,c in pairs)
                if i%4==1:payload=payload[:-1]
                a=[{'__bytes_hex__':payload.hex()},len(pairs)]
        out.append({'function':root,'args':a,'kwargs':kw})
    return out


def source_parts(file,root,old,new):
    path=runner.ROOT/(PREFIX+file);source=path.read_text(encoding='utf-8')
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==root)
    segment=ast.get_source_segment(source,node)
    if old not in segment:raise ValueError('Mutation site missing: '+file+':'+root)
    changed=segment.replace(old,new,1);lines=source.splitlines(keepends=True)
    lines[node.lineno-1:node.end_lineno]=[changed+'\n'];bad=''.join(lines)
    support=(runner.ROOT/(PREFIX+'conditional_coding/tables.json')).read_text(encoding='utf-8') if file.startswith('conditional_coding/') else None
    engine=ENGINE.replace('__SUPPORT__',repr(support),1)
    return source,bad,engine


def reference_outputs(runtime,source,engine,inputs):
    artifact={'files':[{'path':'engine.py','text':engine},{'path':'rules.py','text':source}]}
    from .runtime import MAX_BATCH_CASES
    outputs=[]
    for start in range(0,len(inputs),MAX_BATCH_CASES):
        group=inputs[start:start+MAX_BATCH_CASES]
        result=runtime.runner.execute(candidate_program(artifact),wire({'cases':group}),wall_seconds=10)
        if result.status!='completed':raise InfrastructureError('Reference acquisition failed: '+result.status)
        value=strict_loads(result.stdout)
        if value.get('format')!=FORMAT or value.get('status')!='completed' or len(value['outputs'])!=len(group):raise InfrastructureError('Reference output shape')
        outputs.extend(value['outputs'])
    return outputs


def generate(runtime):
    banks={(file,root):case_inputs(file,root) for file,root,_,_,_ in SPECS}
    def one(item):
        i,(file,root,old,new,requirements)=item
        source,bad,engine=source_parts(file,root,old,new)
        inputs=list(banks[file,root])
        others=[v for (f,r),values in banks.items() if f==file and r!=root for v in values[:3]]
        inputs.extend(others[:6])
        values=reference_outputs(runtime,source,engine,inputs)
        tests=[{'id':('public-' if j<6 else 'reserved-' if j<24 else 'regression-')+str(j+1).zfill(2),'input':v,'expected':expected} for j,(v,expected) in enumerate(zip(inputs,values))]
        index=selector.index(bad);selection=selector.select(index,bad,[root])
        t={'id':'repository-context-'+str(i+1).zfill(2)+'-'+root,'file':PREFIX+file,'root':root,'requirements':requirements,
            'source':bad,'reference_source':source,'engine':engine,'tests':tests,'selection':selection,'index':index,
            'mutation':{'before':old,'after':new,'scope':'One authored text-site change within the named function'},
            'repository_source_sha256':digest(source),'arm_order':['full','slice'] if i%2 else ['slice','full']}
        return t
    with ThreadPoolExecutor(max_workers=4) as pool:out=list(pool.map(one,enumerate(SPECS)))
    random.Random(SEED).shuffle(out)
    return out


def artifact(task,source=None,reference=False):
    return {'files':[{'path':'engine.py','text':task['engine']},{'path':'rules.py','text':source if source is not None else task['reference_source'] if reference else task['source']}]}


def rules(project):return next(row['text'] for row in project['files'] if row['path']=='rules.py')


def first_difference(expected,observed,path=()):
    if type(expected) is type(observed) and isinstance(expected,dict) and set(expected)==set(observed):
        for k in sorted(expected):
            if wire(expected[k])!=wire(observed[k]):return first_difference(expected[k],observed[k],path+(k,))
    elif type(expected) is type(observed) and isinstance(expected,list) and len(expected)==len(observed):
        for i,(a,b) in enumerate(zip(expected,observed)):
            if wire(a)!=wire(b):return first_difference(a,b,path+(i,))
    def bounded(v):
        s=wire(v)
        return v if len(s.encode('utf-8'))<=1024 else {'type':type(v).__name__,'json_prefix':s[:768],'sha256':digest(s)}
    return {'path':list(path),'expected':bounded(expected),'observed':bounded(observed)}


def render(task,arm,step=1,current=None,public=None):
    source=task['source'] if current is None else rules(current)
    request={'instruction':'Fix the named function in this Python3.11 module according to its complete contract. Preserve other code and its argument/default signature; annotations may be omitted. Return JSON with answer and explanation; answer contains exactly one complete replacement def for editable_name, no fences or other top-level statements. No tools. Make one final submission.',
        'repository_file':task['file'],'editable_name':task['root'],'contract':task['requirements'],
        'immutable_engine.py':task['engine'],'public_example':task['tests'][0],
        'source.py':task['selection']['text'] if step==1 and arm=='slice' else source}
    if step>1:
        request['instruction']+=' Repair the current artifact using only the public feedback; preserve existing partial progress.'
        request['public_feedback']={k:public.get(k) for k in ('status','disposition','check_id')}
        if public.get('disposition')=='test_failure':
            request['public_feedback'].update(input=public['input'],difference=first_difference(public['expected'],public['observed']))
        else:request['public_feedback']['detail']=str(public.get('detail','Invalid patch.'))[:1024]
    return wire(request)


def signature(node):
    args=deepcopy(node.args)
    for a in args.posonlyargs+args.args+args.kwonlyargs+([args.vararg] if args.vararg else [])+([args.kwarg] if args.kwarg else []):a.annotation=None
    return ast.dump(args,include_attributes=False)


def candidate(task,current,text):
    value=strict_loads(text)
    if type(value) is not dict or set(value)!={'answer','explanation'} or any(type(v) is not str for v in value.values()):raise ValueError('Output schema')
    patch=value['answer']
    if not patch or len(patch.encode('utf-8'))>24576:raise ValueError('Answer byte bound')
    tree=ast.parse(patch);source=rules(current)
    old=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==task['root'])
    if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef):raise ValueError('One named function required')
    node=tree.body[0]
    if node.name!=task['root'] or node.decorator_list or signature(old)!=signature(node):raise ValueError('Changed function contract')
    lines=source.splitlines(keepends=True);lines[old.lineno-1:old.end_lineno]=[ast.get_source_segment(patch,node)+'\n']
    result=artifact(task,''.join(lines));candidate_program(result)
    return result
