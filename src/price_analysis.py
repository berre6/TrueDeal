
import json

import numpy as np
import pandas as pd


def filter_valid_prices(prices):
    """Pozitif ve sonlu fiyat değerlerini döndürür."""
    prices = np.asarray(prices, dtype=float)

    valid_mask = np.isfinite(prices) & (prices > 0)

    return prices[valid_mask]


def get_price_statistics(prices):
    """Fiyat geçmişinin temel istatistiklerini hesaplar."""
    if len(prices) == 0:
        raise ValueError("İstatistik hesaplamak için fiyat verisi gerekli.")

    return {
        "average": np.mean(prices),
        "median": np.median(prices),
        "minimum": np.min(prices),
        "maximum": np.max(prices),
        "standard_deviation": np.std(prices)
    }


def calculate_price_changes(prices):
    """Ardışık fiyat farklarını ve yüzdesel değişimleri hesaplar."""
    if len(prices) < 2:
        raise ValueError("Değişim hesaplamak için en az iki fiyat gerekli.")

    differences = np.diff(prices)
    percentage_changes = differences / prices[:-1] * 100

    return differences, percentage_changes


def calculate_advertised_discount(original_price, current_price):
    """İlanda gösterilen eski ve güncel fiyat arasındaki farkı hesaplar."""
    original_price = float(original_price)
    current_price = float(current_price)

    if not np.isfinite(original_price) or original_price <= 0:
        raise ValueError("Eski fiyat pozitif ve sonlu olmalıdır.")

    if not np.isfinite(current_price) or current_price <= 0:
        raise ValueError("Güncel fiyat pozitif ve sonlu olmalıdır.")

    discount_amount = original_price - current_price
    discount_percentage = discount_amount / original_price * 100

    return {
        "original_price": original_price,
        "current_price": current_price,
        "discount_amount": discount_amount,
        "discount_percentage": discount_percentage
    }


def _classify_price_fields(current_price, discounted_price):
    """API'den gelen iki fiyat alanının durumunu karşılaştırır."""
    if pd.isna(current_price) or pd.isna(discounted_price):
        return "missing_price_value"

    try:
        current_price = float(current_price)
        discounted_price = float(discounted_price)
    except (ValueError, TypeError):
        return "invalid_price_value"

    if (
        not np.isfinite(current_price)
        or not np.isfinite(discounted_price)
        or current_price <= 0
        or discounted_price <= 0
    ):
        return "invalid_price_value"

    if current_price == discounted_price:
        return "same_value"

    return "different_values"


def _parse_metadata(value):
    """Kampanya veya etiket verisini Python listesine dönüştürür."""
    if isinstance(value, list):
        return value

    if not isinstance(value, str) or not value.strip():
        return []

    try:
        parsed_value = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []

    if isinstance(parsed_value, list):
        return parsed_value

    return []


def analyze_advertised_discounts(products):
    """Ürünlerin fiyat iddialarını, kampanyalarını ve etiketlerini analiz eder."""
    required_columns = {"current_price", "original_price"}
    missing_columns = required_columns - set(products.columns)

    if missing_columns:
        raise ValueError(
            f"Eksik sütunlar: {sorted(missing_columns)}"
        )

    results = []

    for _, product in products.iterrows():
        original_price = product["original_price"]
        current_price = product["current_price"]
        discounted_price = product.get("discounted_price")

        promotions = _parse_metadata(product.get("promotions"))
        tags = _parse_metadata(product.get("tags"))

        valid_promotions = [
            item for item in promotions
            if isinstance(item, dict)
        ]

        valid_tags = [
            item for item in tags
            if isinstance(item, dict)
        ]

        has_lowest_price_tag = any(
            tag.get("type") == "LowestPrice"
            or (
                isinstance(tag.get("tag"), str)
                and tag["tag"].startswith("lowest_price_duration_")
            )
            for tag in valid_tags
        )

        result = {
            "product_name": product.get("product_name"),
            "original_price": original_price,
            "current_price": current_price,
            "discounted_price": discounted_price,
            "discount_amount": np.nan,
            "discount_percentage": np.nan,
            "discount_status": "insufficient_data",
            "price_field_status": _classify_price_fields(
                current_price,
                discounted_price
            ),
            "has_promotion": len(valid_promotions) > 0,
            "promotion_count": len(valid_promotions),
            "has_lowest_price_tag": has_lowest_price_tag
        }

        try:
            discount = calculate_advertised_discount(
                original_price,
                current_price
            )

            result["discount_amount"] = discount["discount_amount"]
            result["discount_percentage"] = discount["discount_percentage"]

            if discount["discount_amount"] > 0:
                result["discount_status"] = "price_reduction_claimed"
            elif discount["discount_amount"] == 0:
                result["discount_status"] = "no_price_reduction"
            else:
                result["discount_status"] = "price_increased"

        except (ValueError, TypeError):
            pass

        results.append(result)

    return pd.DataFrame(results)


if __name__ == "__main__":
    prices = np.array([25000, 27000, 26500, 24000, 23500])

    valid_prices = filter_valid_prices(prices)

    statistics = get_price_statistics(valid_prices)
    differences, percentage_changes = calculate_price_changes(valid_prices)

    print("FİYAT İSTATİSTİKLERİ")

    for name, value in statistics.items():
        print(f"{name}: {value:.2f}")

    print("\nFİYAT DEĞİŞİMLERİ")
    print("Fiyat farkları:", differences)
    print("Yüzdesel değişimler:", np.round(percentage_changes, 2))

    discount = calculate_advertised_discount(30000, 24000)

    print("\nİLAN EDİLEN İNDİRİM")
    for name, value in discount.items():
        print(f"{name}: {value:.2f}")
