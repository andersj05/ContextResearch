# The report gives a second explicit expected simplification in DNF.
from sympy import symbols
from sympy.logic import simplify_logic

A, B = symbols("A B")
assert simplify_logic(A | B, dontcare=A, form="dnf") == B
