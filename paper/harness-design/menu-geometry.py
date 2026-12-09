"""Render the posterior geometry of the verification example in information.tex."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    verification_cost = 1 / 4
    posteriors = [0, 1 / 4, 1 / 2, 3 / 4, 1]
    guessing_costs = [min(x, 1 - x) for x in posteriors]
    open_costs = [min(verification_cost, cost) for cost in guessing_costs]
    required = [verification_cost - cost for cost in open_costs]
    forbidden = [guess - cost for guess, cost in zip(guessing_costs, open_costs)]

    plt.rcParams.update({
        "font.family": "DejaVu Serif",
        "font.size": 8.3,
        "pdf.fonttype": 42,
    })
    figure, (left, right) = plt.subplots(1, 2, figsize=(6.1, 2.38), sharey=True)
    figure.subplots_adjust(left=0.10, bottom=0.30, right=0.963,
                           top=0.84, wspace=0.18)
    blue, rust, dark = "#234e60", "#994529", "#3d4040"
    ticks = ["$0$\ncertain", "$1/4$\nprior", "$1/2$\nambiguous", "$3/4$", "$1$\ncertain"]
    for axis, title, values, color in [
        (left, "Verification required", required, blue),
        (right, "Verification forbidden", forbidden, rust),
    ]:
        axis.set_title(title, loc="left", fontsize=10, fontweight="semibold", pad=6)
        axis.set_xlim(-0.035, 1.035)
        axis.set_ylim(-0.033, 0.275)
        axis.set_xticks(posteriors, ticks)
        axis.set_yticks([0, 1 / 8, 1 / 4], ["$0$", "$1/8$", "$1/4$"])
        axis.tick_params(length=2.5, width=0.6, pad=3, labelsize=7.6)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#d5d7d7", linewidth=0.45)
        axis.axvline(1 / 4, color="#a2a9aa", lw=0.7, ls=(0, (2, 3)), zorder=1)
        axis.plot(posteriors, values, color=color, lw=1.8,
                  solid_capstyle="round", solid_joinstyle="round", zorder=3)
        # Endpoints, the prior, and the ambiguous signal outcome.
        indices = [0, 1, 2, 4]
        axis.scatter([posteriors[i] for i in indices], [values[i] for i in indices],
                     s=17, facecolor="white", edgecolor=color, lw=0.95, zorder=5)
        for edge in ("top", "right"):
            axis.spines[edge].set_visible(False)
        for edge in ("left", "bottom"):
            axis.spines[edge].set_color("#858b8c")
            axis.spines[edge].set_linewidth(0.55)
    left.set_ylabel("Expected loss saved", fontsize=8.4, labelpad=3)
    left.text(0.50, 0.115, "$g_{\\mathrm{req}}=C_g$", color=blue,
              fontsize=9.5, ha="center", va="center")
    right.fill_between(posteriors, 0, forbidden, color="#f5e7df", zorder=0)
    right.plot([0, 1], [0, 0], color=dark, lw=1.25,
               ls=(0, (3, 2.5)), zorder=4)
    right.annotate("Lower convex\nenvelope $C_g=0$", xy=(0.84, 0), xytext=(0.84, 0.135),
                   ha="center", fontsize=7.6, color=dark,
                   arrowprops={"arrowstyle": "-", "lw": 0.6, "color": dark})
    figure.text(0.54, 0.045, "Posterior probability of state 1, $x$", ha="center",
                fontsize=8.8)
    output = Path(__file__).resolve().with_name("menu-geometry.pdf")
    figure.savefig(output, format="pdf", metadata={
        "Title": "Value of lifting required and forbidden verification",
        "Subject": "Exact posterior plan values and their lower convex envelopes",
        "Creator": "menu-geometry.py",
        "CreationDate": None,
        "ModDate": None,
    })
    plt.close(figure)


if __name__ == "__main__":
    main()
