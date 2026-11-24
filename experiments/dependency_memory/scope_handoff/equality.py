"""Fixed-word comparison against a late reference, with explicit lossless recovery."""

from . import literal


def bitmask(indices):
    word = 0
    for index in indices:
        word |= 1 << index
    return word


def failure_ids(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def failure_list(n, source):
    return literal.encode(n, set(failure_ids(source)))


def read_list(n, stream):
    ids, tail = literal.decode(n, stream)
    if tail:
        raise ValueError("Expected exactly one framed failure list")
    return bitmask(ids)


class ComparisonCode:
    def __init__(self, n, base):
        if n < 1 or not 0 <= base < 1 << n:
            raise ValueError("Require a nonempty aligned dictionary and a valid base vector")
        self.n = n
        self.patterns = tuple(dict.fromkeys((0, base, (1 << n) - 1)))

    def word(self, method, mask):
        if not 0 <= mask < 1 << self.n:
            raise ValueError("Vector outside the registered test dictionary")
        if method == "green":
            return int(bool(mask))
        if method == "count":
            return min(3, mask.bit_count())
        if method == "dictionary":
            return self.patterns.index(mask) if mask in self.patterns else 3
        raise ValueError("Unknown comparison method")

    def singleton(self, method, word):
        if method == "dictionary":
            return word < len(self.patterns) or (word == 3 and (1 << self.n) - len(self.patterns) == 1)
        if method == "green":
            return word == 0 or self.n == 1
        if method == "count":
            # Only a zero or full count has one configuration. The top
            # bucket also contains every larger count if the suite has one.
            return word == 0 or word == self.n
        raise ValueError("Unknown comparison method")

    def decide(self, method, word, reference):
        """Return a sound answer or request the original candidate list."""
        if word != self.word(method, reference):
            return "different"
        return "equal" if self.singleton(method, word) else "fetch"

    def eager(self, mask, listing):
        word = self.word("dictionary", mask)
        return format(word, "02b") + (listing if word == 3 else "")

    def read_eager(self, stream):
        word = int(stream[:2], 2)
        if word == 3:
            return read_list(self.n, stream[2:])
        if len(stream) != 2 or word >= len(self.patterns):
            raise ValueError("Unknown dictionary word or trailing payload")
        return self.patterns[word]
