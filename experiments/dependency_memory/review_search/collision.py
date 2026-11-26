"""Check whether the shared helper can distinguish the inputs in the actual review."""
from itertools import product
from .capture import OUT,WORK,read,save
from .restart import DEST
from ..trace_repair.runtime import run

PREFIX='''from unittest.mock import patch
from marshmallow import fields, utils, ValidationError
field = fields.DateTime(format='timestamp_ms')
'''
INPUTS=('False','0','True','1')


def verify():
    case=read(OUT/'cases.json')['timestamp'];root=WORK/'trees'/case['before']; records=[]
    for literal in INPUTS:
        value={'False':False,'0':0,'True':True,'1':1}[literal]
        expected=(float(value)/1000).hex()
        observation=PREFIX+f'''with patch.object(utils, 'from_timestamp', wraps=utils.from_timestamp) as shared:
    field.deserialize({literal})
assert shared.call_count == 1
argument = shared.call_args.args[0]
assert type(argument) is float and argument.hex() == {expected!r}
'''
        ref=PREFIX+f'''try:
    field.deserialize({literal})
except ValidationError:
    accepted = False
else:
    accepted = True
assert accepted is {type(value) is int}
'''
        observed=run(case,root,'example',check=observation); successor=run(case,WORK/'trees'/case['after'],'example',check=ref)
        assert observed['status']==successor['status']=='pass'
        records.append(dict(input=literal,helper_type='float',helper_hex=expected,should_accept=type(value) is int,
                            incumbent_check=observed,human_check=successor))
    signatures=sorted({r['helper_hex'] for r in records}); policies=[]
    for decisions in product((False,True),repeat=len(signatures)):
        choose=dict(zip(signatures,decisions))
        policies.append(dict(choose=choose,correct=sum(choose[r['helper_hex']]==r['should_accept'] for r in records)))
    assert len(signatures)==2 and [p['correct'] for p in policies]==[2,2,2,2]
    return dict(case='timestamp',before=case['before'],human=case['after'],site='src/marshmallow/utils.py:from_timestamp',
                condition='An accept/reject rule on the received argument type and numeric value at the entry of this helper, with equal auxiliary state.',
                distribution='equal mass on four distinct original typed inputs for the millisecond format',observations=records,
                deterministic_policies=policies,best_correct=2,inputs=4)


if __name__=='__main__': save(DEST/'collision.json',verify())
