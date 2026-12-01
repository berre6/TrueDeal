
import json
from pathlib import Path

import pandas as pd


# Projenin ana klasörünü belirliyoruz.
BASE_DIR = Path(__file__).resolve().parent.parent

# API yanıtının bulunduğu dosya.
DATA_PATH = BASE_DIR / "data" / "raw" / "trendyol_search.json"


def load_trendyol_products():
    """Trendyol API yanıtını okuyup ürünleri DataFrame'e dönüştürür."""

    # JSON dosyasını açıp Python veri yapısına dönüştürüyoruz.
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        response = json.load(file)

    # Ürün listesini ve isteğin yapıldığı zamanı alıyoruz.
    response_data = response["data"]
    products = response_data["products"]
    fetched_at = response["fetchedAt"]

    rows = []

    # Her ürünün içinden ihtiyacımız olan bilgileri çıkarıyoruz.
    for product in products:
        price = product.get("price", {})
        seller = product.get("seller", {})
        brand = product.get("brand", {})
        category = product.get("category", {})
        rating = product.get("rating", {})

        row = {
            "product_id": product.get("id"),
            "listing_id": product.get("listingId"),
            "product_name": product.get("name"),
            "brand": brand.get("name"),
            "category": category.get("name"),
            "current_price": price.get("current"),
            "original_price": price.get("original"),
            "discounted_price": price.get("discounted"),
            "merchant_id": seller.get("merchantId"),
            "is_official_seller": seller.get("isOfficial"),
            "rating": rating.get("average"),
            "review_count": rating.get("count"),
            "is_sold_out": product.get("isSoldOut"),
            "product_url": product.get("url"),
            "fetched_at": fetched_at
        }

        rows.append(row)

    # Sözlük listesini DataFrame'e dönüştürüyoruz.
    df = pd.DataFrame(rows)

    return df


if __name__ == "__main__":
    df = load_trendyol_products()

    print("ÜRÜN TABLOSU")
    print(df.head(10).to_string(index=False))

    print("\nVERİ SETİ BİLGİLERİ")
    print("Satır ve sütun sayısı:", df.shape)
    print("\nSütunlar:")
    print(df.columns.tolist())

    print("\nEksik değer sayıları:")
    print(df.isna().sum())
