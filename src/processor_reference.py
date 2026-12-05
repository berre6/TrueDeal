
from pathlib import Path

import pandas as pd


# Model koduna göre kaynaklardan doğrulanan işlemci bilgileri.
# Kaynak türünü de saklıyoruz; ikincil kaynak ile üretici kaynağını
# aynı güven seviyesinde değerlendirmiyoruz.

PROCESSOR_REFERENCES = {
    "82XQ01D3TX": {
        "processor": "AMD_RYZEN_5_40",
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/2183?M=82XQ01D3TX"
        ),
    },
    "82XQ01D2TX": {
        "processor": "AMD_RYZEN_5_40",
        "source_type": "secondary",
        "source_name": "Epey",
        "source_url": (
            "https://www.epey.com/laptop/"
            "lenovo-ideapad-slim-3-82xq01d2tx.html"
        ),
    },
    "82XN00DCTX": {
        "processor": "AMD_RYZEN_5_40",
        "source_type": "secondary",
        "source_name": "Epey",
        "source_url": (
            "https://www.epey.com/laptop/"
            "lenovo-ideapad-slim-3-15amn8-82xn00dctx.html"
        ),
    },
}



def verify_processor_information(specs_df):
    """Çıkarılan işlemci bilgilerini referans kataloğuyla karşılaştırır."""

    results = []

    for _, row in specs_df.iterrows():
        model_code = row["model_code"]
        extracted_processor = row["processor_model"]

        reference = PROCESSOR_REFERENCES.get(model_code)

        if reference is None:
            status = "unverified"
            reference_processor = None
            source_type = None
            source_name = None
            source_url = None

        else:
            reference_processor = reference["processor"]
            source_type = reference["source_type"]
            source_name = reference["source_name"]
            source_url = reference["source_url"]

            if pd.isna(extracted_processor):
                status = "reference_available_extraction_missing"

            elif extracted_processor == reference_processor:
                if source_type == "manufacturer":
                    status = "verified_manufacturer"
                else:
                    status = "verified_secondary"

            else:
                status = "conflict"

        result = {
            "product_name": row["product_name"],
            "model_code": model_code,
            "extracted_processor": extracted_processor,
            "reference_processor": reference_processor,
            "verification_status": status,
            "source_type": source_type,
            "source_name": source_name,
            "source_url": source_url,
        }

        if "_verification_row_id" in specs_df.columns:
            result["_verification_row_id"] = row["_verification_row_id"]

        results.append(result)

    return pd.DataFrame(results)



def main():
    project_root = Path(__file__).resolve().parent.parent

    input_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    specs_df = pd.read_csv(input_path)

    results = verify_processor_information(specs_df)

    print("\nİŞLEMCİ REFERANS DOĞRULAMA RAPORU")
    print("=" * 100)

    print(f"İncelenen ürün: {len(results)}")

    print("\nDOĞRULAMA DURUMLARI")
    print("=" * 100)

    print(
        results["verification_status"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\nREFERANS BULUNAN ÜRÜNLER")
    print("=" * 100)

    referenced_products = results[
        results["reference_processor"].notna()
    ]

    if referenced_products.empty:
        print("Referans bulunan ürün yok.")
    else:
        print(
            referenced_products[
                [
                    "model_code",
                    "extracted_processor",
                    "reference_processor",
                    "verification_status",
                    "source_name",
                ]
            ].to_string(index=False)
        )

    output_path = (
        project_root
        / "data"
        / "processed"
        / "processor_verification.csv"
    )

    results.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nDoğrulama dosyası kaydedildi:")
    print(output_path)


if __name__ == "__main__":
    main()
