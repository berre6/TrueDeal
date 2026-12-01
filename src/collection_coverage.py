
from pathlib import Path

import pandas as pd

from src.collection_config import COLLECTION_QUERIES


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "all_products.csv"
)


def analyze_collection_coverage(df):
    """
    Yapılandırılmış markalar ile toplanmış markaları karşılaştırır.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    if "brand" not in df.columns:
        raise ValueError("DataFrame içerisinde brand sütunu bulunamadı.")

    configured_brands = list(COLLECTION_QUERIES.keys())

    # Marka isimlerini ortak bir biçime dönüştür.
    normalized_brands = (
        df["brand"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # Normalleştirilmiş marka isimlerinin sayılarını hesapla.
    collected_brand_counts = normalized_brands.value_counts()

    brand_counts = {}

    for brand in configured_brands:
        brand_key = brand.upper()

        brand_counts[brand] = int(
            collected_brand_counts.get(brand_key, 0)
        )

    missing_brands = [
        brand.upper()
        for brand, count in brand_counts.items()
        if count == 0
    ]

    total_queries = sum(
        len(queries)
        for queries in COLLECTION_QUERIES.values()
    )

    report = {
        "configured_brand_count": len(configured_brands),
        "configured_query_count": total_queries,
        "collected_brand_count": sum(
            count > 0
            for count in brand_counts.values()
        ),
        "missing_brands": missing_brands,
        "brand_counts": brand_counts,
        "total_products": len(df)
    }

    return report


def main():
    df = pd.read_csv(DATA_PATH)

    report = analyze_collection_coverage(df)

    print("\nKOLEKSİYON KAPSAMI RAPORU")
    print("=" * 60)

    print(f"Yapılandırılmış marka: {report['configured_brand_count']}")
    print(f"Yapılandırılmış arama sorgusu: {report['configured_query_count']}")
    print(f"Verisi bulunan marka: {report['collected_brand_count']}")
    print(f"Toplam ürün: {report['total_products']}")

    print("\nMARKA BAZINDA ÜRÜN SAYILARI")

    for brand, count in report["brand_counts"].items():
        print(f"{brand}: {count}")

    print("\nHENÜZ VERİSİ TOPLANMAYAN MARKALAR")
    print(report["missing_brands"])


if __name__ == "__main__":
    main()
