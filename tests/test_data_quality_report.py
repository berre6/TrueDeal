
import pandas as pd
import pytest

from src.data_quality_report import generate_quality_report


def test_generate_quality_report_success():
    """Genel veri kalite bilgilerinin doğru hesaplandığını kontrol eder."""

    df = pd.DataFrame([
        {
            "source": "trendyol",
            "brand": "LENOVO",
            "listing_id": "123",
            "current_price": 100
        },
        {
            "source": "hepsiburada",
            "brand": "ASUS",
            "listing_id": "456",
            "current_price": 200
        }
    ])

    report = generate_quality_report(df)

    assert report["total_rows"] == 2
    assert report["total_columns"] == 4
    assert report["unique_sources"] == 2
    assert report["unique_brands"] == 2
    assert report["unique_listing_ids"] == 2
    assert report["duplicate_listing_rows"] == 0


def test_generate_quality_report_counts_missing_values():
    """Eksik değerlerin doğru sayıldığını kontrol eder."""

    df = pd.DataFrame([
        {
            "source": "trendyol",
            "brand": "LENOVO",
            "listing_id": "123"
        },
        {
            "source": "trendyol",
            "brand": None,
            "listing_id": "456"
        }
    ])

    report = generate_quality_report(df)

    assert report["missing_source"] == 0
    assert report["missing_listing_id"] == 0
    assert report["missing_values"]["brand"] == 1


def test_generate_quality_report_detects_duplicates():
    """Aynı kaynak ve ilan numarasına sahip tekrarları bulur."""

    df = pd.DataFrame([
        {
            "source": "trendyol",
            "brand": "LENOVO",
            "listing_id": "123"
        },
        {
            "source": "trendyol",
            "brand": "LENOVO",
            "listing_id": "123"
        },
        {
            "source": "hepsiburada",
            "brand": "LENOVO",
            "listing_id": "123"
        }
    ])

    report = generate_quality_report(df)

    assert report["duplicate_listing_rows"] == 1
    assert report["unique_listing_ids"] == 1


def test_generate_quality_report_rejects_invalid_input():
    """DataFrame dışındaki girdileri reddeder."""

    with pytest.raises(TypeError):
        generate_quality_report([1, 2, 3])


@pytest.mark.parametrize(
    "missing_column",
    ["source", "brand", "listing_id"]
)
def test_generate_quality_report_requires_columns(missing_column):
    """Gerekli sütunlardan biri eksik olduğunda hata verir."""

    columns = ["source", "brand", "listing_id"]
    columns.remove(missing_column)

    df = pd.DataFrame(columns=columns)

    with pytest.raises(ValueError):
        generate_quality_report(df)
