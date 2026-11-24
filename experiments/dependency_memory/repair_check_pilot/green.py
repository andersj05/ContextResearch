"""Supplementary green-approval scoring from the actual actor-visible logs."""
from .intake import OUT, read, save


def build():
    tasks=read(OUT/"intake.json")["tasks"]
    by_issue={}
    decisions={}
    for name in tasks:
        ordinary=read(OUT/"public"/(name+".review.json"))["ordinary"]
        evidence=read(OUT/"public"/(name+".final.json"))["reader"]["observation"]
        states=read(OUT/"grades"/(name+".json"))["states"]
        plain=(ordinary["smoke"]["rc"]==0 and bool(ordinary["public_suite"]) and
               ordinary["public_suite"]["rc"]==0 and ordinary["public_suite"]["counts"].get("passed",0)>0)
        reader=evidence["status"]=="pass"
        by_issue[name]={"graded_pass":states["first"]["grade_pass"],"ordinary":plain,"reader":reader,
                        "both":plain and reader,"observed_reader_status":evidence["status"],
                        "replay_reader_status":states["first"]["checks"]["reader"]["status"],
                        "accepted_reader_status":states["reference"]["checks"]["reader"]["status"]}
    for k in ("ordinary","reader","both"):
        decisions[k]={"green":[n for n,v in by_issue.items() if v[k]],
                      "green_incorrect":[n for n,v in by_issue.items() if v[k] and not v["graded_pass"]],
                      "nongreen_correct":[n for n,v in by_issue.items() if not v[k] and v["graded_pass"]]}
    caught=[n for n,v in by_issue.items() if v["ordinary"] and not v["graded_pass"] and
            v["observed_reader_status"]=="assertion failed"]
    return {"issues":by_issue,"decisions":decisions,"ordinary_green_but_reader_asserted":caught,
            "same_warning_passes_on_accepted":[n for n in caught if by_issue[n]["accepted_reader_status"]=="pass"]}


if __name__=="__main__":
    result=build()
    save(OUT/"green-approval.json",result)
    print({k:[len(v["green"]),len(v["green_incorrect"]),len(v["nongreen_correct"])] for k,v in result["decisions"].items()})
