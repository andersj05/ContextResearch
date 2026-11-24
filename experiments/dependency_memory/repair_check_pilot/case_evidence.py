"""Preserve the primary closure record and execute the reporter's two midnight examples."""
import argparse
import ast
import json
import re

from . import actors, grading
from .intake import OUT, WORK, query, read, save, sha

QUERY='''query { repository(owner:"arrow-py",name:"arrow") {
 issue(number:703) { number url createdAt closedAt timelineItems(last:10,itemTypes:[CLOSED_EVENT]) {
 nodes { ... on ClosedEvent { createdAt closer { ... on PullRequest { number url } } } } } }
 pullRequest(number:1181) { number title url mergedAt closingIssuesReferences(first:10) { totalCount nodes { number } } } } }'''
MIDNIGHT="""import arrow
assert arrow.get('2019-10-29T24:00:00').isoformat() == '2019-10-30T00:00:00+00:00'
assert arrow.get('2013-12-31T24:00:00', ['YYYY-MM-DD[T]HH:mm:ss']).isoformat() == '2014-01-01T00:00:00+00:00'
"""


def collect():
    tasks=read(OUT/"intake.json")["tasks"]
    arrow=tasks["arrow-1181"]
    rich=tasks["rich-3470"]
    example={}
    for rev in ("base","head"):
        example[rev]=actors.execute_check(arrow,grading.code(arrow,rev),MIDNIGHT)
    record=next(pr for f in (WORK/"metadata/arrow").glob("[0-9]*.json") for pr in read(f)["nodes"] if pr["number"]==1181)
    hidden=[s for s in re.findall(r"<!--(.*?)-->",record["body"],re.S) if "Closes: #703" in s]
    if len(hidden)!=1 or any(v["status"]!="pass" for v in example.values()): raise ValueError("unexpected provenance replay")
    function={}
    for rev in ("base","head"):
        f=grading.snapshot(rich,rev)/"tests/test_console.py"
        t=f.read_text(encoding="utf8")
        n=next(n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.FunctionDef) and n.name=="test_capture_and_record")
        function[rev]={"test_sha256":sha(f.read_bytes()),"assertions":[ast.unparse(a.test) for a in ast.walk(n) if isinstance(a,ast.Assert)]}
    save(OUT/"case-evidence.json",{"closure":read(OUT/"upstream-closure.json"),"arrow_probe":MIDNIGHT,"arrow_outcomes":example,
         "arrow_comment_sha256":sha(hidden[0].encode()),"arrow_native_closures":record["closingIssuesReferences"]["nodes"],
         "rich_public_and_upstream_test":function})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["fetch-closure","replay"])
    a=p.parse_args()
    if a.action=="fetch-closure": save(OUT/"upstream-closure.json",query(QUERY)["repository"])
    else: collect()
