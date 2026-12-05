
import re
from pathlib import Path

import pandas as pd

from src.processor_reference import verify_processor_information
from src.ram_reference import verify_ram_information
from src.ssd_reference import verify_ssd_information
from src.screen_size_reference import verify_screen_size_information


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "trendyol_products.csv"
)


def extract_model_codes(product_name):
    """Ürün adından Lenovo model kodlarını çıkarır."""

    if not isinstance(product_name, str):
        return []

    pattern = (
        r"(?<![A-Z0-9])"
        r"((?:82|83)[A-Z0-9]{6,7}(?:TR|TX)(?:\d{3})?)"
        r"\b"
    )

    return re.findall(pattern, product_name.upper())


def extract_product_family(product_name, brand):
    """Markaya göre ürün ailesini ürün adından belirler."""

    if not isinstance(product_name, str):
        return None

    if not isinstance(brand, str):
        return None

    normalized_name = product_name.upper()
    normalized_brand = brand.upper()

    family_patterns = {
        "LENOVO": [
            (r"\bIDEAPAD\s+5\s+2-IN-1\b", "IdeaPad 5 2-in-1"),
            (r"\bIDEAPAD\s+SLIM\s+3\b", "IdeaPad Slim 3"),
            (r"\bIDEAPAD\s+SLIM\s+5\b", "IdeaPad Slim 5"),
            (r"\bIDEAPAD\s+FLEX\s+5\b", "IdeaPad Flex 5"),
            (r"\bIDEAPAD\s+5\b", "IdeaPad 5"),
        ],
        "APPLE": [
            (r"\bMACBOOK\s+AIR\b", "MacBook Air"),
            (r"\bMACBOOK\s+PRO\b", "MacBook Pro"),
        ],
    }

    patterns = family_patterns.get(normalized_brand, [])

    for pattern, family_name in patterns:
        if re.search(pattern, normalized_name):
            return family_name

    return None


def extract_ram_capacity(product_name):
    """Ürün adından RAM kapasitesini çıkarır."""

    if not isinstance(product_name, str):
        return None

    normalized_name = product_name.upper()

    pattern = r"(?<!\d)(4|8|16|32|64)\s*GB?\b"

    matches = re.findall(pattern, normalized_name)

    if not matches:
        return None

    return int(matches[0])


def extract_ssd_capacity(product_name):
    """Ürün adından SSD kapasitesini GB cinsinden çıkarır."""

    if not isinstance(product_name, str):
        return None

    normalized_name = product_name.upper()

    pattern = (
        r"(?<!\d)(128|256|512|1024|1)"
        r"\s*(GB|G|TB)?\s*"
        r"(?:M\.?2\s*)?SSD\b"
    )

    match = re.search(pattern, normalized_name)

    if not match:
        return None

    capacity = int(match.group(1))
    unit = match.group(2)

    if capacity == 1 and unit != "TB":
        return None

    if unit == "TB":
        capacity *= 1024

    return capacity


def extract_processor_model(product_name):
    """Ürün adından desteklenen işlemci modelini çıkarır."""

    if not isinstance(product_name, str):
        return None

    normalized_name = product_name.upper()

    intel_core_pattern = (
        r"\bI([3579])\s*-?\s*"
        r"(\d{4,5}[A-Z]{0,2})\b"
    )

    intel_core_match = re.search(
        intel_core_pattern,
        normalized_name
    )

    if intel_core_match:
        series = intel_core_match.group(1)
        model = intel_core_match.group(2)

        return f"INTEL_CORE_I{series}_{model}"

    intel_n_pattern = r"\bN(100|200|300)\b"

    intel_n_match = re.search(
        intel_n_pattern,
        normalized_name
    )

    if intel_n_match:
        return f"INTEL_N{intel_n_match.group(1)}"

    amd_ryzen_pattern = (
        r"\b(?:RYZEN\s*|R)"
        r"([3579])\s*-?\s*"
        r"(\d{2,5}(?!\s*GB\b)[A-Z]{0,2})\b"
    )

    amd_ryzen_match = re.search(
        amd_ryzen_pattern,
        normalized_name
    )

    if amd_ryzen_match:
        series = amd_ryzen_match.group(1)
        model = amd_ryzen_match.group(2)

        return f"AMD_RYZEN_{series}_{model}"

    return None


def extract_screen_size(product_name):
    """Ürün adından ekran boyutunu inç cinsinden çıkarır."""

    if not isinstance(product_name, str):
        return None

    normalized_name = product_name.upper()

    explicit_pattern = (
        r"(?<!\d)"
        r"(\d{2}(?:[.,]\d)?)"
        r"\s*(?:['\"]|İNÇ|INÇ|INC)(?![A-Z])"
    )

    explicit_match = re.search(
        explicit_pattern,
        normalized_name
    )

    if explicit_match:
        return float(
            explicit_match.group(1).replace(",", ".")
        )

    contextual_pattern = (
        r"(?<!\d)"
        r"(\d{2}(?:[.,]\d)?)"
        r"\s+"
        r"(?:FHD\+?|FULL\s*HD|WUXGA|UHD|QHD)"
        r"(?![A-Z0-9])"
    )

    contextual_match = re.search(
        contextual_pattern,
        normalized_name
    )

    if contextual_match:
        return float(
            contextual_match.group(1).replace(",", ".")
        )

    return None


def _create_configuration_key(
    brand,
    model_code,
    ram,
    ssd
):
    """Verilen RAM ve SSD değerleriyle konfigürasyon anahtarı üretir."""

    if (
        not isinstance(brand, str)
        or pd.isna(model_code)
        or pd.isna(ram)
        or pd.isna(ssd)
    ):
        return None

    return (
        f"{brand.upper()}_"
        f"{model_code}_"
        f"{int(ram)}GB_"
        f"{int(ssd)}GB"
    )


def create_listing_configuration_key(row):
    """İlandan çıkarılan RAM ve SSD değerleriyle anahtar üretir."""

    return _create_configuration_key(
        brand=row["brand"],
        model_code=row["model_code"],
        ram=row["ram_gb"],
        ssd=row["ssd_gb"]
    )


def create_reference_configuration_key(row):
    """Referanslarla doğrulanmış RAM ve SSD değerleriyle anahtar üretir."""

    return _create_configuration_key(
        brand=row["brand"],
        model_code=row["model_code"],
        ram=row["verified_ram_gb"],
        ssd=row["verified_ssd_gb"]
    )


def create_configuration_key(row):
    """Eski kullanım için referans anahtarını üretir."""

    return create_reference_configuration_key(row)



def _integrate_verification_results(
    specs_df,
    verification_df,
    attribute,
    reference_column
):
    """Doğrulama sonuçlarını benzersiz satır kimliğiyle ürünlere ekler."""

    row_id_column = "_verification_row_id"

    if row_id_column not in specs_df.columns:
        raise ValueError(
            "Ürün tablosunda doğrulama satır kimliği bulunamadı."
        )

    if row_id_column not in verification_df.columns:
        raise ValueError(
            "Doğrulama sonuçlarında satır kimliği bulunamadı."
        )

    if specs_df[row_id_column].isna().any():
        raise ValueError(
            "Ürün tablosunda eksik doğrulama satır kimliği bulundu."
        )

    if verification_df[row_id_column].isna().any():
        raise ValueError(
            "Doğrulama sonuçlarında eksik satır kimliği bulundu."
        )

    if specs_df[row_id_column].duplicated().any():
        raise ValueError(
            "Ürün tablosunda tekrarlanan doğrulama satır kimliği bulundu."
        )

    if verification_df[row_id_column].duplicated().any():
        raise ValueError(
            "Doğrulama sonuçlarında tekrarlanan satır kimliği bulundu."
        )

    specs_ids = set(specs_df[row_id_column])
    verification_ids = set(verification_df[row_id_column])

    if specs_ids != verification_ids:
        raise ValueError(
            "Ürün ve doğrulama kayıtlarının kimlikleri eşleşmiyor."
        )

    aligned_results = (
        verification_df
        .set_index(row_id_column)
        .reindex(specs_df[row_id_column].tolist())
        .reset_index(drop=True)
    )

    specs_df = specs_df.copy()

    specs_df[reference_column] = (
        aligned_results[reference_column].to_numpy()
    )

    accepted_statuses = [
        "verified_manufacturer",
        "verified_secondary",
        "reference_available_extraction_missing",
    ]

    verified_column = f"verified_{attribute}"

    specs_df[verified_column] = (
        aligned_results[reference_column]
        .where(
            aligned_results["verification_status"].isin(
                accepted_statuses
            )
        )
        .to_numpy()
    )

    specs_df[f"{attribute}_status"] = (
        aligned_results["verification_status"].to_numpy()
    )

    specs_df[f"{attribute}_source"] = (
        aligned_results["source_name"].to_numpy()
    )

    specs_df[f"{attribute}_source_type"] = (
        aligned_results["source_type"].to_numpy()
    )

    specs_df[f"{attribute}_source_url"] = (
        aligned_results["source_url"].to_numpy()
    )

    return specs_df



def integrate_all_verifications(specs_df):
    """Dört donanım özelliğinin doğrulama sonuçlarını birleştirir."""

    row_id_column = "_verification_row_id"

    specs_df = specs_df.copy()

    if row_id_column in specs_df.columns:
        raise ValueError(
            "Ürün tablosunda ayrılmış doğrulama kimliği sütunu zaten mevcut."
        )

    # Her kayıt için analiz süresince geçerli benzersiz kimlik oluştur.
    specs_df[row_id_column] = range(len(specs_df))

    processor_results = verify_processor_information(specs_df)

    specs_df = _integrate_verification_results(
        specs_df,
        processor_results,
        "processor",
        "reference_processor"
    )

    ram_results = verify_ram_information(specs_df)

    specs_df = _integrate_verification_results(
        specs_df,
        ram_results,
        "ram_gb",
        "reference_ram_gb"
    )

    ssd_results = verify_ssd_information(specs_df)

    specs_df = _integrate_verification_results(
        specs_df,
        ssd_results,
        "ssd_gb",
        "reference_ssd_gb"
    )

    screen_size_results = verify_screen_size_information(specs_df)

    specs_df = _integrate_verification_results(
        specs_df,
        screen_size_results,
        "screen_size",
        "reference_screen_size"
    )

    # Geçici kimlik artık gerekli değil.
    specs_df = specs_df.drop(columns=[row_id_column])

    return specs_df



def analyze_product_specs(df):
    """Ürünlerin kimlik ve donanım özelliklerini çıkarır."""

    results = []

    for _, row in df.iterrows():
        product_name = row["product_name"]
        brand = row["brand"]

        model_codes = extract_model_codes(product_name)

        model_code = (
            model_codes[0]
            if len(model_codes) == 1
            else None
        )

        results.append({
            "product_id": row["product_id"],
            "listing_id": row["listing_id"],
            "brand": brand,
            "product_family": extract_product_family(
                product_name,
                brand
            ),
            "model_code": model_code,
            "processor_model": extract_processor_model(product_name),
            "ram_gb": extract_ram_capacity(product_name),
            "ssd_gb": extract_ssd_capacity(product_name),
            "merchant_id": row["merchant_id"],
            "current_price": row["current_price"],
            "product_name": product_name,
            "screen_size": extract_screen_size(product_name),
        })

    specs_df = pd.DataFrame(results)

    # Önce teknik özellikleri referanslarla doğrula.
    specs_df = integrate_all_verifications(specs_df)

    # İlan başlığındaki teknik özelliklere göre anahtar üret.
    specs_df["listing_configuration_key"] = specs_df.apply(
        create_listing_configuration_key,
        axis=1
    )

    # Referanslarla doğrulanmış teknik özelliklere göre anahtar üret.
    specs_df["reference_configuration_key"] = specs_df.apply(
        create_reference_configuration_key,
        axis=1
    )

    # Eski modüllerle uyumluluk için mevcut sütunu koru.
    specs_df["configuration_key"] = (
        specs_df["reference_configuration_key"]
    )

    return specs_df


def analyze_configurations(specs_df):
    """Aynı ilan konfigürasyonuna sahip ürünleri gruplar."""

    valid_specs = specs_df.dropna(
        subset=["listing_configuration_key"]
    )

    summary = (
        valid_specs
        .groupby("listing_configuration_key")
        .agg(
            listing_count=("listing_id", "nunique"),
            unique_sellers=("merchant_id", "nunique"),
            minimum_price=("current_price", "min"),
            maximum_price=("current_price", "max")
        )
        .reset_index()
    )

    return summary


def main():
    """Ürün kimliklerini ve donanım özelliklerini analiz eder."""

    df = pd.read_csv(CSV_PATH)

    specs_df = analyze_product_specs(df)
    summary = analyze_configurations(specs_df)

    attributes = [
        ("İŞLEMCİ", "processor_status"),
        ("RAM", "ram_gb_status"),
        ("SSD", "ssd_gb_status"),
        ("EKRAN BOYUTU", "screen_size_status"),
    ]

    print("ÜRÜN KİMLİKLERİ VE DONANIM DOĞRULAMASI")
    print("=" * 140)

    display_columns = [
        "brand",
        "product_family",
        "model_code",
        "processor_model",
        "verified_processor",
        "processor_status",
        "ram_gb",
        "verified_ram_gb",
        "ram_gb_status",
        "ssd_gb",
        "verified_ssd_gb",
        "ssd_gb_status",
        "screen_size",
        "verified_screen_size",
        "screen_size_status",
        "listing_configuration_key",
        "reference_configuration_key",
    ]

    print(
        specs_df[display_columns].to_string(index=False)
    )

    for attribute_name, status_column in attributes:
        print(f"\n{attribute_name} DOĞRULAMA DURUMLARI")
        print("=" * 100)

        print(
            specs_df[status_column]
            .value_counts(dropna=False)
            .to_string()
        )

    print("\nİLAN KONFİGÜRASYONU ÖZETİ")
    print("=" * 100)

    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
