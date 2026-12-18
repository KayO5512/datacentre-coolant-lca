"""Derived results: percentage changes, damage totals and the electricity split.

Reads the CSVs written by parse_openlca_html.py and writes tables to
results/derived/. All values are per 1 MWh of heat removed by the liquid loop.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = RES / "derived"
TECH = ["PG25", "MO", "PAO"]
LT_ECOTOX = "Freshwater ecotoxicity, long term"

# openLCA variant names -> scenario ids used in the study
LIFETIME_IDS = {
    "PG25 -50%": "PG25-L50", "PG25 - Base": "PG25-BL", "PG25 +50%": "PG25-L150",
    "MO – 50%": "MO-L50", "MO-Base": "MO-BL", "MO +50%": "MO-L150",
    "PAO −50%": "PAO-L50", "PAO - Base": "PAO-BL", "PAO + 50%": "PAO-L150",
}


def wide(name: str) -> pd.DataFrame:
    df = pd.read_csv(RES / f"{name}.csv")
    df["variant"] = df["variant"].replace(LIFETIME_IDS)
    return df.pivot_table(index=["indicator", "unit"], columns="variant", values="value")


def damage_totals(dmg: pd.DataFrame) -> pd.DataFrame:
    """Area totals. IMPACT World+ short-term (first 100 yr) and long-term (after) categories
    cover separate time horizons, so they are added without double counting."""
    units = dmg.index.get_level_values("unit")
    names = dmg.index.get_level_values("indicator")
    return pd.DataFrame({
        "Human health (DALY)": dmg[units == "DALY"].sum(),
        "Ecosystem quality (PDF.m2.yr)": dmg[units != "DALY"].sum(),
        "Ecosystem quality excl. long-term FW ecotoxicity": dmg[(units != "DALY") & (names != LT_ECOTOX)].sum(),
    }).T


def electricity_split(mid: pd.DataFrame) -> pd.DataFrame:
    """Exact split of climate change (long term) into electricity and everything else.

    Only the electricity rows differ between the grid (BL) and renewable (RE) runs.
    The PG25 contribution tree gives its non-electricity stages (21.55 kg CO2e/yr), which fixes the
    per-kWh factors of both electricity mixes; for the oils, E = (BL - RE) / (g - r).
    The derived E reproduces the model inputs exactly, which validates the split.
    """
    cc = mid.xs("Climate change, long term", level="indicator").iloc[0] * 8760   # per year
    pg25_other, pg25_kwh = 21.55, 330_382.5
    g = (cc["PG25-BL"] - pg25_other) / pg25_kwh
    r = (cc["PG25-RE"] - pg25_other) / pg25_kwh
    rows = []
    for t in TECH:
        e = (cc[f"{t}-BL"] - cc[f"{t}-RE"]) / (g - r)
        other = cc[f"{t}-BL"] - e * g
        rows.append({"technology": t, "electricity_kWh_per_yr": e,
                     "grid_total_kg_per_MWh": cc[f"{t}-BL"] / 8760, "renewable_total_kg_per_MWh": cc[f"{t}-RE"] / 8760,
                     "non_electricity_kg_per_MWh": other / 8760,
                     "non_electricity_share_grid_pct": 100 * other / cc[f"{t}-BL"],
                     "non_electricity_share_renewable_pct": 100 * other / cc[f"{t}-RE"]})
    out = pd.DataFrame(rows).set_index("technology")
    out.attrs["factors"] = (g * 1000, r * 1000)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mid, dmg = wide("grid_vs_renewable_midpoint_IW1.29"), wide("grid_vs_renewable_damage_IW1.47")
    lmid, ldmg = wide("lifetime_midpoint_IW1.29"), wide("lifetime_damage_IW1.47")

    re_change = pd.concat({t: 100 * (mid[f"{t}-RE"] / mid[f"{t}-BL"] - 1) for t in TECH}, axis=1)
    re_change.round(1).to_csv(OUT / "renewable_change_midpoint_pct.csv")

    rel = mid[[f"{t}-BL" for t in TECH]]
    (100 * rel.div(rel.max(axis=1), axis=0)).round(1).to_csv(OUT / "baseline_midpoint_relative_to_max_pct.csv")

    tot = damage_totals(dmg)
    tot.to_csv(OUT / "damage_totals_grid_vs_renewable.csv")
    damage_totals(ldmg).to_csv(OUT / "damage_totals_lifetime.csv")

    lt = {}
    for t in TECH:
        lt[(t, "lifetime -50 %")] = 100 * (lmid[f"{t}-L50"] / lmid[f"{t}-BL"] - 1)
        lt[(t, "lifetime +50 %")] = 100 * (lmid[f"{t}-L150"] / lmid[f"{t}-BL"] - 1)
    pd.concat(lt, axis=1).round(2).to_csv(OUT / "lifetime_change_midpoint_pct.csv")

    split = electricity_split(mid)
    split.round(4).to_csv(OUT / "climate_electricity_split.csv")
    g, r = split.attrs["factors"]
    print(f"grid factor {g:.2f} g CO2e/kWh, renewable factor {r:.2f} g CO2e/kWh")
    print(split.round(3).to_string())
    print(tot.to_string())


if __name__ == "__main__":
    main()
