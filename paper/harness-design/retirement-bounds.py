"""Plot sharp check-retirement bounds in the perfect-review example."""
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def bounds_per_hundred(accuracy):
    """The optional policy skips 50 reviews per 100 jobs. Each review costs 0.1."""
    errors = 100 - accuracy
    baseline_saving = 50 * Fraction(1, 10)
    return baseline_saving - min(errors, 50), baseline_saving - max(0, errors - 50)


def main():
    accuracy = list(range(85, 101))
    bounds = [bounds_per_hundred(x) for x in accuracy]
    lower, upper = zip(*[(float(lo), float(hi)) for lo, hi in bounds])
    assert bounds_per_hundred(90) == (-5, 5)
    assert bounds_per_hundred(95)[0] == 0 and bounds_per_hundred(96)[0] == 1
    fig, ax = plt.subplots(figsize=(6.4, 2.15))
    fig.subplots_adjust(left=.11, right=.97, bottom=.24, top=.85)
    ax.fill_between(accuracy, lower, upper, facecolor="#d8e9e7")
    ax.plot(accuracy, lower, color="#175f64", lw=1.7)
    ax.plot(accuracy, upper, color="#175f64", lw=1)
    ax.axhline(0, color="#5d5550", ls=(0, (3, 2)), lw=.85)
    ax.axvline(95, color="#777774", lw=.7, ls=":")
    ax.scatter([90, 90, 96], [-5, 5, 1], s=18, zorder=3, color="#184852")
    ax.text(88.0, 1.4, "Compatible savings", fontsize=8, color="#163f43")
    ax.annotate("At 96%, at least +1", (96, 1), xytext=(95.0, -5.6),
                fontsize=7.5, arrowprops={"arrowstyle": "-", "lw": .75})
    ax.set_title("Saving from optional review per 100 jobs (loss units)", loc="left",
                 fontsize=9, pad=6)
    ax.set(xlim=(85, 100), ylim=(-10.7, 6.5), xlabel="First-pass accuracy",
           xticks=[85, 90, 95, 100], yticks=[-10, -5, 0, 5])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}%"))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8, width=.6, length=3)
    ax.xaxis.label.set_size(8)
    fig.savefig(Path(__file__).with_name("retirement-bounds.pdf"),
                metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
