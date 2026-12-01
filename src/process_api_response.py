
import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

JSON_PATH = PROJECT_ROOT / "data" / "raw" / "trendyol_search.json"
CSV_PATH = PROJECT_ROOT / "data" / "processed" / "trendyol_products.csv"


def load_api_response(file_path):
    """JSON dosyasındaki API yanıtını Python verisine dönüştürür."""

    file_path = Path(file_path)

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("JSON dosyasının ana yapısı bir sözlük olmalıdır.")

    return data


def _get_dict(value):
    """Verilen değer sözlük değilse boş sözlük döndürür."""

    if isinstance(value, dict):
        return value

    return {}


def _serialize_metadata(items, fields):
    """Promosyon veya etiket listesini JSON metnine dönüştürür."""

    if not isinstance(items, list):
        items = []

    normalized_items = []

    for item in items:
        if not isinstance(item, dict):
            continue

        normalized_item = {
            field: item.get(field)
            for field in fields
        }

        normalized_items.append(normalized_item)

    return json.dumps(
        normalized_items,
        ensure_ascii=False
    )


def extract_products(data):
    """API yanıtını ürün ve sayfalama bilgileriyle tabloya dönüştürür."""

    if not isinstance(data, dict):
        raise ValueError("API yanıtı bir sözlük olmalıdır.")

    response_data = data.get("data")

    if not isinstance(response_data, dict):
        raise ValueError("API yanıtında geçerli bir data alanı bulunamadı.")

    products = response_data.get("products", [])

    if not isinstance(products, list):
        raise ValueError("API yanıtındaki products alanı bir liste olmalıdır.")

    fetched_at = data.get("fetchedAt")
    source = data.get("platform")
    search_query = response_data.get("query")

    # API sayfalama bilgileri
    api_page = response_data.get("page")
    api_page_size = response_data.get("pageSize")
    total_results = response_data.get("total")
    has_next_page = response_data.get("hasNextPage")
    api_credits = data.get("credits")

    rows = []

    for product in products:
        if not isinstance(product, dict):
            raise ValueError("Ürün listesindeki her kayıt bir sözlük olmalıdır.")

        price = _get_dict(product.get("price"))
        brand = _get_dict(product.get("brand"))
        category = _get_dict(product.get("category"))
        seller = _get_dict(product.get("seller"))
        rating = _get_dict(product.get("rating"))

        # Promosyon ve etiket bilgilerini JSON metnine dönüştür
        promotions = _serialize_metadata(
            product.get("promotions"),
            ["id", "name", "shortName"]
        )

        tags = _serialize_metadata(
            product.get("tags"),
            ["tag", "displayName", "type"]
        )

        row = {
            # Ürün ve ilan kimlikleri
            "product_id": product.get("id"),
            "listing_id": product.get("listingId"),

            # Ürün bilgileri
            "product_name": product.get("name"),
            "brand": brand.get("name"),
            "category": category.get("name"),
            "product_url": product.get("url"),

            # Fiyat bilgileri
            "current_price": price.get("current"),
            "original_price": price.get("original"),
            "discounted_price": price.get("discounted"),

            # Promosyon ve etiket bilgileri
            "promotions": promotions,
            "tags": tags,

            # Satıcı bilgileri
            "merchant_id": seller.get("merchantId"),
            "is_official_seller": seller.get("isOfficial"),

            # Ürün değerlendirmeleri
            "rating": rating.get("average"),
            "review_count": rating.get("count"),

            # İlan bilgileri
            "is_sold_out": product.get("isSoldOut"),
            "position": product.get("position"),
            "is_sponsored": product.get("isSponsored"),

            # API gözlem bilgileri
            "fetched_at": fetched_at,
            "source": source,
            "search_query": search_query,

            # Sayfalama bilgileri
            "api_page": api_page,
            "api_page_size": api_page_size,
            "total_results": total_results,
            "has_next_page": has_next_page,
            "api_credits": api_credits,
        }

        rows.append(row)

    return pd.DataFrame(rows)


def process_api_response(input_path, output_path):
    """JSON dosyasını işler ve CSV olarak kaydeder."""

    input_path = Path(input_path)
    output_path = Path(output_path)

    data = load_api_response(input_path)
    df = extract_products(data)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("VERİ DÖNÜŞTÜRME TAMAMLANDI!")
    print(f"\nÜrün sayısı: {len(df)}")
    print(f"Satır ve sütun sayısı: {df.shape}")

    print("\nÜRÜN TABLOSU")
    print(df.head(10).to_string(index=False))

    print(f"\nDosya kaydedildi: {output_path}")

    return df


def main():
    """Varsayılan JSON dosyasını işler."""

    process_api_response(
        input_path=JSON_PATH,
        output_path=CSV_PATH
    )


if __name__ == "__main__":
    main()
