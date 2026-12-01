
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import extract_screen_size


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)


def analyze_screen_size_quality():
    """Gerçek ürün verilerindeki ekran boyutu çıkarma başarısını inceler."""

    df = pd.read_csv(CSV_PATH)

    # Her ürün adından ekran boyutunu çıkar.
    df["screen_size"] = [
        extract_screen_size(name)
        for name in df["product_name"]
    ]

    total_products = len(df)
    matched_products = df["screen_size"].notna().sum()
    missing_products = df["screen_size"].isna().sum()

    print("EKRAN BOYUTU VERİ KALİTESİ")
    print("=" * 55)

    print(f"Toplam ürün: {total_products}")
    print(f"Ekran boyutu bulunan: {matched_products}")
    print(f"Ekran boyutu bulunamayan: {missing_products}")

    if total_products > 0:
        success_rate = matched_products / total_products * 100
        print(f"Başarı oranı: %{success_rate:.2f}")

    print("\nEKRAN BOYUTU DAĞILIMI")
    print("=" * 55)

    print(
        df["screen_size"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print("\nEKRAN BOYUTU BULUNAMAYAN ÜRÜNLER")
    print("=" * 55)

    missing_names = df.loc[
        df["screen_size"].isna(),
        "product_name"
    ]

    if missing_names.empty:
        print("Eksik ürün bulunamadı.")
    else:
        for index, name in enumerate(missing_names, start=1):
            print(f"{index}. {name}")


if __name__ == "__main__":
    analyze_screen_size_quality()
