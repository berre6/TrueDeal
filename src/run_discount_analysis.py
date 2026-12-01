
from pathlib import Path
import pandas as pd

from src.price_analysis import analyze_advertised_discounts

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "discount_analysis.csv"
)


def main():
    products = pd.read_csv(INPUT_PATH)

    results = analyze_advertised_discounts(products)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print("İNDİRİM ANALİZİ TAMAMLANDI!")
    print(f"\nToplam ürün: {len(results)}")

    print("\nİNDİRİM DURUMLARI:")
    print(results["discount_status"].value_counts(dropna=False))

    print("\nHESAPLANAN İNDİRİMLER:")
    print(
        results[
            results["discount_status"] == "price_reduction_claimed"
        ][
            ["product_name", "original_price", "current_price",
             "discount_amount", "discount_percentage"]
        ].to_string(index=False)
    )

    print(f"\nSonuç dosyası: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
