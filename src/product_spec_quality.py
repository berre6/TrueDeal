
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

SPEC_COLUMNS = {
    "product_family": "Ürün ailesi",
    "model_code": "Model kodu",
    "processor_model": "İşlemci",
    "ram_gb": "RAM",
    "ssd_gb": "SSD",
    "screen_size": "Ekran boyutu",
    "configuration_key": "Yapılandırma anahtarı",
}


def analyze_spec_quality(specs_df):
    """Ürün özelliklerinin veri kapsama oranlarını hesaplar."""

    total_products = len(specs_df)

    quality_records = []

    for column, label in SPEC_COLUMNS.items():
        available_count = specs_df[column].notna().sum()
        missing_count = total_products - available_count

        coverage_rate = (
            available_count / total_products * 100
            if total_products > 0
            else 0
        )

        quality_records.append(
            {
                "feature": label,
                "available": available_count,
                "missing": missing_count,
                "coverage_rate": round(coverage_rate, 2),
            }
        )

    return pd.DataFrame(quality_records)


def print_missing_products(specs_df):
    """Eksik özellikleri bulunan ürünleri listeler."""

    for column, label in SPEC_COLUMNS.items():
        missing_products = specs_df[specs_df[column].isna()]

        print(f"\n{label.upper()} BİLGİSİ EKSİK ÜRÜNLER")
        print("-" * 55)

        if missing_products.empty:
            print("Eksik ürün bulunamadı.")
            continue

        for _, product in missing_products.iterrows():
            print(f"- {product['product_name']}")


def main():
    """Ürün özellikleri veri kalitesi raporunu oluşturur."""

    raw_df = pd.read_csv(CSV_PATH)

    specs_df = analyze_product_specs(raw_df)

    quality_df = analyze_spec_quality(specs_df)

    print("\nÜRÜN ÖZELLİKLERİ VERİ KALİTESİ RAPORU")
    print("=" * 55)

    print(f"Toplam ürün: {len(specs_df)}")

    print("\nÖZELLİK KAPSAMA ORANLARI")
    print("=" * 55)

    print(quality_df.to_string(index=False))

    print_missing_products(specs_df)

    print("\nGENEL EŞLEŞTİRME DURUMU")
    print("=" * 55)

    matched_count = specs_df["configuration_key"].notna().sum()
    unmatched_count = len(specs_df) - matched_count

    print(f"Eşleştirme anahtarı oluşturulan: {matched_count}")
    print(f"Eşleştirme anahtarı oluşturulamayan: {unmatched_count}")


if __name__ == "__main__":
    main()
