"""Check a single conditional edit site using a trusted, deterministic Python function and JSON examples."""
import argparse
import ast
import builtins
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.repair_feasibility.benchmark import original_results
from experiments.dependency_memory.repair_feasibility.probe import Probes, disposition
from experiments.dependency_memory.repair_feasibility.runtime import BUILTINS, checked_tree, compile_program, sites


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--function',required=True)
    parser.add_argument('--line',type=int,required=True,help='one-based line of the if statement')
    parser.add_argument('--examples',type=Path,required=True,help='JSON array of {args: [...], expected: ...}')
    parser.add_argument('--scope',choices=('any','operands','truth'),default='any',
                        help='information available to a pure replacement Boolean decision')
    args=parser.parse_args()
    tree=checked_tree(args.source.read_text(encoding='utf-8-sig'))
    if not any(isinstance(node,ast.FunctionDef) and node.name==args.function for node in tree.body):
        parser.error('The requested function must be defined at module scope')
    if args.line not in sites(tree):
        parser.error('The requested line must start an if statement')
    unsupported=sorted({n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)
                        and hasattr(builtins,n.id) and n.id not in BUILTINS})
    if unsupported:
        print(json.dumps(dict(disposition='inconclusive',unsupported_builtin_names=unsupported)))
        return
    public=json.loads(args.examples.read_bytes())
    if not isinstance(public,list) or not public or any(not isinstance(e,dict) or 'expected' not in e
            or not isinstance(e.get('args'),list) for e in public):
        parser.error('Examples must be a nonempty array of objects with args and expected')
    examples=[dict(e,id=i) for i,e in enumerate(public)]
    original=original_results(compile_program(tree),args.function,examples)
    probes=Probes(tree,args.function,examples,original)
    report=probes.inspect(args.line)
    print(json.dumps(dict(function=args.function,scope=args.scope,disposition=disposition(report,args.scope),
                          examples=[dict(e,baseline=original[e['id']]['outcome']) for e in examples],
                          matched_traces=sorted(probes.records),evidence=report),indent=2))


if __name__=='__main__': main()
