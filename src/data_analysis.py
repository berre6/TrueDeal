
import pandas as pd
from pathlib import Path


# 1. VERİ SETİNİ YÜKLE
project_root = Path(__file__).resolve().parent.parent
data_path = project_root / "data" / "raw" / "price_history.csv"

df = pd.read_csv(data_path)

df["date"] = pd.to_datetime(df["date"])
df["price"] = pd.to_numeric(df["price"], errors="coerce")


# 2. TARİHE GÖRE SIRALA
df = df.sort_values(
    by=["product", "seller", "date"]
).copy()


# 3. FİYAT DEĞİŞİMLERİNİ HESAPLA
grouped_prices = df.groupby(["product", "seller"])["price"]

df["price_change"] = grouped_prices.diff()

previous_prices = grouped_prices.shift(1)

df["percentage_change"] = (
    df["price_change"] / previous_prices * 100
)


# 4. FİYAT HAREKETLERİNİ SINIFLANDIR
df["price_movement"] = pd.NA

df.loc[
    df["price_change"] > 0,
    "price_movement"
] = "Fiyat arttı"

df.loc[
    df["price_change"] < 0,
    "price_movement"
] = "Fiyat düştü"

df.loc[
    df["price_change"] == 0,
    "price_movement"
] = "Fiyat değişmedi"


# 5. ÜRÜN VE SATICI BAZINDA TARİHSEL FİYAT ÖZETİ
price_summary = (
    df.groupby(["product", "seller"])
    .agg(
        historical_minimum=("price", "min"),
        historical_maximum=("price", "max"),
        average_price=("price", "mean"),
        latest_recorded_price=("price", "last"),
        latest_date=("date", "last"),
        record_count=("price", "count")
    )
    .reset_index()
)


# 6. TARİHSEL MİNİMUM VE ORTALAMA KARŞILAŞTIRMASI
price_summary["difference_from_minimum"] = (
    price_summary["latest_recorded_price"]
    - price_summary["historical_minimum"]
)

price_summary["percentage_above_minimum"] = (
    price_summary["difference_from_minimum"]
    / price_summary["historical_minimum"]
    * 100
)

price_summary["percentage_below_average"] = (
    (price_summary["average_price"]
     - price_summary["latest_recorded_price"])
    / price_summary["average_price"]
    * 100
)


# 7. VERİ YETERLİLİĞİNİ SINIFLANDIR
price_summary["data_quality"] = "Yetersiz veri"

price_summary.loc[
    price_summary["record_count"].between(3, 4),
    "data_quality"
] = "Sınırlı veri"

price_summary.loc[
    price_summary["record_count"] >= 5,
    "data_quality"
] = "Daha güçlü veri"


# 8. HER SATICININ SON FİYATINI BUL
latest_prices = (
    df.groupby(["product", "seller"])
    .tail(1)
    .copy()
)


# 9. HER ÜRÜNÜN EN UCUZ SATICISINI BUL
cheapest_sellers = latest_prices.loc[
    latest_prices.groupby("product")["price"].idxmin()
].copy()


# 10. SATICILAR ARASINDA FİYAT FARKINI HESAPLA
price_comparison = (
    latest_prices.groupby("product")["price"]
    .agg(
        cheapest_price="min",
        most_expensive_price="max"
    )
)

price_comparison["price_difference"] = (
    price_comparison["most_expensive_price"]
    - price_comparison["cheapest_price"]
)

price_comparison["difference_percentage"] = (
    price_comparison["price_difference"]
    / price_comparison["cheapest_price"]
    * 100
)


# 11. SONUÇLARI GÖSTER
print("FİYAT HAREKETLERİ")

print(
    df[
        [
            "product",
            "seller",
            "date",
            "price",
            "percentage_change",
            "price_movement"
        ]
    ].to_string(index=False)
)


print("\nTARİHSEL FİYAT ANALİZİ")

print(
    price_summary.round(2).to_string(index=False)
)


print("\nHER ÜRÜNÜN EN UCUZ SATICISI")

print(
    cheapest_sellers[
        ["product", "seller", "date", "price"]
    ].to_string(index=False)
)


print("\nSATICILAR ARASI FİYAT FARKI")

print(
    price_comparison.round(2).to_string()
)
