"""Locate and reconstruct one arbitrary changed test group with a fixed-width syndrome."""

from collections import Counter
from functools import cache, reduce
from operator import xor


def remainder(value, divisor):
    while value.bit_length() >= divisor.bit_length():
        value ^= divisor << (value.bit_length() - divisor.bit_length())
    return value


@cache
def field_polynomial(degree):
    """First irreducible binary polynomial of this small chunk degree."""
    for candidate in range((1 << degree) + 1, 1 << (degree + 1), 2):
        for d in range(1, degree // 2 + 1):
            if any(remainder(candidate, v) == 0 for v in range((1 << d) + 1, 1 << (d + 1), 2)):
                break
        else:
            return candidate
    raise ArithmeticError("No irreducible polynomial found")


def multiply(a, b, modulus):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        if a.bit_length() == modulus.bit_length():
            a ^= modulus
        b >>= 1
    return result


class BlockCode:
    def __init__(self, labels):
        sizes = Counter(labels)
        if not sizes or min(sizes) < 1:
            raise ValueError("Expected nonempty disjoint groups with positive labels")
        self.order = sorted(sizes, key=lambda g: (-sizes[g], g))
        self.sizes = sizes
        self.first = self.order[0]
        self.singleton = max(sizes.values()) == 1
        self.group_ids = {group: j for j, group in enumerate(self.order, 1)}
        self.positions = {group: [] for group in self.order}
        self.local = []
        for i, group in enumerate(labels):
            self.local.append((group, len(self.positions[group])))
            self.positions[group].append(i)
        self.slopes = {group: a for a, group in enumerate(self.order[1:])}
        p = sizes[self.first]
        s = sizes[self.order[1]] if len(sizes) > 1 else 0
        self.two_largest = p + s
        self.sphere_bits = sum((1 << w) - 1 for w in sizes.values()).bit_length()
        self.lower_bits = max(self.two_largest, self.sphere_bits)
        slope_bits = max(1, (len(sizes) - 2).bit_length()) if len(sizes) > 1 else 1
        self.first_width = max(p, slope_bits)
        self.bits = self.sphere_bits if self.singleton else self.first_width + s
        # Acting componentwise in small fields avoids large field tables. Every
        # chunk admits all slopes and every difference of distinct slopes is invertible.
        chunks = self.first_width // slope_bits
        short, extra = divmod(self.first_width, chunks)
        self.chunks = [short + (i < extra) for i in range(chunks)]

    def scale(self, slope, value):
        total = offset = 0
        for width in self.chunks:
            if not value:
                break
            piece = value & ((1 << width) - 1)
            total |= multiply(slope, piece, field_polynomial(width)) << offset
            value >>= width
            offset += width
        return total

    def encode(self, failures):
        chunks = {}
        for i in failures:
            group, bit = self.local[i]
            chunks[group] = chunks.get(group, 0) ^ (1 << bit)
        if self.singleton:
            return reduce(xor, (self.group_ids[group] for group in chunks), 0)
        top, bottom = chunks.pop(self.first, 0), 0
        for group, value in chunks.items():
            top ^= self.scale(self.slopes[group], value)
            bottom ^= value
        return top | (bottom << self.first_width)

    def decode(self, difference):
        """Give the full coordinate difference, or None for an unused syndrome."""
        if not difference:
            return set()
        if self.singleton:
            return set(self.positions[self.order[difference - 1]]) if difference <= len(self.order) else None
        lower = difference >> self.first_width
        upper = difference & ((1 << self.first_width) - 1)
        group, value = self.first, upper
        if lower:
            value = lower
            group = next((g for g, a in self.slopes.items()
                          if value.bit_length() <= self.sizes[g] and self.scale(a, value) == upper), None)
        if group is None or value.bit_length() > self.sizes[group]:
            return None
        return {i for j, i in enumerate(self.positions[group]) if value & (1 << j)}
