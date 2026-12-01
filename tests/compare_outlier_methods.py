
import numpy as np

from src.anomaly_detection import (
    detect_outliers_iqr,
    detect_outliers_zscore,
    compare_outlier_results
)


prices = np.array([
    10, 10, 10, 10, 10,
    10, 10, 10, 100, 100
])

iqr_result = detect_outliers_iqr(prices)
zscore_result = detect_outliers_zscore(prices)

comparison = compare_outlier_results(
    prices,
    iqr_result,
    zscore_result
)

print("IQR SONUÇLARI")
print(iqr_result["outliers"])

print("\nZ-SCORE SONUÇLARI")
print(zscore_result["outliers"])

print("\nKARŞILAŞTIRMA")
print("Ortak tespit:", comparison["common_outliers"])
print("Sadece IQR:", comparison["iqr_only"])
print("Sadece Z-score:", comparison["zscore_only"])
print("Birleşik sonuç:", comparison["all_detected"])
