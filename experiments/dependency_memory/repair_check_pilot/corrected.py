"""Separate, chronological corrected Arrow row. Original pilot receipts are immutable."""
import argparse
import shutil

from . import analysis, grading, green, intake, linkaudit, regrade, study, verify

ORIGINAL=intake.OUT
HERE=ORIGINAL/"corrected-row"
META=intake.WORK/"corrected-metadata"
ALREADY={"arrow-1063","arrow-1057"}


def pool():
    src=intake.WORK/"metadata/arrow"
    dst=META/"metadata/arrow"
    dst.mkdir(parents=True,exist_ok=True)
    for f in src.glob("issue-*.json"):
        shutil.copyfile(f,dst/f.name)
    for f in src.glob("[0-9]*.json"):
        page=intake.read(f)
        for r in page["nodes"]:
            r["body"]=linkaudit.COMMENT.sub(" ",r["body"] or "")
            r["title"]=linkaudit.COMMENT.sub(" ",r["title"])
        intake.save(dst/f.name,page)
    old=intake.WORK
    try:
        intake.WORK=META
        print(intake.collect("arrow-py/arrow"))
    finally:
        intake.WORK=old
    choices=[r for r in intake.read(dst/"pool.json") if r["reason"]=="metadata eligible" and grading.key(r) not in ALREADY]
    for t in choices[:8]:
        intake.sources(t)


def freeze():
    if (HERE/"intake.json").exists(): raise FileExistsError("corrected row already sealed")
    parent=intake.read(ORIGINAL/"intake.json")
    rows=intake.read(META/"metadata/arrow/pool.json")
    audit=[]
    for t in rows:
        rec={k:t[k] for k in ("pr","created","reason")}
        audit.append(rec)
        if t["reason"]!="metadata eligible": continue
        name=grading.key(t)
        if name in ALREADY:
            rec["reason"]="already aligned in original"
            continue
        q=grading.pin_qual(t)
        if q["state"]=="need source": raise ValueError("fetch next source pair: "+name)
        rec.update(issue=t["issue"],control=study.compact_qual(q))
        if q["state"]!="qualified": continue
        task={**t,"scope":q["scope"],"ordinary_test":q["ordinary_test"],"frame":"corrected follow-up",
              "archives":{rev:(grading.snapshot(t,rev)/".study-ready").read_text() for rev in ("base","head")},
              "base_source_sha256":intake.sha(grading.code(t,"base").encode()),
              "head_source_sha256":intake.sha(grading.code(t,"head").encode())}
        parent.update(frozen_utc=study.utc(),tasks={name:task},audit={"arrow":{"pool_size":len(rows),"screened":audit,"admitted":1}},
                      correction_protocol_commit="bcc4c151")
        intake.save(HERE/"intake.json",parent)
        print("Corrected row",name,t["issue"],t["title"])
        return
    raise ValueError("No aligned control-qualified replacement")


def use_folder():
    for module in (study,analysis,verify,green,regrade):
        module.OUT=HERE


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["pool","freeze","packets","dispatch","grade","score","audit","sources","repeat"])
    p.add_argument("phase",nargs="?")
    a=p.parse_args()
    use_folder()
    if a.action=="pool": pool()
    elif a.action=="freeze": freeze()
    elif a.action=="packets": study.packets(a.phase)
    elif a.action=="dispatch": study.dispatch(a.phase)
    elif a.action=="sources": verify.export_sources()
    elif a.action=="grade":
        for t in intake.read(HERE/"intake.json")["tasks"].values(): analysis.evaluate(t)
    elif a.action=="score":
        analysis.summarize()
        intake.save(HERE/"green-approval.json",green.build())
    elif a.action=="repeat": intake.save(HERE/"regrade.json",dict(regrade.one(t) for t in intake.read(HERE/"intake.json")["tasks"].values()))
    else: print(verify.verify())
