
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import analyze_product_specs


def main():
    """Gerçek ürünlerin teknik özelliklerini analiz edip inceleme dosyasına kaydeder."""

    # Projenin ana dizinini bul.
    project_root = Path(__file__).resolve().parent.parent

    # İşlenmiş ürün verilerini oku.
    input_path = (
        project_root
        / "data"
        / "processed"
        / "trendyol_products.csv"
    )

    products_df = pd.read_csv(input_path)

    # Ürün özelliklerini çıkar ve referanslarla doğrula.
    specs_df = analyze_product_specs(products_df)

    # İnceleme dosyasına kaydedilecek sütunları belirle.
    review_columns = [
        "product_id",
        "product_name",
        "brand",
        "product_family",
        "model_code",
        "processor_model",
        "verified_processor",
        "processor_status",
        "ram_gb",
        "verified_ram_gb",
        "ram_gb_status",
        "ssd_gb",
        "verified_ssd_gb",
        "ssd_gb_status",
        "screen_size",
        "verified_screen_size",
        "screen_size_status",
        "listing_configuration_key",
        "reference_configuration_key",
    ]

    review_df = specs_df[review_columns].copy()

    # Sonuçları terminalde göster.
    print("\nGERÇEK VERİ ÜRÜN ÖZELLİĞİ VE DOĞRULAMA RAPORU")
    print("=" * 110)

    print(f"Toplam ürün: {len(review_df)}")
    print(f"Model kodu bulunan: {review_df['model_code'].notna().sum()}")
    print(f"İşlemci doğrulanan: {review_df['processor_status'].isin(['verified_manufacturer', 'verified_secondary']).sum()}")
    print(f"RAM doğrulanan: {review_df['ram_gb_status'].isin(['verified_manufacturer', 'verified_secondary']).sum()}")
    print(f"SSD doğrulanan: {review_df['ssd_gb_status'].isin(['verified_manufacturer', 'verified_secondary']).sum()}")
    print(f"Ekran boyutu doğrulanan: {review_df['screen_size_status'].isin(['verified_manufacturer', 'verified_secondary']).sum()}")
    print(
        "İlan konfigürasyon anahtarı oluşturulan: "
        f"{review_df['listing_configuration_key'].notna().sum()}"
    )
    print(
        "Referans konfigürasyon anahtarı oluşturulan: "
        f"{review_df['reference_configuration_key'].notna().sum()}"
    )

    # İnceleme dosyasının konumunu belirle.
    output_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    # İnceleme tablosunu CSV olarak kaydet.
    review_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nİnceleme dosyası kaydedildi:")
    print(output_path)


if __name__ == "__main__":
    main()
