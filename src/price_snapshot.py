
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

SNAPSHOT_CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "price_snapshots.csv"
)

SNAPSHOT_COLUMNS = [
    "source",
    "product_id",
    "listing_id",
    "merchant_id",
    "observed_at",
    "current_price",
    "original_price",
    "discounted_price",
    "is_sold_out",
]

SNAPSHOT_KEY_COLUMNS = [
    "source",
    "listing_id",
    "merchant_id",
    "observed_at",
]


def _validate_observed_at(observed_at):
    """
    Fiyat gözlemlerinin tarih bilgilerinin geçerliliğini kontrol eder.
    """

    missing_observed_at = (
        observed_at.isna()
        | observed_at.astype("string").str.strip().eq("")
    )

    if missing_observed_at.any():
        raise ValueError(
            "Fiyat gözlemlerinde observed_at değeri eksik olamaz."
        )

    parsed_dates = pd.to_datetime(
        observed_at,
        format="ISO8601",
        errors="coerce",
        utc=True
    )

    if parsed_dates.isna().any():
        raise ValueError(
            "Geçersiz observed_at tarih değeri bulundu."
        )


def create_price_snapshots(products_df):
    """
    Ürün tablosundan fiyat gözlemi kayıtlarını oluşturur.
    Her satır bir ilanın belirli zamandaki fiyatını temsil eder.
    """

    if not isinstance(products_df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    missing_columns = [
        column
        for column in SNAPSHOT_COLUMNS
        if column not in products_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Eksik sütunlar: {missing_columns}"
        )

    snapshots_df = products_df.reindex(
        columns=SNAPSHOT_COLUMNS
    ).copy()

    _validate_observed_at(snapshots_df["observed_at"])

    return snapshots_df


def remove_duplicate_snapshots(snapshots_df):
    """
    Aynı ilan ve gözlem zamanına ait mükerrer kayıtları ayıklar.
    Son gelen geçerli kaydı korur.
    Kimlik bilgileri eksik kayıtları silmez.
    """

    valid_key_mask = snapshots_df[
        SNAPSHOT_KEY_COLUMNS
    ].notna().all(axis=1)

    valid_records = snapshots_df.loc[valid_key_mask]

    duplicate_indices = valid_records.index[
        valid_records.duplicated(
            subset=SNAPSHOT_KEY_COLUMNS,
            keep="last"
        )
    ]

    return snapshots_df.drop(index=duplicate_indices)


def save_price_snapshots(
    snapshots_df,
    output_path=SNAPSHOT_CSV_PATH
):
    """
    Yeni fiyat gözlemlerini mevcut CSV dosyasına ekler.
    Mükerrer gözlemlerde son gelen kaydı korur.
    """

    if not isinstance(snapshots_df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    if list(snapshots_df.columns) != SNAPSHOT_COLUMNS:
        raise ValueError(
            "Snapshot sütunları beklenen yapıda değil."
        )

    # Kaydedilecek yeni kayıtların gözlem zamanlarını doğrula.
    _validate_observed_at(snapshots_df["observed_at"])

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists():
        existing_df = pd.read_csv(output_path)

        if set(existing_df.columns) != set(SNAPSHOT_COLUMNS):
            missing_columns = [
                column
                for column in SNAPSHOT_COLUMNS
                if column not in existing_df.columns
            ]

            unexpected_columns = [
                column
                for column in existing_df.columns
                if column not in SNAPSHOT_COLUMNS
            ]

            raise ValueError(
                "Mevcut snapshot dosyasının sütun yapısı geçersiz. "
                f"Eksik sütunlar: {missing_columns}. "
                f"Beklenmeyen sütunlar: {unexpected_columns}."
            )

        existing_df = existing_df.reindex(
            columns=SNAPSHOT_COLUMNS
        )

        snapshots_df = pd.concat(
            [existing_df, snapshots_df],
            ignore_index=True
        )

        # Mevcut dosyadaki kayıtları da kontrol et.
        _validate_observed_at(snapshots_df["observed_at"])

    snapshots_df = remove_duplicate_snapshots(snapshots_df)

    snapshots_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    return snapshots_df
