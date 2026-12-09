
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


def test_save_price_snapshots_rejects_missing_observed_at(
    sample_products,
    tmp_path
):
    snapshots_df = create_price_snapshots(sample_products)

    snapshots_df.loc[0, "observed_at"] = None

    output_path = tmp_path / "price_snapshots.csv"

    with pytest.raises(ValueError):
        save_price_snapshots(
            snapshots_df,
            output_path
        )

    assert not output_path.exists()


def test_save_price_snapshots_rejects_empty_observed_at(
    sample_products,
    tmp_path
):
    snapshots_df = create_price_snapshots(sample_products)
    snapshots_df.loc[0, "observed_at"] = ""

    output_path = tmp_path / "price_snapshots.csv"

    with pytest.raises(ValueError):
        save_price_snapshots(snapshots_df, output_path)

    assert not output_path.exists()


def test_save_price_snapshots_rejects_invalid_observed_at(
    sample_products,
    tmp_path
):
    snapshots_df = create_price_snapshots(sample_products)
    snapshots_df.loc[0, "observed_at"] = "2026-99-99"

    output_path = tmp_path / "price_snapshots.csv"

    with pytest.raises(ValueError):
        save_price_snapshots(snapshots_df, output_path)

    assert not output_path.exists()


def test_save_price_snapshots_removes_duplicates(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    save_price_snapshots(snapshots, output_path)
    saved_df = save_price_snapshots(snapshots, output_path)

    assert len(saved_df) == 2



def test_save_price_snapshots_rejects_conflicting_prices(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)
    output_path = tmp_path / "price_snapshots.csv"

    save_price_snapshots(snapshots, output_path)

    original_content = output_path.read_bytes()

    conflicting_snapshots = snapshots.iloc[[0]].copy()
    conflicting_snapshots.loc[
        conflicting_snapshots.index[0],
        "current_price"
    ] = 24900

    with pytest.raises(ValueError, match="farklı fiyatlar"):
        save_price_snapshots(
            conflicting_snapshots,
            output_path
        )

    assert output_path.read_bytes() == original_content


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


def test_save_price_snapshots_preserves_existing_file_when_old_timestamp_is_invalid(
    sample_products,
    tmp_path
):
    output_path = tmp_path / "price_snapshots.csv"

    # Mevcut dosyaya hatalı bir eski kayıt yaz.
    existing_snapshots = create_price_snapshots(sample_products)
    existing_snapshots.loc[0, "observed_at"] = None

    existing_snapshots.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Dosyanın ilk halini sakla.
    original_content = output_path.read_bytes()

    # Yeni ve geçerli kayıtlarla kaydetmeyi dene.
    new_snapshots = create_price_snapshots(sample_products)

    with pytest.raises(ValueError):
        save_price_snapshots(new_snapshots, output_path)

    # Hata durumunda eski dosya değişmemiş olmalı.
    assert output_path.read_bytes() == original_content



def test_save_price_snapshots_normalizes_equivalent_timezones(
    tmp_path,
    sample_products
):
    snapshots = create_price_snapshots(sample_products)

    first_snapshot = snapshots.iloc[[0]].copy()
    first_snapshot.loc[
        first_snapshot.index[0],
        "observed_at"
    ] = "2026-12-01T10:00:00Z"

    second_snapshot = first_snapshot.copy()
    second_snapshot.loc[
        second_snapshot.index[0],
        "observed_at"
    ] = "2026-12-01T13:00:00+03:00"

    snapshots = pd.concat(
        [first_snapshot, second_snapshot],
        ignore_index=True
    )

    output_path = tmp_path / "price_snapshots.csv"

    saved_df = save_price_snapshots(
        snapshots,
        output_path
    )

    assert len(saved_df) == 1
