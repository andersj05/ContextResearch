"""Pair only matching workflow attempts and count the actually re-executed jobs."""
from collections import Counter
from datetime import datetime
from statistics import median
from .common import OUT,read,save


def valid_pair(report):
    current=report.get('last',{})
    if report.get('binding')!='matched' or not current.get('head_sha') or not current.get('workflow_id'):
        return False
    for i in (1,2):
        attempt=report.get('attempt'+str(i),{})
        if (attempt.get('id'),attempt.get('head_sha'),attempt.get('workflow_id'),attempt.get('run_attempt'))!=(
                report['id'],current['head_sha'],current['workflow_id'],i):
            return False
        if attempt.get('status')!='completed' or not attempt.get('conclusion'):
            return False
    return True


def job_times(report,both):
    if not valid_pair(report) or not all(both.get(str(i),{}).get('complete') for i in (1,2)):
        return None
    previous={j['id'] for j in both['1']['jobs']}
    second=both['2']['jobs']
    jobs=[]
    for j in second:
        if j['id'] in previous or j['run_attempt']!=2:
            continue
        if j['run_id']!=report['id'] or j.get('head_sha')!=report['last']['head_sha']:
            return None
        if j.get('conclusion')=='skipped':
            continue
        try:
            start=datetime.fromisoformat(j['started_at'])
            end=datetime.fromisoformat(j['completed_at'])
        except (TypeError,ValueError):
            return None
        if end<start:
            return None
        jobs.append((start,end))
    if not jobs:
        return None
    return dict(jobs=len(jobs),seconds=sum((b-a).total_seconds() for a,b in jobs),
                span=(max(b for a,b in jobs)-min(a for a,b in jobs)).total_seconds())


def main():
    historical=read(OUT/'ci-frame.json.gz')
    looked=read(OUT/'ci-historical.json.gz')
    records=historical['records']
    hist=dict(tables=historical['tables'],strata=historical['strata'],unique=len(records),
        repos=len({r['repo'].lower() for r in records.values()}),lookups=Counter(r['status'] for r in looked),
        paired=sum(map(valid_pair,looked)),pr_event_and_sha_matches=sum(r['event']=='pull_request' and r['commit_matched'] for r in records.values()),
        selected_pr_sha=sum(records[k]['event']=='pull_request' and records[k]['commit_matched'] for k in historical['selected']))
    frame=read(OUT/'ci-recent-frame.json.gz')
    details=read(OUT/'ci-recent.json.gz')
    jobs=read(OUT/'ci-recent-jobs.json.gz')
    runs=list(frame['runs'].values())
    paired=[r for r in details if valid_pair(r)]
    transitions=Counter((r['attempt1']['conclusion'],r['attempt2']['conclusion']) for r in paired)
    observed=sum(v for (a,_),v in transitions.items() if a=='failure')
    flips=transitions['failure','success']
    single=sum(r.get('run_attempt')==1 and r['conclusion']=='failure' for r in runs)
    reruns=sum((r.get('run_attempt') or 0)>1 for r in runs)
    unknown=reruns-len(paired)+sum(r.get('run_attempt') is None or (r['run_attempt']==1 and not r['conclusion']) for r in runs)
    known=single+observed
    weight=reruns/len(details) if details else None
    weighted=(weight*flips/(single+weight*observed) if weight and len(paired)==len(details) and
              single+weight*observed else None)
    audited=[]
    for r in paired:
        key=str(r['id'])
        if key in jobs:
            times=job_times(r,jobs[key])
            if times:
                failures=[j for j in jobs[key]['1']['jobs'] if j.get('run_attempt')==1 and
                          j.get('conclusion')=='failure' and j.get('run_id')==r['id'] and j.get('head_sha')==r['last']['head_sha']]
                label=Counter(step for j in failures for step in j['failed_steps'])
                audited.append(dict(repo=r['repo'],id=r['id'],initial=r['attempt1']['conclusion'],second=r['attempt2']['conclusion'],
                                   failed_step_names=dict(label),**times))
    fil=[j for j in audited if j['initial']=='failure']
    coverage={repo:all('expected' in s and s['expected']==s['observed'] for s in periods)
              for repo,periods in frame['projects'].items()}
    result=dict(historical=hist,recent=dict(start=frame['start'],end=frame['end'],repos=len(coverage),coverage=coverage,
        repos_with_runs=len({r['repo'] for r in runs}),unique_runs=len(runs),rerun=reruns,sampled=len(details),
        paired=len(paired),paired_repos=len({r['repo'] for r in paired}),initial_failure_reruns=observed,
        transitions={' -> '.join(k):v for k,v in sorted(transitions.items())},singles_failed=single,
        unknown_initial_or_pair=unknown,confirmed_first_failures=known,confirmed_flips=flips,
        hash_sample_weight=weight,estimated_recovery_fraction_among_initial_failures=weighted,
        observed_recovery_bounds=[flips/(known+unknown),(flips+unknown)/(known+unknown)] if known+unknown else None,
        jobs_requested=len(jobs),timed=len(audited),timed_initial_failures=len(fil),
        median_retry_job_seconds=median(j['seconds'] for j in fil) if fil else None,
        median_retry_span=median(j['span'] for j in fil) if fil else None,
        sum_retry_job_seconds=sum(j['seconds'] for j in fil),
        by_repo={repo:dict(runs=sum(r['repo']==repo for r in runs),
                            pairs=sum(r['repo']==repo for r in paired),
                            flips=sum(r['repo']==repo and r['attempt1']['conclusion']=='failure' and
                                      r['attempt2']['conclusion']=='success' for r in paired)) for repo in coverage}))
    save(OUT/'ci-analysis.json',result)
    save(OUT/'ci-job-times.json.gz',audited)
    print({k:v for k,v in result['recent'].items() if k not in ('coverage','by_repo')})


if __name__=='__main__':
    main()
