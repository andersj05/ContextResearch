"""Frozen paired contrasts and missing-score conservative inference."""
from collections import Counter
from functools import lru_cache
from math import comb

from .tasks import ARMS

CONTRASTS = (("answer_only", "keep"), ("remove", "keep"),
             ("explanation_only", "remove"), ("answer_only", "remove"))


@lru_cache(maxsize=None)
def exact(wins, losses):
    d = wins + losses
    return min(1., 2 * sum(comb(d,i) for i in range(min(wins,losses)+1)) / 2**d) if d else 1.


def contrast(cohort, calls, a, b):
    cells = Counter()
    lo = hi = 0
    # Set of possible (a-only, b-only) counts over all missing-score completions.
    possible = {(0,0)}
    for task in cohort:
        values = []
        for arm in (a,b):
            c = calls.get(task["id"] + "--" + arm, {})
            values.append(int(c["grade"]["correct"]) if c.get("status") == "received" else None)
        x,y = values
        cells["incomplete" if None in values else "both_correct" if x and y else "both_wrong" if not x and not y else "a_only" if x else "b_only"] += 1
        lo += (x if x is not None else 0) - (y if y is not None else 1)
        hi += (x if x is not None else 1) - (y if y is not None else 0)
        increments = {(int(u==1 and v==0),int(u==0 and v==1))
                      for u in ((0,1) if x is None else (x,)) for v in ((0,1) if y is None else (y,))}
        possible = {(u+du,v+dv) for u,v in possible for du,dv in increments}
    complete = len(cohort) - cells["incomplete"]
    return {"a":a,"b":b,"eligible":len(cohort),"complete_pairs":complete,
            "cells":{k:cells[k] for k in ("a_only","b_only","both_correct","both_wrong","incomplete")},
            "effect":(cells["a_only"]-cells["b_only"])/complete if complete else None,
            "completion_bounds":[lo/len(cohort),hi/len(cohort)] if cohort else None,
            "exact_p":exact(cells["a_only"],cells["b_only"]) if complete else None,
            "conservative_p":max(exact(u,v) for u,v in possible) if cohort else 1.}


def holm(ps):
    order = sorted(range(len(ps)),key=ps.__getitem__)
    result, highest = [None]*len(ps),0.
    for i,index in enumerate(order):
        highest = max(highest,min(1.,(len(ps)-i)*ps[index]))
        result[index] = highest
    return result


def summarize(manifest, calls, events):
    result = {"planned_tasks":len(manifest["tasks"]),"admissions":sum(e["type"]=="admitted" for e in events),
              "known_calls":sum(c["status"]=="received" for c in calls.values()),
              "unknown_calls":sum(c["status"]=="unknown" for c in calls.values()),"phases":{}}
    for phase in ("discovery","confirmation"):
        selected = [t for t in manifest["tasks"] if t["phase"]==phase]
        initials = [calls.get(t["id"]+"--initial",{}) for t in selected]
        eligible = [t for t,c in zip(selected,initials) if c.get("grade",{}).get("status")=="incorrect"]
        arms = {}
        for arm in ARMS:
            received = [calls[t["id"]+"--"+arm] for t in eligible
                        if calls.get(t["id"]+"--"+arm,{}).get("status")=="received"]
            arms[arm] = {"correct":sum(c["grade"]["correct"] for c in received),"received":len(received),
                         "missing":len(eligible)-len(received),"invalid":sum(c["grade"]["status"]=="invalid" for c in received),
                         "repeated_wrong":sum(c["grade"].get("answer")==calls[c["task_id"]+"--initial"]["grade"]["answer"] for c in received)}
        contrasts = [contrast(eligible,calls,a,b) for a,b in CONTRASTS]
        adjusted = holm([c["conservative_p"] for c in contrasts])
        for c,p in zip(contrasts,adjusted):
            c["holm_conservative_p"] = p
        result["phases"][phase] = {"planned":len(selected),"initial_known":sum(c.get("status")=="received" for c in initials),
            "initial_correct":sum(c.get("grade",{}).get("correct",False) for c in initials),
            "initial_invalid":sum(c.get("grade",{}).get("status")=="invalid" for c in initials),
            "eligible":len(eligible),"arms":arms,"contrasts":contrasts,
            "by_level":{str(level): {"planned":sum(t["level"]==level for t in selected),
                "contrasts":[contrast([t for t in eligible if t["level"]==level],calls,a,b) for a,b in CONTRASTS]}
                for level in (1,2,3)}}
        result["phases"][phase]["by_arm_position"] = {
            str(position+1): {arm: {
                "eligible":sum(t["arm_order"][position]==arm for t in eligible),
                "received":sum(t["arm_order"][position]==arm and calls.get(t["id"]+"--"+arm,{}).get("status")=="received" for t in eligible),
                "correct":sum(t["arm_order"][position]==arm and calls.get(t["id"]+"--"+arm,{}).get("grade",{}).get("correct",False) for t in eligible)}
                for arm in ARMS} for position in range(4)}
    for discovery,confirmation in zip(result["phases"]["discovery"]["contrasts"],result["phases"]["confirmation"]["contrasts"]):
        d,c = discovery["effect"],confirmation["effect"]
        bounds = confirmation["completion_bounds"]
        confirmation["candidate_confirmed"] = bool(d is not None and c is not None and d*c>0 and
            confirmation["complete_pairs"]>=40 and abs(c)>=.15 and confirmation["holm_conservative_p"]<=.05 and
            bounds and (bounds[0]>0 or bounds[1]<0))
    known = [c for c in calls.values() if c["status"]=="received"]
    result["usage"] = {k:sum(c.get("usage",{}).get(k,0) for c in known) for k in ("input_tokens","cached_input","output","reasoning")}
    result["summed_call_seconds"] = sum(c.get("elapsed_seconds",0) for c in calls.values())
    return result
