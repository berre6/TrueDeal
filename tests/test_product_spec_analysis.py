
import pandas as pd
import pytest

from src.product_spec_analysis import (
    extract_model_codes,
    extract_product_family,
    extract_ram_capacity,
    extract_ssd_capacity,
    create_configuration_key,
)


@pytest.mark.parametrize(
    "product_name, expected",
    [
        (
            "Lenovo IdeaPad Slim 3 83K80085TR",
            ["83K80085TR"]
        ),
        (
            "Lenovo IdeaPad Slim 3 83K2001VTR014",
            ["83K2001VTR014"]
        ),
        (
            "Lenovo IdeaPad Slim 3 83K2001VTR015",
            ["83K2001VTR015"]
        ),
        (
            "Lenovo IdeaPad Slim 3 83K2001VTR",
            ["83K2001VTR"]
        ),
        (
            "Lenovo IdeaPad Slim 5 83J2003QTR",
            ["83J2003QTR"]
        ),
        (
            "Model kodu bulunmayan bilgisayar",
            []
        ),
        (
            None,
            []
        ),
    ]
)
def test_extract_model_codes(product_name, expected):
    """Model kodu çıkarımının doğru çalıştığını kontrol eder."""

    assert extract_model_codes(product_name) == expected


@pytest.mark.parametrize(
    "product_name, brand, expected",
    [
        (
            "Lenovo IdeaPad Slim 3 83K80085TR",
            "LENOVO",
            "IdeaPad Slim 3"
        ),
        (
            "Lenovo IdeaPad Slim 5 83J2003QTR",
            "LENOVO",
            "IdeaPad Slim 5"
        ),
        (
            "Lenovo IdeaPad Flex 5",
            "LENOVO",
            "IdeaPad Flex 5"
        ),
        (
            "Lenovo IdeaPad 5 2-in-1",
            "LENOVO",
            "IdeaPad 5 2-in-1"
        ),
        (
            "Apple MacBook Air M3",
            "APPLE",
            "MacBook Air"
        ),
        (
            "Apple MacBook Pro M4",
            "APPLE",
            "MacBook Pro"
        ),
        (
            "Bilinmeyen bilgisayar",
            "LENOVO",
            None
        ),
    ]
)
def test_extract_product_family(product_name, brand, expected):
    """Ürün ailesinin marka ve ürün adına göre belirlendiğini kontrol eder."""

    assert extract_product_family(product_name, brand) == expected


@pytest.mark.parametrize(
    "product_name, expected",
    [
        ("Lenovo 16GB RAM 512GB SSD", 16),
        ("Lenovo 8 GB RAM 256GB SSD", 8),
        ("Lenovo 8G RAM", 8),
        ("Lenovo 32GB RAM", 32),
        ("RAM bilgisi bulunmayan bilgisayar", None),
        (None, None),
    ]
)
def test_extract_ram_capacity(product_name, expected):
    """RAM kapasitesinin doğru çıkarıldığını kontrol eder."""

    assert extract_ram_capacity(product_name) == expected


@pytest.mark.parametrize(
    "product_name, expected",
    [
        ("Lenovo 16GB RAM 512GB SSD", 512),
        ("Lenovo 1TB SSD", 1024),
        ("Lenovo 256 GB M.2 SSD", 256),
        ("Lenovo 128GB SSD", 128),
        ("SSD bilgisi bulunmayan bilgisayar", None),
        ("Lenovo 1 SSD", None),
        (None, None),
    ]
)
def test_extract_ssd_capacity(product_name, expected):
    """SSD kapasitesinin doğru çıkarıldığını kontrol eder."""

    assert extract_ssd_capacity(product_name) == expected


@pytest.mark.parametrize(
    "product_info, expected",
    [
        (
            {
                "brand": "LENOVO",
                "model_code": "83K1004ETR",
                "verified_ram_gb": 8,
                "verified_ssd_gb": 512,
            },
            "LENOVO_83K1004ETR_8GB_512GB"
        ),
        (
            {
                "brand": "LENOVO",
                "model_code": "83K1004ETR",
                "verified_ram_gb": 16,
                "verified_ssd_gb": 512,
            },
            "LENOVO_83K1004ETR_16GB_512GB"
        ),
        (
            {
                "brand": "LENOVO",
                "model_code": "83K1004ETR",
                "verified_ram_gb": 16,
                "verified_ssd_gb": 1024,
            },
            "LENOVO_83K1004ETR_16GB_1024GB"
        ),
        (
            {
                "brand": "LENOVO",
                "model_code": "83K1004ETR",
                "verified_ram_gb": 16,
                "verified_ssd_gb": None,
            },
            None
        ),
        (
            {
                "brand": "LENOVO",
                "model_code": None,
                "verified_ram_gb": 16,
                "verified_ssd_gb": 512,
            },
            None
        ),
    ]
)
def test_create_configuration_key(product_info, expected):
    """Ürün konfigürasyon anahtarının doğru oluşturulduğunu kontrol eder."""

    product_row = pd.Series(product_info)

    assert create_configuration_key(product_row) == expected
