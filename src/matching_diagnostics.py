
from pathlib import Path

import pandas as pd

from src.product_spec_analysis import analyze_product_specs


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)


def diagnose_product_matching(specs_df):
    """İlan ve referans konfigürasyonu eşleştirmelerini ayrı inceler."""

    diagnostics = specs_df.copy()

    # Ham veri çıkarımındaki eksiklikler
    diagnostics["missing_model_code"] = (
        diagnostics["model_code"].isna()
    )

    diagnostics["missing_ram"] = (
        diagnostics["ram_gb"].isna()
    )

    diagnostics["missing_ssd"] = (
        diagnostics["ssd_gb"].isna()
    )

    diagnostics["missing_product_family"] = (
        diagnostics["product_family"].isna()
    )

    # Referans doğrulama sütunları yoksa eksik kabul edilir.
    # Ham değerleri doğrulanmış değer olarak kullanmıyoruz.
    if "verified_ram_gb" not in diagnostics.columns:
        diagnostics["verified_ram_gb"] = float("nan")

    if "verified_ssd_gb" not in diagnostics.columns:
        diagnostics["verified_ssd_gb"] = float("nan")

    # Referans doğrulama eksiklikleri
    diagnostics["missing_verified_ram"] = (
        diagnostics["verified_ram_gb"].isna()
    )

    diagnostics["missing_verified_ssd"] = (
        diagnostics["verified_ssd_gb"].isna()
    )

    # İlan konfigürasyon anahtarı
    # Eski test verileri için geçici uyumluluk sağlanır.
    if "listing_configuration_key" in diagnostics.columns:
        listing_key = diagnostics["listing_configuration_key"]

    elif "configuration_key" in diagnostics.columns:
        listing_key = diagnostics["configuration_key"]

    else:
        raise ValueError(
            "İlan konfigürasyon anahtarı bulunamadı."
        )

    diagnostics["missing_listing_configuration_key"] = (
        listing_key.isna()
    )

    diagnostics["matching_status"] = "matched"

    diagnostics.loc[
        diagnostics["missing_listing_configuration_key"],
        "matching_status"
    ] = "unmatched"

    # Referans konfigürasyon anahtarı
    if "reference_configuration_key" in diagnostics.columns:
        reference_key = diagnostics["reference_configuration_key"]
    else:
        reference_key = pd.Series(
            float("nan"),
            index=diagnostics.index
        )

    diagnostics["missing_reference_configuration_key"] = (
        reference_key.isna()
    )

    diagnostics["reference_matching_status"] = "matched"

    diagnostics.loc[
        diagnostics["missing_reference_configuration_key"],
        "reference_matching_status"
    ] = "unmatched"

    return diagnostics


def summarize_matching_diagnostics(diagnostics):
    """İlan ve referans eşleştirme başarılarını ayrı hesaplar."""

    total = len(diagnostics)

    matched_products = (
        diagnostics["matching_status"] == "matched"
    ).sum()

    reference_matched_products = (
        diagnostics["reference_matching_status"] == "matched"
    ).sum()

    summary = {
        "total_products": total,

        # İlan eşleştirmesi
        "matched_products": matched_products,

        "unmatched_products": (
            diagnostics["matching_status"] == "unmatched"
        ).sum(),

        "missing_listing_configuration_key": (
            diagnostics["missing_listing_configuration_key"]
        ).sum(),

        # Referans eşleştirmesi
        "reference_matched_products": reference_matched_products,

        "reference_unmatched_products": (
            diagnostics["reference_matching_status"] == "unmatched"
        ).sum(),

        "missing_reference_configuration_key": (
            diagnostics["missing_reference_configuration_key"]
        ).sum(),

        # Ham veri çıkarımı
        "missing_model_code": (
            diagnostics["missing_model_code"]
        ).sum(),

        "missing_ram": (
            diagnostics["missing_ram"]
        ).sum(),

        "missing_ssd": (
            diagnostics["missing_ssd"]
        ).sum(),

        "missing_product_family": (
            diagnostics["missing_product_family"]
        ).sum(),

        # Referans doğrulaması
        "missing_verified_ram": (
            diagnostics["missing_verified_ram"]
        ).sum(),

        "missing_verified_ssd": (
            diagnostics["missing_verified_ssd"]
        ).sum(),
    }

    # İlan eşleştirme başarı oranı
    summary["matching_success_rate"] = (
        matched_products / total * 100
        if total > 0 else 0
    )

    # Referans eşleştirme başarı oranı
    summary["reference_matching_success_rate"] = (
        reference_matched_products / total * 100
        if total > 0 else 0
    )

    return summary


def main():
    """Ürün eşleştirme kalitesini raporlar."""

    df = pd.read_csv(CSV_PATH)

    specs_df = analyze_product_specs(df)

    diagnostics = diagnose_product_matching(specs_df)

    summary = summarize_matching_diagnostics(diagnostics)

    print("ÜRÜN EŞLEŞTİRME KALİTESİ RAPORU")
    print("=" * 70)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nİLAN EŞLEŞTİRMESİ YAPILAMAYAN ÜRÜNLER")
    print("=" * 100)

    unmatched_listings = diagnostics[
        diagnostics["matching_status"] == "unmatched"
    ]

    listing_columns = [
        "product_name",
        "missing_model_code",
        "missing_ram",
        "missing_ssd",
        "missing_listing_configuration_key",
    ]

    print(
        unmatched_listings[listing_columns].to_string(index=False)
    )

    print("\nREFERANS EŞLEŞTİRMESİ YAPILAMAYAN ÜRÜNLER")
    print("=" * 100)

    unmatched_references = diagnostics[
        diagnostics["reference_matching_status"] == "unmatched"
    ]

    reference_columns = [
        "product_name",
        "missing_verified_ram",
        "missing_verified_ssd",
        "missing_reference_configuration_key",
    ]

    print(
        unmatched_references[reference_columns].to_string(index=False)
    )


if __name__ == "__main__":
    main()
