
import pandas as pd

from src.ssd_reference import verify_ssd_information


def create_product(model_code, ssd_gb):
    """Test için tek ürünlük DataFrame oluşturur."""

    return pd.DataFrame([{
        "product_name": "Test Lenovo Laptop",
        "model_code": model_code,
        "ssd_gb": ssd_gb,
    }])


def test_manufacturer_reference_match():
    products = create_product(
        "82XQ01D3TX",
        512,
    )

    result = verify_ssd_information(products)

    assert result.iloc[0]["verification_status"] == (
        "verified_manufacturer"
    )

    assert result.iloc[0]["reference_ssd_gb"] == 512


def test_secondary_reference_match():
    products = create_product(
        "82XQ01D2TX",
        512,
    )

    result = verify_ssd_information(products)

    assert result.iloc[0]["verification_status"] == (
        "verified_secondary"
    )

    assert result.iloc[0]["reference_ssd_gb"] == 512


def test_reference_exists_but_extraction_is_missing():
    products = create_product(
        "82XQ01D3TX",
        None,
    )

    result = verify_ssd_information(products)

    assert result.iloc[0]["verification_status"] == (
        "reference_available_extraction_missing"
    )


def test_ssd_conflict():
    products = create_product(
        "82XQ01D3TX",
        256,
    )

    result = verify_ssd_information(products)

    assert result.iloc[0]["verification_status"] == "conflict"

    assert result.iloc[0]["extracted_ssd_gb"] == 256
    assert result.iloc[0]["reference_ssd_gb"] == 512


def test_unknown_model_code():
    products = create_product(
        "UNKNOWN123",
        512,
    )

    result = verify_ssd_information(products)

    assert result.iloc[0]["verification_status"] == "unverified"
