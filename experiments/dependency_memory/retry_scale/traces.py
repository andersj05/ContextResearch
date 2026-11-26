"""Extract linked test invocations from pinned shards. Persist hashes and bounded diagnostic labels only."""
from collections import Counter
import json
import re
import shlex
import sys
from .common import OUT,WORK,rank,read,save,sha

TEST=re.compile(r'''(?ix)(?:^|&&|\|\||;|\n)\s*(?:\(\s*)?
    (?:(?:[A-Z_]\w*=\S+|env|timeout\s+\d+[smh]?|uv\s+run|poetry\s+run|pipenv\s+run|bundle\s+exec|npx|pnpm\s+exec)\s+)*
    (?:(?:[.\w/-]*python(?:3(?:\.\d+)?)?\s+-m\s+)?(?:[.\w/-]*/)?(pytest|unittest|tox|nox)\b|
       (cargo\s+test|go\s+test|npm\s+(?:run\s+)?test|yarn\s+(?:run\s+)?test|pnpm\s+(?:run\s+)?test|
        node\s+--test|dotnet\s+test|(?:\./)?gradlew?\s+(?:[\w:-]+:)?test|(?:\./)?mvn[w]?\s+test|swift\s+test|mix\s+test|
        (?:[.\w/-]*/)?(?:jest|vitest|rspec|phpunit|ctest)|(?:make|task)\s+(?:check|test))\b)''')
WRITES=re.compile(r'(?im)(?:^|[;&|\n])\s*(?:apply_patch|patch|rm|mv|cp|touch|mkdir|chmod|tee|sed\s+-[^\s]*i)\b|\.write_(?:text|bytes)\s*\(|open\([^\n)]*,\s*[\x27\x22][wax+]')
REDIRECT=re.compile(r'(?<![>])(?:\d*>>?)\s*([^\s;|]+)')


def may_write(command):
    if WRITES.search(command) or re.search(r'\b(?:gofmt\s+-w|git\s+(?:stash|checkout|restore|reset|clean|apply|switch)|edit\s+--file)\b',command):
        return True
    return any(target != '/dev/null' and not re.fullmatch(r'&\d+',target)
               for target in REDIRECT.findall(command))


def visible_shell(command):
    # Preserve the shell command after a here-document, excluding the embedded program.
    if re.match(r'^(?:/bin/)?(?:ba)?sh\s+-[lc]+\s',command):
        try:
            words=shlex.split(command)
            if len(words)==3:
                command=words[2]
        except ValueError:
            pass
    result=[]
    sentinel=None
    for line in command.splitlines():
        if sentinel is not None:
            if line.strip()==sentinel:
                sentinel=None
            continue
        if line.lstrip().startswith('#'):
            continue
        result.append(line)
        m=re.search(r"<<-?\s*['\"]?([A-Za-z_]\w*)['\"]?",line)
        if m:
            sentinel=m[1]
    return '\n'.join(result)


def solely_test(command):
    if may_write(command) or re.search(r'<<|\$\(|\x60|(?:^|\s)-(?:delete|exec)\b',command):
        return False
    # Quoted grep expressions can contain pipe characters. Use a shell lexer so
    # those characters do not split a filter into invented shell commands.
    cleaned=re.sub(r'[012]?>&[12]|[012]?>\s*/dev/null\b','',command).replace('\n',' ; ')
    try:
        lex=shlex.shlex(cleaned,posix=True,punctuation_chars=';&|')
        lex.whitespace_split=True
        groups=[[]]
        for token in lex:
            if token in (';','&&','||','|'):
                groups.append([])
            elif token in ('&',';;','|&'):
                return False
            else:
                groups[-1].append(token)
    except ValueError:
        return False
    seen=0
    for group in filter(None,groups):
        segment=' '.join(group)
        if TEST.match(segment):
            seen+=1
        elif not (READ.match(segment) or re.match(r'^export\s+[A-Z_]\w*=',segment)):
            return False
    return seen==1
READ=re.compile(r'^(?:cat|ls|pwd|rg|grep|head|tail|wc|find|which|type|nl|diff|stat|file|sed\s+-n|git\s+(?:status|diff|show|log|ls-files)|cd)(?:\s|$)',re.I)
EDIT_TOOL=re.compile(r'(^|[._/])(?:edit|write|apply_patch|replace|str_replace|create_file|multiedit)(?:$|_file)',re.I)
READ_TOOL=re.compile(r'(^|[._/])(?:read|grep|glob|list_files|read_file|search|view)(?:$|_file)',re.I)
SUMMARY=re.compile(r'(?i)\b(\d+)\s+(failed|passed|errors?|skipped|deselected|xfailed|xpassed|tests?)\b')
EXPLICIT_EXIT=re.compile(r'(?i)(?:process exited with (?:code|status)|exit (?:code|status)(?:\s+was)?|return code|exited with code)\s*[:=]?\s*(-?\d+)\b')


def command_of(call):
    inp=call.get('input') or {}
    if isinstance(inp,str):
        try:inp=json.loads(inp)
        except ValueError:return '',None
    if not isinstance(inp,dict):return '',None
    cmd=next((inp[k] for k in ('command','cmd','command_line') if k in inp),None)
    cwd=inp.get('workdir',inp.get('cwd'))
    if isinstance(cmd,list) and all(isinstance(s,str) for s in cmd):
        cmd=cmd[-1] if len(cmd)>=3 and cmd[-2] in ('-lc','-c') else shlex.join(cmd)
    return (cmd if isinstance(cmd,str) else ''),cwd


def classify_call(call):
    cmd,cwd=command_of(call);tool=str(call.get('tool',''))
    if not cmd:
        return ('edit' if EDIT_TOOL.search(tool) else 'read' if READ_TOOL.search(tool) else 'unknown'),None
    command=cmd.replace('\r\n','\n').strip()
    visible=visible_shell(command)
    found=TEST.search(visible)
    if found:
        fam=(found[1] or found[2]).lower()
        return 'test',dict(family=fam,command=sha(json.dumps([cwd,command],ensure_ascii=True).encode()),
                           mixed_write=not solely_test(visible))
    if may_write(visible) or EDIT_TOOL.search(tool):return 'edit',None
    parts=[s.strip() for s in re.split(r'&&|\|\||[;|\n]',visible) if s.strip()]
    if parts and all(READ.match(s) for s in parts) and not re.search(r'\s-(?:delete|exec)\b|\$\(|`',visible):return 'read',None
    return 'unknown',None


def classify_result(event):
    if not event:return 'unknown',['missing result']
    c=event.get('content')
    if not isinstance(c,str) or not c.strip():return 'unknown',['no output']
    evidence=[];tail=c[-3000:];lines=c.splitlines()
    numeric={}
    for line in reversed(lines):
        short=line.strip().strip('=').strip()
        if (re.fullmatch(r'(?i)\d+\s+(?:failed|passed|errors?|skipped|deselected|xfailed|xpassed|warnings?)(?:[^\n]{0,230})',short)
                and re.search(r'\bin \d|\d+ (?:failed|passed)(?:,|$)',short,re.I)):
            numeric={k.lower():int(v) for v,k in SUMMARY.findall(short)}
            if numeric:break
    exits=EXPLICIT_EXIT.findall(c); exitcode=int(exits[-1]) if exits else None
    if exitcode is not None:evidence.append('exit '+str(exitcode))
    if numeric:evidence.extend(f'{n} {k}' for k,n in numeric.items())
    if re.search(r'(?im)^FAILED\s+\(failures=[1-9]|^FAILED\s+\(errors=[1-9]|^test result: FAILED\b|^FAIL\s+\S+\s+\d+\.\d+s|^\s*--- FAIL:\s+\S+|Tests?:\s+[1-9]\d* failed',tail) or numeric.get('failed',0):
        evidence+=['test failure summary']
        if re.search(r'AssertionError|assertion.*failed|assertion failed',c,re.I):evidence.append('assertion signature')
        return 'test_failure',evidence
    if re.search(r'(?i)error collecting|errors? during collection|importerror while importing test module',c):return 'collection',evidence+['collection diagnostic']
    if re.search(r'(?i)(?:module\s*not\s*found\s*error|no module named|cannot find module|command not found|not recognized as .*command|executable file not found|no such file or directory.*(?:pytest|unittest))',c):
        return 'dependency',evidence+['missing dependency or executable']
    if re.search(r'(?i)test timed out|command timed out|time limit exceeded|process timed out',tail):return 'timeout',evidence+['timeout diagnostic']
    go_ok=[s for s in lines if re.match(r'^ok\s+\S+',s)]
    empty_go='no tests to run' in tail and not re.search(r'(?m)^\s*--- PASS:',c) and all('no tests to run' in s for s in go_ok)
    if (empty_go or re.search(r'(?i)no tests (?:ran|collected|found)|collected 0 items|ran 0 tests',tail)) and not numeric.get('passed',0):
        return 'no_tests',evidence+['zero tests diagnostic']
    if numeric.get('error',0) or numeric.get('errors',0):return 'test_error',evidence+['error summary']
    if (numeric.get('passed',0) or re.search(r'(?m)^OK\s*(?:\(skipped=\d+\))?\s*$|^test result: ok\. [1-9]\d* passed|^ok\s+\S+\s+\d+\.\d+s|Tests:\s+[1-9]\d* passed',tail)):
        if exitcode not in (None,0):return 'unknown',evidence+['conflicting exit']
        return 'pass',evidence+['passing test summary']
    if exitcode not in (None,0) or event.get('status') in ('error','failed') or re.search(r'(?m)^BUILD FAILED\b',c):
        return 'command_failure',evidence+['failed command']
    return 'unknown',evidence+['no conclusive runner summary']


def time_of(e):
    return next((e[k] for k in ('timestamp','created_at','time') if isinstance(e.get(k),(int,float,str))),None)


def analyze(row):
    j=json.loads(row['trajectory']);events=j.get('events',[])
    results={};dup=set()
    for e in events:
        if e.get('type')=='tool_result':
            ident=e.get('tool_call_id')
            if ident in results:dup.add(ident)
            results[ident]=e
    actions=[];other_candidates=[];counts=Counter()
    for e in events:
        if e.get('type')!='tool_call':continue
        kind,info=classify_call(e);counts[kind]+=1
        ident=e.get('tool_call_id');res=results.get(ident) if ident and ident not in dup else None
        a=dict(seq=e['seq'],kind=kind,end=res.get('seq') if res else None)
        if kind=='test':
            verdict,evidence=classify_result(res)
            a.update(info,verdict=verdict,evidence=evidence,
                     duration_ms=res.get('duration_ms') if res else None,start_time=time_of(e),end_time=time_of(res or {}),
                     output_sha256=sha(str((res or {}).get('content','')).encode()))
        else:
            cmd,_=command_of(e)
            if re.search(r'\b(pytest|unittest|tests?|ctest|rspec|jest)\b',cmd,re.I):other_candidates.append(e['seq'])
        actions.append(a)
    tests=[]
    for i,a in enumerate(actions):
        if a['kind']!='test':continue
        later=actions[i+1:];done=a['end']
        next_test=next((k for k,b in enumerate(later) if b['kind']=='test' and b['command']==a['command']),None)
        record=dict(a,next_action=later[0]['kind'] if later else 'end',same=None)
        if next_test is not None:
            second=later[next_test];inter=later[:next_test]
            overlap=(done is None or any(x['seq']<done for x in later[:next_test+1]) or
                     any(x['end'] is None or x['end']>a['seq'] for x in actions[:i]) or
                     any(x['end'] is None or x['end']>second['seq'] for x in inter))
            record['same']=dict(seq=second['seq'],verdict=second['verdict'],duration_ms=second['duration_ms'],
                intervening=dict(Counter(x['kind'] for x in inter)),overlap=overlap,
                read_only=not overlap and not a['mixed_write'] and not second['mixed_write'] and all(x['kind']=='read' for x in inter),
                immediate=not inter and not overlap and not a['mixed_write'] and not second['mixed_write'])
        tests.append(record)
    return dict(id=row['trajectory_id'],repo=row['repo'],instance=row['instance_id'],scaffold=row['scaffold'],
                model=row['model'],resolved=row['resolved'],events=len(events),tools=dict(counts),tests=tests,
                near_miss=other_candidates,usage_wall_seconds=(j.get('usage') or {}).get('wall_time_seconds'),
                availability=j.get('normalization',{}),duplicate_result_ids=len(dup))


def main():
    sys.path.insert(0,str(WORK/'deps'));import pyarrow.parquet as pq
    shards=read(OUT/'trace-shards.json')['selected'];out=[];seen=set();frames=[]
    for shard in shards:
        path=WORK/'releases'/shard['path'];table=pq.ParquetFile(path)
        ids=table.read(columns=['trajectory_id']).column(0).to_pylist()
        chosen=sorted(set(ids)-seen,key=lambda s:rank('trace',s))[:256];chosen_set=set(chosen);seen.update(chosen)
        frames.append(dict(path=shard['path'],physical_rows=len(ids),distinct=len(set(ids)),selected=chosen))
        cols=['trajectory_id','repo','instance_id','model','scaffold','resolved','trajectory']
        processed=set()
        for group in range(table.num_row_groups):
            for row in table.read_row_group(group,columns=cols).to_pylist():
                key=row['trajectory_id']
                if key not in chosen_set or key in processed:continue
                processed.add(key)
                try:r=analyze(row)
                except (ValueError,TypeError,KeyError) as e:r=dict(id=key,status='unreadable',reason=type(e).__name__)
                out.append(dict(r,shard=shard['path'],config=shard['config']))
        if processed!=chosen_set:raise ValueError('Incomplete admitted identities')
    save(OUT/'trace-frame.json.gz',frames);save(OUT/'trace-events.json.gz',out)
    print('traces',len(out),'tool tests',sum(len(r.get('tests',[])) for r in out),
          'scored',Counter(t['verdict'] for r in out for t in r.get('tests',[])))


if __name__=='__main__':main()
