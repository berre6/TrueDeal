
import pandas as pd
import pytest

from src.data_deduplication import (
    analyze_duplicate_listings,
    clean_duplicate_listings,
    save_cleaned_listings,
)


def create_test_dataframe():
    """Tekrar ve eksik kimlik içeren örnek veri oluşturur."""

    return pd.DataFrame([
        {"listing_id": "A123", "product_name": "Laptop A"},
        {"listing_id": "B456", "product_name": "Laptop B"},
        {"listing_id": "A123", "product_name": "Laptop A tekrar"},
        {"listing_id": None, "product_name": "Laptop C"},
        {"listing_id": "", "product_name": "Laptop D"},
        {"listing_id": "C789", "product_name": "Laptop E"},
    ])


def test_analyze_duplicate_listings():
    df = create_test_dataframe()

    result = analyze_duplicate_listings(df)

    assert result["summary"]["total_rows"] == 6
    assert result["summary"]["unique_listing_ids"] == 3
    assert result["summary"]["duplicate_groups"] == 1
    assert result["summary"]["duplicate_rows"] == 2
    assert result["summary"]["extra_duplicate_rows"] == 1
    assert result["summary"]["unique_rows"] == 2
    assert result["summary"]["missing_listing_ids"] == 2


def test_clean_duplicate_listings_keeps_first_record():
    df = create_test_dataframe()

    result = clean_duplicate_listings(df)

    cleaned_df = result["cleaned_df"]

    assert len(cleaned_df) == 5
    assert result["removed_rows"] == 1
    assert result["kept_rows"] == 5

    assert "Laptop A" in cleaned_df["product_name"].values
    assert "Laptop A tekrar" not in cleaned_df["product_name"].values


def test_cleaning_preserves_missing_listing_ids():
    df = create_test_dataframe()

    result = clean_duplicate_listings(df)

    cleaned_df = result["cleaned_df"]

    assert cleaned_df["listing_id"].isna().sum() == 1
    assert (cleaned_df["listing_id"] == "").sum() == 1


def test_cleaning_does_not_modify_original_dataframe():
    df = create_test_dataframe()
    original_df = df.copy(deep=True)

    clean_duplicate_listings(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_listing_ids_with_whitespace_are_duplicates():
    df = pd.DataFrame([
        {"listing_id": "A123", "product_name": "Laptop A"},
        {"listing_id": " A123 ", "product_name": "Laptop A tekrar"},
    ])

    result = clean_duplicate_listings(df)

    assert len(result["cleaned_df"]) == 1
    assert result["removed_rows"] == 1


def test_invalid_dataframe_raises_type_error():
    with pytest.raises(TypeError):
        analyze_duplicate_listings([{"listing_id": "A123"}])


def test_missing_listing_column_raises_value_error():
    df = pd.DataFrame([
        {"product_name": "Laptop A"}
    ])

    with pytest.raises(ValueError):
        analyze_duplicate_listings(df)


def test_save_cleaned_listings(tmp_path):
    df = pd.DataFrame([
        {"listing_id": "A123", "product_name": "Laptop A"}
    ])

    output_path = tmp_path / "cleaned.csv"

    saved_path = save_cleaned_listings(df, output_path)

    assert saved_path.exists()

    loaded_df = pd.read_csv(saved_path)

    assert len(loaded_df) == 1
    assert loaded_df.iloc[0]["listing_id"] == "A123"
