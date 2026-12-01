
import numpy as np
import matplotlib.pyplot as plt


def detect_outliers_iqr(prices):
    """IQR yöntemiyle aykırı fiyat değerlerini tespit eder."""

    prices = np.asarray(prices, dtype=float)

    if len(prices) < 4:
        raise ValueError("En az 4 fiyat kaydı gerekli.")

    if not np.all(np.isfinite(prices)):
        raise ValueError("Fiyatlar sonlu sayılardan oluşmalı.")

    q1 = np.percentile(prices, 25)
    q3 = np.percentile(prices, 75)

    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outlier_mask = (
        (prices < lower_bound) |
        (prices > upper_bound)
    )

    return {
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "outlier_mask": outlier_mask,
        "outliers": prices[outlier_mask]
    }


def detect_outliers_zscore(prices, threshold=2.5):
    """Z-score yöntemiyle aykırı fiyat değerlerini tespit eder."""

    prices = np.asarray(prices, dtype=float)

    if len(prices) < 2:
        raise ValueError("En az 2 fiyat kaydı gerekli.")

    if not np.all(np.isfinite(prices)):
        raise ValueError("Fiyatlar sonlu sayılardan oluşmalı.")

    average = np.mean(prices)
    standard_deviation = np.std(prices)

    if standard_deviation == 0:
        raise ValueError(
            "Standart sapma sıfır olduğu için Z-score hesaplanamıyor."
        )

    z_scores = (prices - average) / standard_deviation

    outlier_mask = np.abs(z_scores) > threshold

    return {
        "average": average,
        "standard_deviation": standard_deviation,
        "z_scores": z_scores,
        "outlier_mask": outlier_mask,
        "outliers": prices[outlier_mask]
    }


def compare_outlier_results(prices, iqr_result, zscore_result):
    """IQR ve Z-score yöntemlerinin aykırı değer sonuçlarını karşılaştırır."""

    prices = np.asarray(prices, dtype=float)

    iqr_mask = iqr_result["outlier_mask"]
    zscore_mask = zscore_result["outlier_mask"]

    common_mask = iqr_mask & zscore_mask
    iqr_only_mask = iqr_mask & ~zscore_mask
    zscore_only_mask = ~iqr_mask & zscore_mask
    union_mask = iqr_mask | zscore_mask

    return {
        "common_outliers": prices[common_mask],
        "iqr_only": prices[iqr_only_mask],
        "zscore_only": prices[zscore_only_mask],
        "all_detected": prices[union_mask],
        "common_indices": np.where(common_mask)[0],
        "iqr_only_indices": np.where(iqr_only_mask)[0],
        "zscore_only_indices": np.where(zscore_only_mask)[0]
    }


if __name__ == "__main__":

    prices = np.array([
        24000, 24500, 25000, 25500,
        26000, 26500, 27000, 40000
    ])

    # IQR analizi
    iqr_result = detect_outliers_iqr(prices)

    # Z-score analizi
    zscore_result = detect_outliers_zscore(prices)

    # İki yöntemin karşılaştırılması
    comparison = compare_outlier_results(
        prices,
        iqr_result,
        zscore_result
    )

    print("IQR SONUÇLARI")
    print("Aykırı değerler:", iqr_result["outliers"])

    print("\nZ-SCORE SONUÇLARI")
    print("Z-score değerleri:", np.round(zscore_result["z_scores"], 2))
    print("Aykırı değerler:", zscore_result["outliers"])

    print("\nYÖNTEMLERİN KARŞILAŞTIRILMASI")
    print("Ortak tespit edilenler:", comparison["common_outliers"])
    print("Sadece IQR'ın buldukları:", comparison["iqr_only"])
    print("Sadece Z-score'un buldukları:", comparison["zscore_only"])
    print("En az bir yöntemin buldukları:", comparison["all_detected"])

    # Z-score grafiği
    normal_mask = ~zscore_result["outlier_mask"]
    outlier_mask = zscore_result["outlier_mask"]

    normal_indices = np.where(normal_mask)[0]
    outlier_indices = np.where(outlier_mask)[0]

    plt.figure(figsize=(10, 5))

    plt.plot(
        normal_indices,
        prices[normal_mask],
        color="blue",
        marker="o",
        label="Normal fiyatlar"
    )

    plt.scatter(
        outlier_indices,
        prices[outlier_mask],
        color="red",
        marker="x",
        s=120,
        label="Aykırı değer adayı"
    )

    plt.title("TrueDeal - Z-score Aykırı Değer Tespiti")
    plt.xlabel("Fiyat Kaydının Sırası")
    plt.ylabel("Fiyat (TL)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
