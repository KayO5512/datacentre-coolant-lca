# Methodology

**Goal.** Compare the cradle-to-grave environmental impacts of three data-centre coolants delivering the same liquid-cooling service.

**Functional unit.** Provision of 1 MW of continuous liquid cooling for 8,760 h = 8,760 MWh (31,536,000 MJ) of heat removed by the liquid loop. Results are reported per 1 MWh (3,600 MJ). Cold plates capture 70–94 % of rack heat in practice; the remaining room air cooling is outside the boundary, so results compare equal liquid-cooling services, not complete data-centre cooling for the same IT load.

**System boundary.** Coolant production, transport, operation electricity (coolant pump, dry-cooler fans, secondary pump, controls), maintenance (top-up, replacement, consumables, on-site electricity) and end of life (regeneration or recovery, incineration). Excluded: manufacture of tanks, cold plates and CDUs; IT power; room air cooling; credits for recovered material.

**Data.** Foreground from engineering equations, data sheets and literature; background ecoinvent 3.7 APOS; location Germany. Allocation as defined in processes (PAO: mass allocation among pyrolysis co-products).

**Impact assessment.** IMPACT World+ Default Recommended Midpoint 1.29 (18 categories) and Default Recommended Damage 1.47 (human health in DALY, ecosystem quality in PDF·m²·yr). Damage area totals add short-term and long-term categories, which cover separate time horizons. No normalisation, weighting or single score.

**Scenarios (12, each with both methods).**

| | Baseline | Renewable | Lifetime −50 % | Lifetime +50 % |
|---|---|---|---|---|
| PG25 | DE grid, 15 yr | 100 % renewable | 7.5 yr | 22.5 yr |
| Mineral oil | DE grid, 10 yr | 100 % renewable | 5 yr | 15 yr |
| PAO | DE grid, 10 yr | 100 % renewable | 5 yr | 15 yr |

The renewable mix (process FG-RE-01) uses German 2025 renewable generation shares: onshore wind 36.9 %, solar PV 31.6 %, bioenergy 16.4 %, offshore wind 9.1 %, hydropower 5.9 %, geothermal 0.1 % (matching UBA/AGEE-Stat within 0.1 percentage points). Only operation and on-site maintenance electricity is switched; lifetime runs keep the grid.
