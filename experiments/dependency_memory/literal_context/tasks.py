"""Declared benchmark reuse for a changed context policy, never an old-ID retry."""
from copy import deepcopy
import random
from . import selector
from ..repository_context.tasks import artifact,rules,render,candidate,PREFIX
from ..inspectable_repair import runner
from ..rollback_pilot.records import digest

SEED=2026102305  # new scheduling only; original case seed remains2026102304
BENCHMARK='experiments/dependency_memory/results/repository_context_2026-10-23'


def generate(runtime):
    m=runner.check_bundle(runner.ROOT/BENCHMARK,current=True)
    old=runner.read(runner.ROOT/BENCHMARK/'collection/analysis.json')
    if old['candidate_gate_passed'] or old['admissions']!=67 or old['unknown']!=0:
        raise ValueError('This declared development retest binds the completed failed15%-target benchmark')
    cohort=deepcopy(m['tasks'])
    for t in cohort:
        t['benchmark_task_id']=t['id'];t['id']=t['id'].replace('repository-context-','literal-context-',1)
        t['index']=selector.index(t['source']);t['selection']=selector.select(t['index'],t['source'],[t['root']])
        t['arm_order']=list(reversed(t['arm_order']))
    random.Random(SEED).shuffle(cohort)
    return cohort
