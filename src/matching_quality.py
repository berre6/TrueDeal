
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import analyze_product_specs


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)


def create_seller_prices(specs_df):
    """Aynı konfigürasyondaki ilanları satıcı bazında özetler."""

    valid_specs = specs_df.dropna(
        subset=[
            "listing_configuration_key",
            "merchant_id",
            "current_price"
        ]
    ).copy()

    seller_prices = (
        valid_specs
        .groupby(
            [
                "listing_configuration_key",
                "merchant_id"
            ]
        )
        .agg(
            listing_count=("listing_id", "nunique"),
            seller_price=("current_price", "min")
        )
        .reset_index()
    )

    return seller_prices


def analyze_matching_quality(seller_prices):
    """Konfigürasyon bazında satıcı ve fiyat karşılaştırması yapar."""

    summary = (
        seller_prices
        .groupby("listing_configuration_key")
        .agg(
            unique_sellers=("merchant_id", "nunique"),
            minimum_price=("seller_price", "min"),
            maximum_price=("seller_price", "max"),
            minimum_listing_count=("listing_count", "min")
        )
        .reset_index()
    )

    summary["price_spread"] = (
        summary["maximum_price"]
        - summary["minimum_price"]
    )

    summary["price_spread_percentage"] = (
        summary["price_spread"]
        / summary["minimum_price"]
        * 100
    )

    summary["comparison_eligible"] = (
        summary["unique_sellers"] >= 2
    )

    return summary


def main():
    """İlan konfigürasyonlarının eşleştirme kalitesini raporlar."""

    df = pd.read_csv(CSV_PATH)

    specs_df = analyze_product_specs(df)

    seller_prices = create_seller_prices(specs_df)

    summary = analyze_matching_quality(seller_prices)

    print("SATICI BAZINDA FİYAT KARŞILAŞTIRMASI")
    print("=" * 100)

    print(seller_prices.to_string(index=False))

    print("\nKONFİGÜRASYON EŞLEŞTİRME KALİTESİ")
    print("=" * 100)

    print(summary.to_string(index=False))

    print("\nGENEL ÖZET")
    print("=" * 100)

    print(f"Toplam ürün: {len(specs_df)}")
    print(f"Eşleştirilen satıcı-konfigürasyon kaydı: {len(seller_prices)}")

    if not summary.empty:
        print(
            "Birden fazla satıcıya sahip konfigürasyon:",
            summary["comparison_eligible"].sum()
        )

        print(
            "Karşılaştırmaya uygun konfigürasyon oranı: "
            f"{summary['comparison_eligible'].mean() * 100:.2f}%"
        )
    else:
        print("Henüz karşılaştırılabilir konfigürasyon bulunamadı.")


if __name__ == "__main__":
    main()
