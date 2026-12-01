
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MERGED_CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "all_products.csv"
)


def merge_product_dataframes(dataframes):
    """
    Birden fazla ürün DataFrame'ini birleştirir
    ve aynı kaynağa ait mükerrer ilanları ayıklar.
    """

    if not dataframes:
        raise ValueError("Birleştirilecek DataFrame listesi boş olamaz.")

    for dataframe in dataframes:
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Listedeki bütün elemanlar DataFrame olmalıdır.")

        required_columns = ["source", "listing_id"]

        for column in required_columns:
            if column not in dataframe.columns:
                raise ValueError(
                    f"Gerekli sütun bulunamadı: {column}"
                )

    # DataFrame'leri alt alta birleştir.
    merged_df = pd.concat(
        dataframes,
        ignore_index=True,
        sort=False
    )

    # Kaynak ve ilan numarası bulunan kayıtları belirle.
    valid_key_mask = (
        merged_df["source"].notna()
        & merged_df["listing_id"].notna()
    )

    # Yalnızca geçerli anahtara sahip kayıtlar arasında
    # aynı kaynak ve ilan numarasına sahip mükerrerleri bul.
    duplicate_indices = merged_df.loc[valid_key_mask].index[
        merged_df.loc[valid_key_mask].duplicated(
            subset=["source", "listing_id"],
            keep="first"
        )
    ]

    # Mükerrer kayıtları çıkar.
    cleaned_df = merged_df.drop(index=duplicate_indices)

    return cleaned_df


def merge_product_files(file_paths, output_path=MERGED_CSV_PATH):
    """
    CSV dosyalarını okur, birleştirir ve yeni CSV dosyasına kaydeder.
    """

    if not file_paths:
        raise ValueError("Birleştirilecek dosya listesi boş olamaz.")

    dataframes = []

    for file_path in file_paths:
        dataframe = pd.read_csv(file_path)
        dataframes.append(dataframe)

    merged_df = merge_product_dataframes(dataframes)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    merged_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("VERİ BİRLEŞTİRME TAMAMLANDI!")
    print(f"Toplam ürün sayısı: {len(merged_df)}")
    print(f"Sütun sayısı: {len(merged_df.columns)}")
    print(f"Kaydedilen dosya: {output_path}")

    return merged_df
