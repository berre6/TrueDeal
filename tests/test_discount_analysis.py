
import json

import pytest
import pandas as pd

from src.price_analysis import (
    calculate_advertised_discount,
    analyze_advertised_discounts
)


def test_calculate_advertised_discount():
    result = calculate_advertised_discount(30000, 24000)

    assert result["discount_amount"] == 6000
    assert result["discount_percentage"] == 20


def test_no_discount():
    result = calculate_advertised_discount(30000, 30000)

    assert result["discount_amount"] == 0
    assert result["discount_percentage"] == 0


def test_price_increase():
    result = calculate_advertised_discount(30000, 33000)

    assert result["discount_amount"] == -3000
    assert result["discount_percentage"] == -10


def test_zero_original_price():
    with pytest.raises(ValueError):
        calculate_advertised_discount(0, 20000)


def test_negative_current_price():
    with pytest.raises(ValueError):
        calculate_advertised_discount(30000, -1000)


def test_analyze_advertised_discounts():
    products = pd.DataFrame({
        "product_name": ["Laptop A", "Laptop B", "Laptop C"],
        "original_price": [30000, 30000, 30000],
        "current_price": [24000, 30000, 33000]
    })

    result = analyze_advertised_discounts(products)

    assert len(result) == 3

    assert result.iloc[0]["discount_amount"] == 6000
    assert result.iloc[0]["discount_percentage"] == 20
    assert result.iloc[0]["discount_status"] == "price_reduction_claimed"

    assert result.iloc[1]["discount_percentage"] == 0
    assert result.iloc[1]["discount_status"] == "no_price_reduction"

    assert result.iloc[2]["discount_percentage"] == -10
    assert result.iloc[2]["discount_status"] == "price_increased"


def test_missing_original_price():
    products = pd.DataFrame({
        "product_name": ["Laptop A"],
        "original_price": [None],
        "current_price": [24000]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["discount_status"] == "insufficient_data"
    assert pd.isna(result.iloc[0]["discount_percentage"])


def test_missing_required_column():
    products = pd.DataFrame({
        "product_name": ["Laptop A"],
        "current_price": [24000]
    })

    with pytest.raises(ValueError):
        analyze_advertised_discounts(products)


def test_equal_price_fields():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000],
        "discounted_price": [24000]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["price_field_status"] == "same_value"


def test_different_price_fields():
    products = pd.DataFrame({
        "original_price": [None],
        "current_price": [32999],
        "discounted_price": [29999]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["price_field_status"] == "different_values"


def test_missing_discounted_price():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000],
        "discounted_price": [None]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["price_field_status"] == "missing_price_value"


def test_optional_discounted_price_column():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["price_field_status"] == "missing_price_value"


def test_promotion_metadata():
    products = pd.DataFrame({
        "original_price": [None],
        "current_price": [32999],
        "discounted_price": [29999],
        "promotions": [
            json.dumps([
                {
                    "id": 31490035,
                    "name": "20000 TL'ye 3000 TL İndirim",
                    "shortName": "Çok Al Az Öde"
                }
            ], ensure_ascii=False)
        ]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"] == True
    assert result.iloc[0]["promotion_count"] == 1
    assert result.iloc[0]["discount_status"] == "insufficient_data"


def test_multiple_promotions():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000],
        "promotions": [
            [
                {"id": 1, "name": "Kampanya 1"},
                {"id": 2, "name": "Kampanya 2"}
            ]
        ]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"] == True
    assert result.iloc[0]["promotion_count"] == 2


def test_no_promotion():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000],
        "promotions": ["[]"]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"] == False
    assert result.iloc[0]["promotion_count"] == 0


def test_lowest_price_tag():
    products = pd.DataFrame({
        "original_price": [None],
        "current_price": [32999],
        "tags": [
            json.dumps([
                {
                    "tag": "lowest_price_duration_30",
                    "displayName": "Son 30 Günün En Düşük Fiyatı",
                    "type": "LowestPrice"
                }
            ], ensure_ascii=False)
        ]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_lowest_price_tag"] == True
    assert result.iloc[0]["discount_status"] == "insufficient_data"


def test_missing_campaign_metadata():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"] == False
    assert result.iloc[0]["promotion_count"] == 0
    assert result.iloc[0]["has_lowest_price_tag"] == False


def test_invalid_promotion_json():
    products = pd.DataFrame({
        "original_price": [30000],
        "current_price": [24000],
        "promotions": ["invalid-json"]
    })

    result = analyze_advertised_discounts(products)

    assert result.iloc[0]["has_promotion"] == False
    assert result.iloc[0]["promotion_count"] == 0
