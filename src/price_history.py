
import pandas as pd


def calculate_price_history(snapshots):
    """
    Her ilanın belirli bir satıcıdaki zaman içindeki fiyat değişimini hesaplar.
    """

    required_columns = {
        "source",
        "listing_id",
        "merchant_id",
        "observed_at",
        "current_price",
    }

    missing_columns = required_columns - set(snapshots.columns)

    if missing_columns:
        raise ValueError(
            f"Eksik sütunlar: {sorted(missing_columns)}"
        )

    history = snapshots.copy()

    history["observed_at"] = pd.to_datetime(
        history["observed_at"],
        errors="coerce",
        utc=True
    )

    history["current_price"] = pd.to_numeric(
        history["current_price"],
        errors="coerce"
    )

    if history["observed_at"].isna().any():
        raise ValueError("Geçersiz gözlem tarihi bulundu.")

    grouping_columns = [
        "source",
        "listing_id",
        "merchant_id",
    ]

    snapshot_key_columns = grouping_columns + ["observed_at"]

    valid_identity_mask = history[
        grouping_columns
    ].notna().all(axis=1)

    duplicate_mask = (
        history.duplicated(
            subset=snapshot_key_columns,
            keep=False
        )
        & valid_identity_mask
    )

    duplicate_records = history.loc[duplicate_mask]

    conflicting_prices = (
        duplicate_records
        .groupby(snapshot_key_columns)["current_price"]
        .nunique(dropna=False)
    )

    if (conflicting_prices > 1).any():
        raise ValueError(
            "Aynı gözlem zamanında farklı fiyatlar bulundu."
        )

    history = history.loc[
        ~(
            history.duplicated(
                subset=snapshot_key_columns,
                keep="first"
            )
            & valid_identity_mask
        )
    ].copy()

    history = history.sort_values(
        grouping_columns + ["observed_at"]
    ).copy()

    # Her ilan ve satıcı için son geçerli fiyatı takip et.
    history["_last_valid_price"] = (
        history.groupby(grouping_columns)["current_price"]
        .ffill()
    )

    grouped_prices = history.groupby(grouping_columns)

    history["previous_price"] = (
        grouped_prices["_last_valid_price"].shift(1)
    )

    history["price_difference"] = (
        history["current_price"] - history["previous_price"]
    )

    history["price_change_percent"] = (
        history["price_difference"]
        .div(history["previous_price"])
        .where(history["previous_price"] != 0)
        * 100
    )

    # Ardışık gözlem tarihleri arasındaki süreyi gün cinsinden hesapla.
    time_difference = grouped_prices["observed_at"].diff()

    history["days_since_previous_observation"] = (
        time_difference.dt.total_seconds() / 86400
    )

    # Yardımcı hesaplama sütununu sonuçtan çıkar.
    history = history.drop(columns=["_last_valid_price"])

    return history
