"""Post-grade illustrations for the two submitted source changes. No model calls."""
import argparse
from pathlib import Path
import sys
import uuid

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.trace_repair.editor import task_table
from experiments.dependency_memory.trace_repair.frame import OUT
from experiments.dependency_memory.trace_repair.intake_flow import qualification
from experiments.dependency_memory.trace_repair.runtime import accepted, replace, run, tree
from experiments.dependency_memory.trace_repair.score import import_patch
from experiments.dependency_memory.trace_repair.sources import checkout
from experiments.dependency_memory.repair_check_pilot.intake import read, save


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=OUT/"postgrade-examples.json")
    output=parser.parse_args().output
    if output.exists():
        raise ValueError("Choose a new --output path to preserve the recorded executions")
    run_id=uuid.uuid4().hex[:12]
    tasks=task_table()
    cases=[("networkx-8013","ordinary",
            "assert list(nx.bfs_layers(G, [1, 1])) == list(nx.bfs_layers(G, [1]))"),
           ("sympy-28833","trace","assert expr.doit() == ArrayDiagonal(A, (0, 2, 6), (1, 3, 7))")]
    result=[]
    for ident,arm,extra in cases:
        task=tasks[ident]
        check=read(qualification(ident))["check"]+"\n"+extra
        root=tree(task,"postgrade-example-"+run_id)
        path=root/task["file"]
        patch=read(OUT/"patches"/(ident+"-"+arm+".json"))
        rows={}
        for rev in ("base","submission","accepted"):
            replace(path,(checkout(task)/task["file"]).read_bytes() if rev!="accepted" else accepted(task))
            if rev=="submission":
                import_patch(root,patch)
            rows[rev]=run(task,root,"example",check=check)
        result.append({"issue":ident,"arm":arm,"additional_assertion":extra,"runs":rows})
    save(output,result)
    for row in result:
        print(row["issue"],{r:d["status"] for r,d in row["runs"].items()})


if __name__=="__main__":
    main()
