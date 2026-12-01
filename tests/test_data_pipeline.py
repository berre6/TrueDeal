
from pathlib import Path
from unittest.mock import patch, call

import pandas as pd
import pytest

from src.data_pipeline import run_pipeline, run_multi_brand_pipeline
from src.collection_config import get_all_queries


def test_run_pipeline_success(tmp_path):
    """Pipeline'ın toplama, dönüştürme ve fiyat geçmişi adımlarını test eder."""

    fake_json_path = tmp_path / "trendyol_lenovo_test.json"

    fake_dataframe = pd.DataFrame([
        {"product_id": "123", "product_name": "Test Laptop"},
        {"product_id": "456", "product_name": "Test Laptop 2"}
    ])

    fake_snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 35000,
        }
    ])

    fake_history = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "current_price": 35000,
            "previous_price": None,
        }
    ])

    expected_csv_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "processed"
        / "trendyol_lenovo_test_products.csv"
    )

    snapshot_path = tmp_path / "price_snapshots.csv"
    history_path = tmp_path / "price_history.csv"

    with patch(
        "src.data_pipeline.collect_and_save",
        return_value=fake_json_path
    ) as mock_collect, patch(
        "src.data_pipeline.process_api_response",
        return_value=fake_dataframe
    ) as mock_process, patch(
        "src.data_pipeline.create_snapshots_from_json",
        return_value=fake_snapshots
    ) as mock_snapshots, patch(
        "src.data_pipeline.calculate_price_history",
        return_value=fake_history
    ) as mock_history, patch(
        "src.data_pipeline.SNAPSHOT_CSV_PATH",
        snapshot_path
    ), patch(
        "src.data_pipeline.PRICE_HISTORY_PATH",
        history_path
    ):

        result = run_pipeline(
            query="Lenovo",
            page=1,
            page_size=5,
            sort="SCORE"
        )

    mock_collect.assert_called_once_with(
        query="Lenovo",
        page=1,
        page_size=5,
        sort="SCORE"
    )

    mock_process.assert_called_once_with(
        input_path=fake_json_path,
        output_path=expected_csv_path
    )

    mock_snapshots.assert_called_once_with(
        input_path=fake_json_path,
        output_path=snapshot_path
    )

    mock_history.assert_called_once_with(fake_snapshots)

    assert history_path.exists()
    assert result["raw_json_path"] == fake_json_path
    assert result["csv_path"] == expected_csv_path
    assert result["product_count"] == 2
    assert result["snapshot_path"] == snapshot_path
    assert result["snapshot_count"] == 1
    assert result["history_path"] == history_path


def test_pipeline_stops_when_collection_fails():
    """Veri toplama başarısızsa sonraki işlemler başlamamalıdır."""

    with patch(
        "src.data_pipeline.collect_and_save",
        side_effect=RuntimeError("API bağlantı hatası")
    ) as mock_collect, patch(
        "src.data_pipeline.process_api_response"
    ) as mock_process, patch(
        "src.data_pipeline.create_snapshots_from_json"
    ) as mock_snapshots:

        with pytest.raises(RuntimeError, match="API bağlantı hatası"):
            run_pipeline("Lenovo")

    mock_collect.assert_called_once()
    mock_process.assert_not_called()
    mock_snapshots.assert_not_called()


def test_multi_brand_pipeline_success():
    """Bütün marka sorguları başarılı olduğunda sonuçları kontrol eder."""

    fake_result = {
        "raw_json_path": Path("fake.json"),
        "csv_path": Path("fake.csv"),
        "product_count": 3
    }

    queries = get_all_queries()

    with patch(
        "src.data_pipeline.run_pipeline",
        return_value=fake_result
    ) as mock_pipeline:

        result = run_multi_brand_pipeline(
            page=2,
            page_size=4,
            sort="PRICE_BY_ASC"
        )

    assert mock_pipeline.call_count == 8
    assert result["total_queries"] == 8
    assert result["successful_queries"] == 8
    assert result["failed_queries"] == 0
    assert result["total_products"] == 24
    assert len(result["successful_results"]) == 8
    assert result["failed_results"] == []

    expected_calls = [
        call(
            query=item["query"],
            page=2,
            page_size=4,
            sort="PRICE_BY_ASC"
        )
        for item in queries
    ]

    assert mock_pipeline.call_args_list == expected_calls


def test_multi_brand_pipeline_continues_after_one_failure():
    """Bir sorgu başarısız olduğunda diğer sorgulara devam eder."""

    fake_result = {
        "raw_json_path": Path("fake.json"),
        "csv_path": Path("fake.csv"),
        "product_count": 3
    }

    queries = get_all_queries()

    results = [
        fake_result,
        fake_result,
        RuntimeError("ASUS sorgusu başarısız"),
        fake_result,
        fake_result,
        fake_result,
        fake_result,
        fake_result
    ]

    with patch(
        "src.data_pipeline.run_pipeline",
        side_effect=results
    ) as mock_pipeline:

        result = run_multi_brand_pipeline()

    assert mock_pipeline.call_count == 8
    assert result["total_queries"] == 8
    assert result["successful_queries"] == 7
    assert result["failed_queries"] == 1
    assert result["total_products"] == 21

    assert len(result["successful_results"]) == 7
    assert len(result["failed_results"]) == 1

    failed_item = result["failed_results"][0]

    assert failed_item["brand"] == queries[2]["brand"]
    assert failed_item["query"] == queries[2]["query"]
    assert failed_item["error"] == "ASUS sorgusu başarısız"


def test_multi_brand_pipeline_all_queries_fail():
    """Bütün sorgular başarısız olduğunda sonuçları doğru raporlar."""

    with patch(
        "src.data_pipeline.run_pipeline",
        side_effect=RuntimeError("API bağlantı hatası")
    ) as mock_pipeline:

        result = run_multi_brand_pipeline()

    assert mock_pipeline.call_count == 8
    assert result["total_queries"] == 8
    assert result["successful_queries"] == 0
    assert result["failed_queries"] == 8
    assert result["total_products"] == 0

    assert result["successful_results"] == []
    assert len(result["failed_results"]) == 8

    for failed_item in result["failed_results"]:
        assert failed_item["error"] == "API bağlantı hatası"
