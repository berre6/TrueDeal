
from pathlib import Path

import pandas as pd

from src.screen_size_reference import SCREEN_SIZE_REFERENCES


def main():
    """Gerçek ürün verilerinden ekran boyutu referans adaylarını çıkarır."""

    project_root = Path(__file__).resolve().parent.parent

    input_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    specs_df = pd.read_csv(input_path)

    specs_df["screen_size"] = pd.to_numeric(
        specs_df["screen_size"],
        errors="coerce",
    )

    candidates_df = specs_df.dropna(
        subset=["model_code", "screen_size"]
    ).copy()

    print("\nEKRAN BOYUTU REFERANS ADAYLARI")
    print("=" * 100)

    print(f"Toplam ürün kaydı: {len(specs_df)}")
    print(
        f"Ekran boyutu çıkarılan kayıt: {len(candidates_df)}"
    )

    print("\nMEVCUT REFERANS DIŞINDAKİ MODELLER")
    print("=" * 100)

    new_candidate_count = 0

    for model_code, group in candidates_df.groupby(
        "model_code",
        sort=True,
    ):
        if model_code in SCREEN_SIZE_REFERENCES:
            continue

        screen_sizes = sorted(
            group["screen_size"].unique().tolist()
        )

        product_names = (
            group["product_name"]
            .dropna()
            .drop_duplicates()
            .tolist()
        )

        print(f"\nModel kodu: {model_code}")
        print(f"Çıkarılan ekran boyutu: {screen_sizes} inç")
        print(f"İlan sayısı: {len(group)}")

        for product_name in product_names:
            print(f"Ürün: {product_name}")

        new_candidate_count += 1

    print("\nÖZET")
    print("=" * 100)
    print(
        "Yeni referans adayı model sayısı: "
        f"{new_candidate_count}"
    )
    print(
        "Mevcut referans model sayısı: "
        f"{len(SCREEN_SIZE_REFERENCES)}"
    )


if __name__ == "__main__":
    main()
