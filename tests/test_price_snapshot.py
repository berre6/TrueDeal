
import pandas as pd
import pytest

from src.price_snapshot import (
    SNAPSHOT_COLUMNS,
    create_price_snapshots,
    save_price_snapshots,
)


@pytest.fixture
def sample_products():
    return pd.DataFrame({
        "source": ["trendyol", "trendyol"],
        "product_id": [101, 102],
        "listing_id": ["ilan-1", "ilan-2"],
        "merchant_id": [501, 502],
        "observed_at": [
            "2026-12-01T10:00:00",
            "2026-12-01T10:00:00",
        ],
        "current_price": [25000, 30000],
        "original_price": [28000, 32000],
        "discounted_price": [25000, 30000],
        "is_sold_out": [False, False],
        "product_name": ["Laptop A", "Laptop B"],
    })


def test_create_price_snapshots(sample_products):
    snapshots = create_price_snapshots(sample_products)

    assert len(snapshots) == 2
    assert list(snapshots.columns) == SNAPSHOT_COLUMNS
    assert "product_name" not in snapshots.columns
    assert "observed_at" in snapshots.columns
    assert "fetched_at" not in snapshots.columns


def test_create_price_snapshots_missing_column(sample_products):
    sample_products = sample_products.drop(columns=["listing_id"])

    with pytest.raises(ValueError):
        create_price_snapshots(sample_products)


def test_create_price_snapshots_rejects_missing_observed_at(
    sample_products
):
    sample_products.loc[0, "observed_at"] = None

    with pytest.raises(ValueError):
        create_price_snapshots(sample_products)


def test_create_price_snapshots_rejects_empty_observed_at(
    sample_products
):
    sample_products.loc[0, "observed_at"] = ""

    with pytest.raises(ValueError):
        create_price_snapshots(sample_products)


def test_create_price_snapshots_rejects_invalid_observed_at(
    sample_products
):
    sample_products.loc[0, "observed_at"] = "2026-99-99"

    with pytest.raises(ValueError):
        create_price_snapshots(sample_products)


def test_create_price_snapshots_invalid_input():
    with pytest.raises(TypeError):
        create_price_snapshots(["geçersiz veri"])


def test_save_price_snapshots(tmp_path, sample_products):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    saved_df = save_price_snapshots(
        snapshots,
        output_path
    )

    loaded_df = pd.read_csv(output_path)

    assert len(saved_df) == 2
    assert len(loaded_df) == 2
    assert list(loaded_df.columns) == SNAPSHOT_COLUMNS


def test_save_price_snapshots_removes_duplicates(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    save_price_snapshots(snapshots, output_path)
    saved_df = save_price_snapshots(snapshots, output_path)

    assert len(saved_df) == 2


def test_save_price_snapshots_keeps_last_record(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    save_price_snapshots(snapshots, output_path)

    updated_snapshots = snapshots.copy()
    updated_snapshots.loc[0, "current_price"] = 24900

    saved_df = save_price_snapshots(
        updated_snapshots,
        output_path
    )

    first_listing = saved_df.loc[
        saved_df["listing_id"] == "ilan-1"
    ]

    assert len(first_listing) == 1
    assert first_listing.iloc[0]["current_price"] == 24900


def test_save_price_snapshots_rejects_invalid_existing_schema(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    invalid_existing = snapshots.drop(columns=["merchant_id"])
    invalid_existing.to_csv(output_path, index=False)

    with pytest.raises(ValueError, match="sütun yapısı geçersiz"):
        save_price_snapshots(snapshots, output_path)

    loaded_df = pd.read_csv(output_path)

    assert "merchant_id" not in loaded_df.columns


def test_save_price_snapshots_keeps_records_with_missing_listing_id(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)

    incomplete_snapshot = snapshots.iloc[[0]].copy()
    incomplete_snapshot.loc[
        incomplete_snapshot.index[0],
        "listing_id"
    ] = None

    snapshots = pd.concat(
        [snapshots, incomplete_snapshot],
        ignore_index=True
    )

    output_path = tmp_path / "price_snapshots.csv"

    saved_df = save_price_snapshots(
        snapshots,
        output_path
    )

    assert len(saved_df) == 3
    assert saved_df["listing_id"].isna().sum() == 1


def test_save_price_snapshots_keeps_different_merchants(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)

    second_merchant = snapshots.iloc[[0]].copy()
    second_merchant.loc[
        second_merchant.index[0],
        "merchant_id"
    ] = 999

    snapshots = pd.concat(
        [snapshots, second_merchant],
        ignore_index=True
    )

    output_path = tmp_path / "price_snapshots.csv"

    saved_df = save_price_snapshots(
        snapshots,
        output_path
    )

    first_listing = saved_df[
        saved_df["listing_id"] == "ilan-1"
    ]

    assert len(first_listing) == 2
    assert set(first_listing["merchant_id"]) == {501, 999}
