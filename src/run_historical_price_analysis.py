
from pathlib import Path

import pandas as pd

from src.price_analysis import analyze_historical_prices


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "price_history.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "historical_price_analysis.csv"
)


def main():
    """Geçmiş fiyatları analiz eder ve sonuçları kaydeder."""

    price_history = pd.read_csv(INPUT_PATH)

    analysis = analyze_historical_prices(price_history)

    analysis.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig",
    )

    sufficient_data_count = (
        analysis["analysis_status"] == "sufficient_data"
    ).sum()

    print("TARİHSEL FİYAT ANALİZİ TAMAMLANDI!")
    print(f"Analiz edilen ilan: {len(analysis)}")
    print(f"Yeterli verisi bulunan ilan: {sufficient_data_count}")
    print(f"Yetersiz verili ilan: {len(analysis) - sufficient_data_count}")
    print(f"Kaydedilen dosya: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
