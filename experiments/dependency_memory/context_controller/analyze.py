"""Prespecified descriptive summaries; no selective success-only efficiency."""
import argparse
import json
from pathlib import Path
import statistics
from .config import RUN, ARMS


def read(path): return json.loads(path.read_text(encoding='utf-8'))


def summarize(run=RUN):
    run=Path(run); manifest=read(run/'manifest.json')
    records=[]
    for row in manifest['schedule']:
        location=run/'episodes'/row['id']
        if not(location/'result.json').exists():
            records.append(dict(id=row['id'],task_id=row['task_id'],arm=row['arm'],
                                disposition='admitted_unreconciled' if location.exists() else 'not_admitted'))
            continue
        value=read(location/'result.json')
        receipts=[json.loads(x) for x in (location/'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (location/'calls.jsonl').exists() else []
        records.append(dict(id=row['id'],task_id=row['task_id'],arm=row['arm'],
          disposition='known' if value['known_completion'] else 'unknown_completion',
          success=value['success'],usage=value['usage'],wall_seconds=value['wall_seconds'],
          reader_calls=value['reader_calls'],map_calls=value['map_calls'],
          response_bytes=value['tool_response_bytes'],tool_seconds=value['tool_seconds'],
          read_views=value['read_views'],helper_mutations=value['helper_mutations'],
          truncated_calls=sum(bool(x['truncated']) for x in receipts),
          candidate_counts=[len(x.get('candidates',[])) for x in receipts if x['command']=='read'],
          grade_counts=value['grade_counts']))
    summaries={}
    for arm in ARMS:
        rows=[r for r in records if r['arm']==arm]
        completed=[r for r in rows if r['disposition']=='known']
        metered=[r for r in rows if r.get('usage')]
        summaries[arm]=dict(scheduled=len(rows),known_completions=len(completed),
          graded_success=sum(r.get('success',False) for r in rows),
          usage_observed=len(metered),total_tokens=sum(r['usage']['total_tokens'] for r in metered),
          uncached_input_plus_output=sum(r['usage']['uncached_input_plus_output'] for r in metered),
          observed_wall_seconds=sum(r.get('wall_seconds',0) for r in rows),
          reader_calls=sum(r.get('reader_calls',0) for r in rows),
          episodes_with_read=sum(r.get('reader_calls',0)>0 for r in rows),
          tool_response_bytes=sum(r.get('response_bytes',0) for r in rows),
          tool_seconds=sum(r.get('tool_seconds',0) for r in rows),
          read_views={view:sum(r.get('read_views',[]).count(view) for r in rows) for view in ('default_depth1','narrow','batch','continuation')})
    contrasts={}
    by_pair={(r['task_id'],r['arm']):r for r in records}
    for treatment in ('batch','adaptive'):
        pairs=[]
        for task in manifest['tasks']:
            a,b=by_pair[(task['id'],'reader')],by_pair[(task['id'],treatment)]
            if a['disposition']=='known' and b['disposition']=='known' and a.get('usage') and b.get('usage'):
                pairs.append(dict(task_id=task['id'],reader_success=a['success'],treatment_success=b['success'],
                  token_ratio=b['usage']['total_tokens']/a['usage']['total_tokens'],
                  time_ratio=b['wall_seconds']/a['wall_seconds'],reader_tokens=a['usage']['total_tokens'],
                  treatment_tokens=b['usage']['total_tokens'],reader_seconds=a['wall_seconds'],treatment_seconds=b['wall_seconds']))
        contrasts[treatment]=dict(paired_tasks=len(pairs),pairs=pairs,
          pooled_token_ratio=sum(x['treatment_tokens'] for x in pairs)/sum(x['reader_tokens'] for x in pairs) if pairs else None,
          median_token_ratio=statistics.median(x['token_ratio'] for x in pairs) if pairs else None,
          pooled_time_ratio=sum(x['treatment_seconds'] for x in pairs)/sum(x['reader_seconds'] for x in pairs) if pairs else None,
          median_time_ratio=statistics.median(x['time_ratio'] for x in pairs) if pairs else None)
    report=dict(kind='eight fresh historical tasks, one episode per arm; descriptive',
      complete=len(records)==24 and all(r['disposition']=='known' for r in records),
      records=records,arms=summaries,contrasts_with_reader=contrasts,
      limits=['Selected development cohort; no confirmatory significance or generalization claim.',
              'Task correctness and resource use must be read together; unsuccessful episodes are retained.',
              'Reported token counts are not subscription dollars; server revision and sampling seed unavailable.',
              'Prescribed initial use does not establish optional adoption.'])
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    report=summarize();dest=RUN/'report.json'
    if a.check:
        if read(dest)!=report: raise ValueError('Saved summary differs')
    else: dest.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'complete':report['complete'],'arms':report['arms'],'contrasts':{k:{x:y for x,y in v.items() if x!='pairs'} for k,v in report['contrasts_with_reader'].items()}},indent=2))


if __name__=='__main__':main()
