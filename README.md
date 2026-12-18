# Life cycle assessment of data-centre liquid cooling

Which coolant gives a data centre the lowest environmental footprint: a glycol–water mix in cold plates, or a dielectric oil in immersion tanks? This repository holds the results and analysis code of a comparative life cycle assessment (LCA) built for the Life Cycle Assessment course at Europa-Universität Flensburg (M.Eng. Sustainable Energy and Development, 2026).

Three coolants are compared over their whole life cycle, from fluid production to end of life:

| Coolant | Technology | Modelled by |
|---|---|---|
| **PG25** (25 % propylene glycol, 75 % water) | direct-to-chip cold plates | Kweku Obo Aidoo (this repository's author) |
| **Mineral oil** | single-phase immersion | mineral-oil team |
| **PAO** from waste-plastic pyrolysis oil | single-phase immersion | PAO team |

**Functional unit:** 1 MW of continuous liquid cooling for one year (8,760 MWh of heat removed by the liquid loop). Results are reported per MWh of heat removed.
**Tools:** openLCA 2.7.0 · ecoinvent 3.7 APOS · IMPACT World+ Midpoint 1.29 and Damage 1.47 · Germany.

## Key findings

### 1. Electricity, not the coolant, sets the climate footprint

![Baseline climate change and electricity use](figures/fig1_climate_baseline.png)

On the German grid, cooling electricity (pumps, dry-cooler fans, controls) is **97 % of the oils' climate impact and 99.99 % of PG25's**. PG25 ends up 12–14 % higher than the oils because its cold-plate loop pushes coolant through narrow channels at about 350 kPa: the coolant pump needs 13.4 kW, against 8.2 and 7.6 kW in the immersion systems. PG25 carries twice as much heat per m³ as the oils, but the pressure drop outweighs that.

### 2. Renewable power cuts 86–88 %, and the ranking reverses

![Grid vs renewable electricity](figures/fig2_grid_vs_renewable.png)

With 100 % renewable electricity, PG25 becomes the lowest (2.52 kg CO₂e per MWh). Its loop holds about 100 litres. Each oil system replaces about 1.8 t of fluid a year, and producing, transporting and disposing of that oil does not get cleaner with green power.

![Electricity vs non-electricity share](figures/fig3_electricity_split.png)

The coolant supply and disposal part of the oils' footprint is the same in both cases (about 0.58 kg CO₂e per MWh). It grows from 3 % to 21–22 % of the total because the electricity part shrinks. Even with renewables, about 22–24 t CO₂e per MW per year remain.

### 3. Renewable electricity shifts burdens

![Change by impact category](figures/fig4_renewable_change_by_category.png)

The same switch raises land transformation (+73 to +90 %), water scarcity (+36 to +46 %) and freshwater ecotoxicity (+37 to +38 %) for all three coolants: wind turbines, PV and bioenergy need metals, land and water. At damage level, human health damage halves while modelled ecosystem damage rises by about 24 %, almost all from long-term freshwater ecotoxicity (a highly uncertain category).

### 4. Coolant lifetime matters once electricity is clean

![Lifetime sensitivity](figures/fig5_lifetime_sensitivity.png)

On the German grid, changing the oils' lifetime by ±50 % moves climate change by less than 3 %, but PAO's freshwater eutrophication by up to +60 % and water scarcity by up to +19 %. PAO from waste plastic has 2.3 times the freshwater eutrophication of PG25 in every scenario.

## How the cooling electricity is derived

Electricity is not taken from a generic PUE. For PG25 it follows from the heat balance and pump equations (`model/pg25_cooling_power.py`):

```
mass flow   = heat / (cp × ΔT)                  = 1,000 / (3.99 × 10)       = 25.06 kg/s
pump power  = volume flow × Δp / efficiency     = 0.0248 × 350 / 0.65       = 13.38 kW
electricity = (pump + fans + secondary pump + controls) × 8,760 h          = 330,383 kWh/yr
```

Running the script reproduces the value used in openLCA and the engineering sensitivity cases (for example −15 % at 200 kPa).

## Separating electricity from everything else

Only the electricity rows change between the grid and renewable runs, so the two runs can be solved for the electricity used and for the rest (`analysis/derived_results.py`). The method reproduces the model's electricity inputs exactly (330,383 / 285,033 / 279,585 kWh per year) and gives grid and renewable factors of 569.9 and 66.6 g CO₂e per kWh.

## Repository contents

```
data/raw/      openLCA project report exports (HTML), aggregated LCIA results only
results/       tidy CSVs parsed from the exports; results/derived/ holds % changes, damage totals, electricity split
figures/       charts used above
model/         PG25 cooling-power model, parameters and foreground inventory
analysis/      parse_openlca_html.py → derived_results.py → make_figures.py
docs/          methodology and limitations
```

Reproduce everything:

```bash
pip install -r requirements.txt
python analysis/parse_openlca_html.py
python analysis/derived_results.py
python analysis/make_figures.py
python model/pg25_cooling_power.py
```

## Limitations

This is a course model, and the results show tendencies, not a verdict on products. The main caveats are listed in [docs/limitations.md](docs/limitations.md): pump inputs from data sheets, a historical ecoinvent German grid, assumed coolant lifetimes, mass allocation for PAO, and the uncertainty of long-term toxicity in the damage model. The ecoinvent database and the openLCA models are not included because ecoinvent data is licensed.

## Credits

Course: Life Cycle Assessment, Europa-Universität Flensburg. Mineral-oil and PAO models by my teammates in the mineral-oil and PAO teams; PG25 model, comparison, sensitivities and this analysis by Kweku Obo Aidoo.

Code: MIT licence. Text and figures: CC BY 4.0.
