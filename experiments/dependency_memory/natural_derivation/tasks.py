"""Fresh parameters and unchanged unprompted initial instructions."""
import random
from ..inspectable_repair import math_tasks
from ..inspectable_repair.tasks import INSTRUCTION, FEEDBACK
from ..inspectable_explanation.tasks import independent
from ..rollback_pilot.records import wire, strict_loads

SEED=2026101903
ARMS=('keep','frame_fixed','answer_only','remove')
oracle,grade=math_tasks.oracle,math_tasks.grade


def generate(excluded, per_level=256):
    if per_level!=256:raise ValueError('Frozen cohort requires 256 per level')
    rng=random.Random(SEED);cohort=[]
    for level in (1,2,3):
        pool=[];k=level+3
        for n in range(5*level+5,5*level+14):
            for modulus in range(2*level+3,2*level+12):
                for residue in range(modulus):
                    prompt=(f'How many {k}-element subsets S of {{1,2,...,{n}}} satisfy BOTH conditions?\n'
                        'No two elements of S are consecutive integers.\n'
                        f'The sum of the elements of S is congruent to {residue} modulo {modulus}.\n'
                        'Each unordered subset is counted once.\nReturn the exact count as an integer string in answer.')
                    if prompt not in excluded:pool.append((n,modulus,residue,prompt))
        rng.shuffle(pool)
        if len(pool)<per_level:raise ValueError('Fresh pool exhausted')
        orders=[]
        for _ in range(per_level//4):
            base=list(ARMS);rng.shuffle(base)
            block=[base[i:]+base[:i] for i in range(4)];rng.shuffle(block);orders.extend(block)
        for i,(n,m,r,prompt) in enumerate(pool[:per_level],1):
            task=math_tasks._task('subsets',level,i,dict(n=n,k=k,modulus=m,residue=r),prompt)
            task.update(id=f'natural-L{level}-{i:03d}',suite='natural-derivation-v1',arm_order=orders[i-1])
            cohort.append(task)
    rng.shuffle(cohort)
    return cohort


def render(task,stage,initial=None,screen=None):
    if stage not in ('initial',)+ARMS:raise ValueError('Unknown stage')
    body={'instruction':INSTRUCTION,'task':task['prompt']}
    if stage!='initial':
        v=strict_loads(initial['text'])
        if stage=='frame_fixed' and (not screen or not screen['eligible']):raise ValueError('Uncertified frame edit')
        body.update(feedback=FEEDBACK,failed_attempt={
            'answer':v['answer'] if stage!='remove' else None,
            'explanation':v['explanation'] if stage=='keep' else screen['edited'] if stage=='frame_fixed' else None})
    return wire(body)
