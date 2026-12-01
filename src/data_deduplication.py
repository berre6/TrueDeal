
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)

CLEANED_CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products_deduplicated.csv"
)


def _get_listing_id_series(df, listing_column):
    """İlan kimliklerini karşılaştırmaya uygun biçime dönüştürür."""

    return df[listing_column].astype("string").str.strip()


def analyze_duplicate_listings(df, listing_column="listing_id"):
    """
    İlan kimliğine göre tekrar kayıtları tespit eder.

    Kayıtları silmez veya kaynak DataFrame'i değiştirmez.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    if listing_column not in df.columns:
        raise ValueError(
            f"'{listing_column}' sütunu DataFrame içerisinde bulunamadı."
        )

    normalized_ids = _get_listing_id_series(df, listing_column)

    missing_id_mask = (
        normalized_ids.isna()
        | normalized_ids.eq("")
    )

    valid_ids = normalized_ids.mask(missing_id_mask)

    duplicate_mask = (
        valid_ids.notna()
        & valid_ids.duplicated(keep=False)
    )

    extra_duplicate_mask = (
        valid_ids.notna()
        & valid_ids.duplicated(keep="first")
    )

    unique_mask = (
        valid_ids.notna()
        & ~duplicate_mask
    )

    duplicate_rows = df.loc[duplicate_mask].copy()
    missing_id_rows = df.loc[missing_id_mask].copy()
    unique_rows = df.loc[unique_mask].copy()

    summary = {
        "total_rows": len(df),
        "unique_listing_ids": int(valid_ids.nunique()),
        "duplicate_groups": int(
            valid_ids.loc[duplicate_mask].nunique()
        ),
        "duplicate_rows": len(duplicate_rows),
        "extra_duplicate_rows": int(extra_duplicate_mask.sum()),
        "unique_rows": len(unique_rows),
        "missing_listing_ids": len(missing_id_rows),
    }

    return {
        "summary": summary,
        "duplicate_rows": duplicate_rows,
        "unique_rows": unique_rows,
        "missing_id_rows": missing_id_rows,
    }


def clean_duplicate_listings(df, listing_column="listing_id"):
    """
    Tekrar ilanları kaldırır, kimliği eksik kayıtları korur.

    Her ilan kimliği için ilk kayıt korunur.
    Kaynak DataFrame değiştirilmez.
    """

    analysis = analyze_duplicate_listings(
        df,
        listing_column=listing_column
    )

    normalized_ids = _get_listing_id_series(df, listing_column)

    missing_id_mask = (
        normalized_ids.isna()
        | normalized_ids.eq("")
    )

    valid_ids = normalized_ids.mask(missing_id_mask)

    # İlk ilan kaydını ve kimliği eksik tüm kayıtları koru.
    keep_mask = (
        missing_id_mask
        | ~valid_ids.duplicated(keep="first")
    )

    cleaned_df = df.loc[keep_mask].copy()

    removed_rows = len(df) - len(cleaned_df)

    return {
        "cleaned_df": cleaned_df,
        "removed_rows": removed_rows,
        "kept_rows": len(cleaned_df),
        "analysis": analysis,
    }


def save_cleaned_listings(df, output_path=CLEANED_CSV_PATH):
    """Temizlenmiş ilanları ayrı bir CSV dosyasına kaydeder."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Kaydedilecek veri bir Pandas DataFrame olmalıdır.")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    return output_path


def main():
    """İlanları analiz eder, tekrarları temizler ve CSV olarak kaydeder."""

    if not DEFAULT_CSV_PATH.exists():
        raise FileNotFoundError(
            f"CSV dosyası bulunamadı: {DEFAULT_CSV_PATH}"
        )

    df = pd.read_csv(DEFAULT_CSV_PATH)

    result = clean_duplicate_listings(df)

    print("\nTEKRAR İLAN ANALİZİ")
    print("=" * 50)

    for key, value in result["analysis"]["summary"].items():
        print(f"{key}: {value}")

    print("\nTEMİZLEME SONUCU")
    print("=" * 50)
    print(f"Korunan kayıt: {result['kept_rows']}")
    print(f"Kaldırılan tekrar: {result['removed_rows']}")

    output_path = save_cleaned_listings(result["cleaned_df"])

    print(f"\nTemizlenmiş veri kaydedildi: {output_path}")


if __name__ == "__main__":
    main()
