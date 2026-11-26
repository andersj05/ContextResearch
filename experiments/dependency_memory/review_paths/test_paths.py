import itertools
import unittest

from .analysis import paired, target_paths
from .policy import rankings, split_misses
from .records import handoff


class PathDecisions(unittest.TestCase):
    def test_sharp_ceiling_over_all_file_subsets(self):
        universe = set(range(4))
        subsets = [set(s) for k in range(5) for s in itertools.combinations(universe,k)]
        for candidate in subsets:
            for target in subsets:
                for k in range(5):
                    choices = [s for s in subsets if s<=candidate and len(s)<=k]
                    oracle = max(len(s&target) for s in choices)
                    for s in choices:
                        parts = split_misses(candidate,s,target,k)
                        self.assertEqual(sum(parts.values()),len(target))
                        self.assertEqual(parts["ordering"],oracle-len(s&target))
                        self.assertEqual(parts["outside_diff"]+parts["over_budget"],len(target)-oracle)

    def test_clock_and_author_cannot_leak_the_next_revision(self):
        def tm(t):
            return f"2024-02-01 12:{t}.000000001"
        c = {"owner":1,"revisions":[{"number":1,"created":tm("00:00")},{"number":2,"created":tm("07:00")}]}
        def at(ident,t,author=2,revision=1,**kw):
            return dict(dict(path=ident,id=ident,updated=tm(t),revision=revision,
                             author=author,side="REVISION",auto=False),**kw)
        notes=[at("self","00:01",1),at("bot","00:02",auto=True),at("base","00:04",side="PARENT"),
               at("x","01:00"),at("y","06:00"),at("late","06:01"),at("old","08:00"),at("new","08:01",revision=2)]
        self.assertEqual([r["path"] for r in handoff(c,notes)["comments"]],["x","y"])
        c["revisions"][1]["created"]=tm("06:00")
        self.assertEqual(handoff(c,notes)["disposition"],"rapid_revision")

    def test_shared_budget_batch_ties_and_rename(self):
        files={"a":{"lines_inserted":6},"b":{"lines_deleted":3},"c":{},"d":{},
               "old":{"status":"D","lines_deleted":100},"/COMMIT_MSG":{}}
        anchored=[{"path":p,"updated":"09"} for p in ["d","c","c","absent"]]
        r=rankings(files,anchored)
        self.assertEqual(r["diff"],["a","b","c","d"])
        self.assertEqual(r["latest"],["c","a","b","d"])
        self.assertEqual(r["review"],["c","d","a","b"])
        target=target_paths({"new":{"status":"R","old_path":"d"},"copy":{"status":"C","old_path":"a"},"/COMMIT_MSG":{}})
        self.assertEqual(target,{"d","copy"})
        self.assertEqual(paired([{"rankings":r,"target":["c","d"]}],"review","diff",2)["win"],1)
