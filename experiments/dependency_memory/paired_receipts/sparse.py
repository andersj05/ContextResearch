"""Two fixed-width encodings of an exact sparse failure set, both with overflow."""

from fractions import Fraction
from itertools import product
from math import comb


def pattern_count(n, k):
    return sum(comb(n, r) for r in range(min(n, k) + 1))


def ranked_bits(n, k):
    symbols = pattern_count(n, k) + int(k < n)
    return (symbols - 1).bit_length()


def plain_bits(n, k):
    if k == 0:
        return 1
    if k == 1:
        return (n + 1).bit_length()
    return k * n.bit_length()


def encode(failed, n, k, plain=False):
    indices = sorted(failed)
    if n < 1 or k < 0 or len(set(indices)) != len(indices) or any(not 0 <= i < n for i in indices):
        raise ValueError("Invalid input to a fixed-width failure receipt")
    length = len(indices)
    if plain:
        if k == 0:
            return int(bool(indices))
        if k == 1:
            return n + 1 if length > 1 else (indices[0] + 1 if indices else 0)
        fields = ([1, 1] if length > k else [i + 1 for i in indices])
        fields.extend([0] * (k - len(fields)))
        word = 0
        for field in fields:
            word = (word << n.bit_length()) | field
        return word
    if length > k:
        return pattern_count(n, k)
    offset = sum(comb(n, size) for size in range(length))
    return offset + sum(comb(index, j) for j, index in enumerate(indices, start=1))


def decode(word, n, k, plain=False):
    """Return a set, None on the unique overflow word, or reject a malformed word."""
    if n < 1 or k < 0 or word < 0 or word.bit_length() > (plain_bits if plain else ranked_bits)(n, k):
        raise ValueError("Out-of-range receipt")
    if plain:
        if k == 0:
            return None if word else set()
        if k == 1:
            if word > n + 1:
                raise ValueError("Unused one-index receipt")
            return None if word == n + 1 else ({word - 1} if word else set())
        width = n.bit_length()
        fields = [(word >> (j * width)) & ((1 << width) - 1) for j in reversed(range(k))]
        if fields == [1, 1] + [0] * (k - 2):
            return None
        indices = [v - 1 for v in fields if v]
        if fields != [v + 1 for v in sorted(set(indices))] + [0] * (k - len(set(indices))) or any(i >= n for i in indices):
            raise ValueError("Invalid or unsorted plain index list")
        return set(indices)
    for size in range(min(n, k) + 1):
        block = comb(n, size)
        if word < block:
            # Greedy inverse in colex order. The largest possible index
            # shrinks after each emitted coordinate.
            top = n - 1
            indices = set()
            for j in range(size, 0, -1):
                while comb(top, j) > word:
                    top -= 1
                indices.add(top)
                word -= comb(top, j)
                top -= 1
            return indices
        word -= block
    if k < n and word == 0:
        return None
    raise ValueError("Unused enumerative receipt")


def audit_small():
    checks = 0
    for n in range(1, 9):
        for k in range(4):
            occupied = set()
            for vector in product((0, 1), repeat=n):
                failed = {i for i, value in enumerate(vector) if value}
                expected = failed if len(failed) <= k else None
                for plain in (False, True):
                    word = encode(failed, n, k, plain)
                    if decode(word, n, k, plain) != expected:
                        raise ValueError("Failure-set round trip")
                    if not plain:
                        occupied.add(word)
                    checks += 1
            if occupied != set(range(pattern_count(n, k) + int(k < n))):
                raise ValueError("Enumerative coverage differs from the counting converse")
    return checks


def replay_sparse(export):
    results = {}
    for k in range(4):
        sizes, plain_sizes, overflow, equal_patch = [], [], [], []
        requests = resolved = failing = recovered = 0
        for data in export["issues"].values():
            n = len(data["dictionary"])
            sizes.append(ranked_bits(n, k))
            plain_sizes.append(plain_bits(n, k))
            for name, observation in data["patches"].items():
                if "--r2--" not in name:
                    continue
                row = observation["vector"]
                if set(row) - {"P", "F"}:
                    raise ValueError("Sparse format requires complete binary scope")
                failed = {i for i, flag in enumerate(row) if flag == "F"}
                expected = failed if len(failed) <= k else None
                for plain in (False, True):
                    actual = decode(encode(failed, n, k, plain), n, k, plain)
                    if actual != expected:
                        raise ValueError("Round-two list or ranked receipt does not match the actual grade")
                requests += n
                failing += len(failed)
                equal_patch.append(int(expected is not None))
                if expected is None:
                    overflow.append(name)
                else:
                    resolved += n
                    recovered += len(failed)
        results[str(k)] = {
            "ranked_bits_range": [min(sizes), max(sizes)], "plain_bits_range": [min(plain_sizes), max(plain_sizes)],
            "complete_patches": sum(equal_patch), "patches": len(equal_patch), "overflow": overflow,
            "equal_patch_rate": str(Fraction(sum(equal_patch), len(equal_patch))),
            "resolved": resolved, "requests": requests, "failing_resolved": recovered, "failing": failing,
        }
    return results
