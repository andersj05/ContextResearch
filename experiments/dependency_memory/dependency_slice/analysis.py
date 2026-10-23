"""Frozen quality/resource gates; missing replies never receive a zero cost."""
from math import comb,ceil
from statistics import median
from ..inspectable_explanation.analysis import exact


def harm_upper(k,n):
    if not n:return None
    if k==n:return 1.
    lo,hi=0.,1.
    for _ in range(70):
        p=(lo+hi)/2
        cdf=sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k+1))
        if cdf>.05:lo=p
        else:hi=p
    return (lo+hi)/2


def summarize(cohort,calls,phase):
    n=len(cohort);cells={'slice_only':0,'full_only':0,'both_correct':0,'both_wrong':0,'incomplete':0}
    lo=hi=0;possible_harm=0;ratios=[];cost={'full':0,'slice':0};uncached_cost={'full':0,'slice':0};arm={}
    for a in ('full','slice'):
        known=[calls[t['id']+'--'+a] for t in cohort if calls.get(t['id']+'--'+a,{}).get('status')=='received']
        graded=[c for c in known if c.get('grade') is not None]
        arm[a]={'received':len(known),'graded':len(graded),'correct':sum(c['grade']['score'] for c in graded),
            'invalid':sum(c['grade']['disposition']=='invalid_patch' for c in graded),'missing_score':n-len(graded),
            'usage':{k:sum(c['usage'][k] for c in known) for k in ('input_tokens','cached_input','output','reasoning')}}
    for t in cohort:
        f,s=[calls.get(t['id']+'--'+a,{}) for a in ('full','slice')]
        fv,sv=[c['grade']['score'] if c.get('status')=='received' and c.get('grade') is not None else None for c in (f,s)]
        key='incomplete' if fv is None or sv is None else 'both_correct' if fv and sv else 'both_wrong' if not fv and not sv else 'slice_only' if sv else 'full_only'
        cells[key]+=1
        lo+=(sv if sv is not None else 0)-(fv if fv is not None else 1)
        hi+=(sv if sv is not None else 1)-(fv if fv is not None else 0)
        possible_harm+=int((fv is None or fv==1) and (sv is None or sv==0))
        if f.get('status')==s.get('status')=='received':
            fc=f['usage']['input_tokens']+f['usage']['output'];sc=s['usage']['input_tokens']+s['usage']['output']
            if fc>0:
                ratios.append(sc/fc);cost['full']+=fc;cost['slice']+=sc
                uncached_cost['full']+=fc-f['usage']['cached_input']
                uncached_cost['slice']+=sc-s['usage']['cached_input']
    aggregate=cost['slice']/cost['full'] if cost['full'] else None
    uncached_ratio=uncached_cost['slice']/uncached_cost['full'] if uncached_cost['full'] else None
    upper=harm_upper(possible_harm,n)
    complete=cells['incomplete']==0 and len(ratios)==n
    gate=bool(complete and arm['full']['correct']>=8 and cells['full_only']<=2 and aggregate<=.90) if phase=='calibration' else bool(
        complete and min(arm[a]['correct'] for a in arm)>=ceil(.8*n) and upper<=.05 and aggregate<=.8 and median(ratios)<=.8 and uncached_ratio is not None and uncached_ratio<=.8)
    return {'phase':phase,'tasks':n,'admissions':len(calls),'received':sum(c['status']=='received' for c in calls.values()),
        'unknown':sum(c['status']=='unknown' for c in calls.values()),'arms':arm,'paired_cells':cells,
        'paired_exact_p':exact(cells['slice_only'],cells['full_only']),
        'score_completion_bounds':[lo/n,hi/n] if n else None,'worst_case_harm_count':possible_harm,
        'harm_upper_one_sided_95':upper,'complete_metered_pairs':len(ratios),
        'aggregate_total_token_ratio':aggregate,'median_total_token_ratio':median(ratios) if ratios else None,
        'paired_known_total_tokens':cost,'paired_known_uncached_input_plus_output':uncached_cost,
        'aggregate_uncached_input_plus_output_ratio':uncached_ratio,'gate_passed':gate,
        'interpretation':'calibration_gate' if phase=='calibration' else 'authored_development_candidate_only_real_repository_gate_still_required'}
