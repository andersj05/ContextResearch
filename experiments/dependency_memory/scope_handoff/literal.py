"""A reference-blind and self-delimiting ordinary log of failing test IDs."""

from . import archive


def encode(n, failures):
    ids = sorted(failures)
    width = (n - 1).bit_length()
    count = format(len(ids) + 1, "b")
    header = "0" * (len(count) - 1) + count
    listing = header + "".join(format(i, f"0{width}b") for i in ids if width)
    if len(listing) <= n:
        return "0" + listing
    return "1" + "".join("1" if i in failures else "0" for i in range(n))


def decode(n, stream):
    """Return the decoded failure set and the unconsumed suffix of a valid stream."""
    if stream[0] == "1":
        return {i for i, bit in enumerate(stream[1:n + 1]) if bit == "1"}, stream[n + 1:]
    pos = stream.index("1", 1)
    end = 2 * pos
    count = int(stream[pos:end], 2) - 1
    width = (n - 1).bit_length()
    failed = set()
    for _ in range(count):
        failed.add(int(stream[end:end + width], 2) if width else 0)
        end += width
    return failed, stream[end:]


def build():
    results = {}
    for cohort, issue, names, patches in (*archive.original_inputs(), *archive.transfer_inputs(), *archive.original_inputs(1)):
        rows = {}
        for ident, (failed, _) in patches.items():
            if failed is None:
                rows[ident] = None
                continue
            message = encode(len(names), failed)
            if decode(len(names), message + "101") != (failed, "101"):
                raise AssertionError("Variable-length literal log failed to round-trip or to frame itself")
            rows[ident] = {"failures": len(failed), "bits": len(message), "mode": "raw" if message[0] == "1" else "list"}
        results.setdefault(cohort, {})[issue] = rows
    return results
