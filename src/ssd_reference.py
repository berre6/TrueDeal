
import pandas as pd


# Model koduna göre kaynaklardan doğrulanan SSD bilgileri.
# Üretici ve ikincil kaynakları ayrı güven seviyelerinde tutuyoruz.

SSD_REFERENCES = {
    "82XQ01D3TX": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": "https://psref.lenovo.com/Detail/2183?M=82XQ01D3TX",
    },
    "82XQ01D2TX": {
        "ssd_gb": 512,
        "source_type": "secondary",
        "source_name": "Epey",
        "source_url": (
            "https://www.epey.com/laptop/"
            "lenovo-ideapad-slim-3-82xq01d2tx.html"
        ),
    },
    "82XN00DCTX": {
        "ssd_gb": 512,
        "source_type": "secondary",
        "source_name": "Epey",
        "source_url": (
            "https://www.epey.com/laptop/"
            "lenovo-ideapad-slim-3-15amn8-82xn00dctx.html"
        ),
    },
    "82X700G1TX": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad_Slim_3_15IRU8?M=82X700G1TX"
        ),
    },
    "82XQ00RWTX": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad/IdeaPad_Slim_3_15AMN8?M=82XQ00RWTX"
        ),
    },
    "82XQ00SFTX": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad_Slim_3_15AMN8?M=82XQ00SFTX"
        ),
    },
    "83K1004ETR": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad_Slim_3_15IRH10?M=83K1004ETR"
        ),
    },
    "83K20073TR": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad_Slim_3_16IRH10?M=83K20073TR"
        ),
    },
    "82XQ00JKTX": {
        "ssd_gb": 512,
        "source_type": "secondary",
        "source_name": "Arçelik",
        "source_url": (
            "https://www.arcelik.com.tr/laptop/"
            "lenovo-ryzen-5-8-512-82xq00jktx-bilgisayar"
        ),
    },

    # Yeni üretici doğrulamaları
    "83K700PTTR": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "?M=83K700PTTR"
        ),
    },
    "83K800DKTR": {
        "ssd_gb": 512,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad/IdeaPad_Slim_3_16ARP10?M=83K800DKTR"
        ),
    },
    "83K6006JTR": {
        "ssd_gb": 1024,
        "source_type": "manufacturer",
        "source_name": "Lenovo PSREF",
        "source_url": (
            "https://psref.lenovo.com/Detail/"
            "IdeaPad_Slim_3_14ARP10?M=83K6006JTR"
        ),
    },

    # Yeni ikincil kaynak doğrulamaları
    "83K2001RTR": {
        "ssd_gb": 512,
        "source_type": "secondary",
        "source_name": "TechnoSkor",
        "source_url": (
            "https://teknoskor.com/dizustu-bilgisayarlar/"
            "retail-0198155867798"
        ),
    },
    "83K2001VTR014": {
        "ssd_gb": 512,
        "source_type": "secondary",
        "source_name": "Epey",
        "source_url": (
            "https://www.epey.com/laptop/"
            "lenovo-ideapad-slim-3-83k2001vtr014.html"
        ),
    },
}



def verify_ssd_information(specs_df):
    """Çıkarılan SSD bilgilerini referans kataloğuyla karşılaştırır."""

    results = []

    for _, row in specs_df.iterrows():
        model_code = row["model_code"]
        extracted_ssd = row["ssd_gb"]

        reference = SSD_REFERENCES.get(model_code)

        if reference is None:
            status = "unverified"
            reference_ssd = None
            source_type = None
            source_name = None
            source_url = None

        else:
            reference_ssd = reference["ssd_gb"]
            source_type = reference["source_type"]
            source_name = reference["source_name"]
            source_url = reference["source_url"]

            if pd.isna(extracted_ssd):
                status = "reference_available_extraction_missing"

            elif extracted_ssd == reference_ssd:
                if source_type == "manufacturer":
                    status = "verified_manufacturer"
                else:
                    status = "verified_secondary"

            else:
                status = "conflict"

        result = {
            "product_name": row["product_name"],
            "model_code": model_code,
            "extracted_ssd_gb": extracted_ssd,
            "reference_ssd_gb": reference_ssd,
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
    from pathlib import Path

    project_root = Path(__file__).resolve().parent.parent

    input_path = (
        project_root
        / "data"
        / "processed"
        / "product_spec_review.csv"
    )

    specs_df = pd.read_csv(input_path)

    results = verify_ssd_information(specs_df)

    print("\nSSD REFERANS DOĞRULAMA RAPORU")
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
        results["reference_ssd_gb"].notna()
    ]

    if referenced_products.empty:
        print("Referans bulunan ürün yok.")
    else:
        print(
            referenced_products[
                [
                    "model_code",
                    "extracted_ssd_gb",
                    "reference_ssd_gb",
                    "verification_status",
                    "source_name",
                ]
            ].to_string(index=False)
        )

    output_path = (
        project_root
        / "data"
        / "processed"
        / "ssd_verification.csv"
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
