
from pathlib import Path
import re

import pandas as pd

from src.product_spec_analysis import extract_model_codes


def find_candidate_codes(product_name):
    """
    Ürün başlığındaki Lenovo kodu olabilecek
    kesintisiz alfanümerik dizileri bulur.

    Bu fonksiyon yalnızca adayları gösterir;
    bulunan her dizinin kesin model kodu olduğunu garanti etmez.
    """
    pattern = r"(?<![A-Z0-9])(?:82|83)[A-Z0-9]{6,12}(?![A-Z0-9])"

    return re.findall(pattern, str(product_name).upper())


def diagnose_model_codes(products_df):
    records = []

    for _, row in products_df.iterrows():
        product_name = row["product_name"]

        current_codes = extract_model_codes(product_name)
        candidate_codes = find_candidate_codes(product_name)

        records.append({
            "product_name": product_name,
            "candidate_codes": ", ".join(candidate_codes),
            "current_extracted_codes": ", ".join(current_codes),
            "codes_differ": candidate_codes != current_codes,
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

    diagnostics = diagnose_model_codes(products_df)

    differences = diagnostics[
        diagnostics["codes_differ"]
    ]

    print("\nMODEL KODU ÇIKARIM TANILAMASI")
    print("=" * 100)

    print(f"Toplam ürün: {len(diagnostics)}")
    print(f"Farklılık bulunan ürün: {len(differences)}")

    if differences.empty:
        print("\nAday kodlarla mevcut çıkarım arasında fark bulunmadı.")
    else:
        print("\nİNCELENMESİ GEREKEN ÜRÜNLER")
        print("=" * 100)

        print(
            differences.to_string(index=False)
        )

    output_path = (
        project_root
        / "data"
        / "processed"
        / "model_code_diagnostics.csv"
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
