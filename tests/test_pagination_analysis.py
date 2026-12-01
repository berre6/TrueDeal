
import pytest

from src.data_collector import analyze_pagination


def test_analyze_pagination_success():
    """Sayfalama bilgilerini doğru analiz eder."""

    data = {
        "data": {
            "page": 1,
            "pageSize": 3,
            "total": 4680,
            "hasNextPage": True,
            "products": [
                {"id": str(i)}
                for i in range(1, 37)
            ]
        }
    }

    report = analyze_pagination(
        data,
        requested_page=1,
        requested_page_size=3
    )

    assert report["requested_page"] == 1
    assert report["requested_page_size"] == 3
    assert report["actual_page"] == 1
    assert report["actual_page_size"] == 3
    assert report["returned_product_count"] == 36
    assert report["total_results"] == 4680
    assert report["has_next_page"] is True
    assert report["page_size_mismatch"] is True


def test_analyze_pagination_matching_page_size():
    """Dönen ürün sayısı istenen sayıya eşitse uyumsuzluk bildirmez."""

    data = {
        "data": {
            "page": 1,
            "pageSize": 3,
            "total": 3,
            "hasNextPage": False,
            "products": [
                {"id": "1"},
                {"id": "2"},
                {"id": "3"}
            ]
        }
    }

    report = analyze_pagination(data, 1, 3)

    assert report["page_size_mismatch"] is False


def test_analyze_pagination_invalid_root():
    """Sözlük olmayan API yanıtını reddeder."""

    with pytest.raises(ValueError):
        analyze_pagination([], 1, 3)


def test_analyze_pagination_missing_data():
    """Data alanı bulunmayan yanıtı reddeder."""

    with pytest.raises(ValueError):
        analyze_pagination({}, 1, 3)


def test_analyze_pagination_missing_products():
    """Products listesi bulunmayan yanıtı reddeder."""

    with pytest.raises(ValueError):
        analyze_pagination(
            {"data": {}},
            1,
            3
        )
