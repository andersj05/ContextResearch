"""Exercise a trusted accept(task_input, proposed_output) function against labeled controls."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import sys


def audit(accept, controls):
    counts=dict(accepted_valid=0,retried_valid=0,accepted_invalid=0,retried_invalid=0,undecided=0)
    rows=[]; ids=set()
    if not controls: raise ValueError('At least one labeled control is required')
    for example in controls:
        ident=example['id']; valid=example['valid']
        if not isinstance(ident,str) or not ident or ident in ids or type(valid) is not bool:
            raise ValueError('Controls require distinct string IDs and Boolean validity labels')
        ids.add(ident)
        try:
            accepted=accept(example['input'],example['output'])
            if type(accepted) is not bool: raise TypeError('Expected a Boolean decision')
            outcome=('accepted_' if accepted else 'retried_')+('valid' if valid else 'invalid')
            row=dict(id=ident,outcome=outcome)
        except Exception as exc:
            outcome='undecided';row=dict(id=ident,outcome=outcome,error=type(exc).__name__)
        counts[outcome]+=1;rows.append(row)
    return dict(counts=counts,controls=rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls',type=Path,help='JSON array with id, input, output and independently justified valid')
    parser.add_argument('--checker',required=True,help='local Python module:function returning True to keep a candidate')
    args=parser.parse_args()
    sys.path.insert(0,str(Path.cwd()))
    module,sep,name=args.checker.partition(':')
    if not sep or not name: parser.error('Use a module:function checker')
    result=audit(getattr(import_module(module),name),json.loads(args.controls.read_bytes()))
    print(json.dumps(result,indent=2))
    counts=result['counts']
    return int(any(counts[key] for key in ('retried_valid','accepted_invalid','undecided')))


if __name__=='__main__': raise SystemExit(main())
