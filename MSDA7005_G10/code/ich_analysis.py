# MSDA7005 G10 | National intangible cultural heritage in China
# Run this file in IDLE (F5). Keep code and input together in the project folder.
import os
import html
import re
import math
import time
import json
from urllib.request import Request, urlopen

import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from statsmodels.stats.multitest import multipletests

# Project paths relative to this script.
code_dir = os.path.dirname(__file__)
root = os.path.dirname(code_dir)
input = root + "/input/"
output = root + "/output/"
inventory_dir = output + "00_inventory/"
rq1 = output + "01_category_shares/"
rq2 = output + "02_gdp_per_capita/"
rq3 = output + "03_budget/"
for folder in [inventory_dir, rq1, rq2, rq3]:
    os.makedirs(folder, exist_ok=True)
download = False  # False requires a local inventory CSV in input.

# Clean text fields shared by the three sources.
def clean_text(value):
    if pd.isna(value):
        return pd.NA
    text = str(value)
    text = html.unescape(text)
    text = re.sub(r"</?br\s*/?>", " ", text, flags=re.I)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    if text == "":
        return pd.NA
    return text


def get_page(page):
    url = "https://www.ihchina.cn/getProject.html?province=&rx_time=&type=&cate=&keywords=&category_id=16&limit=10&p="
    url = url + str(page)
    headers = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.ihchina.cn/project.html"}
    request = Request(url, headers=headers)
    with urlopen(request, timeout=45) as response:
        raw = response.read()
    text = raw.decode("utf-8")
    return json.loads(text)


# 1. Keep the nine display columns and the website record ID.
fields = {"auto_id": "Project_sequence", "num": "Project_code", "title": "Project_name", "type": "Category",
          "rx_time": "Announcement_date", "cate": "Listing_type", "province": "Declaring_region_or_unit",
          "protect_unit": "Protecting_unit", "id": "Website_ID"}
print("Output folder:", output)
if download:
    print("[1/5] Requesting the first inventory page.")
    first = get_page(1)
    total = int(first["count"])
    page_count = total / 10
    pages = math.ceil(page_count)
    records = first["list"]
    print(f"Page 1/{pages} | {len(records):,}/{total:,} listings")
    for page in range(2, pages + 1):
        time.sleep(0.5)
        data = get_page(page)
        records.extend(data["list"])
        if page % 10 == 0 or page == pages:
            print(f"Page {page}/{pages} | {len(records):,}/{total:,} listings")
    inventory = pd.DataFrame(records, columns=fields.keys())
    inventory = inventory.rename(columns=fields)
    serial = range(1, len(inventory) + 1)
    inventory.insert(0, "Row_number", serial)
else:
    print("[1/5] Reading input/ich_inventory.csv...")
    inventory = pd.read_csv(inventory_dir + "ich_inventory.csv", dtype=str, encoding="utf-8")

print("[2/5] Cleaning listings and assigning regions.")
for column in fields.values():
    inventory[column] = inventory[column].apply(clean_text)

# Keep the first complete row for each website ID. The protecting unit is optional.
required = ["Website_ID", "Project_sequence", "Project_code", "Project_name", "Category", "Announcement_date", "Listing_type", "Declaring_region_or_unit"]
inventory = inventory.dropna(subset=required)

inventory = inventory.drop_duplicates(subset="Website_ID", keep="first")
inventory.to_csv(inventory_dir + "ich_inventory.csv", encoding="utf-8", index=False)
project_count = inventory["Project_code"].nunique()
print("Listings", len(inventory))
print("Distinct project numbers", project_count)

# 2. Match the full Xinjiang Production and Construction Corps(新疆生产建设兵团) name before Xinjiang(新疆).
names_cn = "北京 天津 河北 山西 内蒙古 辽宁 吉林 黑龙江 上海 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 广西 海南 重庆 四川 贵州 云南 西藏 陕西 甘肃 青海 宁夏 新疆".split()
regions = ["新疆生产建设兵团", "香港", "澳门"] + names_cn
options = "|".join(regions)
pattern = "(" + options + ")"
place = inventory["Declaring_region_or_unit"]
inventory["Assigned_region"] = place.str.extract(pattern, expand=False)

# Five exact names cover six listings.
exceptions = {
    "成都艺术剧院": "四川",
    "中国紫檀博物馆": "北京",
    "中国书店": "北京",
    "北京市荣宝斋": "北京",
    "北京中医药大学": "北京"
}
for unit, region in exceptions.items():
    inventory.loc[place == unit, "Assigned_region"] = region

included = inventory["Assigned_region"].isin(names_cn)
mainland = inventory[included]
other = inventory[~included]
other = other.copy()
other["Assigned_region"] = other["Assigned_region"].fillna("unknown unit")
mainland.to_csv(inventory_dir + "listings_31_regions.csv", index=False, encoding="utf-8")
other.to_csv(inventory_dir + "separate_listings.csv", index=False, encoding="utf-8")
print("Listings in 31 regions", len(mainland))
print("Separate listings", len(other))

# English labels for figures only.
province_en = {
    "北京": "Beijing",
    "天津": "Tianjin",
    "河北": "Hebei",
    "山西": "Shanxi",
    "内蒙古": "Inner Mongolia",
    "辽宁": "Liaoning",
    "吉林": "Jilin",
    "黑龙江": "Heilongjiang",
    "上海": "Shanghai",
    "江苏": "Jiangsu",
    "浙江": "Zhejiang",
    "安徽": "Anhui",
    "福建": "Fujian",
    "江西": "Jiangxi",
    "山东": "Shandong",
    "河南": "Henan",
    "湖北": "Hubei",
    "湖南": "Hunan",
    "广东": "Guangdong",
    "广西": "Guangxi",
    "海南": "Hainan",
    "重庆": "Chongqing",
    "四川": "Sichuan",
    "贵州": "Guizhou",
    "云南": "Yunnan",
    "西藏": "Tibet",
    "陕西": "Shaanxi",
    "甘肃": "Gansu",
    "青海": "Qinghai",
    "宁夏": "Ningxia",
    "新疆": "Xinjiang",
}
category_en = {
    "民间文学": "Folk literature",
    "传统音乐": "Traditional music",
    "传统舞蹈": "Traditional dance",
    "传统戏剧": "Traditional theatre",
    "曲艺": "Quyi (narrative arts)",
    "传统体育、游艺与杂技": "Sports, games and acrobatics",
    "传统美术": "Traditional fine arts",
    "传统技艺": "Traditional craftsmanship",
    "传统医药": "Traditional medicine",
    "民俗": "Folk customs",
}
categories = list(category_en)
# 3. Count listings by region and category.
print("[3/5] RQ1 - Counting listings and plotting category shares.")
counts = pd.DataFrame(0, index=names_cn, columns=categories)
for _, row in mainland.iterrows():
    province = row["Assigned_region"]
    category = row["Category"]
    counts.loc[province, category] += 1

# Order rows by regional totals.
totals = counts.sum(axis=1)
totals = totals.sort_values(ascending=False)
counts = counts.loc[totals.index]
totals.index.name = "Province"
province_totals = totals.reset_index(name="Total_listings")
province_totals.to_csv(inventory_dir + "provincial_totals.csv", index=False, encoding="utf-8")

# 4. RQ1. Compare regional shares with the pooled benchmark.
shares = counts.div(totals, axis=0)
category_totals = counts.sum(axis=0)

baseline = category_totals / len(mainland)
difference = shares - baseline
difference = difference * 100

# Reshape each matrix into one row per region and category.
entry_count = counts.stack()
entry_count.name = "Listing_count"
heritage_summary = entry_count.to_frame()
heritage_summary["Within_province_share"] = shares.stack()
heritage_summary["Difference_from_baseline_pp"] = difference.stack()
heritage_summary.index.names = ["Province", "Category"]
heritage_summary = heritage_summary.reset_index()
heritage_summary.to_csv(rq1 + "provincial_category_summary.csv", index=False, encoding="utf-8")

fig, ax = plt.subplots(figsize=(11, 12))
absolute = difference.abs()
max_by_category = absolute.max()
limit = max_by_category.max()
heat = ax.imshow(difference, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto")
ax.set_xticks(range(10), category_en.values(), rotation=40, ha="right")
labels = []
for name, n in totals.items():
    labels.append(f"{province_en[name]} ({n})")
ax.set_yticks(range(len(labels)), labels)
for i, province in enumerate(difference.index):
    row = difference.loc[province]
    j = row.argmax()
    value = difference.iloc[i, j]
    label_color = "black"
    if value > limit / 2:
        label_color = "white"
    ax.text(j, i, f"{value:+.2f}", ha="center", va="center",
            color=label_color)
ax.set_title("ICH category shares by region relative to the pooled share", pad=15)
fig.colorbar(heat, ax=ax, label="Difference (percentage points)", shrink=0.7)
fig.tight_layout()
fig.savefig(rq1 + "category_heatmap.png", dpi=180)
plt.close(fig)

# 5. RQ2. Compare regional inventory size with GDP per capita.
print("[4/5] RQ2 - Comparing GDP per capita with ICH listings.")
gdp_data = pd.read_csv(input + "gdp_per_capita_2024.csv", encoding="utf-8")
gdp_data["Province"] = gdp_data["Province"].apply(clean_text)
gdp_data["GDP_per_capita_yuan"] = pd.to_numeric(gdp_data["GDP_per_capita_yuan"], errors="coerce")
gdp_data = gdp_data.dropna(subset=["Province", "GDP_per_capita_yuan"])
gdp_data = gdp_data.drop_duplicates()
province_economy = gdp_data.merge(
    province_totals,
    on="Province",
    how="outer",
    validate="one_to_one")

# Highlight the five largest inventories.
top_five = province_economy.nlargest(5, 'Total_listings')
is_top_five = province_economy["Province"].isin(top_five["Province"])
fig, ax = plt.subplots(figsize=(10, 6))
x_values = province_economy["GDP_per_capita_yuan"] / 10000
point_colors = []
for selected in is_top_five:
    if selected:
        point_colors.append("coral")
    else:
        point_colors.append("steelblue")
ax.scatter(x_values, province_economy["Total_listings"], c=point_colors)
for _, row in top_five.iterrows():
    x = row["GDP_per_capita_yuan"] / 10000
    ax.annotate(province_en[row["Province"]], (x, row["Total_listings"]), xytext=(5, 4), textcoords="offset points")
ax.set(xlabel="GDP per capita in 2024 (10,000 yuan)", ylabel="Number of ICH listings",
       title="GDP per capita and ICH listings  |  Orange marks the five largest inventories")
ax.margins(y=0.12)
fig.tight_layout()
fig.savefig(rq2 + "gdp_and_listings.png", dpi=180)
plt.close(fig)

# 6. RQ2. Spearman correlations and BH adjustment.
print("Computing Spearman correlations and BH-adjusted p-values.")
correlation_results = []
category_groups = heritage_summary.groupby('Category')
for category, group in category_groups:
    data = group.merge(
        province_economy,
        on="Province",
        validate="one_to_one")
    data = data.dropna(subset=["GDP_per_capita_yuan", "Within_province_share"])
    rho, p = spearmanr(
        data['GDP_per_capita_yuan'],
        data['Within_province_share'])
    correlation_results.append([category, 'GDP_per_capita_yuan', rho, p])

# Convert the list to a table before adjusting all ten p-values together.
correlation_results = pd.DataFrame(correlation_results, columns=["Category", "Indicator", "Spearman_rho", "Raw_p_value"])
adjusted = multipletests(
    correlation_results['Raw_p_value'],
    method='fdr_bh')
correlation_results["BH_adjusted_p_value"] = adjusted[1]
correlation_results.to_csv(rq2 + "spearman_correlations.csv", index=False, encoding="utf-8")
sorted_results = correlation_results.sort_values('Spearman_rho')
colors = []
for q in sorted_results["BH_adjusted_p_value"]:
    if q < 0.05:
        colors.append("coral")
    else:
        colors.append("steelblue")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(
    sorted_results["Category"].map(category_en),
    sorted_results["Spearman_rho"],
    color=colors)
ax.axvline(0, color="grey", linewidth=0.8)
ax.set(xlabel="Spearman correlation coefficient", title="GDP per capita and category shares\nOrange indicates BH-adjusted p < 0.05")
fig.tight_layout()
fig.savefig(rq2 + "category_correlations.png", dpi=180)
plt.close(fig)

# Budget amounts are in units of 10,000 yuan.
# 7. Deduplicate source rows before folding cities into provinces.
print("[5/5] RQ3 - Combining city budgets and comparing provincial shares.")
df_raw = pd.read_csv(input + "ich_protection_budget_2026.csv", encoding="utf-8")
df_raw["Region_or_unit"] = df_raw["Region_or_unit"].apply(clean_text)
amounts = ["Key_projects", "General_projects", "Annual_budget", "Advance_allocation", "Current_allocation"]
for column in amounts:
    df_raw[column] = pd.to_numeric(df_raw[column], errors="coerce")
required = ["Region_or_unit"] + amounts
df_raw = df_raw.dropna(subset=required)
df_raw = df_raw.drop_duplicates()
city_to_province = {
    "大连": "辽宁",
    "辽宁（不含大连）": "辽宁",
    "宁波": "浙江",
    "浙江（不含宁波）": "浙江",
    "厦门": "福建",
    "福建（不含厦门）": "福建",
    "青岛": "山东",
    "山东（不含青岛）": "山东",
    "深圳": "广东",
    "广东（不含深圳）": "广东",
}
df_raw["Province"] = df_raw["Region_or_unit"].replace(city_to_province)
groups = df_raw.groupby("Province", as_index=False)
df_agg = groups[amounts].sum()
df_31 = df_agg[df_agg["Province"] != "新疆生产建设兵团"]

df_merged = df_31.merge(province_totals, on="Province", validate="one_to_one")
df_merged = df_merged.merge(gdp_data, on="Province", how="left", validate="one_to_one")

# 8. RQ3. Compute shares across all regions before selecting the top twelve.
all_entries = df_merged["Total_listings"].sum()
all_budget = df_merged["Annual_budget"].sum()
df_merged["Listing_share"] = df_merged["Total_listings"] / all_entries
df_merged["Budget_share"] = df_merged["Annual_budget"] / all_budget
gap = df_merged["Budget_share"] - df_merged["Listing_share"]
df_merged["Budget_minus_listing_share_pp"] = gap * 100
df_merged.to_csv(rq3 + "provincial_budget_comparison.csv", index=False, encoding="utf-8")
absolute_gap = df_merged["Budget_minus_listing_share_pp"].abs()
largest = absolute_gap.nlargest(12)
top12 = df_merged.loc[largest.index]
top12 = top12.sort_values("Budget_minus_listing_share_pp", ascending=False)

fig, ax = plt.subplots(figsize=(10, 6))
plot_rows = top12.iterrows()
for i, (_, row) in enumerate(plot_rows):
    entry_pct = row["Listing_share"] * 100
    budget_pct = row["Budget_share"] * 100
    ax.plot([entry_pct, budget_pct], [i,i], c="gray")
    ax.scatter(entry_pct, i, c="steelblue")
    ax.scatter(budget_pct, i, c="coral")
    ax.text(1.02, i, f"{row['Budget_minus_listing_share_pp']:+.2f}", transform=ax.get_yaxis_transform(), va="center")
ax.set_yticks(range(len(top12)), top12["Province"].map(province_en))
ax.invert_yaxis()
ax.set_xlim(left=0)
ax.set_xlabel("Share of the total across 31 regions (%)")
ax.set_title("12 largest absolute gaps between budget and listing shares\nBlue = listings     Orange = 2026 budget     Right = budget minus listings (pp)", pad=15)
fig.tight_layout()
fig.savefig(rq3 + "budget_and_listing_shares.png", dpi=180)
plt.close(fig)

print("Done. Saved 7 CSV files and 4 charts to", output)