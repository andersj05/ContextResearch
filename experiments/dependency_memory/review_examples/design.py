"""Measure the real predecision observations and seal the three editor packets per PR."""
import random

from ..issue_checks.replay import runtime_check
from ..repair_check_pilot.intake import read, sha
from ..review_transfer.grid import CALLS
from .common import ARMS, CASES, OUT, PRIOR, checkout, outputs, save_once

SEEDS = {"click-2365": 23651125, "sympy-28696": 286961125}
EXAMPLES = {
    "click-2365": [
        [["mint", "sage"], True, False, True],
        [["mint", "mint"], True, False, True],
    ],
    "sympy-28696": [[19, -1, True], [19, -1, False]],
}


def schedule():
    generators = {case: random.Random(seed) for case, seed in SEEDS.items()}
    rows = []
    for block in range(1, 7):
        for case in CASES:
            arms = list(ARMS)
            generators[case].shuffle(arms)
            for arm in arms:
                rows.append(dict(id=f"{case}-{block:02}-{arm}", case=case, block=block, arm=arm))
    return rows


def example_text(case, args, value, commit):
    if case == "click-2365":
        origin = "the parent of the singleton-formatting change"
        call = (f"kind = click.Choice({args[0]!r})\n"
                'option = click.Option(["--item"], type=kind, required=False, show_choices=True)\n'
                "kind.get_metavar(option)")
    else:
        origin = "the implementation under review"
        call = f"latex(Pow({args[0]}, {args[1]}, evaluate={args[2]}))"
    return (f"\n\nOne observed public call on {origin} ({commit[:12]}):\n"
            f"{call}\nReturned string: {value}")


def packets(case, observation):
    base = (PRIOR / "packets" / (case + "-decision.txt")).read_bytes().decode()
    before, after = base.rsplit("\n\nReturn the complete replacement def ", 1)
    result = {"decision": base}
    for arm, args, value in zip(ARMS[1:], EXAMPLES[case], observation["values"], strict=True):
        extra = example_text(case, args, value, observation["pin"]["commit"])
        result[arm] = before + extra + "\n\nReturn the complete replacement def " + after
    return result


def freeze():
    runtime_check()
    folder = OUT / "packets"
    folder.mkdir(exist_ok=True, parents=True)
    evidence, packet_hashes = {}, {}
    for case in CASES:
        with checkout(case, parent=case == "click-2365") as (task, _, root, _, pin):
            values, seconds = outputs(task, root, CALLS[case], EXAMPLES[case])
        expected = ([r"\frac{1}{19}"] * 2 if case == "sympy-28696" else
                    ["[mint|sage]", "[mint|mint]"])
        if values != expected:
            raise ValueError((case, values))
        evidence[case] = dict(pin=pin, arguments=EXAMPLES[case], values=values,
                              caller_sha256=sha(CALLS[case].encode()), batch_seconds=seconds)
        for arm, packet in packets(case, evidence[case]).items():
            key = case + "-" + arm
            path = folder / (key + ".txt")
            raw = packet.encode()
            if path.exists() and path.read_bytes() != raw:
                raise ValueError("Previously sealed packet differs")
            if not path.exists():
                path.write_bytes(raw)
            packet_hashes[key] = dict(sha256=sha(raw), bytes=len(raw))
    path = OUT / "observations.json"
    if path.exists():
        previous = read(path)
        for case in CASES:
            evidence[case]["batch_seconds"] = previous[case]["batch_seconds"]
    save_once(path, evidence)
    save_once(OUT / "freeze.json", dict(seeds=SEEDS, schedule=schedule(), packets=packet_hashes))
    print("Verified four observed outputs and six packets for 36 assigned editors.")


if __name__ == "__main__":
    freeze()
