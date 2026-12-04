
import json

import pandas as pd
import pytest

from src.process_api_response import (
    load_api_response,
    extract_products,
    process_api_response,
)


@pytest.fixture
def sample_api_response():
    """Gerçek API yapısına uygun örnek yanıt oluşturur."""

    return {
        "platform": "trendyol",
        "endpoint": "/v1/trendyol/search",
        "fetchedAt": "2026-11-29T12:00:00Z",
        "data": {
            "query": "ASUS VivoBook laptop",
            "products": [
                {
                    "id": "product-1",
                    "listingId": "listing-1",
                    "name": "ASUS VivoBook 15",
                    "brand": {"name": "ASUS"},
                    "category": {"name": "Laptop"},
                    "price": {
                        "current": 25000,
                        "original": 30000,
                        "discounted": 25000,
                    },
                    "seller": {
                        "merchantId": "merchant-1",
                        "isOfficial": True,
                    },
                    "rating": {
                        "average": 4.5,
                        "count": 120,
                    },
                    "promotions": [
                        {
                            "id": 123,
                            "name": "20000 TL'ye 3000 TL İndirim",
                            "shortName": "Çok Al Az Öde",
                        }
                    ],
                    "tags": [
                        {
                            "tag": "lowest_price_duration_30",
                            "displayName": "Son 30 Günün En Düşük Fiyatı",
                            "type": "LowestPrice",
                        }
                    ],
                    "isSoldOut": False,
                    "url": "https://example.com/product-1",
                }
            ],
        },
    }


def test_load_api_response_success(tmp_path, sample_api_response):
    """Geçerli JSON dosyasının okunmasını kontrol eder."""

    json_path = tmp_path / "sample.json"

    json_path.write_text(
        json.dumps(sample_api_response),
        encoding="utf-8",
    )

    result = load_api_response(json_path)

    assert result["platform"] == "trendyol"
    assert result["data"]["query"] == "ASUS VivoBook laptop"


def test_load_api_response_invalid_root(tmp_path):
    """JSON kök yapısı sözlük değilse hata oluşmasını kontrol eder."""

    json_path = tmp_path / "invalid.json"

    json_path.write_text(
        json.dumps(["ürün", "ürün"]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_api_response(json_path)


def test_extract_products_success(sample_api_response):
    """Ürün bilgilerinin tabloya dönüştürülmesini kontrol eder."""

    df = extract_products(sample_api_response)

    assert len(df) == 1
    assert df.iloc[0]["product_id"] == "product-1"
    assert df.iloc[0]["listing_id"] == "listing-1"
    assert df.iloc[0]["product_name"] == "ASUS VivoBook 15"
    assert df.iloc[0]["brand"] == "ASUS"
    assert df.iloc[0]["current_price"] == 25000
    assert df.iloc[0]["merchant_id"] == "merchant-1"
    assert df.iloc[0]["rating"] == 4.5
    assert df.iloc[0]["observed_at"] == "2026-11-29T12:00:00Z"
    assert "fetched_at" not in df.columns


def test_extract_products_preserves_missing_values():
    """Eksik ürün bilgilerinin None olarak korunmasını kontrol eder."""

    data = {
        "platform": "trendyol",
        "fetchedAt": "2026-11-29T12:00:00Z",
        "data": {
            "query": "Laptop",
            "products": [
                {
                    "id": "product-2",
                    "listingId": "listing-2",
                    "name": "Laptop",
                }
            ],
        },
    }

    df = extract_products(data)

    assert pd.isna(df.iloc[0]["brand"])
    assert pd.isna(df.iloc[0]["current_price"])
    assert pd.isna(df.iloc[0]["rating"])


def test_extract_products_invalid_data():
    """Geçersiz API yanıtının reddedilmesini kontrol eder."""

    with pytest.raises(ValueError):
        extract_products([])


def test_extract_products_invalid_products():
    """Products alanı liste değilse hata oluşmasını kontrol eder."""

    data = {
        "data": {
            "products": "geçersiz veri",
        }
    }

    with pytest.raises(ValueError):
        extract_products(data)


def test_process_api_response_saves_csv(
    tmp_path,
    sample_api_response,
):
    """JSON dönüşümünün CSV dosyası oluşturmasını kontrol eder."""

    json_path = tmp_path / "sample.json"
    csv_path = tmp_path / "output" / "products.csv"

    json_path.write_text(
        json.dumps(sample_api_response),
        encoding="utf-8",
    )

    df = process_api_response(
        input_path=json_path,
        output_path=csv_path,
    )

    assert csv_path.exists()
    assert len(df) == 1

    saved_df = pd.read_csv(csv_path)

    assert saved_df.iloc[0]["brand"] == "ASUS"
    assert saved_df.iloc[0]["product_id"] == "product-1"

    saved_promotions = json.loads(saved_df.iloc[0]["promotions"])
    assert saved_promotions[0]["id"] == 123

    saved_tags = json.loads(saved_df.iloc[0]["tags"])
    assert saved_tags[0]["type"] == "LowestPrice"


def test_extract_products_includes_source_and_search_query(
    sample_api_response
):
    """Kaynak ve arama sorgusunun ürünlere aktarılmasını kontrol eder."""

    df = extract_products(sample_api_response)

    assert df.iloc[0]["source"] == "trendyol"
    assert df.iloc[0]["search_query"] == "ASUS VivoBook laptop"


def test_extract_products_missing_source_metadata():
    """Kaynak metaverisi bulunmadığında eksik değerlerin korunmasını kontrol eder."""

    data = {
        "data": {
            "products": [
                {
                    "id": "product-3",
                    "listingId": "listing-3",
                    "name": "Laptop",
                }
            ]
        }
    }

    df = extract_products(data)

    assert pd.isna(df.iloc[0]["source"])
    assert pd.isna(df.iloc[0]["search_query"])


def test_extract_products_includes_promotions(sample_api_response):
    """Promosyon bilgilerinin doğru çıkarılmasını kontrol eder."""

    df = extract_products(sample_api_response)

    promotions = json.loads(df.iloc[0]["promotions"])

    assert len(promotions) == 1
    assert promotions[0]["id"] == 123
    assert promotions[0]["name"] == "20000 TL'ye 3000 TL İndirim"
    assert promotions[0]["shortName"] == "Çok Al Az Öde"


def test_extract_products_includes_tags(sample_api_response):
    """Ürün etiketlerinin doğru çıkarılmasını kontrol eder."""

    df = extract_products(sample_api_response)

    tags = json.loads(df.iloc[0]["tags"])

    assert len(tags) == 1
    assert tags[0]["tag"] == "lowest_price_duration_30"
    assert tags[0]["displayName"] == "Son 30 Günün En Düşük Fiyatı"
    assert tags[0]["type"] == "LowestPrice"


def test_extract_products_missing_promotions_and_tags():
    """Promosyon ve etiket bulunmadığında boş listelerin korunmasını kontrol eder."""

    data = {
        "data": {
            "products": [
                {
                    "id": "product-4",
                    "listingId": "listing-4",
                    "name": "Laptop",
                }
            ]
        }
    }

    df = extract_products(data)

    assert json.loads(df.iloc[0]["promotions"]) == []
    assert json.loads(df.iloc[0]["tags"]) == []
