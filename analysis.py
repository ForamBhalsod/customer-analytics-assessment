import pandas as pd              # pd is the short name — everyone uses this
import numpy as np               # np is the short name
import matplotlib.pyplot as plt  # plt is the short name
import seaborn as sns            # sns is the short name
from scipy import stats          # for correlation and statistics tests
import warnings
warnings.filterwarnings("ignore")
# ── Load the dataset ────────────────────────────────────────────
df = pd.read_csv("data/customer_data.csv")

# df stands for "dataframe" — this is the standard variable name
# It is like an Excel table living inside Python

# ── First look at the data ──────────────────────────────────────
print("Shape (rows, columns):", df.shape)
print("\nFirst 5 rows:")
print(df.head())
print("\nColumn names and types:")
print(df.dtypes)
# ── Block 2: Data quality check ────────────────────────────────
print("=== DATA QUALITY REPORT ===")
print(f"Total rows: {len(df):,}")
print(f"Total columns: {len(df.columns)}")

# Check missing values in every column
print("\nMissing values per column:")
missing_count = df.isnull().sum()
missing_pct   = (df.isnull().sum() / len(df) * 100).round(1)
print(pd.DataFrame({"Missing Count": missing_count, "Missing %": missing_pct}))

# Check for duplicate rows
print(f"\nDuplicate rows: {df.duplicated().sum()}")

# See basic statistics for number columns
print("\nBasic statistics:")
print(df.describe().round(2))
# ── Block 3: Data Cleaning ──────────────────────────────────────

# Step 3a: Parse the date column
# Right now Python thinks purchase_date is just text ("2024-07-21")
# We need Python to know it is a real date
df["purchase_date"] = pd.to_datetime(df["purchase_date"])

# Extract useful time features from the date
df["month"]       = df["purchase_date"].dt.month      # 1 = Jan, 12 = Dec
df["month_name"]  = df["purchase_date"].dt.strftime("%b")  # "Jan", "Feb" etc
df["quarter"]     = df["purchase_date"].dt.quarter    # 1, 2, 3, or 4

# Step 3b: Fill missing values (imputation)
# Strategy: fill each blank with the MEDIAN of that customer's segment
# Why median? It is resistant to extreme values. Why by segment? More accurate.
for col in ["avg_session_minutes", "satisfaction_score", "email_open_rate"]:
    before = df[col].isnull().sum()
    df[col] = df.groupby("customer_segment")[col].transform(
        lambda x: x.fillna(x.median())
    )
    print(f"Filled {before} missing values in {col}")

# Step 3c: Handle outliers in total_spend
# Cap extreme values at the 99th percentile so they do not skew averages
p99 = df["total_spend"].quantile(0.99)
n_capped = (df["total_spend"] > p99).sum()
df["total_spend"] = df["total_spend"].clip(upper=p99)
print(f"Capped {n_capped} spend outliers above ${p99:.2f}")

# Step 3d: Create new useful columns (feature engineering)
df["spend_per_visit"] = (df["total_spend"] / df["num_site_visits"]).round(2)
df["high_value"]      = (df["total_spend"] > df["total_spend"].quantile(0.75)).astype(int)

# Verify — should show 0 missing values now
print(f"\nMissing values after cleaning: {df.isnull().sum().sum()}")

# Save the clean data to a new file
df.to_csv("data/customer_data_clean.csv", index=False)
print("Clean data saved!")
# Step 3c: Handle outliers in total_spend
# Cap extreme values at the 99th percentile so they do not skew averages
p99 = df["total_spend"].quantile(0.99)
n_capped = (df["total_spend"] > p99).sum()
df["total_spend"] = df["total_spend"].clip(upper=p99)
print(f"Capped {n_capped} spend outliers above ${p99:.2f}")

# Step 3d: Create new useful columns (feature engineering)
df["spend_per_visit"] = (df["total_spend"] / df["num_site_visits"]).round(2)
df["high_value"]      = (df["total_spend"] > df["total_spend"].quantile(0.75)).astype(int)

# Verify — should show 0 missing values now
print(f"\nMissing values after cleaning: {df.isnull().sum().sum()}")

# Save the clean data to a new file
df.to_csv("data/customer_data_clean.csv", index=False)
print("Clean data saved!")
# ── Block 4: Core KPI Statistics ───────────────────────────────

print("=== OVERALL BUSINESS KPIS ===")
print(f"Total customers:      {len(df):,}")
print(f"Total revenue:       ${df['total_spend'].sum():,.2f}")
print(f"Average spend:       ${df['total_spend'].mean():,.2f}")
print(f"Overall churn rate:   {df['churned'].mean()*100:.1f}%")
print(f"Avg satisfaction:     {df['satisfaction_score'].mean():.2f} / 5")
print(f"Avg email open rate:  {df['email_open_rate'].mean()*100:.1f}%")

# ── Segment Analysis ────────────────────────────────────────────
print("\n=== BY CUSTOMER SEGMENT ===")
seg = df.groupby("customer_segment").agg(
    customers    = ("customer_id",        "count"),
    total_rev    = ("total_spend",        "sum"),
    avg_spend    = ("total_spend",        "mean"),
    churn_rate   = ("churned",            "mean"),
    avg_sat      = ("satisfaction_score", "mean"),
).round(2)
seg["revenue_%"] = (seg["total_rev"] / seg["total_rev"].sum() * 100).round(1)
print(seg.reindex(["Premium", "Standard", "Basic"]))

# ── Channel Analysis ────────────────────────────────────────────
print("\n=== BY ACQUISITION CHANNEL ===")
chan = df.groupby("acquisition_channel").agg(
    customers = ("customer_id", "count"),
    revenue   = ("total_spend", "sum"),
    avg_spend = ("total_spend", "mean"),
    churn_pct = ("churned",     "mean"),
).round(2)
print(chan.sort_values("revenue", ascending=False))
# ── Block 5: Create All 5 Charts ───────────────────────────────

# Set a consistent colour palette for all charts
BLUE   = "#1a6fbf"
TEAL   = "#0d7a5c"
AMBER  = "#c97c1a"
RED    = "#b83232"
PURPLE = "#534ab7"
BG     = "#f8f9fa"  # light grey background
# Make all charts have clean axes and consistent font
plt.rcParams.update({
    "axes.facecolor":   BG,
    "axes.spines.top":  False,
    "axes.spines.right": False,
    "axes.labelsize":   11,
    "axes.titlesize":   13,
    "axes.titleweight": "bold",
})

# ─── CHART 1: Revenue by Segment ──────────────────────────────
# Shows the revenue split — which segment is most valuable
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Customer Segment Analysis", fontsize=14, fontweight="bold")

seg_rev = df.groupby("customer_segment")["total_spend"].sum()
seg_rev = seg_rev.reindex(["Premium", "Standard", "Basic"])
colors  = [BLUE, TEAL, AMBER]

bars = ax1.bar(seg_rev.index, seg_rev.values, color=colors, width=0.55, edgecolor="white")
ax1.set_title("Total Revenue by Segment")
ax1.set_ylabel("Revenue ($)")
# Add value labels on top of each bar
for bar in bars:
    pct = bar.get_height() / seg_rev.sum() * 100
    ax1.text(bar.get_x() + bar.get_width()/2,
             bar.get_height() + 200,
             f"${bar.get_height():,.0f}\n({pct:.0f}%)",
             ha="center", va="bottom", fontsize=9, fontweight="bold")

seg_cnt = df["customer_segment"].value_counts().reindex(["Premium","Standard","Basic"])
ax2.pie(seg_cnt.values, labels=seg_cnt.index, colors=colors,
        autopct="%1.0f%%", startangle=90, wedgeprops={"edgecolor":"white","linewidth":2})
ax2.set_title("Customer Mix by Segment")

plt.tight_layout()
plt.savefig("charts/01_segment_revenue.png", dpi=150, bbox_inches="tight")
plt.close()  # Important: close each chart before making the next one
print("Chart 1 saved!")

# ─── CHART 2: Monthly Revenue Trend ───────────────────────────
# Shows seasonal patterns — when revenue peaks and dips
monthly = df.groupby("month")["total_spend"].sum().reset_index()
month_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

fig, ax = plt.subplots(figsize=(12, 5))
ax.bar(monthly["month"], monthly["total_spend"], color=BLUE, alpha=0.7,
       width=0.6, label="Monthly Revenue")
ax.plot(monthly["month"], monthly["total_spend"],
        color=BLUE, linewidth=2, marker="o", markersize=5)

# Add a trend line using linear regression
slope, intercept, r, p, _ = stats.linregress(monthly["month"], monthly["total_spend"])
trend = slope * monthly["month"] + intercept
ax.plot(monthly["month"], trend, "--", color=RED, linewidth=1.8,
        label=f"Trend line (slope={slope:+.0f}/month)")

ax.set_xticks(monthly["month"])
ax.set_xticklabels(month_labels)
ax.set_title("Monthly Revenue Trend — 2024")
ax.set_ylabel("Revenue ($)")
ax.legend()

plt.tight_layout()
plt.savefig("charts/02_monthly_trend.png", dpi=150, bbox_inches="tight")
plt.close()
print("Chart 2 saved!")

# ─── CHART 3: Acquisition Channel Performance ──────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Acquisition Channel Performance", fontsize=14, fontweight="bold")

chan_rev = df.groupby("acquisition_channel")["total_spend"].sum().sort_values()
ax1.barh(chan_rev.index, chan_rev.values, color=TEAL, edgecolor="white", height=0.6)
ax1.set_title("Revenue by Channel")
ax1.set_xlabel("Total Revenue ($)")
chan_churn = df.groupby("acquisition_channel")["churned"].mean() * 100
chan_churn = chan_churn.sort_values(ascending=False)
bar_cols   = [RED if v > 25 else AMBER if v > 18 else TEAL for v in chan_churn]
ax2.bar(chan_churn.index, chan_churn.values, color=bar_cols, edgecolor="white", width=0.55)
ax2.axhline(df["churned"].mean()*100, color="gray", linestyle="--", linewidth=1.5,
            label=f'Avg churn ({df["churned"].mean()*100:.1f}%)')
ax2.set_title("Churn Rate by Channel (%)")
ax2.set_ylabel("Churn Rate (%)")
ax2.tick_params(axis="x", rotation=15)
ax2.legend()

plt.tight_layout()
plt.savefig("charts/03_channel_churn.png", dpi=150, bbox_inches="tight")
plt.close()
print("Chart 3 saved!")

# ─── CHART 4: Churn Heatmap ────────────────────────────────────
import seaborn as sns

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Churn Risk Analysis", fontsize=14, fontweight="bold")

# Heatmap: churn rate by segment × region
pivot = df.pivot_table(values="churned", index="customer_segment",
                       columns="region", aggfunc="mean") * 100
sns.heatmap(pivot, ax=ax1, cmap="RdYlGn_r", annot=True, fmt=".1f",
            linewidths=0.5, cbar_kws={"label": "Churn %"})
ax1.set_title("Churn Rate: Segment × Region (%)")

# Bar chart: churn by segment
churn_seg = df.groupby("customer_segment")["churned"].mean() * 100
churn_seg = churn_seg.reindex(["Premium","Standard","Basic"])
ax2.bar(churn_seg.index, churn_seg.values, color=[TEAL, AMBER, RED],
        edgecolor="white", width=0.55)
ax2.axhline(df["churned"].mean()*100, color="gray", linestyle="--",
            label=f'Overall avg ({df["churned"].mean()*100:.1f}%)')
ax2.set_title("Churn Rate by Segment")
ax2.set_ylabel("Churn Rate (%)")
ax2.legend()
plt.tight_layout()
plt.savefig("charts/04_churn_analysis.png", dpi=150, bbox_inches="tight")
plt.close()
print("Chart 4 saved!")

# ─── CHART 5: Product Performance ─────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Product Performance", fontsize=14, fontweight="bold")

prod_rev = df.groupby("product_purchased")["total_spend"].sum().sort_values(ascending=False)
prod_sat = df.groupby("product_purchased")["satisfaction_score"].mean().reindex(prod_rev.index)
prod_colors = [BLUE, TEAL, AMBER, RED, PURPLE]

ax1.bar(prod_rev.index, prod_rev.values, color=prod_colors, edgecolor="white", width=0.6)
ax1.set_title("Revenue by Product")
ax1.set_ylabel("Revenue ($)")

ax2.bar(prod_sat.index, prod_sat.values, color=prod_colors, edgecolor="white", width=0.6)
ax2.axhline(df["satisfaction_score"].mean(), color="gray", linestyle="--",
            label=f'Overall avg ({df["satisfaction_score"].mean():.2f})')
ax2.set_title("Avg Satisfaction by Product")
ax2.set_ylabel("Satisfaction Score (1–5)")
ax2.set_ylim(0, 5.5)
ax2.legend()

plt.tight_layout()
plt.savefig("charts/05_product_performance.png", dpi=150, bbox_inches="tight")
plt.close()
print("Chart 5 saved!")

print("\nAll 5 charts saved to the charts/ folder!")
