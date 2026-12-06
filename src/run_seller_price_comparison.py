
import json
from pathlib import Path

import pandas as pd

from src.price_analysis import compare_seller_prices


def main():
    # Veri klasörünün yolunu belirle.
    data_folder = Path("data/processed")

    # Ürün özelliklerini ve Trendyol ilan bilgilerini oku.
    specs = pd.read_csv(data_folder / "product_spec_review.csv")
    products = pd.read_csv(data_folder / "trendyol_products.csv")

    # Ürün özelliklerini ilan, satıcı, fiyat ve stok bilgileriyle birleştir.
    comparison_data = specs.merge(
        products[
            [
                "product_id",
                "listing_id",
                "merchant_id",
                "current_price",
                "is_sold_out",
            ]
        ],
        on="product_id",
        how="left",
        validate="one_to_one",
    )

    # Her teknik özellik için doğrulama durumunu ekle.
    verification_files = [
        ("processor_verification.csv", "processor_status"),
        ("ram_verification.csv", "ram_status"),
        ("ssd_verification.csv", "ssd_status"),
        ("screen_size_verification.csv", "screen_status"),
    ]

    for filename, status_column in verification_files:
        verification = pd.read_csv(data_folder / filename)

        verification = verification[
            ["product_name", "model_code", "verification_status"]
        ].rename(
            columns={"verification_status": status_column}
        )

        comparison_data = comparison_data.merge(
            verification,
            on=["product_name", "model_code"],
            how="left",
            validate="one_to_one",
        )

    # Satıcılar arasındaki fiyat karşılaştırmasını yap.
    result = compare_seller_prices(comparison_data)

    # Sonuç dosyasını kaydet.
    output_path = data_folder / "seller_price_comparison.csv"

    if not result.empty:
        # Satıcı detaylarını CSV içinde JSON biçiminde sakla.
        result["seller_price_details"] = result[
            "seller_price_details"
        ].apply(
            lambda value: json.dumps(value, ensure_ascii=False)
        )

    result.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nSATICI FİYAT KARŞILAŞTIRMASI TAMAMLANDI!")
    print(f"İncelenen ürün kaydı: {len(comparison_data)}")
    print(f"Karşılaştırılabilir ürün grubu: {len(result)}")

    if result.empty:
        print("Birden fazla satıcısı olan uygun ürün grubu bulunamadı.")
    else:
        print("\nKarşılaştırma sonuçları:")
        print(
            result[
                [
                    "brand",
                    "product_family",
                    "processor_model",
                    "ram_gb",
                    "ssd_gb",
                    "screen_size",
                    "seller_count",
                    "listing_count",
                    "lowest_price",
                    "highest_price",
                    "price_difference_percent",
                    "comparison_status",
                ]
            ].to_string(index=False)
        )

        print("\nKarşılaştırma durumları:")
        print(result["comparison_status"].value_counts().to_string())

    print(f"\nKaydedilen dosya: {output_path}")


if __name__ == "__main__":
    main()
