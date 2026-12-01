
from pathlib import Path
import re

import pandas as pd

from src.product_spec_analysis import (
    analyze_product_specs,
    extract_product_family,
    extract_model_codes,
    extract_processor_model,
    extract_ssd_capacity,
    extract_screen_size,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)

MISSING_FEATURES = {
    "product_family": "Ürün ailesi",
    "model_code": "Model kodu",
    "processor_model": "İşlemci",
    "ssd_gb": "SSD",
    "screen_size": "Ekran boyutu",
}


# Her özelliğin mevcut çıkarım fonksiyonunu belirliyoruz.

def extract_family_from_row(row):
    return extract_product_family(
        row["product_name"],
        row["brand"],
    )


def extract_model_code_from_row(row):
    return extract_model_codes(row["product_name"])


def extract_processor_from_row(row):
    return extract_processor_model(row["product_name"])


def extract_ssd_from_row(row):
    return extract_ssd_capacity(row["product_name"])


def extract_screen_size_from_row(row):
    return extract_screen_size(row["product_name"])


# Fonksiyonları özellik isimleriyle eşleştiriyoruz.

EXTRACTORS = {
    "product_family": extract_family_from_row,
    "model_code": extract_model_code_from_row,
    "processor_model": extract_processor_from_row,
    "ssd_gb": extract_ssd_from_row,
    "screen_size": extract_screen_size_from_row,
}


# Başlıkta açıkça bulunması beklenen bilgiler.

STRONG_EVIDENCE = {
    "product_family": (
        r"\bIDEAPAD\s+(?:SLIM\s*[35]|FLEX\s*5|"
        r"5\s*2-IN-1)\b"
    ),
    "model_code": (
        r"(?<![A-Z0-9])"
        r"(?:82|83)[A-Z0-9]{6,7}(?:TR|TX)"
        r"(?![A-Z0-9])"
    ),
    "processor_model": (
        r"\b(?:I[3579]\s*-?\s*\d{4,5}[A-Z]{0,2}|"
        r"(?:RYZEN\s*|R)[3579]\s*-?\s*\d{3,5}[A-Z]{0,2}|"
        r"N(?:100|200|300))\b"
    ),
    "ssd_gb": (
        r"\b(?:128|256|512|1024|1)"
        r"\s*(?:GB|TB|G)?\s*"
        r"(?:M\.?2\s*)?SSD\b"
    ),
    "screen_size": (
        r"(?<!\d)\d{2}(?:[.,]\d)?\s*"
        r"(?:['\"]|İNÇ|INÇ|INC)(?![A-Z])"
    ),
}


# Kesin olmayan ancak araştırma yapılmasını gerektiren ipuçları.

WEAK_EVIDENCE = {
    "product_family": ["IDEAPAD"],
    "model_code": ["IDEAPAD"],
    "processor_model": ["RYZEN", "CORE", "INTEL"],
    "ssd_gb": ["SSD", "GB", "TB"],
    "screen_size": ["IDEAPAD"],
}


def has_extracted_value(value):
    """Çıkarıcıdan anlamlı bir sonuç gelip gelmediğini kontrol eder."""

    if isinstance(value, (list, tuple, set)):
        return len(value) > 0

    return value is not None


def has_strong_evidence(feature, product_name):
    """Başlıkta açık ve güçlü bir bilgi işareti arar."""

    pattern = STRONG_EVIDENCE[feature]

    return re.search(pattern, product_name, re.IGNORECASE) is not None


def has_weak_evidence(feature, product_name):
    """Başlıkta araştırma gerektiren zayıf ipuçlarını arar."""

    keywords = WEAK_EVIDENCE[feature]

    return any(
        keyword in product_name
        for keyword in keywords
    )


def classify_missing_spec(feature, row):
    """Eksik özelliğin olası nedenini sınıflandırır."""

    product_name = str(row["product_name"]).upper()

    extractor = EXTRACTORS[feature]

    extracted_value = extractor(row)

    # Çıkarıcı bilgi bulabiliyorsa mevcut analizle tutarsızlık vardır.
    if has_extracted_value(extracted_value):
        return (
            "extractor_limitation",
            "Mevcut analizde eksik görünen bilgi çıkarıcı tarafından bulundu.",
        )

    # Başlıkta açık bilgi var ama çıkarıcı yakalayamıyor.
    if has_strong_evidence(feature, product_name):
        return (
            "extractor_limitation",
            "Başlıkta açık bilgi bulunmasına rağmen çıkarıcı sonuç üretemedi.",
        )

    # Başlıkta yalnızca araştırma yapmaya yetecek ipucu var.
    if has_weak_evidence(feature, product_name):
        return (
            "external_verification",
            "Başlıkta ilgili bilgiye dair ipucu var ancak kesin çıkarım yapılamıyor.",
        )

    return (
        "insufficient_information",
        "Başlıkta bu özelliği belirlemek için yeterli bilgi bulunmuyor.",
    )


def diagnose_missing_specs(specs_df):
    """Eksik özellikleri ürün bazında inceleyerek raporlar."""

    records = []

    for feature, feature_label in MISSING_FEATURES.items():

        missing_products = specs_df[
            specs_df[feature].isna()
        ]

        for _, product in missing_products.iterrows():

            status, reason = classify_missing_spec(
                feature,
                product,
            )

            records.append(
                {
                    "product_name": product["product_name"],
                    "feature": feature_label,
                    "status": status,
                    "reason": reason,
                }
            )

    return pd.DataFrame(
        records,
        columns=[
            "product_name",
            "feature",
            "status",
            "reason",
        ],
    )


def print_diagnostic_report(diagnostics):
    """Eksik özellik teşhis raporunu ekrana yazdırır."""

    print("\nEKSİK ÜRÜN ÖZELLİKLERİ TEŞHİS RAPORU")
    print("=" * 70)

    status_labels = {
        "extractor_limitation": "Çıkarıcı iyileştirmesi gerekli",
        "external_verification": "Harici doğrulama gerekli",
        "insufficient_information": "Yetersiz bilgi",
    }

    if diagnostics.empty:
        print("Eksik özellik bulunamadı.")
        return

    for status, label in status_labels.items():

        selected = diagnostics[
            diagnostics["status"] == status
        ]

        print(f"\n{label.upper()}")
        print("-" * 70)

        print(f"Toplam kayıt: {len(selected)}")

        for _, record in selected.iterrows():
            print(f"\nÜrün: {record['product_name']}")
            print(f"Eksik özellik: {record['feature']}")
            print(f"Neden: {record['reason']}")


def main():
    """Ürün özellikleri için eksik veri teşhisi yapar."""

    raw_df = pd.read_csv(CSV_PATH)

    specs_df = analyze_product_specs(raw_df)

    diagnostics = diagnose_missing_specs(specs_df)

    print_diagnostic_report(diagnostics)


if __name__ == "__main__":
    main()
