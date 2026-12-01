
import pandas as pd

from src.screen_size_reference import verify_screen_size_information


def create_specs_df(model_code, screen_size):
    """Tek bir ürün için test verisi oluşturur."""
    return pd.DataFrame([
        {
            "product_name": "Lenovo IdeaPad Slim 3",
            "model_code": model_code,
            "screen_size": screen_size,
        }
    ])


def test_manufacturer_reference_match():
    specs_df = create_specs_df("82XQ01D3TX", 15.6)

    result = verify_screen_size_information(specs_df)

    assert result.iloc[0]["verification_status"] == "verified_manufacturer"
    assert result.iloc[0]["reference_screen_size"] == 15.6


def test_secondary_reference_match():
    specs_df = create_specs_df("82XQ01D2TX", 15.6)

    result = verify_screen_size_information(specs_df)

    assert result.iloc[0]["verification_status"] == "verified_secondary"
    assert result.iloc[0]["reference_screen_size"] == 15.6


def test_reference_exists_but_extraction_missing():
    specs_df = create_specs_df("82XQ01D3TX", None)

    result = verify_screen_size_information(specs_df)

    assert result.iloc[0]["verification_status"] == "reference_available_extraction_missing"
    assert result.iloc[0]["reference_screen_size"] == 15.6


def test_screen_size_conflict():
    specs_df = create_specs_df("82XQ01D3TX", 14.0)

    result = verify_screen_size_information(specs_df)

    assert result.iloc[0]["verification_status"] == "conflict"
    assert result.iloc[0]["extracted_screen_size"] == 14.0
    assert result.iloc[0]["reference_screen_size"] == 15.6


def test_unknown_model_code():
    specs_df = create_specs_df("UNKNOWN123", 15.6)

    result = verify_screen_size_information(specs_df)

    assert result.iloc[0]["verification_status"] == "unverified"
    assert pd.isna(result.iloc[0]["reference_screen_size"])
