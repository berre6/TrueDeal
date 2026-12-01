
import pandas as pd
import pytest

from src.collection_coverage import analyze_collection_coverage
from src.collection_config import COLLECTION_QUERIES


def test_collection_coverage_counts_brands_and_queries():
    """Marka ve sorgu sayılarını doğru hesapladığını kontrol eder."""

    df = pd.DataFrame({
        "brand": ["Lenovo", "Lenovo", "ASUS"]
    })

    report = analyze_collection_coverage(df)

    assert report["configured_brand_count"] == len(COLLECTION_QUERIES)

    assert report["configured_query_count"] == sum(
        len(queries)
        for queries in COLLECTION_QUERIES.values()
    )

    assert report["total_products"] == 3


def test_collection_coverage_normalizes_brand_names():
    """Büyük-küçük harf farklılıklarını aynı marka kabul eder."""

    df = pd.DataFrame({
        "brand": ["lenovo", "LENOVO", "Lenovo"]
    })

    report = analyze_collection_coverage(df)

    assert report["brand_counts"]["Lenovo"] == 3
    assert report["collected_brand_count"] == 1


def test_collection_coverage_detects_missing_brands():
    """Ürünü bulunmayan markaları eksik olarak raporlar."""

    df = pd.DataFrame({
        "brand": ["Lenovo"]
    })

    report = analyze_collection_coverage(df)

    assert "APPLE" in report["missing_brands"]
    assert "ASUS" in report["missing_brands"]
    assert report["brand_counts"]["Lenovo"] == 1
    assert report["brand_counts"]["Apple"] == 0


def test_collection_coverage_rejects_invalid_input():
    """DataFrame dışındaki veri türlerini reddeder."""

    with pytest.raises(TypeError):
        analyze_collection_coverage(["Lenovo", "ASUS"])


def test_collection_coverage_requires_brand_column():
    """Brand sütunu bulunmadığında hata verir."""

    df = pd.DataFrame({
        "product_name": ["Laptop A", "Laptop B"]
    })

    with pytest.raises(ValueError):
        analyze_collection_coverage(df)
