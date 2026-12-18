"""Figures for the README (static PNGs). Run after derived_results.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from derived_results import TECH, electricity_split, wide

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
NAME = {"PG25": "PG25\n(cold plate)", "MO": "Mineral oil\n(immersion)", "PAO": "PAO\n(immersion)"}
COL = {"PG25": "#2470C8", "MO": "#E0A11B", "PAO": "#0A7F5A"}   # validated for CVD separation on white
INK, MUTED, GRID = "#1A1F2B", "#5A6372", "#E3E6EB"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left"})


def finish(fig, name, source):
    fig.text(0.01, 0.01, source, fontsize=8.5, color=MUTED)
    fig.savefig(FIG / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def label_bars(ax, bars, fmt):
    for b in bars:
        ax.annotate(fmt.format(b.get_height()), (b.get_x() + b.get_width() / 2, b.get_height()), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=10.5, color=INK)


def main():
    FIG.mkdir(exist_ok=True)
    mid = wide("grid_vs_renewable_midpoint_IW1.29")
    lmid = wide("lifetime_midpoint_IW1.29")
    cc = mid.xs("Climate change, long term", level="indicator").iloc[0]
    split = electricity_split(mid)
    src = "Source: own openLCA 2.7 model, ecoinvent 3.7 APOS, IMPACT World+ Midpoint 1.29. Per MWh of heat removed by the liquid loop."

    # 1 baseline climate change and electricity use (two panels, no shared axis)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.3, 1]})
    bars = a.bar([NAME[t] for t in TECH], [cc[f"{t}-BL"] for t in TECH], color=[COL[t] for t in TECH], width=0.55)
    label_bars(a, bars, "{:.2f}")
    a.set_title("Climate change, German grid (kg CO₂e per MWh)")
    a.set_ylim(0, 25); a.yaxis.grid(color=GRID); a.set_axisbelow(True)
    kwh = split["electricity_kWh_per_yr"] / 8760
    bars = b.bar([NAME[t] for t in TECH], kwh, color=[COL[t] for t in TECH], width=0.55)
    label_bars(b, bars, "{:.1f}")
    b.set_title("Cooling electricity (kWh per MWh)")
    b.set_ylim(0, 45); b.yaxis.grid(color=GRID); b.set_axisbelow(True)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "fig1_climate_baseline.png", src)

    # 2 grid vs renewable
    fig, ax = plt.subplots(figsize=(9, 4.4))
    x = range(len(TECH)); w = 0.36
    g = ax.bar([i - w / 2 - 0.01 for i in x], [cc[f"{t}-BL"] for t in TECH], w, color=[COL[t] for t in TECH], label="German grid (ecoinvent 3.7)")
    r = ax.bar([i + w / 2 + 0.01 for i in x], [cc[f"{t}-RE"] for t in TECH], w, color="white", edgecolor=[COL[t] for t in TECH],
               hatch="///", linewidth=1.5, label="100 % renewable mix (DE 2025 shares)")
    label_bars(ax, g, "{:.2f}"); label_bars(ax, r, "{:.2f}")
    ax.set_xticks(list(x), [f"{NAME[t]}\n−{100 * (1 - cc[f'{t}-RE'] / cc[f'{t}-BL']):.0f} %" for t in TECH])
    ax.set_title("Climate change, long term (kg CO₂e per MWh): renewables cut 86–88 % and reverse the order")
    ax.set_ylim(0, 25); ax.yaxis.grid(color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "fig2_grid_vs_renewable.png", src)

    # 3 electricity vs everything else
    fig, ax = plt.subplots(figsize=(9, 3.9))
    rows = [(t, s) for t in TECH for s in ("grid", "renewable")][::-1]
    for i, (t, s) in enumerate(rows):
        other = split.loc[t, f"non_electricity_share_{s}_pct"]
        ax.barh(i, 100 - other, color=COL[t], height=0.62)
        ax.barh(i, other, left=100 - other, color="#8A93A3", height=0.62, edgecolor="white", linewidth=2)
        ax.annotate(f"{other:.1f} %" if other >= 0.1 else f"{other:.2f} %", (101, i), va="center", fontsize=10, color=INK)
    ax.set_yticks(range(len(rows)), [f"{NAME[t].splitlines()[0]} · {s}" for t, s in rows])
    ax.set_xlim(0, 112); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_title("Share of climate impact: electricity (colour) vs coolant supply, maintenance and end of life (grey)")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    finish(fig, "fig3_electricity_split.png", src + " Split derived from grid and renewable runs.")

    # 4 renewable change by category
    cats = ["Climate change, long term", "Ionizing radiations", "Fossil and nuclear energy use", "Human toxicity non cancer",
            "Mineral resources use", "Particulate matter formation", "Freshwater eutrophication", "Freshwater ecotoxicity",
            "Water scarcity", "Land transformation, biodiversity"]
    ch = pd.DataFrame({t: [100 * (mid.xs(c, level="indicator")[f"{t}-RE"].iloc[0] / mid.xs(c, level="indicator")[f"{t}-BL"].iloc[0] - 1) for c in cats] for t in TECH}, index=cats)
    fig, ax = plt.subplots(figsize=(9, 5.6))
    h = 0.26
    for k, t in enumerate(TECH):
        ax.barh([i + (1 - k) * h for i in range(len(cats))], ch[t], h * 0.9, color=COL[t], label=t)
    ax.axvline(0, color=INK, linewidth=0.8)
    ax.set_yticks(range(len(cats)), [c.replace(", biodiversity", "").replace(" non cancer", ", non-cancer") for c in cats])
    ax.invert_yaxis(); ax.xaxis.grid(color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("change from German grid to 100 % renewable electricity (%)")
    ax.set_title("Renewables cut most impacts, but raise ecotoxicity, water scarcity and land use")
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    finish(fig, "fig4_renewable_change_by_category.png", src)

    # 5 lifetime sensitivity (index, three small multiples, each with its own scale)
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.8))
    for ax, (c, ttl) in zip(axs, [("Climate change, long term", "Climate change"), ("Freshwater eutrophication", "FW eutrophication"), ("Water scarcity", "Water scarcity")]):
        row = lmid.xs(c, level="indicator").iloc[0]
        for t in TECH:
            vals = [100 * row[f"{t}-{s}"] / row[f"{t}-BL"] for s in ("L50", "BL", "L150")]
            ax.plot(["−50 %", "base", "+50 %"], vals, color=COL[t], linewidth=2, marker="o", markersize=7, label=t)
        ax.set_title(ttl); ax.yaxis.grid(color=GRID); ax.set_axisbelow(True)
    axs[0].legend(frameon=False)
    fig.suptitle("Coolant lifetime ±50 % on the German grid (index, base = 100): small for climate, large for PAO", x=0.01, ha="left", fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    finish(fig, "fig5_lifetime_sensitivity.png", src)
    print("figures written:", sorted(p.name for p in FIG.glob("*.png")))


if __name__ == "__main__":
    main()
