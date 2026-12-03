"""Creates a messy, realistic retail orders dataset (practice data).
Swap this out for a real Kaggle dataset later; analysis.py works on the same columns."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
N = 6000
catalog = {
    "Electronics": [("Headphones", 1800), ("Smartwatch", 4500), ("Power Bank", 1200), ("Speaker", 2500)],
    "Fashion":     [("T-Shirt", 600), ("Jeans", 1500), ("Sneakers", 2800), ("Jacket", 3200)],
    "Home":        [("Lamp", 900), ("Cushion Set", 700), ("Wall Clock", 850), ("Organizer", 500)],
    "Beauty":      [("Face Wash", 350), ("Perfume", 1900), ("Moisturizer", 650), ("Lipstick", 450)],
    "Grocery":     [("Dry Fruits", 800), ("Tea Pack", 300), ("Olive Oil", 950), ("Snack Box", 400)],
}
regions = ["North", "South", "East", "West"]
pay = ["UPI", "Credit Card", "Debit Card", "COD", "Net Banking"]

# seasonality: more orders in Oct-Dec
days = pd.date_range("2023-01-01", "2024-12-31")
w = np.where(days.month.isin([10, 11, 12]), 2.0, 1.0)
dates = rng.choice(days, size=N, p=w / w.sum())

rows = []
for i in range(N):
    cat = rng.choice(list(catalog))
    prod, price = catalog[cat][rng.integers(0, 4)]
    rows.append({
        "order_id": f"ORD{100000 + i}",
        "order_date": pd.Timestamp(dates[i]),
        "customer_id": f"CUST{rng.integers(1, 801):04d}",
        "region": rng.choice(regions, p=[.3, .25, .2, .25]),
        "category": cat, "product": prod,
        "quantity": int(rng.integers(1, 5)),
        "unit_price": round(price * rng.uniform(0.9, 1.1), 2),
        "discount_pct": int(rng.choice([0, 5, 10, 15, 20], p=[.4, .2, .2, .1, .1])),
        "payment_method": rng.choice(pay, p=[.4, .2, .15, .15, .1]),
        "delivery_days": int(rng.integers(1, 10)),
    })
df = pd.DataFrame(rows)

# ---- inject realistic mess ----
fmt = rng.choice(["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"], size=N)
df["order_date"] = [d.strftime(f) for d, f in zip(df["order_date"], fmt)]
df.loc[rng.choice(N, 120, replace=False), "quantity"] = np.nan
df.loc[rng.choice(N, 80, replace=False), "unit_price"] = np.nan
df.loc[rng.choice(N, 150, replace=False), "payment_method"] = None
idx = rng.choice(N, 500, replace=False)
df.loc[idx, "region"] = df.loc[idx, "region"].str.lower()
idx = rng.choice(N, 300, replace=False)
df.loc[idx, "region"] = " " + df.loc[idx, "region"] + " "
df.loc[rng.choice(N, 40, replace=False), "delivery_days"] = -1   # bad values
df = pd.concat([df, df.sample(100, random_state=1)], ignore_index=True)  # duplicates

df.to_csv("data/raw_orders.csv", index=False)
print("Saved data/raw_orders.csv", df.shape)
