
import pandas as pd

from src.processor_reference import verify_processor_information


def create_product(model_code, processor):
    """Test için tek ürünlük DataFrame oluşturur."""

    return pd.DataFrame([{
        "product_name": "Test Lenovo Laptop",
        "model_code": model_code,
        "processor_model": processor,
    }])


def test_manufacturer_reference_match():
    products = create_product(
        "82XQ01D3TX",
        "AMD_RYZEN_5_40",
    )

    result = verify_processor_information(products)

    assert result.iloc[0]["verification_status"] == (
        "verified_manufacturer"
    )


def test_secondary_reference_match():
    products = create_product(
        "82XQ01D2TX",
        "AMD_RYZEN_5_40",
    )

    result = verify_processor_information(products)

    assert result.iloc[0]["verification_status"] == (
        "verified_secondary"
    )


def test_reference_exists_but_extraction_is_missing():
    products = create_product(
        "82XQ01D3TX",
        None,
    )

    result = verify_processor_information(products)

    assert result.iloc[0]["verification_status"] == (
        "reference_available_extraction_missing"
    )


def test_processor_conflict():
    products = create_product(
        "82XQ01D3TX",
        "AMD_RYZEN_7_170",
    )

    result = verify_processor_information(products)

    assert result.iloc[0]["verification_status"] == "conflict"


def test_unknown_model_code():
    products = create_product(
        "UNKNOWN123",
        "AMD_RYZEN_5_7520U",
    )

    result = verify_processor_information(products)

    assert result.iloc[0]["verification_status"] == "unverified"
