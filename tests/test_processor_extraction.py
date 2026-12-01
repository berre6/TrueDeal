
from src.product_spec_analysis import extract_processor_model


def test_extract_intel_core_processors():
    """Intel Core işlemci modellerinin çıkarılmasını kontrol eder."""

    assert (
        extract_processor_model("Intel Core i5-13420H")
        == "INTEL_CORE_I5_13420H"
    )

    assert (
        extract_processor_model("i7-13620H")
        == "INTEL_CORE_I7_13620H"
    )

    assert (
        extract_processor_model("Intel Core i3 1315U")
        == "INTEL_CORE_I3_1315U"
    )


def test_extract_intel_n_processors():
    """Intel N serisi işlemcilerin çıkarılmasını kontrol eder."""

    assert (
        extract_processor_model("Intel N100 İşlemci")
        == "INTEL_N100"
    )


def test_extract_amd_ryzen_processors():
    """AMD Ryzen işlemci modellerinin çıkarılmasını kontrol eder."""

    assert (
        extract_processor_model("AMD Ryzen 5 7520U")
        == "AMD_RYZEN_5_7520U"
    )

    assert (
        extract_processor_model("R5-7520U")
        == "AMD_RYZEN_5_7520U"
    )

    assert (
        extract_processor_model("AMD Ryzen 7 5825U")
        == "AMD_RYZEN_7_5825U"
    )

    assert (
        extract_processor_model("Ryzen 7-7735HS")
        == "AMD_RYZEN_7_7735HS"
    )

    assert (
        extract_processor_model("AMD Ryzen 7 170")
        == "AMD_RYZEN_7_170"
    )

    assert (
        extract_processor_model("AMD Ryzen 5 40")
        == "AMD_RYZEN_5_40"
    )


def test_unknown_processor_returns_none():
    """Bulunmayan işlemci bilgisinin None dönmesini kontrol eder."""

    assert extract_processor_model("16GB 512GB SSD") is None


def test_non_string_product_name_returns_none():
    """Metin olmayan ürün adlarının güvenli şekilde işlenmesini kontrol eder."""

    assert extract_processor_model(None) is None
    assert extract_processor_model(12345) is None
