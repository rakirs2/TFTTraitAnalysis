# TFT Trait Analysis

Build a dataset of all TFT (Teamfight Tactics) champions and traits across sets 1-17.

## Goal

Two CSV files:
- `champions.csv`: every champion with patch, name, cost, traits
- `traits.csv`: every trait with patch, name, breakpoints, members

## Approach

```
tft_champions_all_sets.csv  ──────┐
(sets 1-15)                       │
                                  ├──► parse.py ──► champions 1-15
                                  │
tactics.tools ──► scrape.py ──────┤──► normalize.py ──► build.py ──► output/
(sets 16-17 units, 1-17 traits)   │
                                  └──► scrape.py ──► raw traits 1-17
```

### Phases

| Phase | Script | Input | Output |
|-------|--------|-------|--------|
| Parse | `parse.py` | `tft_champions_all_sets.csv` | `output/champions_1_15.csv` |
| Scrape | `scrape.py` | tactics.tools URLs | `raw/units_s16.json`, `raw/units_s17.json`, `raw/traits.json` |
| Normalize | `normalize.py` | parsed + scraped data | trait name mappings |
| Build | `build.py` | all intermediate data | `output/champions.csv`, `output/traits.csv` |

### Principles

- Vanilla Python stdlib whenever possible (only `playwright` is external)
- Pure functions, JSON for intermediate storage
- Each script runs standalone or as part of pipeline
- No frameworks, no pandas, no beautifulsoup

## File Structure

```
tft-champion-analysis/
├── PLAN.md
├── SPEC.md
├── AGENTS.md
├── requirements.txt
├── src/
│   ├── parse.py
│   ├── scrape.py
│   ├── normalize.py
│   └── build.py
├── output/
└── tft_champions_all_sets.csv
```
