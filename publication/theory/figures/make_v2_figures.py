#!/usr/bin/env python3
"""Generate v2 manuscript figures (Figures 5, 6, 7) directly from verified CSVs."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("/Users/treymenefee/pinnacle-point-models-theory/publication/theory")
FOLLOW = ROOT / "followups"
FIGS = ROOT / "figures"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

NAVY = "#1B365D"
TEAL = "#2A8C82"
AMBER = "#D97706"
SLATE = "#64748B"
CORAL = "#C2410C"
LIGHT_TEAL = "#7CC6BE"


def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def make_fig5():
    """Figure 5: Paired panels for Availability at N=25 and Continuity at N=40 (check rows, 200 runs)."""
    rows = [r for r in load_csv(FOLLOW / "study/cost_summary.csv") if r["case"] == "check"]
    lookup = {(int(r["people"]), int(r["cap"]), int(r["youth"])): r for r in rows}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"wspace": 0.28})

    # Panel A: Availability at N=25
    groups = [
        ("Assigned\nspecialists", -1),
        ("Fixed-sequence\npooling teams", 0),
        ("Flexible scarce-\nskill learners", 6),
    ]
    x = np.arange(len(groups))
    w = 0.25

    no_sup = [float(lookup[(25, c, 0)]["available"]) * 100 for _, c in groups]
    sup_all = [float(lookup[(25, c, 10)]["available"]) * 100 for _, c in groups]
    sup_adult = [float(lookup[(25, c, 10)]["adult_available"]) * 100 for _, c in groups]

    b1 = ax1.bar(x - w, no_sup, w, label="No extra practice", color=SLATE, alpha=0.88)
    b2 = ax1.bar(x, sup_all, w, label="Supported practice (all ages)", color=NAVY)
    b3 = ax1.bar(x + w, sup_adult, w, label="Supported practice (adults only)", color=LIGHT_TEAL, edgecolor=NAVY, linewidth=0.7)

    for idx, (bars, vals) in enumerate([(b1, no_sup), (b2, sup_all), (b3, sup_adult)]):
        for gi, (bar, v) in enumerate(zip(bars, vals)):
            if gi == 2:
                continue  # label all-100% group once cleanly
            h = bar.get_height()
            dx = -0.02 if (gi == 1 and idx == 1) else (0.03 if (gi == 1 and idx == 2) else 0.0)
            ax1.text(bar.get_x() + bar.get_width() / 2 + dx, h + 0.55, f"{v:.1f}%",
                     ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#1E293B")
    ax1.text(x[2], 100.8, "All three: 100.0%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)

    ax1.set_xticks(x)
    ax1.set_xticklabels([g[0] for g in groups], fontsize=8.8)
    ax1.set_ylim(74, 106.0)
    ax1.set_ylabel("Late availability (% of final 500 years)")
    ax1.set_title("A. Late availability at 25 people (6 four-step specialties)")
    ax1.grid(axis="y", linestyle=":", alpha=0.4)

    # Panel B: Uninterrupted continuity at N=40 (with Wilson 95% intervals)
    c_no = [float(lookup[(40, c, 0)]["continuous"]) * 100 for _, c in groups]
    c_no_lo = [c_no[i] - float(lookup[(40, c, 0)]["continuous_lower"]) * 100 for i, (_, c) in enumerate(groups)]
    c_no_hi = [float(lookup[(40, c, 0)]["continuous_upper"]) * 100 - c_no[i] for i, (_, c) in enumerate(groups)]

    c_all = [float(lookup[(40, c, 10)]["continuous"]) * 100 for _, c in groups]
    c_all_lo = [c_all[i] - float(lookup[(40, c, 10)]["continuous_lower"]) * 100 for i, (_, c) in enumerate(groups)]
    c_all_hi = [float(lookup[(40, c, 10)]["continuous_upper"]) * 100 - c_all[i] for i, (_, c) in enumerate(groups)]

    c_ad = [float(lookup[(40, c, 10)]["adult_continuous"]) * 100 for _, c in groups]
    c_ad_lo = [c_ad[i] - float(lookup[(40, c, 10)]["adult_continuous_lower"]) * 100 for i, (_, c) in enumerate(groups)]
    c_ad_hi = [float(lookup[(40, c, 10)]["adult_continuous_upper"]) * 100 - c_ad[i] for i, (_, c) in enumerate(groups)]

    b1 = ax2.bar(x - w, c_no, w, yerr=[c_no_lo, c_no_hi], capsize=3, error_kw={"lw": 1.0},
                 label="No extra practice", color=SLATE, alpha=0.88)
    b2 = ax2.bar(x, c_all, w, yerr=[c_all_lo, c_all_hi], capsize=3, error_kw={"lw": 1.0},
                 label="Supported practice (all ages)", color=NAVY)
    b3 = ax2.bar(x + w, c_ad, w, yerr=[c_ad_lo, c_ad_hi], capsize=3, error_kw={"lw": 1.0},
                 label="Supported practice (adults only)", color=LIGHT_TEAL, edgecolor=NAVY, linewidth=0.7)

    for bars, highs in ((b1, c_no_hi), (b2, c_all_hi), (b3, c_ad_hi)):
        for gi, (bar, hi) in enumerate(zip(bars, highs)):
            if gi == 2:
                continue
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, min(h + hi + 1.8, 103.5), f"{h:.0f}%",
                     ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1E293B")
    ax2.text(x[2], 103.2, "All three: 100%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)

    ax2.set_xticks(x)
    ax2.set_xticklabels([g[0] for g in groups], fontsize=8.8)
    ax2.set_ylim(0, 113)
    ax2.set_ylabel("Uninterrupted continuity (% of 200 runs)")
    ax2.set_title("B. Uninterrupted 1,000-year continuity at 40 people")
    ax2.grid(axis="y", linestyle=":", alpha=0.4)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=True,
               bbox_to_anchor=(0.5, 1.04), fontsize=8.6)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out = FIGS / "fig_v2_availability_continuity.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("Wrote", out)


def make_fig6():
    """Figure 6: Population-scaling curves for 2, 6, 12, and 20 four-step specialties."""
    rows = [r for r in load_csv(FOLLOW / "study/grid.csv") if int(r["steps"]) == 4]
    panels = [2, 6, 12, 20]

    fig, axes = plt.subplots(2, 2, figsize=(10.2, 6.8), sharey=True, gridspec_kw={"hspace": 0.34, "wspace": 0.16})
    for ax, sk in zip(axes.flat, panels):
        sub = [r for r in rows if int(r["skills"]) == sk]
        for youth, col, label, ls, marker in [
            (0, CORAL, "No extra practice", "-", "o"),
            (10, NAVY, "Supported practice (all ages)", "-", "s"),
        ]:
            pts = sorted([r for r in sub if int(r["youth"]) == youth], key=lambda r: int(r["people"]))
            xs = [int(r["people"]) for r in pts]
            ys = [float(r["continuous"]) * 100 for r in pts]
            lo = [ys[i] - float(r["continuous_lower"]) * 100 for i, r in enumerate(pts)]
            hi = [float(r["continuous_upper"]) * 100 - ys[i] for i, r in enumerate(pts)]
            ax.errorbar(xs, ys, yerr=[lo, hi], color=col, linestyle=ls, marker=marker,
                        markersize=4.5, linewidth=1.7, capsize=2.5, label=label)
            # First tested crossing >= 90%
            cross = next((int(r["people"]) for r in pts if float(r["continuous"]) >= 0.90), None)
            if cross is not None:
                cy = next(float(r["continuous"]) * 100 for r in pts if int(r["people"]) == cross)
                if youth == 10:
                    offset = (-18, 7)
                elif sk == 20:
                    offset = (-62, -16)
                else:
                    offset = (6, -15)
                ax.annotate(f"≥90%: N={cross}", xy=(cross, cy), xytext=offset,
                            textcoords="offset points", fontsize=7.8, fontweight="bold", color=col)

        # Adult-only supported curve (dashed)
        pts10 = sorted([r for r in sub if int(r["youth"]) == 10], key=lambda r: int(r["people"]))
        xs10 = [int(r["people"]) for r in pts10]
        yad = [float(r["adult_continuous"]) * 100 for r in pts10]
        ax.plot(xs10, yad, color=TEAL, linestyle="--", marker="^", markersize=3.8, linewidth=1.2,
                alpha=0.85, label="Supported (adults only)")

        ax.axhline(90, color=SLATE, linestyle=":", linewidth=1.0, alpha=0.8)
        ax.set_title(f"{sk} four-step specialties")
        ax.set_xlabel("Group size (people)")
        ax.set_ylim(-3, 109)
        ax.grid(axis="y", linestyle=":", alpha=0.35)

    axes[0, 0].set_ylabel("Uninterrupted continuity (% of 200 runs)")
    axes[1, 0].set_ylabel("Uninterrupted continuity (% of 200 runs)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=True,
               bbox_to_anchor=(0.5, 1.02), fontsize=8.8)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out = FIGS / "fig_v2_population_curves.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("Wrote", out)


def make_fig7():
    """Figure 7: Reconstructed Paleolithic craft repertoires + 512-subset bow-and-arrow ablation."""
    chains = load_csv(ROOT / "empirical/directed_chains_summary.csv")
    rep = load_csv(FOLLOW / "previous/repertoire.csv")

    tech_order = [
        ("Oldowan flake", "Oldowan\nflake (2.6 Ma)"),
        ("Schoningen wooden spear", "Schöningen\nspear (300 ka)"),
        ("PP5-6 heat-treated microlith", "PP5-6\nmicrolith (71 ka)"),
        ("Sibudu compound adhesive", "Sibudu\nadhesive (70 ka)"),
        ("MSA hafted stone-tipped spear", "MSA hafted\nspear (70 ka)"),
        ("MSA bow-and-arrow set", "MSA bow &\narrow (64 ka)"),
    ]
    by_tr = {(r["technology"], r["regime"]): int(r["b_star_uniform"]) for r in chains}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0], "wspace": 0.25})

    y = np.arange(len(tech_order))
    h = 0.26
    disj = [by_tr[(t, "disjoint")] for t, _ in tech_order]
    lith = [by_tr[(t, "lithic_fire_only")] for t, _ in tech_order]
    full = [by_tr[(t, "full_hidalgo")] for t, _ in tech_order]

    ax1.barh(y + h, disj, h, color=CORAL, alpha=0.85, label="No shared repertoire (nominal phases)")
    ax1.barh(y, lith, h, color=AMBER, alpha=0.9, label="Stone + fire only")
    ax1.barh(y - h, full, h, color=NAVY, label="Full reconstructed repertoire")

    for i in range(len(tech_order)):
        ax1.text(disj[i] + 0.3, y[i] + h, str(disj[i]), va="center", fontsize=8.0, color=CORAL, fontweight="bold")
        ax1.text(lith[i] + 0.3, y[i], str(lith[i]), va="center", fontsize=8.0, color="#92400E", fontweight="bold")
        ax1.text(full[i] + 0.3, y[i] - h, str(full[i]), va="center", fontsize=8.0, color=NAVY, fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels([lbl for _, lbl in tech_order], fontsize=8.5)
    ax1.set_xlim(0, 22)
    ax1.set_xlabel("Minimum-bottleneck jump (phases)")
    ax1.set_title("A. Bottleneck reduction across 6 Paleolithic craft sets")
    ax1.grid(axis="x", linestyle=":", alpha=0.4)
    ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.8)

    # Panel B: 512-subset ablation for MSA bow-and-arrow (holding stone + fire fixed)
    barriers = [int(r["barrier"]) for r in rep]
    vals, counts = np.unique(barriers, return_counts=True)
    med = int(np.median(barriers))

    ax2.bar(vals, counts, color=TEAL, edgecolor=NAVY, linewidth=0.6, alpha=0.88)
    ax2.axvline(med, color=CORAL, linestyle="--", linewidth=1.8, label=f"Median across 512 subsets = {med}")
    ax2.set_xlabel("MSA bow-and-arrow bottleneck (phases)")
    ax2.set_ylabel("Number of organic-craft subsets (out of 512)")
    ax2.set_title("B. Sensitivity to organic intermediates (512 subsets)")
    ax2.set_xticks(range(2, 16, 2))
    ax2.grid(axis="y", linestyle=":", alpha=0.4)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.0)

    fig.tight_layout()
    out = FIGS / "fig_v2_craft_repertoires.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("Wrote", out)


if __name__ == "__main__":
    make_fig5()
    make_fig6()
    make_fig7()
