
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)


def extract_model_codes(product_name):
    """Ürün adından Lenovo model kodu adaylarını çıkarır."""

    if not isinstance(product_name, str):
        return []

    normalized_name = product_name.upper()

    pattern = r"(?<![A-Z0-9])(?:82|83)[A-Z0-9]{8,11}(?![A-Z0-9])"

    return re.findall(pattern, normalized_name)


def analyze_model_codes(df):
    """Ürünlerdeki model kodu adaylarını inceler."""

    results = []

    for _, row in df.iterrows():
        model_codes = extract_model_codes(row["product_name"])

        for code in model_codes:
            results.append({
                "model_code": code,
                "product_id": row["product_id"],
                "listing_id": row["listing_id"],
                "product_name": row["product_name"],
                "merchant_id": row["merchant_id"],
                "current_price": row["current_price"],
                "discounted_price": row["discounted_price"],
                "is_sold_out": row["is_sold_out"]
            })

    return pd.DataFrame(results)


def analyze_repeated_codes(code_df):
    """Tekrarlanan model kodlarının ilan istatistiklerini hesaplar."""

    repeated_counts = code_df["model_code"].value_counts()

    repeated_codes = repeated_counts[
        repeated_counts > 1
    ].index

    repeated_df = code_df[
        code_df["model_code"].isin(repeated_codes)
    ].copy()

    summary = (
        repeated_df
        .groupby("model_code")
        .agg(
            listing_count=("listing_id", "nunique"),
            unique_product_ids=("product_id", "nunique"),
            unique_sellers=("merchant_id", "nunique"),
            minimum_price=("current_price", "min"),
            maximum_price=("current_price", "max")
        )
        .reset_index()
    )

    return repeated_df, summary


def main():
    """Tekrarlanan model kodlarının ilan ve fiyat detaylarını gösterir."""

    df = pd.read_csv(CSV_PATH)

    code_df = analyze_model_codes(df)

    if code_df.empty:
        print("Model kodu adayı bulunamadı.")
        return

    repeated_df, summary = analyze_repeated_codes(code_df)

    print("TEKRAR EDEN MODEL KODLARI - ÖZET")
    print("=" * 70)
    print(summary.to_string(index=False))

    print("\nİLAN VE FİYAT DETAYLARI")
    print("=" * 70)

    columns = [
        "model_code",
        "product_id",
        "listing_id",
        "merchant_id",
        "current_price",
        "discounted_price",
        "is_sold_out",
        "product_name"
    ]

    print(
        repeated_df[columns]
        .sort_values(["model_code", "merchant_id"])
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
