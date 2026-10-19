"""Prespecified paired summaries, without importing any live transport."""
from math import comb


def comparison(manifest, calls):
    eligible = [t for t in manifest["tasks"] if calls.get(t["id"]+"--initial",{}).get("grade",{}).get("status") == "incorrect"]
    wins = {"keep":0,"remove":0,"both_correct":0,"both_wrong":0,"incomplete":0}
    repeated, received = {"keep":0,"remove":0}, {"keep":0,"remove":0}
    for task in eligible:
        initial = calls[task["id"]+"--initial"]
        values = []
        for arm in ("keep","remove"):
            call = calls.get(task["id"]+"--"+arm,{})
            known = call.get("status") == "received"
            values.append(int(call["grade"]["correct"]) if known else None)
            received[arm] += known
            repeated[arm] += bool(known and call["grade"].get("answer") == initial["grade"]["answer"])
        key = "incomplete" if None in values else "both_correct" if values == [1,1] else "both_wrong" if values == [0,0] else "keep" if values == [1,0] else "remove"
        wins[key] += 1
    complete = len(eligible)-wins["incomplete"]
    discordant = wins["keep"]+wins["remove"]
    # Exact two-sided conditional binomial test of equal discordant probabilities.
    p = min(1.0,2*sum(comb(discordant,i) for i in range(min(wins["keep"],wins["remove"])+1))/2**discordant) if discordant else 1.0
    return {"eligible":len(eligible),"complete_pairs":complete,"discordant_pairs":discordant,
            "wins":wins,"keep_correct_complete":wins["keep"]+wins["both_correct"],
            "remove_correct_complete":wins["remove"]+wins["both_correct"],
            "remove_minus_keep":(wins["remove"]-wins["keep"])/complete if complete else None,
            "exact_discordance_p":p if complete else None,
            "repeated_wrong":repeated,"received_repairs":received,
            "interpretation":"Exploratory authored tasks; the exact test assumes independent pairs. Related templates and selected failures limit generalization. A large p-value does not establish equivalence."}


def summarize(manifest,calls,events):
    from ..inspectable_repair import runner
    result = runner.analyze(manifest,calls,events)
    result["comparison"] = comparison(manifest,calls)
    for key,values in (("family",("paths","subsets","probability","necklaces")),("level",(1,2,3)),("first_arm",("keep","remove"))):
        result["by_"+key] = {}
        for value in values:
            subset = [t for t in manifest["tasks"] if t[key] == value]
            selected = {**manifest,"tasks":subset,"task_count":len(subset)}
            initials = [calls.get(t["id"]+"--initial",{}) for t in subset]
            result["by_"+key][str(value)] = {"planned":len(subset),"initial_known":sum(c.get("status") == "received" for c in initials),
                "initial_correct":sum(c.get("grade",{}).get("correct",False) for c in initials), **comparison(selected,calls)}
    return result
