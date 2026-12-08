
import numpy as np
import pandas as pd
import pytest
import json

from src.price_analysis import (
    filter_valid_prices,
    get_price_statistics,
    calculate_price_changes,
    calculate_advertised_discount,
    analyze_advertised_discounts,
    analyze_historical_prices,
    compare_seller_prices,
)


def test_filter_valid_prices():
    prices = [1000, 0, -500, 2000, np.nan]

    result = filter_valid_prices(prices)

    np.testing.assert_array_equal(result, [1000, 2000])


def test_get_price_statistics():
    prices = np.array([1000, 2000, 3000])

    result = get_price_statistics(prices)

    assert result["average"] == 2000
    assert result["median"] == 2000
    assert result["minimum"] == 1000
    assert result["maximum"] == 3000
    assert result["standard_deviation"] == pytest.approx(np.std(prices))


def test_get_price_statistics_empty_input():
    with pytest.raises(ValueError):
        get_price_statistics([])


def test_calculate_price_changes():
    prices = np.array([1000, 1200, 900])

    differences, percentages = calculate_price_changes(prices)

    np.testing.assert_array_equal(differences, [200, -300])
    np.testing.assert_allclose(percentages, [20, -25])


def test_calculate_price_changes_with_one_price():
    prices = np.array([1000])

    with pytest.raises(ValueError):
        calculate_price_changes(prices)


@pytest.mark.parametrize(
    "original_price, current_price, expected_amount, expected_percentage",
    [
        (30000, 24000, 6000, 20),
        (25000, 20000, 5000, 20),
        (20000, 20000, 0, 0),
        (20000, 22000, -2000, -10),
    ],
)
def test_calculate_advertised_discount(
    original_price,
    current_price,
    expected_amount,
    expected_percentage,
):
    result = calculate_advertised_discount(
        original_price,
        current_price
    )

    assert result["discount_amount"] == expected_amount
    assert result["discount_percentage"] == expected_percentage


@pytest.mark.parametrize(
    "original_price, current_price",
    [
        (0, 1000),
        (-1000, 500),
        (1000, 0),
        (1000, -500),
        (np.inf, 1000),
        (1000, np.nan),
    ],
)
def test_calculate_advertised_discount_invalid_prices(
    original_price,
    current_price,
):
    with pytest.raises(ValueError):
        calculate_advertised_discount(
            original_price,
            current_price
        )


def test_analyze_advertised_discounts():
    products = pd.DataFrame([
        {
            "product_name": "Test Laptop",
            "original_price": 30000,
            "current_price": 24000,
            "discounted_price": 24000,
            "promotions": "[]",
            "tags": "[]",
        },
        {
            "product_name": "Test Laptop 2",
            "original_price": 20000,
            "current_price": 22000,
            "discounted_price": 22000,
            "promotions": "[]",
            "tags": "[]",
        },
    ])

    result = analyze_advertised_discounts(products)

    assert len(result) == 2
    assert result.iloc[0]["discount_amount"] == 6000
    assert result.iloc[0]["discount_percentage"] == 20
    assert result.iloc[0]["discount_status"] == "price_reduction_claimed"
    assert result.iloc[1]["discount_status"] == "price_increased"


def test_analyze_advertised_discounts_missing_columns():
    products = pd.DataFrame([
        {"product_name": "Test Laptop"}
    ])

    with pytest.raises(ValueError, match="Eksik sütunlar"):
        analyze_advertised_discounts(products)


def test_analyze_advertised_discounts_promotions_and_tags():
    products = pd.DataFrame([
        {
            "product_name": "Test Laptop",
            "original_price": 30000,
            "current_price": 24000,
            "discounted_price": 24000,
            "promotions": '[{"name": "Campaign"}]',
            "tags": '[{"type": "LowestPrice"}]',
        }
    ])

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"]
    assert result.iloc[0]["promotion_count"] == 1
    assert result.iloc[0]["has_lowest_price_tag"]

def test_analyze_historical_prices():
    price_history = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-23T10:00:00Z",
            "current_price": 1000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-24T10:00:00Z",
            "current_price": 1200,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-25T10:00:00Z",
            "current_price": 900,
        },
    ])

    result = analyze_historical_prices(price_history)

    assert len(result) == 1
    assert result.iloc[0]["observation_count"] == 3
    assert result.iloc[0]["valid_price_count"] == 3
    assert result.iloc[0]["first_price"] == 1000
    assert result.iloc[0]["last_price"] == 900
    assert result.iloc[0]["minimum_price"] == 900
    assert result.iloc[0]["maximum_price"] == 1200
    assert result.iloc[0]["average_price"] == pytest.approx(3100 / 3)
    assert result.iloc[0]["total_change_percent"] == -10
    assert result.iloc[0]["analysis_status"] == "sufficient_data"


def test_analyze_historical_prices_with_one_observation():
    price_history = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-23T10:00:00Z",
            "current_price": 1000,
        },
    ])

    result = analyze_historical_prices(price_history)

    assert result.iloc[0]["first_price"] == 1000
    assert result.iloc[0]["last_price"] == 1000
    assert pd.isna(result.iloc[0]["total_change_percent"])
    assert result.iloc[0]["analysis_status"] == "insufficient_data"


def test_analyze_historical_prices_separates_merchants():
    price_history = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-23T10:00:00Z",
            "current_price": 1000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 502,
            "observed_at": "2026-11-23T10:00:00Z",
            "current_price": 1500,
        },
    ])

    result = analyze_historical_prices(price_history)

    assert len(result) == 2
    assert set(result["merchant_id"]) == {501, 502}


def test_analyze_historical_prices_ignores_invalid_prices():
    price_history = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-23T10:00:00Z",
            "current_price": 1000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-24T10:00:00Z",
            "current_price": 0,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "merchant_id": 501,
            "observed_at": "2026-11-25T10:00:00Z",
            "current_price": 1200,
        },
    ])

    result = analyze_historical_prices(price_history)

    assert result.iloc[0]["observation_count"] == 3
    assert result.iloc[0]["valid_price_count"] == 2
    assert result.iloc[0]["first_price"] == 1000
    assert result.iloc[0]["last_price"] == 1200
    assert result.iloc[0]["total_change_percent"] == 20


def test_analyze_historical_prices_missing_columns():
    price_history = pd.DataFrame([
        {"listing_id": "A123", "current_price": 1000}
    ])

    with pytest.raises(ValueError, match="Eksik sütunlar"):
        analyze_historical_prices(price_history)



def test_compare_seller_prices_groups_listings_by_merchant():
    products = pd.DataFrame([
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A1",
            "merchant_id": 501,
            "current_price": 1000,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A2",
            "merchant_id": 501,
            "current_price": 900,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "B1",
            "merchant_id": 502,
            "current_price": 1100,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
    ])

    result = compare_seller_prices(products)

    assert len(result) == 1
    assert result.iloc[0]["seller_count"] == 2
    assert result.iloc[0]["listing_count"] == 3
    assert result.iloc[0]["lowest_price"] == 900
    assert result.iloc[0]["highest_price"] == 1100
    assert result.iloc[0]["price_difference"] == 200
    assert result.iloc[0]["price_difference_percent"] == pytest.approx(
        200 / 900 * 100
    )
    assert result.iloc[0]["comparison_status"] == "partial_comparison"


def test_compare_seller_prices_excludes_conflicting_specs():
    products = pd.DataFrame([
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A1",
            "merchant_id": 501,
            "current_price": 1000,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "conflict",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "B1",
            "merchant_id": 502,
            "current_price": 1100,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
    ])

    result = compare_seller_prices(products)

    assert result.empty


def test_compare_seller_prices_excludes_sold_out_listings():
    products = pd.DataFrame([
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A1",
            "merchant_id": 501,
            "current_price": 1000,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "B1",
            "merchant_id": 502,
            "current_price": 1100,
            "is_sold_out": True,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
    ])

    result = compare_seller_prices(products)

    assert result.empty


def test_compare_seller_prices_requires_multiple_merchants():
    products = pd.DataFrame([
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A1",
            "merchant_id": 501,
            "current_price": 1000,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
        {
            "brand": "LENOVO",
            "product_family": "IDEAPAD_SLIM_3",
            "processor_model": "AMD_RYZEN_5_7520U",
            "ram_gb": 8,
            "ssd_gb": 512,
            "screen_size": 15.6,
            "model_code": "82XQ00RWTX",
            "listing_id": "A2",
            "merchant_id": 501,
            "current_price": 900,
            "is_sold_out": False,
            "processor_status": "unverified",
            "ram_status": "verified_manufacturer",
            "ssd_status": "verified_manufacturer",
            "screen_status": "verified_manufacturer",
        },
    ])

    result = compare_seller_prices(products)

    assert result.empty


def create_seller_comparison_row(
    listing_id,
    merchant_id,
    model_code,
    reference_configuration_key,
    current_price,
):
    """Satıcı karşılaştırma testleri için örnek ürün kaydı oluşturur."""

    return {
        "brand": "LENOVO",
        "product_family": "IDEAPAD_SLIM_3",
        "processor_model": "AMD_RYZEN_5_7520U",
        "ram_gb": 8,
        "ssd_gb": 512,
        "screen_size": 15.6,
        "model_code": model_code,
        "listing_id": listing_id,
        "merchant_id": merchant_id,
        "current_price": current_price,
        "is_sold_out": False,
        "processor_status": "verified_manufacturer",
        "ram_status": "verified_manufacturer",
        "ssd_status": "verified_manufacturer",
        "screen_status": "verified_manufacturer",
        "reference_configuration_key": reference_configuration_key,
    }

def test_compare_seller_prices_creates_verified_comparison():
    products = pd.DataFrame([
        create_seller_comparison_row(
            listing_id="A1",
            merchant_id=501,
            model_code="82XQ00RWTX",
            reference_configuration_key="LENOVO_RYZEN5_8GB_512GB",
            current_price=25000,
        ),
        create_seller_comparison_row(
            listing_id="B1",
            merchant_id=502,
            model_code="82XQ00RWTX",
            reference_configuration_key="LENOVO_RYZEN5_8GB_512GB",
            current_price=27000,
        ),
    ])

    result = compare_seller_prices(products)

    assert len(result) == 1
    assert result.iloc[0]["seller_count"] == 2
    assert result.iloc[0]["lowest_price"] == 25000
    assert result.iloc[0]["highest_price"] == 27000
    assert result.iloc[0]["comparison_status"] == "verified_comparison"


def test_compare_seller_prices_does_not_verify_different_reference_keys():
    products = pd.DataFrame([
        create_seller_comparison_row(
            listing_id="A1",
            merchant_id=501,
            model_code="82XQ00JKTX",
            reference_configuration_key="CONFIGURATION_A",
            current_price=25000,
        ),
        create_seller_comparison_row(
            listing_id="B1",
            merchant_id=502,
            model_code="82XQ00RWTX",
            reference_configuration_key="CONFIGURATION_B",
            current_price=27000,
        ),
    ])

    result = compare_seller_prices(products)

    assert not result.empty
    assert "verified_comparison" not in result["comparison_status"].values
    assert set(result["comparison_status"]) == {"partial_comparison"}


def test_compare_seller_prices_rejects_different_model_codes_with_same_reference_key():
    products = pd.DataFrame([
        create_seller_comparison_row(
            listing_id="A1",
            merchant_id=501,
            model_code="82XQ00JKTX",
            reference_configuration_key="SAME_REFERENCE",
            current_price=25000,
        ),
        create_seller_comparison_row(
            listing_id="B1",
            merchant_id=502,
            model_code="82XQ00RWTX",
            reference_configuration_key="SAME_REFERENCE",
            current_price=27000,
        ),
    ])

    result = compare_seller_prices(products)

    assert not result.empty
    assert "verified_comparison" not in result["comparison_status"].values
    assert set(result["comparison_status"]) == {"partial_comparison"}



def test_compare_seller_prices_includes_verification_evidence():
    first = create_seller_comparison_row(
        listing_id="A1",
        merchant_id=501,
        model_code="82XQ00RWTX",
        reference_configuration_key=None,
        current_price=25000,
    )

    second = create_seller_comparison_row(
        listing_id="B1",
        merchant_id=502,
        model_code="82XQ00RWTX",
        reference_configuration_key=None,
        current_price=27000,
    )

    first["processor_status"] = "unverified"
    second["processor_status"] = "unverified"

    result = compare_seller_prices(pd.DataFrame([first, second]))

    assert len(result) == 1

    row = result.iloc[0]

    assert row["comparison_status"] == "partial_comparison"
    assert row["comparison_reliability"] == "limited"

    assert json.loads(row["verified_fields"]) == [
        "ram",
        "ssd",
        "screen",
    ]

    assert json.loads(row["unverified_fields"]) == ["processor"]

    summary = json.loads(row["verification_summary"])

    assert summary["processor"]["status_counts"] == {
        "unverified": 2
    }

    assert summary["ram"]["all_listings_verified"] is True
    assert "processor" in row["comparison_reason"]


def test_compare_seller_prices_marks_unverified_group_as_insufficient():
    first = create_seller_comparison_row(
        listing_id="A1",
        merchant_id=501,
        model_code="82XQ00RWTX",
        reference_configuration_key=None,
        current_price=25000,
    )

    second = create_seller_comparison_row(
        listing_id="B1",
        merchant_id=502,
        model_code="82XQ00RWTX",
        reference_configuration_key=None,
        current_price=27000,
    )

    for product in [first, second]:
        product["processor_status"] = "unverified"
        product["ram_status"] = "unverified"
        product["ssd_status"] = "unverified"
        product["screen_status"] = "unverified"

    result = compare_seller_prices(pd.DataFrame([first, second]))

    assert len(result) == 1
    assert result.iloc[0]["comparison_reliability"] == "insufficient"

    assert json.loads(result.iloc[0]["verified_fields"]) == []

    assert json.loads(result.iloc[0]["unverified_fields"]) == [
        "processor",
        "ram",
        "ssd",
        "screen",
    ]


def test_compare_seller_prices_marks_verified_comparison_as_high():
    products = pd.DataFrame([
        create_seller_comparison_row(
            listing_id="A1",
            merchant_id=501,
            model_code="82XQ00RWTX",
            reference_configuration_key="LENOVO_RYZEN5_8GB_512GB",
            current_price=25000,
        ),
        create_seller_comparison_row(
            listing_id="B1",
            merchant_id=502,
            model_code="82XQ00RWTX",
            reference_configuration_key="LENOVO_RYZEN5_8GB_512GB",
            current_price=27000,
        ),
    ])

    result = compare_seller_prices(products)

    assert len(result) == 1
    assert result.iloc[0]["comparison_status"] == "verified_comparison"
    assert result.iloc[0]["comparison_reliability"] == "high"

    assert json.loads(result.iloc[0]["verified_fields"]) == [
        "processor",
        "ram",
        "ssd",
        "screen",
    ]

    assert json.loads(result.iloc[0]["unverified_fields"]) == []
