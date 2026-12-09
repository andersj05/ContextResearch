"""Draw the recorded outcomes of the retries selected only by the broader panel."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from repair_audit import ARMS, read_import_checks


HERE = Path(__file__).resolve().parent
FEEDBACK = ("Failure totals", "Change counts", "Counts + input names")
INK = "#243335"
MUTED = "#526367"
PASS = "#1d6067"


def read_cases():
    bundled = HERE / "replication-data"
    if bundled.is_dir():
        data = bundled / "repair-routing-input.json"
        checks = bundled / "import-check.json.gz"
    else:
        results = HERE.parents[1] / "experiments/dependency_memory/results"
        data = results / "harness_decisions_2026-12-07/repair-routing-input.json"
        checks = results / "guard_feedback_2026-11-26/import-check.json.gz"
    rows = json.loads(data.read_bytes())["proposals"]
    loaded, _ = read_import_checks(checks, rows)
    extra = [row for row in rows if row["example_pass"] and not row["panel_pass"]]
    if {row["review"] for row in extra} != {"tabulate-319"}:
        raise ValueError("The additional triggers must belong to the review shown in the figure.")
    return sorted(extra, key=lambda row: int(row["id"].rsplit("-p", 1)[1])), loaded


def draw(output):
    cases, loaded = read_cases()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(5.52, 1.74))
    fig.subplots_adjust(left=0.005, right=0.995, bottom=0.02, top=0.99)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    xs = [0.363 + 0.059 * i for i in range(len(cases))]

    def label(x, y, text, align="left", **style):
        ax.text(x, y, text, va="center", ha=align, color=INK, **style)

    label(0.005, 0.93, "First proposal", weight="bold")
    for x, row in zip(xs, cases):
        label(x, 0.93, row["id"].rsplit("-", 1)[1], "center", weight="bold")
        label(x, 0.755, str(row["first_errors"]), "center")
    label(0.005, 0.755, "Held-out errors")
    ax.hlines(0.656, 0, 1, color="#a4b0b1", linewidth=0.65)
    label(0.005, 0.564, "Retry feedback", weight="bold")
    label(0.988, 0.564, "Editor time", "right", weight="bold")
    for y, arm, title in zip((0.428, 0.288, 0.148), ARMS, FEEDBACK):
        label(0.005, y, title)
        seconds = sum(row["retries"][arm]["seconds"] for row in cases)
        label(0.988, y, f"{seconds:.1f} s", "right")
        for x, row in zip(xs, cases):
            if loaded[f"{row['id']}-{arm}"]:
                if row["retries"][arm]["errors"] != 0:
                    raise ValueError("A loaded replacement has an unplotted partial grade.")
                ax.scatter(x, y, s=46, marker="o", color=PASS)
            else:
                ax.scatter(x, y, s=21, marker="x", color=MUTED, linewidths=1)

    ax.scatter(0.015, 0.022, s=30, color=PASS)
    label(0.036, 0.022, "Passed every held-out input", fontsize=7)
    ax.scatter(0.473, 0.022, s=18, marker="x", color=MUTED, linewidths=1)
    label(0.493, 0.022, "Replacement failed to import", fontsize=7)
    fig.savefig(output, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "retry-outcomes.pdf")
    draw(parser.parse_args().output)
