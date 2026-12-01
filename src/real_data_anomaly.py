
from pathlib import Path

import numpy as np
import pandas as pd

from src.anomaly_detection import (
    detect_outliers_iqr,
    detect_outliers_zscore
)


def analyze_price_history(df):
    """Ürün ve satıcı bazında aykırı fiyat analizi yapar."""

    required_columns = {"product", "seller", "date", "price"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Veri setinde gerekli sütunlar bulunmuyor.")

    data = df.copy()

    data["price"] = pd.to_numeric(data["price"], errors="coerce")

    if data["price"].isna().any():
        raise ValueError("Fiyat sütununda geçersiz değerler var.")

    if not np.all(np.isfinite(data["price"])):
        raise ValueError("Fiyatlar sonlu sayılardan oluşmalı.")

    if (data["price"] <= 0).any():
        raise ValueError("Fiyatlar pozitif olmalı.")

    grouped_results = []

    # Her ürün ve satıcı için ayrı analiz yap
    for (product, seller), group in data.groupby(
        ["product", "seller"],
        sort=False
    ):

        group = group.copy()

        prices = group["price"].to_numpy(dtype=float)

        group["iqr_checked"] = False
        group["iqr_outlier"] = False

        group["zscore_checked"] = False
        group["zscore_outlier"] = False

        # IQR için en az 4 kayıt gerekli
        if len(prices) >= 4:

            iqr_result = detect_outliers_iqr(prices)

            group["iqr_checked"] = True
            group["iqr_outlier"] = iqr_result["outlier_mask"]

        # Z-score için en az 2 kayıt ve sıfırdan farklı standart sapma gerekli
        if len(prices) >= 2 and np.std(prices) > 0:

            zscore_result = detect_outliers_zscore(prices)

            group["zscore_checked"] = True
            group["zscore_outlier"] = zscore_result["outlier_mask"]

        # En az bir yöntem aykırı bulduysa True
        group["any_outlier"] = (
            group["iqr_outlier"] |
            group["zscore_outlier"]
        )

        grouped_results.append(group)

    # Analiz edilen grupları tek DataFrame üzerinde birleştir
    result = pd.concat(grouped_results)

    result = result.sort_values(
        ["product", "seller", "date"]
    ).reset_index(drop=True)

    return result


if __name__ == "__main__":

    # Proje ana dizinini bul
    project_root = Path(__file__).resolve().parents[1]

    data_path = project_root / "data" / "raw" / "price_history.csv"

    # CSV dosyasını oku
    df = pd.read_csv(data_path)

    df["date"] = pd.to_datetime(df["date"])

    # Gerçek fiyat geçmişini analiz et
    result = analyze_price_history(df)

    print("ÜRÜN VE SATICI BAZINDA AYKIRI DEĞER ANALİZİ")

    columns = [
        "product",
        "seller",
        "date",
        "price",
        "iqr_checked",
        "iqr_outlier",
        "zscore_checked",
        "zscore_outlier",
        "any_outlier"
    ]

    print(result[columns].to_string(index=False))

    # Aykırı değer adaylarını göster
    anomalies = result[result["any_outlier"]]

    print("\nAYKIRI DEĞER ADAYLARI")

    if anomalies.empty:
        print("Herhangi bir aykırı değer adayı bulunamadı.")
    else:
        print(
            anomalies[
                ["product", "seller", "date", "price"]
            ].to_string(index=False)
        )
