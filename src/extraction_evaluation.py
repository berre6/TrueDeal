
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import (
    extract_product_family,
    extract_model_codes,
    extract_processor_model,
    extract_ram_capacity,
    extract_ssd_capacity,
    extract_screen_size,
)


def extract_lenovo_family(product_name):
    """Lenovo ürün ailesini çıkarır."""

    return extract_product_family(product_name, "Lenovo")


# Her özellik için beklenen sonuçları belirliyoruz.
# Her tuple: (ürün başlığı, beklenen sonuç)

EVALUATION_CASES = {
    "Ürün ailesi": [
        ("Lenovo IdeaPad Slim 3 16GB", "IdeaPad Slim 3"),
        ("Lenovo IdeaPad Slim 5 16GB", "IdeaPad Slim 5"),
        ("Lenovo IdeaPad Flex 5 16GB", "IdeaPad Flex 5"),
    ],

    "Model kodu": [
        ("Lenovo IdeaPad Slim 3 83K1004ETR", ["83K1004ETR"]),
        ("Lenovo IdeaPad Slim 3 82XQ00RWTX", ["82XQ00RWTX"]),
        ("Lenovo IdeaPad Slim 3", []),
    ],

    "İşlemci": [
        (
            "Lenovo Laptop Intel Core i5-13420H",
            "INTEL_CORE_I5_13420H",
        ),
        (
            "Lenovo Laptop Ryzen 5 7520U",
            "AMD_RYZEN_5_7520U",
        ),
        (
            "Lenovo Laptop Ryzen 5 40",
            None,
        ),
    ],

    "RAM": [
        ("Lenovo Laptop 8GB RAM", 8),
        ("Lenovo Laptop 16GB RAM", 16),
        ("Lenovo Laptop 32GB RAM", 32),
    ],

    "SSD": [
        ("Lenovo Laptop 256GB SSD", 256),
        ("Lenovo Laptop 512GB SSD", 512),
        ("Lenovo Laptop 1TB SSD", 1024),
    ],

    "Ekran boyutu": [
        ('Lenovo Laptop 14" IPS', 14.0),
        ('Lenovo Laptop 15.6" FHD', 15.6),
        ("Lenovo Laptop 16 WUXGA", 16.0),
    ],
}


# Özellikleri çıkaran fonksiyonları eşleştiriyoruz.

EXTRACTORS = {
    "Ürün ailesi": extract_lenovo_family,
    "Model kodu": extract_model_codes,
    "İşlemci": extract_processor_model,
    "RAM": extract_ram_capacity,
    "SSD": extract_ssd_capacity,
    "Ekran boyutu": extract_screen_size,
}


def evaluate_extractor(feature, extractor, cases):
    """Bir çıkarıcının beklenen sonuçlara göre performansını ölçer."""

    records = []

    for product_name, expected in cases:

        actual = extractor(product_name)

        passed = actual == expected

        records.append(
            {
                "feature": feature,
                "product_name": product_name,
                "expected": expected,
                "actual": actual,
                "passed": passed,
            }
        )

    return records


def create_evaluation_report():
    """Bütün çıkarıcıların değerlendirme sonuçlarını toplar."""

    all_records = []

    for feature, cases in EVALUATION_CASES.items():

        extractor = EXTRACTORS[feature]

        records = evaluate_extractor(
            feature,
            extractor,
            cases,
        )

        all_records.extend(records)

    return pd.DataFrame(all_records)


def print_evaluation_report(results):
    """Değerlendirme sonuçlarını özetler."""

    print("\nÜRÜN ÖZELLİKLERİ ÇIKARIM DEĞERLENDİRMESİ")
    print("=" * 65)

    total_tests = len(results)
    passed_tests = results["passed"].sum()
    failed_tests = total_tests - passed_tests

    success_rate = (
        passed_tests / total_tests * 100
        if total_tests > 0
        else 0
    )

    print(f"Toplam test: {total_tests}")
    print(f"Başarılı: {passed_tests}")
    print(f"Başarısız: {failed_tests}")
    print(f"Başarı oranı: %{success_rate:.2f}")

    print("\nÖZELLİK BAZINDA SONUÇLAR")
    print("=" * 65)

    for feature in EVALUATION_CASES:

        selected = results[
            results["feature"] == feature
        ]

        passed = selected["passed"].sum()
        total = len(selected)

        rate = passed / total * 100 if total else 0

        print(
            f"{feature}: "
            f"{passed}/{total} başarılı "
            f"(%{rate:.2f})"
        )

    failed_records = results[
        results["passed"] == False
    ]

    print("\nBAŞARISIZ TESTLER")
    print("=" * 65)

    if failed_records.empty:
        print("Bütün değerlendirme örnekleri başarılı.")
    else:
        for _, record in failed_records.iterrows():

            print(f"\nÖzellik: {record['feature']}")
            print(f"Ürün: {record['product_name']}")
            print(f"Beklenen: {record['expected']}")
            print(f"Gerçek: {record['actual']}")


def main():
    """Çıkarıcıların performans değerlendirmesini başlatır."""

    results = create_evaluation_report()

    print_evaluation_report(results)


if __name__ == "__main__":
    main()
