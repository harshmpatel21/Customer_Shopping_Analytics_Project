"""
Customer Shopping Behavior Analytics — Python analysis.

Generates summary tables and chart images for all six analyses:
    1. Customer segmentation
    2. Product preferences
    3. Seasonal sales trends
    4. Repeat purchase behavior
    5. Top categories
    6. Average order value

Outputs:
    - charts/*.png  (visualizations)
    - data/summary_*.csv  (aggregated tables, used by the Excel build)
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

# ---- consistent styling ----
plt.rcParams.update({
    "figure.figsize": (10, 6),
    "figure.dpi": 110,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "font.family": "DejaVu Sans",
    "font.size": 11,
})
PALETTE = ["#1f6feb", "#2da44e", "#bf8700", "#cf222e", "#8250df", "#0969da"]

df = pd.read_csv(DATA / "shopping_behavior.csv")
df.columns = (df.columns.str.lower()
              .str.replace(r"[^\w\s]", "", regex=True)
              .str.replace(r"\s+", "_", regex=True))
for col in ["subscription_status", "discount_applied", "promo_code_used"]:
    df[col] = (df[col] == "Yes").astype(int)

print(f"Loaded {len(df):,} rows, {df.shape[1]} columns")
print(f"Total revenue in dataset: ${df['purchase_amount_usd'].sum():,}")
print(f"Overall AOV: ${df['purchase_amount_usd'].mean():.2f}")
print()


# =============================================================================
# 1. CUSTOMER SEGMENTATION
# =============================================================================
print("=" * 70)
print("1. CUSTOMER SEGMENTATION")
print("=" * 70)

age_bins = [-1, 24, 34, 44, 54, 64, 200]
age_labels = ["Under 25", "25-34", "35-44", "45-54", "55-64", "65+"]
df["age_band"] = pd.cut(df["age"], bins=age_bins, labels=age_labels)

seg = df.groupby("age_band", observed=True).agg(
    customers=("customer_id", "count"),
    avg_spend=("purchase_amount_usd", "mean"),
    total_revenue=("purchase_amount_usd", "sum"),
    avg_prior_purchases=("previous_purchases", "mean"),
    subscribers=("subscription_status", "sum"),
).round(2)
print(seg)
seg.to_csv(DATA / "summary_segments.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
seg["customers"].plot(kind="bar", ax=axes[0], color=PALETTE[0], edgecolor="white")
axes[0].set_title("Customers by Age Band", fontweight="bold")
axes[0].set_ylabel("Customers")
axes[0].set_xlabel("")
axes[0].tick_params(axis="x", rotation=0)

seg["avg_spend"].plot(kind="bar", ax=axes[1], color=PALETTE[1], edgecolor="white")
axes[1].set_title("Average Spend by Age Band", fontweight="bold")
axes[1].set_ylabel("Avg Spend ($)")
axes[1].set_xlabel("")
axes[1].tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.savefig(CHARTS / "01_segmentation_age.png", bbox_inches="tight")
plt.close()

# Subscriber comparison
sub = df.groupby("subscription_status").agg(
    customers=("customer_id", "count"),
    avg_order_value=("purchase_amount_usd", "mean"),
    avg_prior_purchases=("previous_purchases", "mean"),
    total_revenue=("purchase_amount_usd", "sum"),
).round(2)
sub.index = ["Non-subscriber", "Subscriber"]
print("\nSubscriber comparison:")
print(sub)
sub.to_csv(DATA / "summary_subscribers.csv")


# =============================================================================
# 2. PRODUCT PREFERENCES
# =============================================================================
print("\n" + "=" * 70)
print("2. PRODUCT PREFERENCES")
print("=" * 70)

top_items = (df.groupby(["item_purchased", "category"])
             .agg(units_sold=("customer_id", "count"),
                  revenue=("purchase_amount_usd", "sum"),
                  avg_price=("purchase_amount_usd", "mean"))
             .round(2)
             .sort_values("units_sold", ascending=False))
print("\nTop 10 items:")
print(top_items.head(10))
top_items.to_csv(DATA / "summary_products.csv")

fig, ax = plt.subplots(figsize=(10, 6))
top10 = top_items.head(10).reset_index()
ax.barh(top10["item_purchased"][::-1], top10["units_sold"][::-1], color=PALETTE[0])
ax.set_title("Top 10 Items by Units Sold", fontweight="bold")
ax.set_xlabel("Units Sold")
plt.tight_layout()
plt.savefig(CHARTS / "02_top_items.png", bbox_inches="tight")
plt.close()


# =============================================================================
# 3. SEASONAL SALES TRENDS
# =============================================================================
print("\n" + "=" * 70)
print("3. SEASONAL SALES TRENDS")
print("=" * 70)

season_order = ["Spring", "Summer", "Fall", "Winter"]
season = (df.groupby("season")
          .agg(orders=("customer_id", "count"),
               revenue=("purchase_amount_usd", "sum"),
               avg_order_value=("purchase_amount_usd", "mean"))
          .round(2)
          .reindex(season_order))
print(season)
season.to_csv(DATA / "summary_seasons.csv")

# Season x category for stacked bar
sc = (df.groupby(["season", "category"])["purchase_amount_usd"].sum()
      .unstack(fill_value=0).reindex(season_order))
sc.to_csv(DATA / "summary_season_category.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
season["revenue"].plot(kind="bar", ax=axes[0], color=PALETTE[2], edgecolor="white")
axes[0].set_title("Revenue by Season", fontweight="bold")
axes[0].set_ylabel("Revenue ($)")
axes[0].set_xlabel("")
axes[0].tick_params(axis="x", rotation=0)

sc.plot(kind="bar", stacked=True, ax=axes[1], color=PALETTE[:4], edgecolor="white")
axes[1].set_title("Revenue by Season × Category", fontweight="bold")
axes[1].set_ylabel("Revenue ($)")
axes[1].set_xlabel("")
axes[1].tick_params(axis="x", rotation=0)
axes[1].legend(title="Category", loc="upper right", frameon=False)
plt.tight_layout()
plt.savefig(CHARTS / "03_seasonal_trends.png", bbox_inches="tight")
plt.close()


# =============================================================================
# 4. REPEAT PURCHASE BEHAVIOR
# =============================================================================
print("\n" + "=" * 70)
print("4. REPEAT PURCHASE BEHAVIOR")
print("=" * 70)

loyalty_bins = [-1, 0, 10, 25, 40, 1000]
loyalty_labels = ["New (0)", "Low (1-10)", "Medium (11-25)", "High (26-40)", "VIP (40+)"]
df["loyalty_tier"] = pd.cut(df["previous_purchases"], bins=loyalty_bins, labels=loyalty_labels)

loyalty = df.groupby("loyalty_tier", observed=True).agg(
    customers=("customer_id", "count"),
    avg_spend=("purchase_amount_usd", "mean"),
    total_revenue=("purchase_amount_usd", "sum"),
).round(2)
print(loyalty)
loyalty.to_csv(DATA / "summary_loyalty.csv")

freq = df.groupby("frequency_of_purchases").agg(
    customers=("customer_id", "count"),
    avg_prior_purchases=("previous_purchases", "mean"),
    avg_spend=("purchase_amount_usd", "mean"),
).round(2).sort_values("avg_prior_purchases", ascending=False)
print("\nBy stated purchase frequency:")
print(freq)
freq.to_csv(DATA / "summary_frequency.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
loyalty["customers"].plot(kind="bar", ax=axes[0], color=PALETTE[3], edgecolor="white")
axes[0].set_title("Customers by Loyalty Tier", fontweight="bold")
axes[0].set_ylabel("Customers")
axes[0].set_xlabel("")
axes[0].tick_params(axis="x", rotation=15)

axes[1].hist(df["previous_purchases"], bins=25, color=PALETTE[4], edgecolor="white")
axes[1].set_title("Distribution of Previous Purchases", fontweight="bold")
axes[1].set_xlabel("Previous Purchases")
axes[1].set_ylabel("Customers")
plt.tight_layout()
plt.savefig(CHARTS / "04_repeat_behavior.png", bbox_inches="tight")
plt.close()


# =============================================================================
# 5. TOP CATEGORIES
# =============================================================================
print("\n" + "=" * 70)
print("5. TOP CATEGORIES")
print("=" * 70)

cat = (df.groupby("category")
       .agg(orders=("customer_id", "count"),
            revenue=("purchase_amount_usd", "sum"),
            aov=("purchase_amount_usd", "mean"))
       .round(2)
       .sort_values("revenue", ascending=False))
cat["revenue_share_pct"] = (100 * cat["revenue"] / cat["revenue"].sum()).round(1)
print(cat)
cat.to_csv(DATA / "summary_categories.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].pie(cat["revenue"], labels=cat.index,
            autopct="%1.1f%%", colors=PALETTE[:4], startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 2})
axes[0].set_title("Revenue Share by Category", fontweight="bold")

cat["aov"].plot(kind="bar", ax=axes[1], color=PALETTE[5], edgecolor="white")
axes[1].set_title("AOV by Category", fontweight="bold")
axes[1].set_ylabel("AOV ($)")
axes[1].set_xlabel("")
axes[1].tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.savefig(CHARTS / "05_categories.png", bbox_inches="tight")
plt.close()


# =============================================================================
# 6. AVERAGE ORDER VALUE (deeper cuts)
# =============================================================================
print("\n" + "=" * 70)
print("6. AVERAGE ORDER VALUE")
print("=" * 70)
print(f"Overall AOV: ${df['purchase_amount_usd'].mean():.2f}")
print(f"Range: ${df['purchase_amount_usd'].min()} – ${df['purchase_amount_usd'].max()}")

aov_disc = df.groupby("discount_applied")["purchase_amount_usd"].agg(["mean", "count"]).round(2)
aov_disc.index = ["No discount", "Discount used"]
aov_disc.columns = ["aov", "orders"]
print("\nAOV by discount usage:")
print(aov_disc)
aov_disc.to_csv(DATA / "summary_aov_discount.csv")

aov_pay = df.groupby("payment_method")["purchase_amount_usd"].agg(["mean", "count"]).round(2)
aov_pay.columns = ["aov", "orders"]
aov_pay = aov_pay.sort_values("aov", ascending=False)
print("\nAOV by payment method:")
print(aov_pay)
aov_pay.to_csv(DATA / "summary_aov_payment.csv")

aov_ship = df.groupby("shipping_type")["purchase_amount_usd"].agg(["mean", "count"]).round(2)
aov_ship.columns = ["aov", "orders"]
aov_ship = aov_ship.sort_values("aov", ascending=False)
print("\nAOV by shipping type:")
print(aov_ship)
aov_ship.to_csv(DATA / "summary_aov_shipping.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
aov_pay["aov"].plot(kind="barh", ax=axes[0], color=PALETTE[0])
axes[0].set_title("AOV by Payment Method", fontweight="bold")
axes[0].set_xlabel("AOV ($)")

aov_ship["aov"].plot(kind="barh", ax=axes[1], color=PALETTE[1])
axes[1].set_title("AOV by Shipping Type", fontweight="bold")
axes[1].set_xlabel("AOV ($)")
plt.tight_layout()
plt.savefig(CHARTS / "06_aov_breakdown.png", bbox_inches="tight")
plt.close()


# =============================================================================
# Headline KPIs (used by Excel dashboard)
# =============================================================================
kpi = pd.DataFrame({
    "metric": [
        "Total Customers",
        "Total Revenue",
        "Average Order Value",
        "Subscriber Rate",
        "Discount Usage Rate",
        "Avg Review Rating",
        "Avg Previous Purchases",
    ],
    "value": [
        f"{len(df):,}",
        f"${df['purchase_amount_usd'].sum():,}",
        f"${df['purchase_amount_usd'].mean():.2f}",
        f"{100*df['subscription_status'].mean():.1f}%",
        f"{100*df['discount_applied'].mean():.1f}%",
        f"{df['review_rating'].mean():.2f}",
        f"{df['previous_purchases'].mean():.1f}",
    ],
})
kpi.to_csv(DATA / "summary_kpis.csv", index=False)
print("\n" + "=" * 70)
print("HEADLINE KPIs")
print("=" * 70)
print(kpi.to_string(index=False))

print(f"\n✓ Analysis complete. {len(list(CHARTS.glob('*.png')))} charts saved to {CHARTS}")
