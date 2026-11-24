# A small perturbation on either side of one gives a logarithm of known sign.
from sympy import S, log

delta = S(10) ** -12
assert 20 + log(1 - delta) < 20 < 20 + log(1 + delta)
