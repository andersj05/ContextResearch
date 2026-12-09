"""Draw the one-test controller and its installation frontier. Requires Matplotlib."""

from fractions import Fraction as F
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


INK, CURVE, FEE = "#253538", "#234e60", "#994529"
THRESHOLD = F(1, 1000)


def test_gain(accuracy):
    """Expected operating loss saved per job before amortizing installation."""
    m = F(21, 20) - accuracy
    return (max(F(0), F(13, 20) * m - F(7, 100))
            + max(F(0), F(7, 400) - F(11, 40) * m)) / 3


def decision_strip(axis):
    left, right = F(7, 65), F(13, 35)
    # In the middle test branch its loss is 7/100 + 7x/20.
    assert F(7, 100) + F(7, 20) * left == left
    assert F(7, 100) + F(7, 20) * right == F(1, 5)
    breaks = [0, left, right, F(1, 2)]
    regions = [("Prescribe\nmajority", "#e1e4e1"), ("Buy test", "#cfe5e1"),
               ("Delegate", "#efdccf")]
    for lo, hi, (label, color) in zip(breaks, breaks[1:], regions):
        axis.add_patch(Rectangle((float(lo), 0.10), float(hi-lo), 0.80,
                                 facecolor=color, edgecolor="none"))
        axis.text(float((lo+hi)/2), 0.49, label, ha="center", va="center",
                  color=INK, fontsize=9, linespacing=.94)
    for split in breaks:
        axis.plot([float(split)] * 2, [0.0, 0.90], color=INK, lw=0.60, clip_on=False)
    axis.set(xlim=(0, 0.5), ylim=(0, 1), yticks=[])
    axis.set_xticks([float(x) for x in breaks], ["0", "7/65", "13/35", "1/2"])
    axis.tick_params(axis="x", length=0, pad=1.5)
    for spine in axis.spines.values():
        spine.set_visible(False)


def gain_plot(axis, x, y, zoom=False):
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#d5d9d8", lw=0.45)
    for name in ("top", "right"):
        axis.spines[name].set_visible(False)
    for name in ("left", "bottom"):
        axis.spines[name].set(color="#8a9090", linewidth=0.6)
    axis.tick_params(width=0.6, length=2.5, pad=2.5)
    axis.plot(x, y, color=CURVE, lw=1.75, solid_joinstyle="round", zorder=3)
    axis.axhline(float(THRESHOLD), color=FEE, ls=(0, (4, 2.5)), lw=1.0, zorder=2)
    axis.fill_between(x, y, float(THRESHOLD), where=[v >= float(THRESHOLD) for v in y],
                      interpolate=True, color="#e4efeb", linewidth=0, zorder=1)
    axis.set_xlabel("Model accuracy $s$", fontsize=8.4, labelpad=2.5)
    if zoom:
        axis.set(xlim=(0.985, 1), ylim=(-0.00005, 0.00165))
        axis.set_xticks([0.985, 0.990, 0.995, 1], [".985", ".990", ".995", "1"])
        axis.set_yticks([0, .001, .0015], ["0", ".0010", ".0015"])
    else:
        axis.set(xlim=(.85, 1), ylim=(-.0005, .0213))
        axis.set_xticks([.85, .90, .95, 1], [".85", ".90", ".95", "1"])
        axis.set_yticks([0, .01, .02], ["0", ".01", ".02"])
        axis.set_ylabel("Gross gain per job", labelpad=3)


def main():
    # These are the exact fee crossings and the endpoints of the zero-gain interval.
    lower, upper = F(1219, 1300), F(1097, 1100)
    zero_left, zero_right = F(49, 52), F(217, 220)
    assert test_gain(lower) == test_gain(upper) == THRESHOLD
    assert test_gain(zero_left) == test_gain(zero_right) == 0
    assert test_gain(F(17, 20)) == F(1, 50) and test_gain(F(1)) == F(1, 800)
    knots = [F(17, 20), lower, zero_left, F(197, 200), zero_right, upper, F(1)]
    x, y = [float(v) for v in knots], [float(test_gain(v)) for v in knots]
    plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 8.2,
                         "pdf.fonttype": 42, "axes.unicode_minus": True})
    fig = plt.figure(figsize=(6.15, 3.17))
    fig.text(.08, .945, "A   First action by minority probability $x$  ($s=0.85$)",
             fontsize=9.4, fontweight="semibold", color=INK)
    decision_strip(fig.add_axes([.082, .745, .876, .143]))
    fig.text(.08, .585, "B   Does the gain cover the installation fee?",
             fontsize=9.4, fontweight="semibold", color=INK)
    main_axis = fig.add_axes([.09, .135, .47, .373])
    zoom_axis = fig.add_axes([.708, .135, .25, .373])
    gain_plot(main_axis, x, y)
    gain_plot(zoom_axis, x, y, zoom=True)
    zoom_axis.set_title("Right edge enlarged", loc="left", fontsize=8.1, pad=4)
    main_axis.axvspan(.985, 1, color="#eff0f0", zorder=0)
    main_axis.text(.853, .0024, "Fee $F/N=0.001$", fontsize=7.6, color=FEE)
    for ax, cutoff, pos, label in [
        (main_axis, lower, (.95, .009), "$1219/1300$"),
        (zoom_axis, upper, (.990, .00135), "$1097/1100$"),
    ]:
        point = (float(cutoff), float(THRESHOLD))
        ax.plot(*point, marker="o", ms=3.6, mec=CURVE, mew=.8, mfc="white", zorder=4)
        ax.annotate(label, xy=point, xytext=pos, fontsize=7.8, color=INK,
                    ha="center", va="center",
                    arrowprops={"arrowstyle": "-", "lw": .6, "color": INK, "shrinkB": 3})
    output = Path(__file__).resolve().with_name("design-frontier.pdf")
    fig.savefig(output, metadata={"Title": "Optimal first action and installation frontier",
                "Creator": "design-frontier.py", "CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
