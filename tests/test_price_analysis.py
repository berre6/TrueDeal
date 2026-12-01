import numpy as np
import pytest

from src.price_analysis import (
    filter_valid_prices,
    get_price_statistics,
    calculate_price_changes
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


def test_calculate_price_changes():
    prices = np.array([1000, 1200, 900])

    differences, percentages = calculate_price_changes(prices)

    np.testing.assert_array_equal(differences, [200, -300])
    np.testing.assert_allclose(percentages, [20, -25])


def test_calculate_price_changes_with_one_price():
    prices = np.array([1000])

    with pytest.raises(ValueError):
        calculate_price_changes(prices)