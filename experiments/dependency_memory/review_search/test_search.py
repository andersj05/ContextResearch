"""Independent checks on discovery accounting, actor isolation and paired grades."""
from pathlib import Path
import tempfile
import unittest

from .capture import OUT, read
from .navigation import Repository
from .restart import DEST
from .wire import ARMS, blocks


class SearchChecks(unittest.TestCase):
    def test_static_search_can_cross_the_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'main.py').write_text('from util import twice\ndef reviewed(x):\n    return twice(x)\n',encoding='utf8')
            (root/'util.py').write_text('def twice(n):\n    return n+n\n',encoding='utf8')
            repo=Repository(root)
            text,paths=repo.neighbors([('main.py',2,'reviewed',3)])
            self.assertIn('util.py',paths);self.assertIn('def twice',text)
            plain,seen=repo.search('twice','')
            self.assertEqual(set(seen),{'main.py','util.py'});self.assertIn('def twice',plain)
            self.assertEqual(repo.read('../hidden.py',1,3)[1],[])

    def test_counterbalanced_independent_allocation(self):
        for group in blocks(['x','y','z']).values():
            self.assertEqual({r['arm'] for r in group[:3]},set(ARMS))
            self.assertEqual([r['arm'] for r in group[:3]], [r['arm'] for r in reversed(group[3:])])
            self.assertEqual(len({r['id'] for r in group}),6)

    @unittest.skipUnless((DEST/'summary.json').exists(),'result not yet generated')
    def test_saved_outcomes_and_threads(self):
        result=read(DEST/'summary.json');rows=result['rows']; self.assertEqual(len(rows),24)
        tasks=read(OUT/'cases.json');grades=read(DEST/'grades.json'); seen=set()
        for r in rows:
            name=r['id'];rec=read(DEST/'episodes'/(name+'.json')); case=tasks[r['case']]
            t=rec['transport']['thread'];self.assertNotIn(t,seen);seen.add(t)
            self.assertEqual(rec['transport']['route']['prior_turns'],0)
            self.assertEqual(rec['transport']['route']['active_mcp'],0)
            targets=set(case['outside']); self.assertFalse(targets.intersection(case['diff']))
            reads={p for x in rec['lookups'] if x['op']=='read' for p in x['paths']}
            self.assertEqual(set(r['target_read']),reads & targets)
            g=grades[name];self.assertEqual(r['wide_final'],bool(g and g[-1]['applied'] and all(g[-1][k]['status']=='pass' for k in ('public','hidden'))))
            self.assertEqual(r['rework'],int(len(rec['submissions'])==2));self.assertLessEqual(len(rec['submissions']),2)
            if rec['submissions']:
                self.assertGreaterEqual(r['total_seconds'],rec['submissions'][-1]['checked_seconds'])
            if rec['actions'] and all(a.get('last') for a in rec['actions']):
                # The provider's last model step need not cover a whole user turn.
                prior=0
                for action in rec['actions']:
                    total=action['usage']['totalTokens']
                    self.assertGreaterEqual(total-prior,action['last']['totalTokens'])
                    prior=total
                self.assertEqual(prior,r['tokens'])
        first=read(OUT/'first-launch-accounting.json');self.assertFalse(seen.intersection(r['thread'] for r in first))
        self.assertEqual(len({(r['case'],r['arm'],r['rep']) for r in rows}),24)
