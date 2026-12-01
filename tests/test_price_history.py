
import pandas as pd

from src.price_history import calculate_price_history


def test_calculate_price_history():
    """Fiyat değişiminin doğru hesaplanmasını test eder."""

    snapshots = pd.DataFrame([
        {
            "source": "trendyol",
            "listing_id": "A123",
            "observed_at": "2026-11-28T10:00:00Z",
            "current_price": 35000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "observed_at": "2026-11-29T10:00:00Z",
            "current_price": 34000,
        },
        {
            "source": "trendyol",
            "listing_id": "A123",
            "observed_at": "2026-11-30T10:00:00Z",
            "current_price": 32000,
        },
    ])

    result = calculate_price_history(snapshots)

    assert result["previous_price"].iloc[0] != result["previous_price"].iloc[0]
    assert result["previous_price"].iloc[1] == 35000
    assert result["price_difference"].iloc[1] == -1000
    assert round(result["price_change_percent"].iloc[1], 2) == -2.86
    assert result["previous_price"].iloc[2] == 34000
    assert result["price_difference"].iloc[2] == -2000
    assert round(result["price_change_percent"].iloc[2], 2) == -5.88
