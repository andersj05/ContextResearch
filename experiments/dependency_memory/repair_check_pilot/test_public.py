import unittest

from . import actors
from .analysis import ablations,binomial_sign


class PilotChecks(unittest.TestCase):
    def test_literal_edit_uses_original_numbering(self):
        given="a = 1\nb = 2\nc = 3\n"
        changes=[{"start":1,"end":1,"text":"a = 3\na += 1"},{"start":3,"end":3,"text":"c = 4"}]
        self.assertEqual(actors.edit(given,changes),("a = 3\na += 1\nb = 2\nc = 4\n","applied"))
        self.assertEqual(actors.edit(given,[{"start":1,"end":66,"text":"lost"}])[0],given)

    def test_distant_changes_give_two_complementary_partial_patches(self):
        base="".join(f"v{i} = 0\n" for i in range(25))
        gold=base.replace("v1 = 0","v1 = 1").replace("v23 = 0","v23 = 1")
        self.assertEqual(set(ablations(base,gold).values()),{base.replace("v1 = 0","v1 = 1"),base.replace("v23 = 0","v23 = 1")})
        self.assertFalse(ablations(base,base.replace("v1 = 0","v1 = 1")))

    def test_literal_assert_and_interactive_print(self):
        task={"package":"arrow","body":"```pycon\n>>> print(4)\n4\n```"}
        check=actors.literal(task)
        self.assertIn("redirect_stdout",check)
        exec(check,{})
        self.assertTrue(actors.validate_probe("import socket\nassert True","arrow"))
        self.assertTrue(actors.validate_probe("import arrow\nprint(arrow.now())","arrow"))

    def test_move_identical_evidence(self):
        t={"title":"Example","body":"Original issue","file":"file.py"}
        log="normal command"; extra="one exact observation"
        b=actors.packet(t,"x=1","final",log+"\n"+extra)
        c=actors.packet(t,"x=1","final",log,extra)
        self.assertEqual(b.count(extra),1)
        self.assertEqual(c.count(extra),1)
        self.assertLess(b.index(log),b.index(extra))
        self.assertLess(c.index(extra),c.index(log))
        self.assertEqual(binomial_sign(0,0),1)
