"""Keep every check while respecting the inherited container-input byte bound."""
from ..rollback_patch_v9.runtime import PatchRuntime,MAX_SUITE_INPUT_BYTES
from ..rollback_pilot.records import wire


def batches(tests):
    result=[];current=[]
    for test in tests:
        if len(wire({'cases':[test['input']]}).encode('utf-8'))>MAX_SUITE_INPUT_BYTES:
            raise ValueError('One test exceeds the isolated input bound')
        proposed=current+[test]
        if current and len(wire({'cases':[t['input'] for t in proposed]}).encode('utf-8'))>MAX_SUITE_INPUT_BYTES:
            result.append(current);current=[test]
        else:current=proposed
    if current:result.append(current)
    if not result:raise ValueError('Nonempty suite required')
    return result


class ContextRuntime:
    def __init__(self,inner=None):self.inner=inner or PatchRuntime()
    def audit(self):
        return {'inherited':self.inner.audit(),'batch_input_bytes':MAX_SUITE_INPUT_BYTES,
            'batching':'Greedy contiguous original-order groups, based only on frozen input bytes; fresh container per group, state does not carry across groups; every check retained.'}
    def check(self,candidate,tests,*,public=False):
        if public:raise ValueError('This study exposes no grader feedback to actors')
        groups=batches(tests);rows=[self.inner.check(candidate,group,public=False) for group in groups]
        score=int(all(row['score'] for row in rows))
        failure=next((row['disposition'] for row in rows if not row['score']),'correct')
        return {'status':'private_pass' if score else 'private_fail','score':score,'disposition':failure,
            'test_count':sum(row['test_count'] for row in rows),
            'passed_count':sum(row['passed_count'] for row in rows),'batches':len(groups)}
