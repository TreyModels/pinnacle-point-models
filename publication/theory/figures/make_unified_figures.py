"""Generate four 300-DPI publication figures for the unified three-way manuscript."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
RES_H = ROOT / "results" / "hidalgo_three_way_v1"
RES_V3 = ROOT / "results" / "three_way_juvenility_v3"
EMP = ROOT / "empirical"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "figure.dpi": 300,
})

C_NAVY = "#1B365D"
C_TEAL = "#1F7A8C"
C_AMBER = "#D97706"
C_CORAL = "#C0392B"
C_SLATE = "#64748B"
C_GREEN = "#2E7D32"


def load_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def fig1_traps():
    rows = load_csv(RES_H / "test1_summary.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1), gridspec_kw={"width_ratios": [1.3, 1.0]})

    bs = [2, 3, 4, 5]
    def get(b, init, N, arm):
        for r in rows:
            if int(r["b_star"]) == b and r["init_state"] == init and int(r["N"]) == N and r["arm"] == arm:
                return float(r["mean_late"])
        raise KeyError((b, init, N, arm))

    ax1.plot(bs, [get(b, "empty", 25, "tau0_free") for b in bs], "o-", color=C_SLATE, lw=2.0, label="No youth (N=25)")
    ax1.plot(bs, [get(b, "empty", 200, "tau0_free") for b in bs], "s--", color=C_NAVY, lw=1.8, alpha=0.85, label="No youth, 8x pop (N=200)")
    ax1.plot(bs, [get(b, "empty", 25, "tau10_free") for b in bs], "^-", color=C_TEAL, lw=2.3, label="10-yr youth, free (N=25)")
    ax1.plot(bs, [get(b, "empty", 25, "tau10_moderate") for b in bs], "D:", color=C_AMBER, lw=2.1, label="10-yr youth, slot-cost (N=25)")

    ax1.axhline(0.5, color="#999999", ls="--", lw=0.9)
    ax1.text(2.05, 0.52, "Persistence threshold (0.50)", fontsize=8, color="#666666")
    ax1.annotate("Youth peaks (+0.19)\nat b* = 4 cliff", xy=(4, get(4, "empty", 25, "tau10_free")),
                 xytext=(2.25, 0.68), fontsize=8, color=C_TEAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85),
                 arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=1.0))
    ax1.annotate("Slot crowding erases\nyouth gain at b* = 5", xy=(5, get(5, "empty", 25, "tau10_moderate")),
                 xytext=(3.55, 0.28), fontsize=8, color=C_AMBER,
                 arrowprops=dict(arrowstyle="->", color=C_AMBER, lw=1.0))
    ax1.set_xticks(bs)
    ax1.set_xlabel("Hardest required jump (minimum-bottleneck barrier, b*)")
    ax1.set_ylabel("Late-period skilled share")
    ax1.set_ylim(-0.02, 1.05)
    ax1.set_title("A. Structural cliff vs. population size and youth")
    ax1.legend(loc="lower left", fontsize=8)

    # Panel B: Empty vs Endowed across all 48 pairs
    pairs = {}
    for r in rows:
        key = (int(r["b_star"]), int(r["N"]), r["arm"])
        pairs.setdefault(key, {})[r["init_state"]] = float(r["mean_late"])
    b_colors = {2: C_GREEN, 3: C_TEAL, 4: C_AMBER, 5: C_CORAL}
    for b in bs:
        xs = [v["empty"] for k, v in pairs.items() if k[0] == b]
        ys = [v["endowed"] for k, v in pairs.items() if k[0] == b]
        ax2.scatter(xs, ys, color=b_colors[b], s=28, alpha=0.85, label=f"b* = {b}")
    ax2.plot([0, 1], [0, 1], "--", color="#888888", lw=1.0)
    ax2.text(0.08, 0.88, "Zero initial-state hysteresis\n(mean diff = +0.0004)", fontsize=8.2,
             bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#CBD5E1"))
    ax2.set_xlim(-0.02, 1.04)
    ax2.set_ylim(-0.02, 1.04)
    ax2.set_xlabel("Starting from empty (0% skilled)")
    ax2.set_ylabel("Starting endowed (100% skilled)")
    ax2.set_title("B. Unconditional convergence in starting state")
    ax2.legend(loc="lower right", fontsize=8)

    fig.tight_layout(pad=1.3)
    fig.savefig(FIG / "fig_unified_three_way_traps.png", dpi=300)
    plt.close(fig)


def fig2_mobile_reinvestment():
    v3 = load_csv(RES_V3 / "summary.csv")
    t2b = load_csv(RES_H / "test2b_summary.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))

    # Panel A: Benchmark B strict support (cost=2, life=constant)
    def gv3(dwell, rho, sc, tau, arm):
        for r in v3:
            if (r["benchmark"] == "B" and r["life"] == "constant" and r["cost"] == "2"
                and r["dwell"] == str(dwell) and r["rho"] == str(rho)
                and r["scaffold"] == sc and r["tau"] == str(tau) and r["arm"] == str(arm)):
                return float(r["mean_late"]), float(r["persistence"])
        raise KeyError((dwell, rho, sc, tau, arm))

    cats = [
        ("Annual moves\nNo traces", 1, "0.5", "none"),
        ("Annual moves\nFast traces", 1, "0.5", "trace"),
        ("10-yr stays\nSlow traces", 10, "0.05", "trace"),
    ]
    x = np.arange(len(cats))
    w = 0.20
    vals_t0 = [gv3(d, rh, sc, 0, 0)[0] for _, d, rh, sc in cats]
    vals_y = [gv3(d, rh, sc, 10, 0)[0] for _, d, rh, sc in cats]
    vals_c1 = [gv3(d, rh, sc, 10, 1)[0] for _, d, rh, sc in cats]
    vals_c2 = [gv3(d, rh, sc, 10, 2)[0] for _, d, rh, sc in cats]

    ax1.bar(x - 1.5*w, vals_t0, w, color=C_SLATE, label="No youth (tau=0)")
    ax1.bar(x - 0.5*w, vals_y, w, color=C_TEAL, label="Youth 10 yr (strict)")
    ax1.bar(x + 0.5*w, vals_c1, w, color=C_AMBER, label="Adult grant C1")
    ax1.bar(x + 1.5*w, vals_c2, w, color=C_NAVY, alpha=0.8, label="Adult apprentice C2")
    ax1.axhline(0.5, color="#999999", ls="--", lw=0.9)
    ax1.annotate("+13.1 pp\nstrict gain", xy=(1 - 0.5*w, vals_y[1]), xytext=(0.68, 0.94),
                 fontsize=7.8, color=C_TEAL, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=0.9))
    ax1.annotate("Persistence:\n54% -> 100%", xy=(2 - 0.5*w, vals_y[2]), xytext=(1.62, 0.76),
                 fontsize=7.8, color=C_GREEN, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=0.9))
    ax1.set_xticks(x)
    ax1.set_xticklabels([c[0] for c in cats], fontsize=8.5)
    ax1.set_ylim(0, 1.08)
    ax1.set_ylabel("Late-period skilled share")
    ax1.set_title("A. Mobile workshops: traces unlock youth (strict cost)")
    ax1.legend(loc="upper left", fontsize=7.6)

    # Panel B: Test 2b binding Riccati surplus funding (empty, N=25, tau=10)
    costs = [0, 150, 200, 250, 350]
    def gt2b(sc, bonus, c):
        for r in t2b:
            if (r["scaffold"] == sc and r["init_state"] == "empty" and int(r["N"]) == 25
                and int(r["bonus"]) == bonus and int(r["tau"]) == 10 and int(float(r["c_youth"])) == c):
                return float(r["support_rate"]), float(r["mean_late"])
        raise KeyError((sc, bonus, c))

    ax2.plot(costs, [gt2b("shared", 1, c)[0] for c in costs], "o-", color=C_GREEN, lw=2.1, label="Shared (b*=3), 1x target")
    ax2.plot(costs, [gt2b("mid", 3, c)[0] for c in costs], "^-", color=C_TEAL, lw=2.2, label="Mid (b*=4), 3x Riccati bonus")
    ax2.plot(costs, [gt2b("mid", 1, c)[0] for c in costs], "^--", color=C_AMBER, lw=1.9, label="Mid (b*=4), 1x target")
    ax2.plot(costs, [gt2b("disjoint", 1, c)[0] for c in costs], "s-", color=C_CORAL, lw=2.0, label="Disjoint (b*=5), 1x target")

    ax2.annotate("+25.8 pp youth funded\nby 3x Riccati surplus\n(+5.2 pp skill gain)",
                 xy=(350, gt2b("mid", 3, 350)[0]), xytext=(12, 0.68),
                 fontsize=7.8, color=C_TEAL,
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#CBD5E1", alpha=0.92),
                 arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=1.0))
    ax2.set_xticks(costs)
    ax2.set_xlabel("Surplus cost per supported youth-year")
    ax2.set_ylabel("Share of youth-years funded by tool surplus")
    ax2.set_ylim(0.38, 1.04)
    ax2.set_title("B. Stepping stones & Riccati surplus fund teenagers")
    ax2.legend(loc="lower left", fontsize=7.6)

    fig.tight_layout(pad=1.3)
    fig.savefig(FIG / "fig_unified_mobile_reinvestment.png", dpi=300)
    plt.close(fig)


def fig3_personbytes():
    rows = load_csv(RES_H / "test3_summary.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1.35, 1.0]})

    Ns = [10, 25, 50, 100, 200]
    def g3(N, arch, arm):
        for r in rows:
            if (int(r["N"]) == N and r["architecture"] == arch and int(r["M"]) == 6
                and int(r["k_mod"]) == 4 and r["arm"] == arm):
                return float(r["mean_collective_late"]), float(r["mean_adult_capable_rate"])
        raise KeyError((N, arch, arm))

    x = np.arange(len(Ns))
    ax1.plot(x, [g3(n, "generalist", "tau0_free")[0] for n in Ns], "o--", color=C_SLATE, lw=1.8, label="Generalist (tau=0)")
    ax1.plot(x, [g3(n, "generalist", "tau10_free")[0] for n in Ns], "o-", color=C_NAVY, lw=2.0, label="Generalist (tau=10)")
    ax1.plot(x, [g3(n, "specialist_needed", "tau0_free")[0] for n in Ns], "^--", color=C_AMBER, lw=1.9, label="Coordinated specialist (tau=0)")
    ax1.plot(x, [g3(n, "specialist_needed", "tau10_free")[0] for n in Ns], "^-", color=C_TEAL, lw=2.4, label="Coordinated specialist (tau=10)")
    ax1.plot(x, [g3(n, "specialist_random", "tau10_free")[0] for n in Ns], "s:", color=C_CORAL, lw=1.7, label="Random specialist (tau=10)")

    ax1.annotate("Tiny band (N=10):\nO-ring collapse", xy=(0, g3(10, "specialist_needed", "tau0_free")[0]),
                 xytext=(0.45, 0.14), fontsize=8, color=C_CORAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#FECACA", alpha=0.92),
                 arrowprops=dict(arrowstyle="->", color=C_CORAL, lw=1.0))
    ax1.annotate("N=25 sign reversal:\ntau=0 loses (0.83 vs 0.88)\ntau=10 wins (0.98 vs 0.91)",
                 xy=(1, g3(25, "specialist_needed", "tau10_free")[0]),
                 xytext=(1.55, 0.42), fontsize=8, color=C_TEAL, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=1.1))
    ax1.set_xticks(x)
    ax1.set_xticklabels([str(n) for n in Ns])
    ax1.set_xlabel("Band size (N)")
    ax1.set_ylabel("Collective capability (all 6 modules alive)")
    ax1.set_ylim(-0.02, 1.06)
    ax1.set_title("A. 24-step tech (6 modules x 4 steps): three-way phase space")
    ax1.legend(loc="lower right", fontsize=7.6)

    # Panel B: Individual adult mastery mechanism at N=200 (asymptotic rate)
    labels = ["Generalist\n(all 6 modules)", "Specialist\n(1 assigned module)"]
    t0_vals = [g3(200, "generalist", "tau0_free")[1], g3(200, "specialist_needed", "tau0_free")[1]]
    t10_vals = [g3(200, "generalist", "tau10_free")[1], g3(200, "specialist_needed", "tau10_free")[1]]
    xb = np.arange(2)
    wb = 0.30
    ax2.bar(xb - wb/2, t0_vals, wb, color=C_SLATE, label="No youth (tau=0)")
    ax2.bar(xb + wb/2, t10_vals, wb, color=C_TEAL, label="10-yr youth (tau=10)")
    for i, (v0, v10) in enumerate(zip(t0_vals, t10_vals)):
        ax2.text(i - wb/2, v0 + 0.02, f"{v0*100:.0f}%", ha="center", fontsize=8.5)
        ax2.text(i + wb/2, v10 + 0.02, f"{v10*100:.0f}%", ha="center", fontsize=8.5, fontweight="bold", color=C_TEAL)
    ax2.set_xticks(xb)
    ax2.set_xticklabels(labels, fontsize=8.8)
    ax2.set_ylim(0, 1.05)
    ax2.set_ylabel("Adult mastery rate")
    ax2.set_title("B. Why youth flips N=25 (+27 pp)")
    ax2.legend(loc="upper left", fontsize=8)

    fig.tight_layout(pad=1.3)
    fig.savefig(FIG / "fig_unified_personbytes.png", dpi=300)
    plt.close(fig)


def fig4_paleolithic_chains():
    rows = load_csv(EMP / "directed_chains_summary.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1.25, 1.0]})

    techs = [
        ("oldowan_flake", "Oldowan\nflake\n(2.6 Ma)"),
        ("schoningen_spear", "Schoningen\nspear\n(300 ka)"),
        ("pp_silcrete_microlith", "PP5-6\nmicrolith\n(71 ka)"),
        ("sibudu_adhesive", "Sibudu\nadhesive\n(70 ka)"),
        ("msa_hafted_spear", "MSA hafted\nspear\n(70 ka)"),
        ("msa_bow_arrow", "MSA bow &\narrow\n(64 ka)"),
    ]
    def gr(tid, reg):
        for r in rows:
            if r["id"] == tid and r["regime"] == reg:
                return r
        raise KeyError((tid, reg))

    x = np.arange(len(techs))
    w = 0.26
    dis = [int(gr(t, "disjoint")["b_star_uniform"]) for t, _ in techs]
    lit = [int(gr(t, "lithic_fire_only")["b_star_uniform"]) for t, _ in techs]
    ful = [int(gr(t, "full_hidalgo")["b_star_uniform"]) for t, _ in techs]

    ax1.bar(x - w, dis, w, color=C_CORAL, alpha=0.88, label="No scaffolding (nominal steps)")
    ax1.bar(x, lit, w, color=C_AMBER, alpha=0.88, label="Lithic + fire scaffolding only")
    ax1.bar(x + w, ful, w, color=C_TEAL, label="Full Hidalgo (+ organic crafts)")
    ax1.axhspan(3, 5, color=C_TEAL, alpha=0.10, label="Model cliff zone (b* = 3 to 5)")
    ax1.annotate("19 -> 3 steps\n(11 orders of magnitude\nsmaller search space)",
                 xy=(5 + w, 3), xytext=(1.65, 13.8), fontsize=8, color=C_TEAL, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#CBD5E1", alpha=0.92),
                 arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=1.0))
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in techs], fontsize=7.8)
    ax1.set_ylabel("Hardest required single jump (b*)")
    ax1.set_ylim(0, 21.5)
    ax1.set_title("A. Real Paleolithic chains: organic scaffolding collapses b*")
    ax1.legend(loc="upper left", fontsize=7.5)

    # Panel B: 1,000 random phase-weight Monte Carlo draws (Disjoint vs Full Hidalgo)
    y = np.arange(len(techs))
    mc_dis = [float(gr(t, "disjoint")["mc_b_star_median"]) for t, _ in techs]
    mc_ful = [float(gr(t, "full_hidalgo")["mc_b_star_median"]) for t, _ in techs]
    mc_ful_lo = [float(gr(t, "full_hidalgo")["mc_b_star_q05"]) for t, _ in techs]
    mc_ful_hi = [float(gr(t, "full_hidalgo")["mc_b_star_q95"]) for t, _ in techs]

    ax2.barh(y + 0.18, mc_dis, 0.34, color=C_CORAL, alpha=0.75, label="No scaffolding (MC median)")
    ax2.barh(y - 0.18, mc_ful, 0.34, color=C_TEAL, label="Full Hidalgo (MC median, 90% CI)")
    ax2.errorbar(mc_ful, y - 0.18,
                 xerr=[np.array(mc_ful) - np.array(mc_ful_lo), np.array(mc_ful_hi) - np.array(mc_ful)],
                 fmt="none", ecolor=C_NAVY, elinewidth=1.2, capsize=2.5)
    ax2.set_yticks(y)
    ax2.set_yticklabels([lbl.replace("\n", " ") for _, lbl in techs], fontsize=8)
    ax2.invert_yaxis()
    ax2.set_xlabel("Weighted bottleneck barrier (1,000 random draws)")
    ax2.set_title("B. Robustness to unequal step difficulty")
    ax2.legend(loc="upper right", fontsize=7.6)

    fig.tight_layout(pad=1.3)
    fig.savefig(FIG / "fig_unified_paleolithic_chains.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1_traps()
    fig2_mobile_reinvestment()
    fig3_personbytes()
    fig4_paleolithic_chains()
    print("Generated 4 unified publication figures in", FIG)
