"""Retail Sales Analysis: clean -> KPIs -> trends -> RFM segments -> SQL checks."""
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ 1. LOAD
raw = pd.read_csv("data/raw_orders.csv")
print(f"Raw rows: {len(raw):,}")

# ---------------------------------------------------------------- 2. CLEAN
df = raw.copy()
before = len(df)
df = df.drop_duplicates(subset="order_id")
dupes = before - len(df)

df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True)
df["region"] = df["region"].str.strip().str.title()
df["payment_method"] = df["payment_method"].fillna("Unknown")

# quantity: fill with median per product; unit_price: fill with median price per product
df["quantity"] = df["quantity"].fillna(df.groupby("product")["quantity"].transform("median"))
df["unit_price"] = df["unit_price"].fillna(df.groupby("product")["unit_price"].transform("median"))

bad_delivery = (df["delivery_days"] < 0).sum()
df.loc[df["delivery_days"] < 0, "delivery_days"] = pd.NA
df["delivery_days"] = df["delivery_days"].astype("Float64")

df["revenue"] = (df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)).round(2)
df["month"] = df["order_date"].dt.to_period("M").astype(str)
df["year"] = df["order_date"].dt.year

print(f"Removed {dupes} duplicate orders, fixed {bad_delivery} invalid delivery values")
df.to_csv("outputs/cleaned_orders.csv", index=False)

# ------------------------------------------------------------------ 3. KPIs
total_rev = df["revenue"].sum()
orders = df["order_id"].nunique()
aov = total_rev / orders
customers = df["customer_id"].nunique()
repeat_rate = (df.groupby("customer_id")["order_id"].nunique() > 1).mean()

monthly = df.groupby("month")["revenue"].sum()
mom = monthly.pct_change() * 100
by_cat = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
disc = df.groupby("discount_pct").agg(orders=("order_id", "count"), avg_qty=("quantity", "mean"), revenue=("revenue", "sum"))
yoy = df.groupby("year")["revenue"].sum()

lines = [
    f"Total revenue        : Rs {total_rev:,.0f}",
    f"Total orders         : {orders:,}",
    f"Average order value  : Rs {aov:,.0f}",
    f"Unique customers     : {customers:,}",
    f"Repeat customer rate : {repeat_rate:.1%}",
    f"Top category         : {by_cat.index[0]} ({by_cat.iloc[0] / total_rev:.1%} of revenue)",
    f"Top region           : {by_region.index[0]} ({by_region.iloc[0] / total_rev:.1%} of revenue)",
    f"Best month           : {monthly.idxmax()} (Rs {monthly.max():,.0f})",
    f"Revenue growth 2023->2024: {(yoy.get(2024, 0) / yoy.get(2023, 1) - 1):.1%}",
    f"Avg delivery days    : {df['delivery_days'].astype(float).mean():.1f}",
]
open("outputs/kpi_summary.txt", "w").write("\n".join(lines))
print("\n".join(lines))

# --------------------------------------------------------------- 4. CHARTS
plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(11, 4))
monthly.plot(ax=ax, marker="o", color="#1B6CA8")
ax.set_title("Monthly Revenue Trend"); ax.set_ylabel("Revenue (Rs)"); ax.set_xlabel("")
plt.xticks(rotation=60); plt.tight_layout(); plt.savefig("outputs/charts/monthly_revenue.png", dpi=120); plt.close()

by_cat.plot(kind="barh", color="#1B6CA8", figsize=(7, 4)).invert_yaxis()
plt.title("Revenue by Category"); plt.xlabel("Revenue (Rs)"); plt.tight_layout()
plt.savefig("outputs/charts/revenue_by_category.png", dpi=120); plt.close()

by_region.plot(kind="bar", color="#1B6CA8", figsize=(6, 4))
plt.title("Revenue by Region"); plt.xticks(rotation=0); plt.tight_layout()
plt.savefig("outputs/charts/revenue_by_region.png", dpi=120); plt.close()

# ----------------------------------------------------- 5. RFM SEGMENTATION
snap = df["order_date"].max() + pd.Timedelta(days=1)
rfm = df.groupby("customer_id").agg(
    recency=("order_date", lambda s: (snap - s.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum"),
)
rfm["R"] = pd.qcut(rfm["recency"], 4, labels=[4, 3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M"] = pd.qcut(rfm["monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
rfm["score"] = rfm["R"] + rfm["F"] + rfm["M"]

def segment(s):
    if s >= 10: return "Champions"
    if s >= 8:  return "Loyal"
    if s >= 6:  return "Potential"
    if s >= 4:  return "At Risk"
    return "Lost"

rfm["segment"] = rfm["score"].apply(segment)
seg = rfm.groupby("segment").agg(customers=("monetary", "size"), revenue=("monetary", "sum")).sort_values("revenue", ascending=False)
seg["revenue_share_%"] = (seg["revenue"] / seg["revenue"].sum() * 100).round(1)
print("\nRFM segments:\n", seg)
rfm.to_csv("outputs/rfm_segments.csv")
seg["customers"].plot(kind="bar", color="#1B6CA8", figsize=(7, 4))
plt.title("Customers per RFM Segment"); plt.xticks(rotation=0); plt.tight_layout()
plt.savefig("outputs/charts/rfm_segments.png", dpi=120); plt.close()

# ------------------------------------------------------- 6. SQL QUERIES
con = sqlite3.connect(":memory:")
df.assign(order_date=df["order_date"].dt.strftime("%Y-%m-%d")).to_sql("orders", con, index=False)
sql_text = open("sql/queries.sql").read()
for block in [b.strip() for b in sql_text.split(";") if b.strip()]:
    title = block.splitlines()[0].lstrip("- ").strip()
    print(f"\n[SQL] {title}")
    print(pd.read_sql_query(block, con).head(8).to_string(index=False))
