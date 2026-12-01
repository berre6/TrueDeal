
from pathlib import Path

import pandas as pd

from src.ram_reference import RAM_REFERENCES


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "product_spec_review.csv"
)


def main():
    """RAM referansı eklemek için aday model kodlarını listeler."""

    specs_df = pd.read_csv(CSV_PATH)

    candidates = (
        specs_df[
            specs_df["model_code"].notna()
        ][
            ["model_code", "ram_gb", "product_name"]
        ]
        .drop_duplicates(subset="model_code")
        .sort_values("model_code")
        .copy()
    )

    candidates["reference_available"] = (
        candidates["model_code"].isin(RAM_REFERENCES)
    )

    print("\nRAM REFERANS ADAYLARI")
    print("=" * 110)

    print(
        candidates[
            [
                "model_code",
                "ram_gb",
                "reference_available",
                "product_name",
            ]
        ].to_string(index=False)
    )

    print("\nÖZET")
    print("=" * 110)

    print(f"Farklı model kodu: {len(candidates)}")

    print(
        "Referansı bulunan model kodu:",
        candidates["reference_available"].sum()
    )

    print(
        "Referansı bulunmayan model kodu:",
        (~candidates["reference_available"]).sum()
    )


if __name__ == "__main__":
    main()
