
from pathlib import Path
import re

import pandas as pd

from src.product_spec_analysis import extract_processor_model


def diagnose_ryzen_processors(products_df):
    """Ryzen işlemci içeren ürün başlıklarını inceler."""

    records = []

    # Ryzen veya R5-7520U gibi kısa yazımları bul.
    processor_mention_pattern = r"\b(?:RYZEN|R[3579]\s*-?)"

    for _, row in products_df.iterrows():
        product_name = row["product_name"]

        if not isinstance(product_name, str):
            continue

        if not re.search(
            processor_mention_pattern,
            product_name.upper()
        ):
            continue

        extracted_model = extract_processor_model(product_name)

        if extracted_model is None:
            status = "İşlemci modeli çıkarılamadı"
        else:
            status = "Üretici kaynağından doğrulanmalı"

        records.append({
            "product_name": product_name,
            "extracted_processor": extracted_model,
            "review_status": status,
        })

    return pd.DataFrame(records)


def main():
    project_root = Path(__file__).resolve().parent.parent

    input_path = (
        project_root
        / "data"
        / "processed"
        / "trendyol_products.csv"
    )

    products_df = pd.read_csv(input_path)

    diagnostics = diagnose_ryzen_processors(products_df)

    print("\nRYZEN İŞLEMCİ ÇIKARIM TANILAMASI")
    print("=" * 100)

    print(f"İncelenen ürün sayısı: {len(diagnostics)}")

    print("\nÇIKARIM SONUÇLARI")
    print("=" * 100)

    print(diagnostics.to_string(index=False))

    print("\nİŞLEMCİ MODELİ DAĞILIMI")
    print("=" * 100)

    print(
        diagnostics["extracted_processor"]
        .value_counts(dropna=False)
        .to_string()
    )

    output_path = (
        project_root
        / "data"
        / "processed"
        / "processor_diagnostics.csv"
    )

    diagnostics.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nTanılama dosyası kaydedildi:")
    print(output_path)


if __name__ == "__main__":
    main()
