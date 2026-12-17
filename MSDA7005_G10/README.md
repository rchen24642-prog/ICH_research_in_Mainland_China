# MSDA7005 Group 10 | Intangible Cultural Heritage in China

This is the final code for our MSDA7005 group project. We study how national intangible cultural heritage (ICH) listings vary across 31 provincial-level regions in China. We compare the mix of heritage categories, examine associations with 2024 GDP per capita, and compare each region’s share of listings with its share of the 2026 ICH protection budget.

## How to run

Extract the entire folder and keep `code/`, `input/` and `output/` together. From the `MSDA7005_G10` folder, run these commands in Terminal with Python 3 installed.

```bash
python3 -m pip install pandas matplotlib scipy statsmodels
python3 code/ich_analysis.py
```

Alternatively, after installing the packages, open `code/ich_analysis.py` in IDLE and press **F5**.

- **Default run** (`download = False`). Keep `output/00_inventory/ich_inventory.csv` in place. The script reads this file even though the first progress message mentions `input/`.
- **Fresh download** (`download = True`). The script retrieves the [official ICH inventory](https://www.ihchina.cn/project.html) and prints progress every 10 pages. Live results may change.

Both modes overwrite files in `output/`, including the inventory. Keep a copy of the original package to reproduce the submitted results.

## Project files and expected outputs

All paths are relative to the [MSDA7005_G10](MSDA7005_G10/) folder. The `code/` folder contains the Python script, `input/` contains two source tables, and `output/` contains seven CSV tables and four PNG figures.

| Folder | Subfolder / File | Contents |
| --- | --- | --- |
| **`code/`** | [`ich_analysis.py`](MSDA7005_G10/code/ich_analysis.py) | Collects and cleans the inventory, runs all three analyses and saves the tables and figures. |
| **`input/`** | [`gdp_per_capita_2024.csv`](MSDA7005_G10/input/gdp_per_capita_2024.csv) | 2024 GDP per capita in yuan for each of the 31 regions. |
|  | [`ich_protection_budget_2026.csv`](MSDA7005_G10/input/ich_protection_budget_2026.csv) | 2026 central ICH protection budget in units of 10,000 yuan, including key and general projects. |
| **`output/`** | `00_inventory/`<br>[`ich_inventory.csv`](MSDA7005_G10/output/00_inventory/ich_inventory.csv) | Full inventory of 3,610 listings under 1,557 project codes. The default run also reads this file as input. |
|  | `00_inventory/`<br>[`listings_31_regions.csv`](MSDA7005_G10/output/00_inventory/listings_31_regions.csv) | 3,536 listings used in the analysis, with their assigned regions. |
|  | `00_inventory/`<br>[`separate_listings.csv`](MSDA7005_G10/output/00_inventory/separate_listings.csv) | 74 listings reported separately, including 44 institutional listings without a provincial match, 12 from Hong Kong, 11 from Macao and 7 from the Xinjiang Production and Construction Corps. |
|  | `00_inventory/`<br>[`provincial_totals.csv`](MSDA7005_G10/output/00_inventory/provincial_totals.csv) | Total listing counts for the 31 regions, reused in RQ2 and RQ3. |
|  | `01_category_shares/`<br>[`provincial_category_summary.csv`](MSDA7005_G10/output/01_category_shares/provincial_category_summary.csv) | RQ1. Counts and shares for all 310 region–category pairs, with differences from the pooled shares in percentage points. |
|  | `01_category_shares/`<br>[`category_heatmap.png`](MSDA7005_G10/output/01_category_shares/category_heatmap.png) | Appendix 1. Heatmap of regional category shares relative to the pooled shares. |
|  | `02_gdp_per_capita/`<br>[`gdp_and_listings.png`](MSDA7005_G10/output/02_gdp_per_capita/gdp_and_listings.png) | Appendix 2. Scatterplot of GDP per capita and total listing counts across 31 regions. |
|  | `02_gdp_per_capita/`<br>[`spearman_correlations.csv`](MSDA7005_G10/output/02_gdp_per_capita/spearman_correlations.csv) | RQ2. Spearman correlations between GDP per capita and each category’s regional share, with raw and Benjamini–Hochberg adjusted p-values. |
|  | `02_gdp_per_capita/`<br>[`category_correlations.png`](MSDA7005_G10/output/02_gdp_per_capita/category_correlations.png) | Appendix 3. Bar chart of the ten correlations, highlighting adjusted p-values below 0.05. |
|  | `03_budget/`<br>[`provincial_budget_comparison.csv`](MSDA7005_G10/output/03_budget/provincial_budget_comparison.csv) | RQ3. Budget and listing shares for each region, with budget share minus listing share in percentage points. |
|  | `03_budget/`<br>[`budget_and_listing_shares.png`](MSDA7005_G10/output/03_budget/budget_and_listing_shares.png) | Appendix 4. Comparison of the 12 regions with the largest absolute gaps between budget and listing shares. |

We used 2024 GDP per capita for RQ2 because we could not find 2025 figures for all 31 regions when we collected the data.

The package includes **7 CSV tables and 4 PNG figures** in `output/`. The inventory contains 3,610 listings under 1,557 distinct project codes. The analysis includes 3,536 listings across 31 regions and reports 74 separately.


## Changes since the presentation

- We combined the scripts into one program and now reuse the same regional totals for RQ2 and RQ3.
- We assign regions using the declaring region or institution name and a small dictionary of exceptions. Two Rongbaozhai listings and one Beijing University of Chinese Medicine listing now count toward Beijing, raising the analysis total from 3,533 to 3,536.
- We count listings directly in a pandas DataFrame, use English column names and chart labels, and show progress during each stage.
