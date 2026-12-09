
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
    """Fiyat gözlemlerinin tarih bilgilerinin geçerliliğini kontrol eder."""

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
        utc=True,
    )

    if parsed_dates.isna().any():
        raise ValueError(
            "Geçersiz observed_at tarih değeri bulundu."
        )


def create_price_snapshots(products_df):
    """Ürün tablosundan fiyat gözlemi kayıtlarını oluşturur."""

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


def _prepare_snapshot_keys(snapshots_df):
    """Karşılaştırma için kimlikleri ve zamanları standartlaştırır."""

    comparison_df = snapshots_df.copy()

    identity_columns = [
        "source",
        "listing_id",
        "merchant_id",
    ]

    for column in identity_columns:
        comparison_df[column] = (
            comparison_df[column].astype("string")
        )

    comparison_df["observed_at"] = pd.to_datetime(
        comparison_df["observed_at"],
        format="ISO8601",
        errors="coerce",
        utc=True,
    )

    return comparison_df


def _validate_snapshot_conflicts(snapshots_df):
    """Aynı gözlem anahtarındaki çelişkili fiyatları reddeder."""

    comparison_df = _prepare_snapshot_keys(snapshots_df)

    valid_identity_mask = comparison_df[
        SNAPSHOT_KEY_COLUMNS
    ].notna().all(axis=1)

    valid_records = comparison_df.loc[valid_identity_mask].copy()

    valid_records["current_price"] = pd.to_numeric(
        valid_records["current_price"],
        errors="coerce",
    )

    conflicting_prices = (
        valid_records
        .groupby(SNAPSHOT_KEY_COLUMNS)["current_price"]
        .nunique(dropna=False)
    )

    if (conflicting_prices > 1).any():
        raise ValueError(
            "Aynı gözlem anahtarında farklı fiyatlar bulundu."
        )


def remove_duplicate_snapshots(snapshots_df):
    """
    Aynı ilan, satıcı ve gözlem zamanına ait tekrarları ayıklar.
    Çelişkili fiyatları silmek yerine hata üretir.
    Kimlik bilgileri eksik kayıtları korur.
    """

    _validate_snapshot_conflicts(snapshots_df)

    comparison_df = _prepare_snapshot_keys(snapshots_df)

    comparison_key_columns = [
        "source",
        "listing_id",
        "merchant_id",
        "observed_at",
    ]

    valid_key_mask = comparison_df[
        comparison_key_columns
    ].notna().all(axis=1)

    valid_records = comparison_df.loc[valid_key_mask]

    duplicate_indices = valid_records.index[
        valid_records.duplicated(
            subset=comparison_key_columns,
            keep="last",
        )
    ]

    return snapshots_df.drop(index=duplicate_indices)


def save_price_snapshots(
    snapshots_df,
    output_path=SNAPSHOT_CSV_PATH,
):
    """Yeni fiyat gözlemlerini mevcut CSV dosyasına ekler."""

    if not isinstance(snapshots_df, pd.DataFrame):
        raise TypeError("Girdi bir Pandas DataFrame olmalıdır.")

    if list(snapshots_df.columns) != SNAPSHOT_COLUMNS:
        raise ValueError(
            "Snapshot sütunları beklenen yapıda değil."
        )

    _validate_observed_at(snapshots_df["observed_at"])

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.exists():
        existing_df = pd.read_csv(
            output_path,
            dtype={
                "source": "string",
                "listing_id": "string",
                "merchant_id": "string",
            },
        )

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

        _validate_observed_at(existing_df["observed_at"])

        snapshots_df = pd.concat(
            [existing_df, snapshots_df],
            ignore_index=True,
        )

    # Çelişkili kayıt kontrolü ve tekilleştirme,
    # dosyaya yazma işleminden önce gerçekleştirilir.
    snapshots_df = remove_duplicate_snapshots(snapshots_df)

    snapshots_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    return snapshots_df
