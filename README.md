# MSDA7005 Group 10 | Intangible Cultural Heritage in China

This is the final code for our MSDA7005 group project. We study how national intangible cultural heritage (ICH) listings vary across 31 provincial-level regions in China. We compare the mix of heritage categories, examine associations with 2024 GDP per capita, and compare each region’s share of listings with its share of the 2026 ICH protection budget.

## Project files and expected outputs

| Path | Contents |
| --- | --- |
| `code/ich_analysis.py` | Data collection, cleaning, analysis and plotting |
| `input/gdp_per_capita_2024.csv` | GDP per capita in yuan |
| `input/ich_protection_budget_2026.csv` | Protection funding in units of 10,000 yuan |
| `output/00_inventory/` | Full inventory, included and separate listings, and regional totals |
| `output/01_category_shares/` | RQ1. Regional category shares and a heatmap of differences from the pooled shares |
| `output/02_gdp_per_capita/` | RQ2. GDP and listing counts scatterplot, Spearman correlations with BH-adjusted p-values, and a correlation chart |
| `output/03_budget/` | RQ3. Budget comparison for all 31 regions and a chart of the 12 largest absolute gaps between budget and listing shares |

We used 2024 GDP per capita for RQ2 because we could not find 2025 figures for all 31 regions when we collected the data.

The package includes **7 CSV tables and 4 PNG figures** in `output/`. The inventory contains 3,610 listings under 1,557 distinct project codes. The analysis includes 3,536 listings across 31 regions and reports 74 separately.

## How to run

Extract the entire folder and keep `code/`, `input/` and `output/` together. From the `MSDA7005_G10` folder, run these commands in Terminal with Python 3 installed(for macOS).

```bash
python3 -m pip install pandas matplotlib scipy statsmodels
python3 code/ich_analysis.py
```

Alternatively, after installing the packages, open `code/ich_analysis.py` in IDLE and press **F5**.

- **Default run** (`download = False`). Keep `output/00_inventory/ich_inventory.csv` in place. The script reads this file even though the first progress message mentions `input/`.
- **Fresh download** (`download = True`). The script retrieves the [official ICH inventory](https://www.ihchina.cn/project.html) and prints progress every 10 pages. Live results may change.

Both modes overwrite files in `output/`, including the inventory. Keep a copy of the original package to reproduce the submitted results.

## Changes since the presentation

- We combined the scripts into one program and now reuse the same regional totals for RQ2 and RQ3.
- We assign regions using the declaring region or institution name and a small dictionary of exceptions. Two Rongbaozhai listings and one Beijing University of Chinese Medicine listing now count toward Beijing, raising the analysis total from 3,533 to 3,536.
- We count listings directly in a pandas DataFrame, use English column names and chart labels, and show progress during each stage.
