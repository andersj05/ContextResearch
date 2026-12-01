import unittest
from decoder import decode_switch

class PublicTests(unittest.TestCase):
    def test_canonical_tokens(self):
        self.assertIs(decode_switch("on"), True)
        self.assertIs(decode_switch("off"), False)
    def test_unknown_token(self):
        with self.assertRaises(ValueError):
            decode_switch("perhaps")
    def test_nonstring(self):
        with self.assertRaises(TypeError):
            decode_switch(None)
