
import pandas as pd
import pytest

from src.matching_quality import (
    create_seller_prices,
    analyze_matching_quality,
)


def create_sample_data():
    """Kontrollü bir eşleştirme senaryosu oluşturur."""

    return pd.DataFrame([
        {
            "listing_configuration_key": "LAPTOP_A",
            "merchant_id": 101,
            "listing_id": "A1",
            "current_price": 30000,
        },
        {
            "listing_configuration_key": "LAPTOP_A",
            "merchant_id": 101,
            "listing_id": "A2",
            "current_price": 31000,
        },
        {
            "listing_configuration_key": "LAPTOP_A",
            "merchant_id": 202,
            "listing_id": "A3",
            "current_price": 32000,
        },
        {
            "listing_configuration_key": "LAPTOP_B",
            "merchant_id": 303,
            "listing_id": "B1",
            "current_price": 25000,
        },
    ])


def test_create_seller_prices():
    """Aynı satıcının ilanlarını tek fiyat altında toplar."""

    sample_data = create_sample_data()

    result = create_seller_prices(sample_data)

    seller_one = result[
        (result["listing_configuration_key"] == "LAPTOP_A")
        & (result["merchant_id"] == 101)
    ]

    assert len(seller_one) == 1
    assert seller_one.iloc[0]["listing_count"] == 2
    assert seller_one.iloc[0]["seller_price"] == 30000


def test_analyze_matching_quality():
    """Çok satıcılı ve tek satıcılı konfigürasyonları ayırt eder."""

    sample_data = create_sample_data()

    seller_prices = create_seller_prices(sample_data)

    result = analyze_matching_quality(seller_prices)

    laptop_a = result[
        result["listing_configuration_key"] == "LAPTOP_A"
    ].iloc[0]

    laptop_b = result[
        result["listing_configuration_key"] == "LAPTOP_B"
    ].iloc[0]

    assert laptop_a["unique_sellers"] == 2
    assert laptop_a["comparison_eligible"]
    assert laptop_a["minimum_price"] == 30000
    assert laptop_a["maximum_price"] == 32000
    assert laptop_a["price_spread"] == 2000
    assert laptop_a["price_spread_percentage"] == pytest.approx(
        6.6667,
        abs=0.0001
    )

    assert laptop_b["unique_sellers"] == 1
    assert not laptop_b["comparison_eligible"]
