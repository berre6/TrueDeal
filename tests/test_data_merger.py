
import pandas as pd
import pytest

from src.data_merger import merge_product_dataframes


def test_merge_product_dataframes_combines_dataframes():
    """İki DataFrame'in alt alta birleştirildiğini kontrol eder."""

    df1 = pd.DataFrame([
        {"source": "trendyol", "listing_id": "123", "current_price": 100}
    ])

    df2 = pd.DataFrame([
        {"source": "trendyol", "listing_id": "456", "current_price": 200}
    ])

    result = merge_product_dataframes([df1, df2])

    assert len(result) == 2
    assert result["listing_id"].tolist() == ["123", "456"]


def test_merge_removes_duplicate_listings():
    """Aynı kaynak ve ilan numarasına sahip mükerrerleri ayıklar."""

    df1 = pd.DataFrame([
        {"source": "trendyol", "listing_id": "123", "current_price": 100}
    ])

    df2 = pd.DataFrame([
        {"source": "trendyol", "listing_id": "123", "current_price": 90}
    ])

    result = merge_product_dataframes([df1, df2])

    assert len(result) == 1
    assert result.iloc[0]["current_price"] == 100


def test_merge_preserves_same_listing_id_from_different_sources():
    """Farklı kaynaklardaki aynı ilan numaralarını korur."""

    df1 = pd.DataFrame([
        {"source": "trendyol", "listing_id": "123", "current_price": 100}
    ])

    df2 = pd.DataFrame([
        {"source": "hepsiburada", "listing_id": "123", "current_price": 95}
    ])

    result = merge_product_dataframes([df1, df2])

    assert len(result) == 2
    assert set(result["source"]) == {"trendyol", "hepsiburada"}


def test_merge_preserves_records_with_missing_identifiers():
    """Kaynak veya ilan numarası eksik kayıtları silmez."""

    df = pd.DataFrame([
        {"source": "trendyol", "listing_id": None, "current_price": 100},
        {"source": None, "listing_id": "123", "current_price": 200},
        {"source": "trendyol", "listing_id": "456", "current_price": 300}
    ])

    result = merge_product_dataframes([df])

    assert len(result) == 3


def test_merge_rejects_empty_dataframe_list():
    """Boş DataFrame listesi gönderildiğinde hata verir."""

    with pytest.raises(ValueError):
        merge_product_dataframes([])
