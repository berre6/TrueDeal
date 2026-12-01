
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "all_products.csv"
)


def generate_quality_report(df):
    """
    Ürün DataFrame'i için veri kalite özeti oluşturur.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    required_columns = ["source", "brand", "listing_id"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Gerekli sütun bulunamadı: {column}")

    # Eksik değer sayılarını hesapla.
    missing_values = df.isna().sum()

    # Kaynak ve ilan numarası bulunan kayıtları seç.
    valid_key_mask = (
        df["source"].notna()
        & df["listing_id"].notna()
    )

    valid_records = df.loc[valid_key_mask]

    # Aynı kaynak ve ilan numarasına sahip kayıtları bul.
    duplicate_mask = valid_records.duplicated(
        subset=["source", "listing_id"],
        keep="first"
    )

    # Marka ve kaynak dağılımlarını hesapla.
    source_counts = df["source"].value_counts(dropna=False)
    brand_counts = df["brand"].value_counts(dropna=False)

    report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "unique_sources": df["source"].nunique(),
        "unique_brands": df["brand"].nunique(),
        "unique_listing_ids": valid_records["listing_id"].nunique(),
        "missing_source": int(df["source"].isna().sum()),
        "missing_listing_id": int(df["listing_id"].isna().sum()),
        "duplicate_listing_rows": int(duplicate_mask.sum()),
        "missing_values": missing_values,
        "source_counts": source_counts,
        "brand_counts": brand_counts
    }

    return report


def main():
    df = pd.read_csv(DATA_PATH)

    report = generate_quality_report(df)

    print("\nVERİ KALİTE RAPORU")
    print("=" * 60)

    print(f"Toplam kayıt: {report['total_rows']}")
    print(f"Toplam sütun: {report['total_columns']}")
    print(f"Farklı pazaryeri: {report['unique_sources']}")
    print(f"Farklı marka: {report['unique_brands']}")
    print(f"Benzersiz ilan numarası: {report['unique_listing_ids']}")
    print(f"Eksik kaynak: {report['missing_source']}")
    print(f"Eksik ilan numarası: {report['missing_listing_id']}")
    print(f"Ekstra mükerrer ilan: {report['duplicate_listing_rows']}")

    print("\nPAZARYERİ DAĞILIMI")
    print(report["source_counts"])

    print("\nMARKA DAĞILIMI")
    print(report["brand_counts"])

    print("\nSÜTUNLARA GÖRE EKSİK DEĞERLER")
    print(report["missing_values"])


if __name__ == "__main__":
    main()
