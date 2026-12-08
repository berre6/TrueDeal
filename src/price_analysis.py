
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


def analyze_historical_prices(price_history):
    """İlanların geçmiş fiyat davranışlarını ayrı ayrı analiz eder."""

    required_columns = {
        "source",
        "listing_id",
        "merchant_id",
        "observed_at",
        "current_price",
    }

    missing_columns = required_columns - set(price_history.columns)

    if missing_columns:
        raise ValueError(f"Eksik sütunlar: {sorted(missing_columns)}")

    identity_columns = ["source", "listing_id", "merchant_id"]

    if price_history[identity_columns].isna().any().any():
        raise ValueError("İlan ve satıcı kimlik bilgileri eksik olamaz.")

    history = price_history.copy()

    history["observed_at"] = pd.to_datetime(
        history["observed_at"],
        errors="coerce",
        utc=True,
    )

    if history["observed_at"].isna().any():
        raise ValueError("Geçersiz gözlem tarihi bulundu.")

    history["current_price"] = pd.to_numeric(
        history["current_price"],
        errors="coerce",
    )

    valid_price_mask = (
        np.isfinite(history["current_price"])
        & (history["current_price"] > 0)
    )

    results = []

    for identity, group in history.groupby(identity_columns):
        group = group.sort_values("observed_at")

        valid_prices = group.loc[
            valid_price_mask.loc[group.index],
            "current_price",
        ]

        result = {
            "source": identity[0],
            "listing_id": identity[1],
            "merchant_id": identity[2],
            "observation_count": len(group),
            "valid_price_count": len(valid_prices),
            "first_price": np.nan,
            "last_price": np.nan,
            "minimum_price": np.nan,
            "maximum_price": np.nan,
            "average_price": np.nan,
            "total_change_percent": np.nan,
            "analysis_status": "insufficient_data",
        }

        if len(valid_prices) > 0:
            result["first_price"] = valid_prices.iloc[0]
            result["last_price"] = valid_prices.iloc[-1]
            result["minimum_price"] = valid_prices.min()
            result["maximum_price"] = valid_prices.max()
            result["average_price"] = valid_prices.mean()

        if len(valid_prices) >= 2:
            first_price = result["first_price"]
            last_price = result["last_price"]

            result["total_change_percent"] = (
                (last_price - first_price) / first_price
            ) * 100

            result["analysis_status"] = "sufficient_data"

        results.append(result)

    return pd.DataFrame(results)


def _build_verification_evidence(
    group,
    status_columns,
    verified_statuses,
    comparison_status,
):
    """Karşılaştırma grubunun teknik doğrulama kanıtlarını oluşturur."""

    field_names = {
        "processor_status": "processor",
        "ram_status": "ram",
        "ssd_status": "ssd",
        "screen_status": "screen",
    }

    verified_fields = []
    unverified_fields = []
    verification_summary = {}

    for status_column in status_columns:
        field_name = field_names[status_column]

        statuses = (
            group[status_column]
            .fillna("missing_status")
            .astype(str)
        )

        status_counts = (
            statuses.value_counts()
            .sort_index()
            .to_dict()
        )

        verification_summary[field_name] = {
            "status_counts": {
                status: int(count)
                for status, count in status_counts.items()
            },
            "all_listings_verified": bool(
                statuses.isin(verified_statuses).all()
            ),
        }

        if statuses.isin(verified_statuses).all():
            verified_fields.append(field_name)
        else:
            unverified_fields.append(field_name)

    if comparison_status == "verified_comparison":
        reliability = "high"
        reason = (
            "Tüm teknik özellikler doğrulanmış, ilanlar aynı model "
            "koduna ve referans konfigürasyonuna sahip."
        )

    elif verified_fields:
        reliability = "limited"

        if unverified_fields:
            reason = (
                "Karşılaştırma grubunda en az bir ilanda doğrulanmamış teknik özellikler bulunuyor: "
                "teknik özellikler bulunuyor: "
                + ", ".join(unverified_fields)
                + ". Bu nedenle kesin model eşleşmesi kabul edilmedi."
            )
        else:
            reason = (
                "Teknik özellikler doğrulanmış olsa da aynı model kodu "
                "ve referans konfigürasyonu kesin olarak doğrulanamadı."
            )

    else:
        reliability = "insufficient"
        reason = (
            "Karşılaştırma grubunda tüm ilanlar için doğrulanmış "
            "teknik özellik bulunmuyor. Fiyat farkı yalnızca "
            "mevcut ilan bilgileri üzerinden değerlendirilmelidir."
        )

    return {
        "verified_fields": json.dumps(
            verified_fields,
            ensure_ascii=False,
        ),
        "unverified_fields": json.dumps(
            unverified_fields,
            ensure_ascii=False,
        ),
        "verification_summary": json.dumps(
            verification_summary,
            ensure_ascii=False,
        ),
        "comparison_reliability": reliability,
        "comparison_reason": reason,
    }


def compare_seller_prices(products):
    """Aynı konfigürasyona ait ilanları satıcılar arasında karşılaştırır."""

    required_columns = {
        "brand",
        "product_family",
        "processor_model",
        "ram_gb",
        "ssd_gb",
        "screen_size",
        "model_code",
        "listing_id",
        "merchant_id",
        "current_price",
        "is_sold_out",
        "processor_status",
        "ram_status",
        "ssd_status",
        "screen_status",
    }

    missing_columns = required_columns - set(products.columns)

    if missing_columns:
        raise ValueError(f"Eksik sütunlar: {sorted(missing_columns)}")

    comparison = products.copy()

    configuration_columns = [
        "brand",
        "product_family",
        "processor_model",
        "ram_gb",
        "ssd_gb",
        "screen_size",
    ]

    status_columns = [
        "processor_status",
        "ram_status",
        "ssd_status",
        "screen_status",
    ]

    comparison = comparison.dropna(
        subset=configuration_columns + [
            "listing_id",
            "merchant_id",
        ]
    )

    # Çelişkili teknik özelliklere sahip ilanları çıkar.
    conflict_mask = comparison[status_columns].eq("conflict").any(axis=1)
    comparison = comparison.loc[~conflict_mask].copy()

    # Yalnızca stokta olduğu açıkça bilinen ilanları kullan.
    available_values = {
        False, 0, "false", "False", "FALSE", "0", "no", "No"
    }

    comparison = comparison[
        comparison["is_sold_out"].isin(available_values)
    ].copy()

    # Geçersiz fiyatları çıkar.
    comparison["current_price"] = pd.to_numeric(
        comparison["current_price"],
        errors="coerce",
    )

    valid_price_mask = (
        np.isfinite(comparison["current_price"])
        & (comparison["current_price"] > 0)
    )

    comparison = comparison.loc[valid_price_mask].copy()

    if comparison.empty:
        return pd.DataFrame()

    verified_statuses = {
        "verified_manufacturer",
        "verified_secondary",
    }

    results = []
    verified_indices = set()

    def create_comparison_result(group, configuration, status):
        """Bir ürün grubunun fiyat ve doğrulama karşılaştırmasını oluşturur."""

        seller_prices = (
            group.groupby("merchant_id")
            .agg(
                seller_price=("current_price", "min"),
                seller_listing_count=("listing_id", "nunique"),
            )
            .reset_index()
        )

        if len(seller_prices) < 2:
            return None

        lowest_price = seller_prices["seller_price"].min()
        highest_price = seller_prices["seller_price"].max()

        price_difference = highest_price - lowest_price
        price_difference_percent = (
            price_difference / lowest_price
        ) * 100

        model_codes = sorted(
            group["model_code"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        evidence = _build_verification_evidence(
            group=group,
            status_columns=status_columns,
            verified_statuses=verified_statuses,
            comparison_status=status,
        )

        return {
            "brand": configuration[0],
            "product_family": configuration[1],
            "processor_model": configuration[2],
            "ram_gb": configuration[3],
            "ssd_gb": configuration[4],
            "screen_size": configuration[5],
            "model_codes": model_codes,
            "listing_count": group["listing_id"].nunique(),
            "seller_count": len(seller_prices),
            "lowest_price": lowest_price,
            "highest_price": highest_price,
            "price_difference": price_difference,
            "price_difference_percent": price_difference_percent,
            "seller_price_details": seller_prices.to_dict("records"),
            "comparison_status": status,
            **evidence,
        }

    # Kesin karşılaştırmaya uygun ilanları belirle.
    all_specs_verified = comparison[status_columns].isin(
        verified_statuses
    ).all(axis=1)

    # Referans anahtarı varsa kesin karşılaştırma yap.
    if "reference_configuration_key" in comparison.columns:

        exact_candidates = comparison[
            all_specs_verified
            & comparison["reference_configuration_key"].notna()
        ].copy()

        # Aynı referans konfigürasyonuna sahip ilanları karşılaştır.
        for reference_key, group in exact_candidates.groupby(
            "reference_configuration_key",
            sort=False,
        ):
            # Referans anahtarı aynı olsa bile teknik özellikleri kontrol et.
            same_model_code = (
                group["model_code"].notna().all()
                and group["model_code"].nunique(dropna=False) == 1
            )

            same_technical_configuration = (
                same_model_code
                and all(
                    group[column].nunique(dropna=False) == 1
                    for column in configuration_columns
                )
            )

            if not same_technical_configuration:
                continue

            configuration = tuple(
                group.iloc[0][column]
                for column in configuration_columns
            )

            result = create_comparison_result(
                group,
                configuration,
                "verified_comparison",
            )

            if result is not None:
                results.append(result)
                verified_indices.update(group.index)

    # Kesin karşılaştırmaya girmeyen ilanları kısmi olarak değerlendir.
    partial_candidates = comparison.loc[
        ~comparison.index.isin(verified_indices)
    ].copy()

    for configuration, group in partial_candidates.groupby(
        configuration_columns,
        sort=False,
        dropna=False,
    ):
        result = create_comparison_result(
            group,
            configuration,
            "partial_comparison",
        )

        if result is not None:
            results.append(result)

    return pd.DataFrame(results)
