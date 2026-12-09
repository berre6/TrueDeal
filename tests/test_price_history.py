import pandas as pd
import pytest

from src.price_history import calculate_price_history


def test_calculate_price_history():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 32000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(result["previous_price"].iloc[0])
    assert result["previous_price"].iloc[1] == 35000
    assert result["price_difference"].iloc[1] == -1000
    assert round(result["price_change_percent"].iloc[1], 2) == -2.86
    assert result["previous_price"].iloc[2] == 34000
    assert result["price_difference"].iloc[2] == -2000
    assert round(result["price_change_percent"].iloc[2], 2) == -5.88


def test_zero_previous_price():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 0,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 1000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(result["price_change_percent"].iloc[1])


def test_invalid_price_becomes_nan():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": "geçersiz",
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(result["current_price"].iloc[0])


def test_missing_listing_id_does_not_group_records():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["previous_price"].isna().all()


def test_missing_merchant_id_does_not_group_records():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["previous_price"].isna().all()


def test_different_merchants_have_separate_price_histories():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 502,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 33000,
        },
    ])

    result = calculate_price_history(snapshots)

    merchant_501 = result[
        result["merchant_id"] == 501
    ]

    merchant_502 = result[
        result["merchant_id"] == 502
    ]

    assert pd.isna(merchant_501["previous_price"].iloc[0])
    assert merchant_501["previous_price"].iloc[1] == 35000

    assert pd.isna(merchant_502["previous_price"].iloc[0])


def test_invalid_observed_at_raises_error():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "geçersiz tarih",
            "current_price": 35000,
        },
    ])

    with pytest.raises(ValueError, match="Geçersiz gözlem tarihi"):
        calculate_price_history(snapshots)


def test_missing_required_column_raises_error():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
    ])

    with pytest.raises(ValueError, match="merchant_id"):
        calculate_price_history(snapshots)


def test_duplicate_snapshots_with_same_price_are_deduplicated():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert len(result) == 2
    assert result["previous_price"].iloc[1] == 35000


def test_conflicting_prices_at_same_timestamp_raise_error():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 34000,
        },
    ])

    with pytest.raises(ValueError, match="Aynı gözlem zamanında farklı fiyatlar"):
        calculate_price_history(snapshots)


def test_invalid_price_does_not_break_price_history():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": "geçersiz",
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 33000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert len(result) == 4
    assert pd.isna(result["current_price"].iloc[1])

    assert result["previous_price"].iloc[2] == 35000
    assert result["price_difference"].iloc[2] == -1000

    assert result["previous_price"].iloc[3] == 34000
    assert result["price_difference"].iloc[3] == -1000


def test_missing_identity_records_are_not_deduplicated():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert len(result) == 2
    assert result["current_price"].tolist() == [35000, 35000]
    assert result["previous_price"].isna().all()


def test_missing_merchant_records_are_not_deduplicated():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert len(result) == 2
    assert result["current_price"].tolist() == [35000, 35000]
    assert result["previous_price"].isna().all()


def test_different_sources_have_separate_price_histories():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "hepsiburada",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 33000,
        },
        {
            "source": "hepsiburada",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 32000,
        },
    ])

    result = calculate_price_history(snapshots)

    trendyol = result[result["source"] == "trendyol"]
    hepsiburada = result[result["source"] == "hepsiburada"]

    assert pd.isna(trendyol["previous_price"].iloc[0])
    assert trendyol["previous_price"].iloc[1] == 35000

    assert pd.isna(hepsiburada["previous_price"].iloc[0])
    assert hepsiburada["previous_price"].iloc[1] == 34000


def test_unsorted_snapshots_are_sorted_before_price_calculation():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 32000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["observed_at"].is_monotonic_increasing
    assert result["current_price"].tolist() == [35000, 34000, 32000]

    assert pd.isna(result["previous_price"].iloc[0])
    assert result["previous_price"].iloc[1] == 35000
    assert result["previous_price"].iloc[2] == 34000


def test_duplicate_snapshot_with_invalid_price_raises_error():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": "geçersiz",
        },
    ])

    with pytest.raises(
        ValueError,
        match="Aynı gözlem zamanında farklı fiyatlar"
    ):
         calculate_price_history(snapshots)


def test_unchanged_price_has_zero_change():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 35000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["price_difference"].iloc[1] == 0
    assert result["price_change_percent"].iloc[1] == 0


def test_price_increase_is_calculated_correctly():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 30000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 33000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["previous_price"].iloc[1] == 30000
    assert result["price_difference"].iloc[1] == 3000
    assert result["price_change_percent"].iloc[1] == 10

def test_days_since_previous_observation():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-28T22:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 33000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(
        result["days_since_previous_observation"].iloc[0]
    )
    assert result["days_since_previous_observation"].iloc[1] == 0.5
    assert result["days_since_previous_observation"].iloc[2] == 1.5


def test_observation_intervals_are_separated_by_merchant_and_source():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 502,
            "observed_at": "2026-12-01T12:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": 33000,
        },
        {
            "source": "hepsiburada",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-02T12:00:00Z",
            "current_price": 32000,
        },
    ])

    result = calculate_price_history(snapshots)

    merchant_501 = result[
        (result["source"] == "trendyol")
        & (result["merchant_id"] == 501)
    ]

    merchant_502 = result[
        (result["source"] == "trendyol")
        & (result["merchant_id"] == 502)
    ]

    hepsiburada = result[
        result["source"] == "hepsiburada"
    ]

    assert pd.isna(
        merchant_501["days_since_previous_observation"].iloc[0]
    )
    assert merchant_501["days_since_previous_observation"].iloc[1] == 1

    assert merchant_502["days_since_previous_observation"].isna().all()
    assert hepsiburada["days_since_previous_observation"].isna().all()

def test_missing_identity_records_have_no_observation_interval():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": None,
            "merchant_id": 501,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 33000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": None,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": 32000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["days_since_previous_observation"].isna().all()



def test_days_since_previous_valid_price():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": "geçersiz",
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-04T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(
        result["days_since_previous_valid_price"].iloc[0]
    )

    assert pd.isna(
        result["days_since_previous_valid_price"].iloc[1]
    )

    assert result["days_since_previous_valid_price"].iloc[2] == 3


def test_consecutive_invalid_prices_preserve_previous_valid_date():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": None,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-03T10:00:00Z",
            "current_price": "geçersiz",
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-04T10:00:00Z",
            "current_price": 34000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert pd.isna(
        result["days_since_previous_valid_price"].iloc[1]
    )

    assert pd.isna(
        result["days_since_previous_valid_price"].iloc[2]
    )

    assert result["days_since_previous_valid_price"].iloc[3] == 3


def test_no_valid_prices_have_no_previous_valid_price_interval():
    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-01T10:00:00Z",
            "current_price": None,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-12-02T10:00:00Z",
            "current_price": "geçersiz",
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["days_since_previous_valid_price"].isna().all()
