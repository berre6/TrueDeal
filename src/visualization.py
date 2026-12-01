
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# 1. VERİ SETİNİ YÜKLE
project_root = Path(__file__).resolve().parent.parent
data_path = project_root / "data" / "raw" / "price_history.csv"

df = pd.read_csv(data_path)

df["date"] = pd.to_datetime(df["date"])


# 2. LAPTOP X VERİLERİNİ SEÇ
laptop_data = df.loc[
    df["product"] == "Laptop X"
].copy()


# 3. ÇİZGİ GRAFİĞİ
plt.figure(figsize=(10, 5))

for seller in laptop_data["seller"].unique():

    seller_data = laptop_data.loc[
        laptop_data["seller"] == seller
    ]

    seller_data = seller_data.sort_values("date")

    plt.plot(
        seller_data["date"],
        seller_data["price"],
        marker="o",
        label=seller
    )

    for date, price in zip(
        seller_data["date"],
        seller_data["price"]
    ):
        plt.annotate(
            f"{price:,.0f} TL",
            (date, price),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center"
        )


plt.title("Laptop X - Satıcı Bazında Fiyat Geçmişi")
plt.xlabel("Tarih")
plt.ylabel("Fiyat (TL)")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# 4. HER SATICININ SON FİYATINI BUL
latest_prices = (
    laptop_data.sort_values("date")
    .groupby("seller")
    .tail(1)
)


# 5. BAR CHART
plt.figure(figsize=(8, 5))

plt.bar(
    latest_prices["seller"],
    latest_prices["price"]
)

for seller, price, date in zip(
    latest_prices["seller"],
    latest_prices["price"],
    latest_prices["date"]
):
    plt.annotate(
        f"{price:,.0f} TL\n{date.strftime('%d.%m.%Y')}",
        (seller, price),
        textcoords="offset points",
        xytext=(0, 5),
        ha="center"
    )

plt.title("Laptop X - Satıcıların Son Kaydedilen Fiyatları")
plt.xlabel("Satıcı")
plt.ylabel("Fiyat (TL)")
plt.grid(axis="y")
plt.tight_layout()
plt.show()


# 6. SELLER A FİYATLARINI SEÇ
seller_a_prices = laptop_data.loc[
    laptop_data["seller"] == "Seller A",
    "price"
]


# 7. HISTOGRAM
plt.figure(figsize=(8, 5))

plt.hist(
    seller_a_prices,
    bins=5,
    edgecolor="black"
)


# 8. HISTOGRAM'I DÜZENLE
plt.title("Laptop X - Seller A Fiyat Dağılımı")
plt.xlabel("Fiyat (TL)")
plt.ylabel("Kayıt Sayısı")

plt.grid(axis="y")
plt.tight_layout()

plt.show()
