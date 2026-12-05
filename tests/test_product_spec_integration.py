
import pandas as pd

from src.product_spec_analysis import (
    integrate_all_verifications,
    create_configuration_key,
    _integrate_verification_results,
)


def create_specs_df(
    model_code,
    processor_model,
    ram_gb,
    ssd_gb,
    screen_size
):
    """Entegrasyon testleri için ürün tablosu oluşturur."""

    return pd.DataFrame([
        {
            "product_name": "Lenovo IdeaPad Slim 3",
            "brand": "LENOVO",
            "model_code": model_code,
            "processor_model": processor_model,
            "ram_gb": ram_gb,
            "ssd_gb": ssd_gb,
            "screen_size": screen_size,
        }
    ])


def test_all_attributes_are_integrated_correctly():
    specs_df = create_specs_df(
        "82XQ01D2TX",
        "AMD_RYZEN_5_40",
        8,
        512,
        15.6
    )

    result = integrate_all_verifications(specs_df)

    assert result.iloc[0]["verified_processor"] == "AMD_RYZEN_5_40"
    assert result.iloc[0]["verified_ram_gb"] == 8
    assert result.iloc[0]["verified_ssd_gb"] == 512
    assert result.iloc[0]["verified_screen_size"] == 15.6


def test_missing_extraction_preserves_reference_value():
    specs_df = create_specs_df(
        "82XQ01D3TX",
        "AMD_RYZEN_5_40",
        16,
        None,
        15.6
    )

    result = integrate_all_verifications(specs_df)

    assert pd.isna(result.iloc[0]["ssd_gb"])
    assert result.iloc[0]["verified_ssd_gb"] == 512

    key = create_configuration_key(result.iloc[0])

    assert key == "LENOVO_82XQ01D3TX_16GB_512GB"


def test_conflicting_values_do_not_create_configuration_key():
    specs_df = create_specs_df(
        "82XQ01D2TX",
        "AMD_RYZEN_7_170",
        16,
        256,
        14.0
    )

    result = integrate_all_verifications(specs_df)

    key = create_configuration_key(result.iloc[0])

    assert key is None


def test_unknown_model_does_not_create_configuration_key():
    specs_df = create_specs_df(
        "UNKNOWN123",
        "AMD_RYZEN_5_40",
        8,
        512,
        15.6
    )

    result = integrate_all_verifications(specs_df)

    key = create_configuration_key(result.iloc[0])

    assert key is None


def test_missing_model_code_does_not_create_configuration_key():
    specs_df = create_specs_df(
        None,
        "AMD_RYZEN_5_40",
        8,
        512,
        15.6
    )

    result = integrate_all_verifications(specs_df)

    result["verified_ram_gb"] = 8
    result["verified_ssd_gb"] = 512

    key = create_configuration_key(result.iloc[0])

    assert key is None


def test_verification_results_are_matched_by_row_id_not_order():
    specs_df = pd.DataFrame([
        {
            "_verification_row_id": 0,
            "product_name": "Ürün A",
        },
        {
            "_verification_row_id": 1,
            "product_name": "Ürün B",
        },
    ])

    verification_df = pd.DataFrame([
        {
            "_verification_row_id": 1,
            "reference_ram_gb": 16,
            "verification_status": "verified_manufacturer",
            "source_name": "Lenovo PSREF",
            "source_type": "manufacturer",
            "source_url": "https://example.com/product-b",
        },
        {
            "_verification_row_id": 0,
            "reference_ram_gb": 8,
            "verification_status": "verified_secondary",
            "source_name": "Epey",
            "source_type": "secondary",
            "source_url": "https://example.com/product-a",
        },
    ])

    result = _integrate_verification_results(
        specs_df,
        verification_df,
        "ram_gb",
        "reference_ram_gb",
    )

    assert result["product_name"].tolist() == [
        "Ürün A",
        "Ürün B",
    ]

    assert result["verified_ram_gb"].tolist() == [8, 16]

    assert result["ram_gb_source"].tolist() == [
        "Epey",
        "Lenovo PSREF",
    ]
