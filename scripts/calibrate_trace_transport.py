"""Four diagnostic sessions on a toy problem; never read or resubmit a repair packet."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.handoff_reuse import model_session as native
from experiments.dependency_memory.repair_check_pilot.intake import save, sha
from experiments.dependency_memory.trace_repair.editor import RULE
from experiments.dependency_memory.trace_repair.frame import OUT
from experiments.dependency_memory.trace_repair.transport import CLIENT, EDITOR

TOY="""Original report
An in-memory sequence function returns the wrong neighboring pairs when given a generator.
It should return each adjacent pair once. Ordinary lists already work.

Failing public example
from toy import neighboring
assert list(neighboring(iter([3, 4, 6]))) == [(3, 4), (4, 6)]

Diagnostic
AssertionError

Searchable inventory
toy/__init__.py, toy/pairs.py, tests/test_pairs.py

Initial source lookup
toy/pairs.py (neighboring)
1: def neighboring(values):
2:     return zip(values, list(values)[1:])

Turn 1 of 4. Remaining: 40000 charged tokens, 359 active seconds, 2 reruns and 1 public test."""


class Observer:
    def __init__(self, server):
        self.server=server
        self.items=[]
        self.usage=None

    def observe(self,msg):
        method=msg.get("method")
        event=msg.get("params",{})
        if method=="item/completed" and event.get("item",{}).get("type")=="agentMessage":
            item=event["item"]
            try:
                parsed=json.loads(item["text"])
            except (ValueError,KeyError):
                parsed=None
            self.items.append({"phase":item.get("phase"),"edit_shape":isinstance(parsed,dict)
                               and isinstance(parsed.get("actions"),list) and isinstance(parsed.get("note"),str)})
        if method=="thread/tokenUsage/updated":
            self.usage=event.get("tokenUsage",{}).get("total")
        return msg

    @property
    def notifications(self):
        return [self.observe(m) for m in self.server.notifications]

    @notifications.setter
    def notifications(self, value):
        self.server.notifications=value

    def receive(self, timeout):
        return self.observe(self.server.receive(timeout))

    def rpc(self, method, params):
        return self.server.rpc(method,params)


def run(identity):
    path=OUT/"transport-calibration"/(identity+".json")
    if path.exists():
        return
    prompt=RULE+"\n\n"+TOY
    if identity.startswith("commentary"):
        prompt+="\nGive a brief progress update before submitting your structured final response."
    exe,client=native.client()
    if client!=CLIENT:
        raise ValueError("Unexpected client")
    native.SCHEMA=EDITOR
    native.BASE="Use the supplied public material and the specified answer format to perform this programming task."
    with native.session(exe) as (server,thread,metadata):
        record={"id":identity,"client":client,"model":metadata,"prompt_sha256":sha(prompt.encode()),"status":"admitted"}
        path.parent.mkdir(exist_ok=True)
        with path.open("x",encoding="utf8") as f:
            json.dump(record,f)
        observer=Observer(server)
        start=time.monotonic()
        try:
            native.generate(observer,thread,prompt)
            record["status"]="accepted"
        except (ValueError,TimeoutError) as err:
            record.update(status="rejected",error=str(err))
        record.update(items=observer.items,usage_at_completion=observer.usage,seconds=round(time.monotonic()-start,6))
        save(path,record)
        print(identity,record["status"],record["items"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",action="store_true",required=True)
    p.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run,["ordinary-1","commentary-1","ordinary-2","commentary-2"]))
