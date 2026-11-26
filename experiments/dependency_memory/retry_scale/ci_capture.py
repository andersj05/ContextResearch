"""Read bounded public Actions metadata. Never trigger or modify a workflow."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from email.utils import parsedate_to_datetime
import json
import re
import subprocess
from time import sleep
from urllib.parse import urlencode
from .common import OUT,WORK,rank,read,save,sha

FIELDS=('id','workflow_id','name','head_sha','run_attempt','status','conclusion','created_at','run_started_at','updated_at','event')


def api(endpoint):
    cache=WORK/'ci-api'/(sha(endpoint.encode())+'.json.gz')
    if cache.exists():return read(cache)
    for i in range(5):
        proc=subprocess.run(['gh','api',endpoint],capture_output=True,timeout=90)
        if proc.returncode==0:
            payload=json.loads(proc.stdout);res={'status':200,'data':payload};break
        err=proc.stderr.decode(errors='replace')
        match=re.search(r'HTTP (\d{3})',err);code=int(match[1]) if match else 0
        if code in (404,410,451):res={'status':code};break
        if i==4:return {'status':code,'error':'request unavailable'}
        sleep((6 if code in (403,429) else 1)*2**i)
    save(cache,res);return res


def compact(r):return {k:r.get(k) for k in FIELDS}


def lookup(row):
    base=f"repos/{row['repo']}/actions/runs/{row['run_id']}"
    current=api(base);report={'repo':row['repo'],'id':row['run_id'],'status':current['status']}
    if current['status']!=200:return report
    last=compact(current['data']);report['last']=last
    if last['head_sha']!=row['head'] or last['id']!=row['run_id']:
        report['binding']='mismatch';return report
    report['binding']='matched'
    if last['run_attempt']>1:
        for i in (1,2):
            res=api(base+'/attempts/'+str(i));report['attempt'+str(i)]=compact(res['data']) if res['status']==200 else {'unavailable':res['status']}
    return report


def jobs_for(record):
    base=f"repos/{record['repo']}/actions/runs/{record['id']}/attempts/"
    out={}
    for attempt in (1,2):
        jobs=[];total=None
        for page in range(1,15):
            res=api(base+str(attempt)+'/jobs?per_page=100&page='+str(page))
            if res['status']!=200:break
            data=res['data'];total=data['total_count']
            for job in data['jobs']:
                jobs.append({**{k:job.get(k) for k in ('id','name','run_id','run_attempt','head_sha','conclusion','started_at','completed_at')},
                    'failed_steps':[s.get('name','') for s in job.get('steps',[]) if s.get('conclusion') in ('failure','timed_out')]})
            if len(jobs)>=total:break
        out[str(attempt)]=dict(total=total,complete=total is not None and len(jobs)==total,jobs=jobs)
    return out


def parallel(fn,items):
    with ThreadPoolExecutor(max_workers=3) as pool:return list(pool.map(fn,items))


def historical(frame):
    results=parallel(lookup,[frame['records'][k] for k in frame['selected']])
    save(OUT/'ci-historical.json.gz',results)
    pairs=[r for r in results if 'attempt1' in r]
    chosen=sorted(pairs,key=lambda r:rank('historic-jobs',str(r['id'])))[:80]
    save(OUT/'ci-historical-jobs.json.gz',{str(r['id']):v for r,v in zip(chosen,parallel(jobs_for,chosen))})
    print('Historical lookups',len(results),'reruns',len(pairs),flush=True)


def service_day():
    stamp=WORK/'ci-api'/'date.json'
    if stamp.exists():return datetime.fromisoformat(read(stamp)['start'])
    header=subprocess.check_output(['gh','api','-i','rate_limit'],text=True)
    m=re.search(r'(?im)^date:\s*([^\r\n]+)',header)
    if not m:raise ValueError('Missing service date')
    day=parsedate_to_datetime(m[1]).astimezone(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    start=day-timedelta(days=45);save(stamp,dict(service_date=day.isoformat(),start=start.isoformat()));return start


def list_period(repo,start,end):
    def fmt(dt):return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    def page(i):
        query=urlencode(dict(event='pull_request',created=fmt(start)+'..'+fmt(end),per_page=100,page=i))
        return api('repos/'+repo+'/actions/runs?'+query)
    first=page(1)
    if first['status']!=200:return [],[dict(start=fmt(start),end=fmt(end),unavailable=first['status'])]
    total=first['data']['total_count']
    if total>1000 and end>start:
        half=start+timedelta(seconds=int((end-start).total_seconds())//2)
        left,a=list_period(repo,start,half);right,b=list_period(repo,half+timedelta(seconds=1),end)
        return left+right,a+b
    rows=list(first['data']['workflow_runs'])
    for i in range(2,(total+99)//100+1):
        res=page(i)
        if res['status']!=200:break
        rows+=res['data']['workflow_runs']
    return [dict(compact(x),repo=repo) for x in rows],[dict(start=fmt(start),end=fmt(end),expected=total,observed=len({x['id'] for x in rows}))]


def recent(frame):
    start=service_day();end=start+timedelta(days=14,seconds=-1)
    projects=frame['recent_repositories']
    listings=parallel(lambda p:list_period(p,start,end),projects)
    all_runs={};coverage={}
    for project,(runs,windows) in zip(projects,listings):
        coverage[project]=windows
        for r in runs:all_runs[str(r['id'])]=r
    reruns=[r for r in all_runs.values() if (r.get('run_attempt') or 0)>1]
    sampled=sorted(reruns,key=lambda r:rank('recent-run',str(r['id'])))[:320]
    save(OUT/'ci-recent-frame.json.gz',dict(start=start.isoformat(),end=end.isoformat(),projects=coverage,runs=all_runs,selected=[r['id'] for r in sampled]))
    details=parallel(lookup,[dict(repo=r['repo'],head=r['head_sha'],run_id=r['id']) for r in sampled])
    save(OUT/'ci-recent.json.gz',details)
    paired=[r for r in details if 'attempt1' in r]
    chosen=sorted(paired,key=lambda r:rank('recent-jobs',str(r['id'])))[:80]
    save(OUT/'ci-recent-jobs.json.gz',{str(r['id']):j for r,j in zip(chosen,parallel(jobs_for,chosen))})
    print('Recent',len(projects),'repos',len(all_runs),'runs',len(sampled),'sampled reruns',start,end,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('frame',choices=('historical','recent'))
    args=parser.parse_args();{'historical':historical,'recent':recent}[args.frame](read(OUT/'ci-frame.json.gz'))
