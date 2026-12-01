
from pathlib import Path

import pandas as pd


# Proje yolları
PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = PROJECT_ROOT / "data" / "processed" / "trendyol_products.csv"


def load_products(file_path):
    """İşlenmiş ürün CSV dosyasını yükler."""

    df = pd.read_csv(file_path)

    return df


def assess_data_quality(df):
    """Ürün verilerinin kalite kontrollerini gerçekleştirir."""

    # Tekrarlanan kayıtlar
    duplicate_products = df["product_id"].duplicated().sum()
    duplicate_listings = df["listing_id"].duplicated().sum()

    # Farklı ürün, ilan ve satıcı sayıları
    unique_products = df["product_id"].nunique()
    unique_listings = df["listing_id"].nunique()
    unique_sellers = df["merchant_id"].nunique()

    # Eksik değerler
    missing_values = df.isna().sum()

    # Fiyat alanlarını sayısal formata dönüştür
    current_prices = pd.to_numeric(
        df["current_price"],
        errors="coerce"
    )

    discounted_prices = pd.to_numeric(
        df["discounted_price"],
        errors="coerce"
    )

    # Geçersiz fiyat kontrolleri
    invalid_current_prices = (
        current_prices.isna() | (current_prices <= 0)
    ).sum()

    invalid_discounted_prices = (
        discounted_prices.isna() | (discounted_prices <= 0)
    ).sum()

    # Stokta olmayan ürünler
    sold_out_count = df["is_sold_out"].sum()

    # Satıcı başına ilan sayısı
    seller_listing_counts = df["merchant_id"].value_counts()

    # Veri toplama zamanları
    fetch_time_count = df["fetched_at"].nunique()

    results = {
        "total_rows": len(df),
        "unique_products": unique_products,
        "unique_listings": unique_listings,
        "unique_sellers": unique_sellers,
        "duplicate_products": duplicate_products,
        "duplicate_listings": duplicate_listings,
        "invalid_current_prices": invalid_current_prices,
        "invalid_discounted_prices": invalid_discounted_prices,
        "sold_out_count": sold_out_count,
        "fetch_time_count": fetch_time_count,
        "missing_values": missing_values,
        "seller_listing_counts": seller_listing_counts
    }

    return results


def print_quality_report(results):
    """Veri kalitesi sonuçlarını ekrana yazdırır."""

    print("TRUEDEAL - VERİ KALİTESİ RAPORU")
    print("=" * 45)

    print(f"Toplam kayıt: {results['total_rows']}")
    print(f"Farklı ürün ID sayısı: {results['unique_products']}")
    print(f"Farklı ilan ID sayısı: {results['unique_listings']}")
    print(f"Farklı satıcı sayısı: {results['unique_sellers']}")

    print("\nTEKRAR KONTROLÜ")
    print(f"Tekrarlanan product_id: {results['duplicate_products']}")
    print(f"Tekrarlanan listing_id: {results['duplicate_listings']}")

    print("\nFİYAT KONTROLÜ")
    print(f"Geçersiz current_price: {results['invalid_current_prices']}")
    print(f"Geçersiz discounted_price: {results['invalid_discounted_prices']}")

    print("\nSTOK KONTROLÜ")
    print(f"Stokta olmayan ürün: {results['sold_out_count']}")

    print("\nVERİ TOPLAMA KONTROLÜ")
    print(f"Farklı veri toplama zamanı: {results['fetch_time_count']}")

    print("\nEKSİK DEĞERLER")
    print(results["missing_values"].to_string())

    print("\nSATICI BAŞINA İLAN SAYISI")
    print(results["seller_listing_counts"].to_string())


def main():
    """Verileri yükler ve kalite raporunu oluşturur."""

    df = load_products(CSV_PATH)

    results = assess_data_quality(df)

    print_quality_report(results)


if __name__ == "__main__":
    main()
