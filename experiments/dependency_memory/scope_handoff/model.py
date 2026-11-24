"""One changed coordinate, a late protected set, and exact individual reads."""

from functools import reduce
from operator import xor


def reread_limits(n, bits):
    """Optimal worst-case unit reads, for reconstruction and a late yes/no query."""
    if n < 1 or bits < 0:
        raise ValueError("Expected a nonempty suite and a nonnegative bit budget")
    messages = 1 << min(bits, n.bit_length())
    scope = max(0, (n + messages - 1) // (2 * messages - 1))
    return n // messages, scope


def scope_labels(n, bits):
    """The zero label shares its cell with the possibility of no change."""
    _, reads = reread_limits(n, bits)
    return tuple(0 if i < reads else 1 + (i - reads) // (2 * reads + 1)
                 for i in range(n))


def full_labels(n, bits):
    reread_limits(n, bits)
    messages = 1 << min(bits, n.bit_length())
    return tuple((i + 1) % messages for i in range(n))


def encode(failures, labels):
    """The encoder sees only the current vector and the shared columns."""
    return reduce(xor, (labels[i] for i in failures), 0)


def choose_side(labels, difference, protected, prices):
    """A positive read on this list returns the indicated answer."""
    inside, outside = [], []
    for i, label in enumerate(labels):
        if label == difference:
            (inside if i in protected else outside).append(i)
    if difference == 0 or sum(prices[i] for i in inside) <= sum(prices[i] for i in outside):
        return inside, True
    return outside, False


def scope_answer(labels, difference, protected, prices, read_changed):
    """Read a candidate coordinate only when the message and reference require it."""
    probes, on_hit = choose_side(labels, difference, protected, prices)
    for coordinate in probes:
        if read_changed(coordinate):
            return on_hit
    return not on_hit


def recover_index(labels, difference, read_changed):
    """Return the one changed index or None, using only exact coordinate reads."""
    candidates = [i for i, value in enumerate(labels) if value == difference]
    if difference and not candidates:
        raise ValueError("Unreachable message under the one-change promise")
    if difference:
        last = candidates.pop()
    else:
        last = None
    for i in candidates:
        if read_changed(i):
            return i
    return last


def group_labels(dictionary):
    groups = [name.partition("::")[0] for name in dictionary]
    names = sorted(set(groups))
    ids = {name: i for i, name in enumerate(names, 1)}
    return names, tuple(ids[group] for group in groups)


def decode_groups(difference, count):
    if difference == 0:
        return []
    return [difference] if difference <= count else None


def guarded_message(failures):
    """Extended Hamming syndrome with distinct zero-based coordinate labels."""
    return (len(failures) % 2, reduce(xor, failures, 0))


def guarded_groups(message, reference, labels):
    tag = message[1] ^ reference[1]
    if message[0] == reference[0]:
        return [] if tag == 0 else None
    return [labels[tag]] if tag < len(labels) else None
