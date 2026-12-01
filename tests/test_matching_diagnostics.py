
import pandas as pd
import pytest

from src.matching_diagnostics import (
    diagnose_product_matching,
    summarize_matching_diagnostics,
)


def create_sample_data():
    """Eşleştirme tanılama testi için örnek veri oluşturur."""

    return pd.DataFrame([
        {
            "product_name": "Laptop A",
            "model_code": "MODEL_A",
            "ram_gb": 16,
            "ssd_gb": 512,
            "product_family": "Family A",
            "configuration_key": "CONFIG_A",
        },
        {
            "product_name": "Laptop B",
            "model_code": None,
            "ram_gb": 8,
            "ssd_gb": 256,
            "product_family": "Family B",
            "configuration_key": None,
        },
        {
            "product_name": "Laptop C",
            "model_code": "MODEL_C",
            "ram_gb": 16,
            "ssd_gb": None,
            "product_family": "Family C",
            "configuration_key": None,
        },
        {
            "product_name": "Laptop D",
            "model_code": None,
            "ram_gb": 8,
            "ssd_gb": None,
            "product_family": None,
            "configuration_key": None,
        },
    ])


def test_diagnose_product_matching():
    """Eksik ürün bilgilerinin doğru işaretlendiğini kontrol eder."""

    sample_data = create_sample_data()

    result = diagnose_product_matching(sample_data)

    assert len(result) == 4

    assert result["matching_status"].tolist() == [
        "matched",
        "unmatched",
        "unmatched",
        "unmatched",
    ]

    assert result["missing_model_code"].sum() == 2
    assert result["missing_ram"].sum() == 0
    assert result["missing_ssd"].sum() == 2
    assert result["missing_product_family"].sum() == 1


def test_summarize_matching_diagnostics():
    """Eşleştirme özeti ve başarı oranının doğru hesaplandığını kontrol eder."""

    sample_data = create_sample_data()

    diagnostics = diagnose_product_matching(sample_data)

    summary = summarize_matching_diagnostics(diagnostics)

    assert summary["total_products"] == 4
    assert summary["matched_products"] == 1
    assert summary["unmatched_products"] == 3

    assert summary["missing_model_code"] == 2
    assert summary["missing_ram"] == 0
    assert summary["missing_ssd"] == 2
    assert summary["missing_product_family"] == 1

    assert summary["matching_success_rate"] == pytest.approx(25.0)
