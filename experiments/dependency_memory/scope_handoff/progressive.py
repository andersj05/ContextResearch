"""Compare canonical byte streams with one prefix and at most one suffix read."""

from collections import Counter
from itertools import combinations

from . import archive, equality, literal


def varint(value):
    out = bytearray()
    while value >= 128:
        out.append((value & 127) | 128)
        value >>= 7
    out.append(value)
    return out


def pack(fmt, n, mask):
    if fmt == "sparse":
        bits = equality.failure_list(n, mask)
        length = (len(bits) + 7) // 8
        return int(bits.ljust(8 * length, "0"), 2).to_bytes(length, "big")
    if fmt != "gaps":
        raise ValueError("Unknown lossless format")
    raw = bytearray()
    previous = -1
    for index in equality.failure_ids(mask):
        raw.extend(varint(index - previous))
        previous = index
    return bytes(raw + b"\0")


def unpack(fmt, n, payload):
    if fmt == "sparse":
        bits = "".join(format(byte, "08b") for byte in payload)
        ids, tail = literal.decode(n, bits)
        if len(tail) > 7 or "1" in tail:
            raise ValueError("Invalid sparse-list frame")
        return equality.bitmask(ids)
    if fmt != "gaps":
        raise ValueError("Unknown lossless format")
    mask = shift = value = 0
    index = -1
    for pos, byte in enumerate(payload):
        value |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            continue
        if not value:
            if shift or pos + 1 != len(payload):
                raise ValueError("Invalid gap-list terminator")
            return mask
        index += value
        if index >= n:
            raise ValueError("Gap points outside the suite")
        mask |= 1 << index
        shift = value = 0
    raise ValueError("Incomplete gap list")


def first_byte_complete(fmt, n, byte):
    if fmt == "gaps":
        return byte == 0
    if fmt != "sparse":
        raise ValueError("Unknown lossless format")
    bits = format(byte, "08b")
    if bits[0] == "1":
        return 1 + n <= 8
    delimiter = bits.find("1", 1)
    if delimiter < 0 or 2 * delimiter > 8:
        return False
    count = int(bits[delimiter:2 * delimiter], 2) - 1
    return 2 * delimiter + count * (n - 1).bit_length() <= 8


def decide(fmt, n, prefix, reference, reference_word, *, singleton_fix=False):
    if prefix != reference_word[0]:
        return "different"
    if singleton_fix and n == 1:
        # The green stream is a complete byte. The only other source is red.
        return "equal"
    if first_byte_complete(fmt, n, prefix):
        if unpack(fmt, n, bytes([prefix])) != reference:
            raise AssertionError("A complete first byte has two meanings")
        return "equal"
    return "fetch"


def compare_issue(fmt, n, masks):
    words = {key: pack(fmt, n, value) for key, value in masks.items()}
    for key, raw in words.items():
        if unpack(fmt, n, raw) != masks[key] or first_byte_complete(fmt, n, raw[0]) != (len(raw) == 1):
            raise AssertionError("A candidate word or prefix boundary failed verification")
    sources = {}
    totals = {"independent": Counter(), "fanout": Counter()}
    for key, source in masks.items():
        raw = words[key]
        flags = Counter()
        for ref_id, reference in masks.items():
            if ref_id == key:
                continue
            answer = decide(fmt, n, raw[0], reference, words[ref_id])
            fallback = answer == "fetch"
            truth = "equal" if source == reference else "different"
            if fallback:
                recovered = unpack(fmt, n, bytes([raw[0]]) + raw[1:])
                answer = "equal" if recovered == reference else "different"
            green_fetch = bool(source and reference and n > 1)
            if answer != truth or (n > 1 and fallback and not green_fetch):
                raise AssertionError("Incorrect comparison or extra retrieval versus the green flag")
            flags.update(queries=1, prefix_fetches=int(fallback), green_fetches=int(green_fetch),
                         equal=int(truth == "equal"), different=int(truth == "different"))
        if not flags["queries"]:
            continue
        sources[key] = {"word_bytes": len(raw), "first_byte": raw[0], **flags}
        for mode, tally in totals.items():
            many = mode == "independent"
            messages = flags["queries"] if many else 1
            fetched = flags["prefix_fetches"] if many else int(flags["prefix_fetches"] > 0)
            green = flags["green_fetches"] if many else int(flags["green_fetches"] > 0)
            prefix_bytes = messages + fetched * (len(raw) - 1)
            eager_bytes = messages * len(raw)
            green_bytes = messages + green * len(raw)
            if prefix_bytes > eager_bytes or (n > 1 and prefix_bytes > green_bytes):
                raise AssertionError("Byte dominance failed on an individual sender")
            tally.update(messages=messages, prefix_bytes=prefix_bytes, eager_bytes=eager_bytes,
                         green_bytes=green_bytes, prefix_fetches=fetched, green_fetches=green)
    return {"sources": sources, **totals}


def finite_checks():
    counts = Counter()
    for fmt in ("sparse", "gaps"):
        for n in range(1, 5):
            values = range(1 << n)
            words = [pack(fmt, n, x) for x in values]
            for x in values:
                fallback = []
                repaired = []
                for y in values:
                    raw = words[x]
                    answer = decide(fmt, n, raw[0], y, words[y])
                    fallback.append(answer == "fetch")
                    fixed = decide(fmt, n, raw[0], y, words[y], singleton_fix=True)
                    repaired.append(fixed == "fetch")
                    if fixed != "fetch" and (fixed == "equal") != (x == y):
                        raise AssertionError("The singleton correction made a false decision")
                    decoded = unpack(fmt, n, raw)
                    if decoded != x or (answer == "fetch" and len(raw) == 1):
                        raise AssertionError("A finite byte stream failed")
                    if answer != "fetch" and (answer == "equal") != (x == y):
                        raise AssertionError("Unsound prefix certificate")
                    counts["single_queries"] += 1
                for y, z in combinations(values, 2):
                    eager = len(words[x])
                    green = 1 + eager * int(bool(x and (y or z) and n > 1))
                    charge = 1 + (eager - 1) * int(fallback[y] or fallback[z])
                    if charge > min(eager, green):
                        if (fmt, n, x) != ("gaps", 1, 1):
                            raise AssertionError("Unexpected counterexample to the frozen rule")
                        counts["frozen_single_test_fanout_exceptions"] += 1
                    corrected = 1 + (eager - 1) * int(repaired[y] or repaired[z])
                    if corrected > min(eager, green):
                        raise AssertionError("Finite fan-out dominance failed after the singleton correction")
                    counts["two_reference_sets"] += 1
    return dict(counts)


def build(controller):
    suites = []
    for cohort, evidence in controller.items():
        for issue, data in evidence["issues"].items():
            masks = {k: equality.bitmask(v["failed_ids"]) for k, v in data["grades"].items() if v["usable"]}
            suites.append((cohort, issue, data["tests"], masks, len(data["grades"])))
    for cohort, issue, names, patches in (*archive.original_inputs(), *archive.transfer_inputs(), *archive.original_inputs(1)):
        masks = {k: equality.bitmask(ids) for k, (ids, _) in patches.items() if ids is not None}
        suites.append((cohort, issue, len(names), masks, len(patches)))
    results = {}
    for cohort, issue, n, masks, scheduled in suites:
        vals = results.setdefault(cohort, {})
        vals[issue] = {"candidates": scheduled, "usable": len(masks), "tests": n,
                       **{fmt: compare_issue(fmt, n, masks) for fmt in ("sparse", "gaps")}}
    summary = {}
    for cohort, issues in results.items():
        summary[cohort] = {}
        for fmt in ("sparse", "gaps"):
            formats = summary[cohort][fmt] = {}
            for mode in ("independent", "fanout"):
                counts = Counter()
                for issue in issues.values():
                    counts.update(issue[fmt][mode])
                saved = counts["eager_bytes"] - counts["prefix_bytes"]
                counts["bytes_saved"] = saved
                # Keep the exact numerator/denominator, including a zero denominator.
                formats[mode] = {**counts, "break_even_extra_bytes_per_fetch": [saved, counts["prefix_fetches"]],
                                 "prefix_minus_eager_with_overhead": {
                                     str(h): h * counts["prefix_fetches"] - saved for h in (0, 8, 32, 128)}}
    return {"finite": finite_checks(), "cohorts": results, "summary": summary}
