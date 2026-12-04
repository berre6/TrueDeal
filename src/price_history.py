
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

    history = history.sort_values(
        grouping_columns + ["observed_at"]
    ).copy()

    grouped_prices = history.groupby(
        grouping_columns
    )["current_price"]

    history["previous_price"] = grouped_prices.shift(1)

    history["price_difference"] = (
        history["current_price"] - history["previous_price"]
    )

    history["price_change_percent"] = (
        history["price_difference"]
        .div(history["previous_price"])
        .where(history["previous_price"] != 0)
        * 100
    )

    return history
