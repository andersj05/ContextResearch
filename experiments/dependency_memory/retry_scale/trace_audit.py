"""Select receipt checks independently of outcome. Only bounded redacted cues go to ignored local storage."""
from collections import Counter
import json
import argparse
import re
import sys
from .common import OUT, WORK, rank, read, save
from .traces import command_of, visible_shell

CUES=re.compile(r'(?i)failed|passed|error|test result:|Ran \d+ tests|\bOK\b|exit(?:ed)? (?:code|with code)|no tests|not found|timed out|^FAIL|^ok\s')
TESTISH=re.compile(r'test|pytest|rspec|unittest|jest|mvn|cargo|gradle|make check',re.I)


def safe_cue(line):
    line=re.sub(r'https?://\S+|\b[A-Za-z0-9+/=_-]{40,}\b','[redacted]',line)
    return re.sub(r'[\x00-\x1f]',' ',line)[:200]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--validation',action='store_true')
    validation=parser.parse_args().validation
    sys.path.insert(0,str(WORK/'deps'))
    import pyarrow.parquet as pq
    items=read(OUT/'trace-events.json.gz')
    eligible={'recognized':[], 'keyword_excluded':[]}
    for row in items:
        for label,seqs in [('recognized',[t['seq'] for t in row.get('tests',[])]),('keyword_excluded',row.get('near_miss',[]))]:
            eligible[label].extend((rank('trace-audit',row['id']+'/'+str(n)),row['id'],n) for n in seqs)
    path=OUT/('trace-validation-sample.json' if validation else 'trace-audit-sample.json')
    if path.exists():
        samples=read(path)['selected']
    else:
        used=set()
        if validation:
            used={(a[1],a[2]) for records in read(OUT/'trace-audit-sample.json')['selected'].values() for a in records}
        samples={k:sorted((r for r in a if (r[1],r[2]) not in used),
                         key=lambda r:rank('validation',r[0]) if validation else r[0])[:20 if validation else 40]
                 for k,a in eligible.items()}
        save(path,dict(frame={k:len(a) for k,a in eligible.items()},selected=samples))
    wanted={a[1] for records in samples.values() for a in records}
    source={}
    for shard in read(OUT/'trace-shards.json')['selected']:
        table=pq.ParquetFile(WORK/'releases'/shard['path'])
        for batch in table.iter_batches(batch_size=40,columns=['trajectory_id','trajectory']):
            for row in batch.to_pylist():
                if row['trajectory_id'] in wanted:
                    source[row['trajectory_id']]=json.loads(row['trajectory'])['events']
    checks=[]
    index={(r['id'],t['seq']):t for r in items for t in r.get('tests',[])}
    for label,records in samples.items():
        for digest,ident,seq in records:
            ev=source[ident]
            call=next(e for e in ev if e['seq']==seq)
            res=next((e for e in ev if e['type']=='tool_result' and e.get('tool_call_id')==call.get('tool_call_id')),{})
            cmd,_=command_of(call)
            lines=cmd.splitlines()
            command=[safe_cue(s) for s in lines if TESTISH.search(s)][:3]
            output=(res.get('content') or '')
            if not isinstance(output,str):output=''
            marks=[safe_cue(s) for s in output.splitlines() if CUES.search(s)]
            shell=visible_shell(cmd).splitlines()
            checks.append(dict(id=digest,frame=label,head=safe_cue(lines[0]) if lines else '',
                shell_tail=[safe_cue(s) for s in shell[-2:]],output_tail=[safe_cue(s) for s in output.splitlines()[-2:]],
                test_cues=command,result_cues=(marks[:1]+marks[-2:]) if len(marks)>3 else marks,
                automatic=index.get((ident,seq),{}).get('verdict')))
    save(WORK/('validation-cues.json' if validation else 'receipt-cues.json'),checks)
    print('Auditable rows',len(checks),{k:len(a) for k,a in eligible.items()})


if __name__=='__main__':
    main()
