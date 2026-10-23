"""Small deterministic matching under a conservative local call-closure rule."""
from functools import lru_cache
from ..literal_context import selector


def plan(source,roots):
    roots=sorted(roots);index=selector.index(source)
    if not roots or len(set(roots))!=len(roots):raise ValueError('Distinct named roots required')
    if len(roots)>16:return {'groups':[[r] for r in roots],'reason':'planner_limit','closures':{}}
    views={r:selector.select(index,source,[r]) for r in roots}
    if any(v['fallback_reason'] for v in views.values()):
        return {'groups':[[r] for r in roots],'reason':'selector_fallback','closures':{r:v['selected_names'] for r,v in views.items()}}
    compatible={(i,j):roots[i] not in views[roots[j]]['selected_names'] and roots[j] not in views[roots[i]]['selected_names'] for i in range(len(roots)) for j in range(i+1,len(roots))}
    @lru_cache(None)
    def solve(mask):
        if not mask:return ()
        i=next(i for i in range(len(roots)) if mask>>i&1);rest=mask^(1<<i)
        choices=[((i,),)+solve(rest)]
        for j in range(i+1,len(roots)):
            if rest>>j&1 and compatible[i,j]:choices.append(((i,j),)+solve(rest^(1<<j)))
        return min(choices,key=lambda v:(len(v),v))
    result=solve((1<<len(roots))-1)
    return {'groups':[[roots[i] for i in g] for g in result],'reason':None,
        'closures':{r:v['selected_names'] for r,v in views.items()},
        'scope':'Maximum pairing only under this finite syntactic relation. No semantic independence proof for arbitrary Python; at most16 roots per file, otherwise singles.'}
