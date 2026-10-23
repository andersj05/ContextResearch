"""Fixed eight-case cap preserves every check within existing stream limits."""
from ..dependency_slice.runtime import batches as input_batches
from ..rollback_patch_v9.runtime import PatchRuntime

MAX_BATCH_CASES=8


def groups(tests):
    return [group for start in range(0,len(tests),MAX_BATCH_CASES) for group in input_batches(tests[start:start+MAX_BATCH_CASES])]


class Runtime:
    def __init__(self,inner=None):self.inner=inner or PatchRuntime()
    def audit(self):return {'inherited':self.inner.audit(),'maximum_cases_per_group':MAX_BATCH_CASES,'state':'Fresh container per contiguous group; every original case retained, no cross-group module state.'}
    def check(self,candidate,tests,*,public=False):
        rows=[self.inner.check(candidate,g,public=public) for g in groups(tests)]
        passed=sum(r['passed_count'] for r in rows);count=sum(r['test_count'] for r in rows);ok=int(all(r['score'] for r in rows))
        first=next((r for r in rows if not r['score']),rows[0])
        if public:
            return {**first,'score':ok,'test_count':count,'passed_count':passed,'batches':len(rows)}
        return {'status':'private_pass' if ok else 'private_fail','score':ok,'disposition':'correct' if ok else first['disposition'],'test_count':count,'passed_count':passed,'batches':len(rows)}
