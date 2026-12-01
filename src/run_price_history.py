
from pathlib import Path

import pandas as pd

from src.price_history import calculate_price_history


PROJECT_ROOT = Path(__file__).resolve().parent.parent

SNAPSHOT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "price_snapshots.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "price_history.csv"
)


def main():
    """Fiyat snapshot verilerini analiz eder ve sonucu kaydeder."""

    snapshots = pd.read_csv(SNAPSHOT_PATH)

    history = calculate_price_history(snapshots)

    history.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    print("FİYAT GEÇMİŞİ ANALİZİ TAMAMLANDI!")
    print(f"Toplam gözlem: {len(history)}")
    print(
        "Farklı ilan sayısı:",
        history["listing_id"].nunique()
    )
    print(
        "Önceki fiyatı bulunan kayıt:",
        history["previous_price"].notna().sum()
    )
    print(f"Kaydedilen dosya: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
