
import json
from pathlib import Path
from unittest.mock import patch

import pytest
import requests

from src.data_collector import (
    search_products,
    save_api_response,
    collect_and_save
)


def test_search_products_success():
    """Başarılı API yanıtının doğru döndürüldüğünü test eder."""

    expected_data = {
        "data": {
            "products": [
                {"id": "123", "name": "Lenovo IdeaPad"}
            ]
        }
    }

    with patch(
        "src.data_collector.get_api_token",
        return_value="test-token"
    ), patch("src.data_collector.requests.get") as mock_get:

        mock_get.return_value.json.return_value = expected_data

        result = search_products(
            "Lenovo IdeaPad",
            page=1,
            page_size=3,
            sort="SCORE"
        )

    assert result == expected_data

    mock_get.assert_called_once_with(
        "https://data-api.roketfy.com/v1/trendyol/search",
        headers={"Authorization": "Bearer test-token"},
        params={
            "q": "Lenovo IdeaPad",
            "page": 1,
            "pageSize": 3,
            "sort": "SCORE"
        },
        timeout=30
    )


def test_search_products_http_error():
    """HTTP hatasının doğru aktarıldığını test eder."""

    with patch(
        "src.data_collector.get_api_token",
        return_value="test-token"
    ), patch("src.data_collector.requests.get") as mock_get:

        mock_get.return_value.raise_for_status.side_effect = (
            requests.HTTPError("HTTP 500")
        )

        with pytest.raises(requests.HTTPError):
            search_products("Lenovo IdeaPad")


@pytest.mark.parametrize(
    "query, page, page_size",
    [
        ("", 1, 3),
        ("Lenovo", 0, 3),
        ("Lenovo", 1, 100)
    ]
)
def test_invalid_parameters_do_not_send_request(
    query,
    page,
    page_size
):
    """Geçersiz parametrelerin API isteği göndermediğini test eder."""

    with patch("src.data_collector.requests.get") as mock_get:

        with pytest.raises(ValueError):
            search_products(
                query,
                page=page,
                page_size=page_size
            )

        mock_get.assert_not_called()


def test_save_api_response_success(tmp_path):
    """API yanıtının JSON dosyasına doğru kaydedildiğini test eder."""

    expected_data = {
        "data": {
            "products": [
                {"id": "123", "name": "Test Laptop"}
            ]
        }
    }

    with patch(
        "src.data_collector.RAW_DATA_DIR",
        tmp_path
    ):
        file_path = save_api_response(
            expected_data,
            "Lenovo IdeaPad"
        )

    assert file_path.exists()
    assert file_path.suffix == ".json"
    assert "lenovo_ideapad" in file_path.name

    with file_path.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == expected_data


def test_save_api_response_invalid_data():
    """Sözlük olmayan verilerin kaydedilmesini engeller."""

    with pytest.raises(ValueError):
        save_api_response(
            ["geçersiz veri"],
            "Lenovo"
        )


def test_save_api_response_empty_query():
    """Boş arama kelimesiyle dosya oluşturulmasını engeller."""

    with pytest.raises(ValueError):
        save_api_response(
            {"data": {}},
            ""
        )


def test_collect_and_save():
    """Toplama ve kaydetme işlemlerinin birleştirildiğini test eder."""

    expected_data = {
        "data": {
            "products": [
                {"id": "123", "name": "ASUS Vivobook"}
            ]
        }
    }

    expected_path = Path("test_output.json")

    with patch(
        "src.data_collector.search_products",
        return_value=expected_data
    ) as mock_search, patch(
        "src.data_collector.save_api_response",
        return_value=expected_path
    ) as mock_save:

        result = collect_and_save(
            "ASUS Vivobook",
            page=1,
            page_size=5
        )

    mock_search.assert_called_once_with(
        query="ASUS Vivobook",
        page=1,
        page_size=5,
        sort="SCORE"
    )

    mock_save.assert_called_once_with(
        data=expected_data,
        query="ASUS Vivobook"
    )

    assert result == expected_path


@pytest.mark.parametrize(
    "page, page_size",
    [
        ("abc", 3),
        (1.5, 3),
        (True, 3),
        (1, "üç"),
        (1, 3.5),
        (1, True)
    ]
)
def test_invalid_integer_types_do_not_send_request(
    page,
    page_size
):
    """Tam sayı olmayan sayfa parametrelerini reddeder."""

    with patch("src.data_collector.requests.get") as mock_get:

        with pytest.raises(ValueError):
            search_products(
                "Lenovo",
                page=page,
                page_size=page_size
            )

        mock_get.assert_not_called()

