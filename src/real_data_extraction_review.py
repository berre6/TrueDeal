
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import analyze_product_specs


def main():
    # Projenin ana dizinini bul
    project_root = Path(__file__).resolve().parent.parent

    # İşlenmiş ürün verilerini oku
    input_path = (
        project_root
        / "data"
        / "processed"
        / "trendyol_products.csv"
    )

    products_df = pd.read_csv(input_path)

    # Mevcut çıkarım fonksiyonlarını gerçek ürünlere uygula
    specs_df = analyze_product_specs(products_df)

    # İncelenecek sütunları belirle
    review_columns = [
        "product_id",
        "product_name",
        "brand",
        "product_family",
        "model_code",
        "processor_model",
        "ram_gb",
        "ssd_gb",
        "screen_size",
        "configuration_key",
    ]

    review_df = specs_df[review_columns].copy()

    # Sonuçları terminalde göster
    print("\nGERÇEK VERİ ÜRÜN ÖZELLİĞİ ÇIKARIM RAPORU")
    print("=" * 100)

    print(f"Toplam ürün: {len(review_df)}")
    print(f"Ürün ailesi bulunan: {review_df['product_family'].notna().sum()}")
    print(f"Model kodu bulunan: {review_df['model_code'].notna().sum()}")
    print(f"İşlemci bulunan: {review_df['processor_model'].notna().sum()}")
    print(f"RAM bulunan: {review_df['ram_gb'].notna().sum()}")
    print(f"SSD bulunan: {review_df['ssd_gb'].notna().sum()}")
    print(f"Ekran boyutu bulunan: {review_df['screen_size'].notna().sum()}")
    print(
        "Konfigürasyon anahtarı oluşturulan: "
        f"{review_df['configuration_key'].notna().sum()}"
    )

    print("\nÜRÜN BAZINDA ÇIKARIMLAR")
    print("=" * 100)

    print(
        review_df[
            [
                "product_name",
                "product_family",
                "model_code",
                "processor_model",
                "ram_gb",
                "ssd_gb",
                "screen_size",
            ]
        ].to_string(index=False)
    )

    # İnceleme tablosunu CSV olarak kaydet
    output_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    review_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nİnceleme dosyası kaydedildi:")
    print(output_path)


if __name__ == "__main__":
    main()
