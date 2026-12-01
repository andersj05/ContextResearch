import unittest
from decoder import decode_switch

class ContractTests(unittest.TestCase):
    pass

def accepted(token, expected):
    def test(self):
        self.assertIs(decode_switch(token), expected)
    return test

def rejected(token, expected):
    def test(self):
        with self.assertRaises(expected):
            decode_switch(token)
    return test

for name, token, expected in [
    ("upper", "ON", True), ("lower", "off", False),
    ("spaces", "  on  ", True), ("tab_crlf", "\tOff\r\n", False),
    ("unicode_space", "\u2003on\u2003", True), ("mixed", "oN", True),
    ("leading_space", "  off", False)]:
    setattr(ContractTests, "test_accept_"+name, accepted(token, expected))
for name, token in [("empty", ""), ("maybe", "maybe"), ("two", "on off"),
                    ("true", "true"), ("yes", "yes")]:
    setattr(ContractTests, "test_reject_"+name, rejected(token, ValueError))
for name, token in [("none", None), ("integer", 1), ("boolean", False), ("list", [])]:
    setattr(ContractTests, "test_type_"+name, rejected(token, TypeError))
