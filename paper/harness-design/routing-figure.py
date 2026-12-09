"""Render the exact two-route illustration for the article (Python 3 + Matplotlib)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter


def main():
    prior, recovery, failure_cost, routing_cost = 0.70, 0.50, 2.0, 0.10
    cost_crossing = prior + routing_cost / failure_cost
    ink, grid, shade = "#234e60", "#ced4d5", "#e8f1ef"
    plt.rcParams.update({
        "font.family": "DejaVu Serif",
        "font.size": 8.4,
        "axes.unicode_minus": True,
        "pdf.fonttype": 42,
    })
    figure, axes = plt.subplots(1, 2, figsize=(6.1, 2.26))
    figure.subplots_adjust(left=0.075, right=0.985, bottom=0.255,
                           top=0.86, wspace=0.29)

    panels = [
        ("Success advantage (percentage points)",
         lambda s: 100 * (1 - recovery) * (s - prior),
         prior, [-10, -5, 0, 5, 10, 15], (-11.0, 16.0)),
        ("Operating-cost saving (cost units)",
         lambda s: failure_cost * (s - prior) - routing_cost,
         cost_crossing, [-0.4, -0.2, 0, 0.2, 0.4], (-0.55, 0.55)),
    ]
    for axis, (title, difference, crossing, y_ticks, y_limits) in zip(axes, panels):
        axis.set_title(title, loc="left", fontsize=8.5, pad=9, fontweight="semibold")
        axis.set_xlim(0.50, 1.0)
        axis.set_ylim(*y_limits)
        axis.axvspan(cost_crossing, 1.0, color=shade, linewidth=0, zorder=0)
        axis.axvline(cost_crossing, color="#80948c", lw=0.65, ls=(0, (2, 3)), zorder=1)
        axis.axhline(0, color="#676e70", lw=0.75, zorder=2)
        axis.plot([0.50, 1.0], [difference(0.50), difference(1.0)],
                  solid_capstyle="round", lw=1.65, color=ink, zorder=3)
        axis.plot(crossing, 0, marker="o", ms=4.4, mec=ink, mfc="white", zorder=4)
        axis.annotate(f"$s={crossing:.2f}$", (crossing, 0), xytext=(-6, 10),
                      textcoords="offset points", ha="right", va="bottom",
                      fontsize=8.0, color=ink,
                      arrowprops={"arrowstyle": "-", "lw": 0.65, "color": ink})
        axis.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        axis.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        axis.set_yticks(y_ticks)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color=grid, lw=0.4)
        for spine in ("top", "right"):
            axis.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            axis.spines[spine].set_linewidth(0.65)
            axis.spines[spine].set_color("#6f7779")
        axis.tick_params(length=2.75, width=0.6, pad=3, labelsize=7.6)
    axes[1].text(0.875, -0.43, "Both improve", ha="center", va="center",
                 fontsize=7.5, color="#29463e")
    figure.text(0.53, 0.058, "Probability of choosing the correct route, $s$",
                ha="center", fontsize=8.8)
    out = Path(__file__).resolve().with_name("routing-thresholds.pdf")
    figure.savefig(out, format="pdf", metadata={
        "Title": "Exact illustration of two routing thresholds",
        "Subject": "Success advantage and operating-cost saving, with separate scales",
        "Creator": "routing-figure.py",
        "CreationDate": None,
        "ModDate": None,
    })
    plt.close(figure)


if __name__ == "__main__":
    main()
