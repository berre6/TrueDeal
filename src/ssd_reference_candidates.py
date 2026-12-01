
from pathlib import Path

import pandas as pd

from src.ssd_reference import SSD_REFERENCES


def main():
    """Gerçek ürün verilerinden SSD referans adaylarını çıkarır."""

    project_root = Path(__file__).resolve().parent.parent

    input_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    specs_df = pd.read_csv(input_path)

    # SSD kapasitesini sayısal formata dönüştür.
    specs_df["ssd_gb"] = pd.to_numeric(
        specs_df["ssd_gb"],
        errors="coerce",
    )

    # Model kodu veya SSD kapasitesi eksik kayıtları çıkar.
    candidates_df = specs_df.dropna(
        subset=["model_code", "ssd_gb"]
    ).copy()

    print("\nSSD REFERANS ADAYLARI")
    print("=" * 100)

    print(f"Toplam ürün kaydı: {len(specs_df)}")
    print(f"SSD kapasitesi çıkarılan kayıt: {len(candidates_df)}")

    print("\nMEVCUT REFERANS DIŞINDAKİ MODELLER")
    print("=" * 100)

    new_candidate_count = 0

    for model_code, group in candidates_df.groupby(
        "model_code",
        sort=True,
    ):
        if model_code in SSD_REFERENCES:
            continue

        capacities = sorted(
            group["ssd_gb"].astype(int).unique().tolist()
        )

        product_names = (
            group["product_name"]
            .dropna()
            .drop_duplicates()
            .tolist()
        )

        print(f"\nModel kodu: {model_code}")
        print(f"Çıkarılan SSD kapasitesi: {capacities} GB")
        print(f"İlan sayısı: {len(group)}")

        for product_name in product_names:
            print(f"Ürün: {product_name}")

        new_candidate_count += 1

    print("\nÖZET")
    print("=" * 100)
    print(f"Yeni referans adayı model sayısı: {new_candidate_count}")
    print(f"Mevcut referans model sayısı: {len(SSD_REFERENCES)}")


if __name__ == "__main__":
    main()
