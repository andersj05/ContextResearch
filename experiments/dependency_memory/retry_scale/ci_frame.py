"""Reconcile the released table to unique CI runs before drawing a stratified sample."""
from collections import Counter,defaultdict
import csv
import io
import subprocess
from .common import OUT,WORK,rank,save,sha


def main():
    arc=WORK/'releases'/'MSR_Replication_Kit.7z'; tables={}
    for file in ('workflow_analysis.csv','workflow_details_with_pr_sha_repo.csv'):
        raw=subprocess.check_output(['tar','-xOf',str(arc),'MSR_Replication_Kit/data/rq1/'+file])
        rows=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
        ids=set(); runmap={};labels=Counter();missing=0;conflicts=set();n=0
        for row in rows:
            n+=1;repo=row['full_name'];rid=row['run_id']
            if not repo or not rid or not rid.isdigit():missing+=1;continue
            key=repo.lower()+'/'+rid;ids.add(key)
            if file.startswith('workflow_analysis'):
                agent=row['agent'];labels[agent]+=1
                record=runmap.setdefault(key,dict(repo=repo,run_id=int(rid),head=row['head_sha'],event=row['event'],
                    conclusion=row['conclusion'],created=row['created_at'],workflow=row['workflow_id'],labels=set(),prs=set(),commit_matched=False))
                if (record['head'],record['conclusion'])!=(row['head_sha'],row['conclusion']):conflicts.add(key)
                record['labels'].add(agent);record['prs'].add(row['pr_id'])
                record['commit_matched'] |= bool(row['sha']) and row['sha']==row['head_sha']
        tables[file]=dict(rows=n,unique_runs=len(ids),missing_ids=missing,sha256=sha(raw))
        if file.startswith('workflow_analysis'):
            analysis=runmap;all_ids=ids;stats=dict(labels=dict(labels),conflicting_runs=sorted(conflicts))
        else:tables[file]['intersection_with_analysis']=len(ids&all_ids)
    records={}
    for key,r in sorted(analysis.items()):
        # The release calls its five agent categories Claude, Copilot, Codex, Cursor and Devin.
        if not any(any(a in label.lower() for a in ('claude','copilot','codex','cursor','devin')) for label in r['labels']):continue
        records[key]=dict(r,labels=sorted(r['labels']),prs=sorted(r['prs']))
    strata={};chosen=[];repos=Counter(r['repo'] for r in records.values())
    for final in ('success','failure'):
        peers=[k for k,r in records.items() if r['conclusion']==final]
        sample=sorted(peers,key=lambda s:rank('historical-run',s))[:400]
        strata[final]=dict(eligible=len(peers),sampled=len(sample));chosen+=sample
    projects=sorted((repo for repo,n in repos.items() if n>=10),key=lambda s:rank('recent-repo',s))[:24]
    save(OUT/'ci-frame.json.gz',dict(tables=tables,release=stats,records=records,strata=strata,selected=chosen,recent_repositories=projects))
    print(tables,stats['labels'],'agent runs',len(records),strata,'recent',len(projects),flush=True)


if __name__=='__main__':main()
