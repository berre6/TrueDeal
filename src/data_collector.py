
import os
import re
import json
from pathlib import Path
from datetime import datetime

import requests
from dotenv import load_dotenv


API_URL = "https://data-api.roketfy.com/v1/trendyol/search"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def get_api_token():
    """API erişim anahtarını ortam değişkenlerinden alır."""

    load_dotenv()

    api_token = os.getenv("ROKETFY_API_TOKEN")

    if not api_token:
        raise ValueError(
            "ROKETFY_API_TOKEN bulunamadı. .env dosyasını kontrol edin."
        )

    return api_token


def search_products(query, page=1, page_size=3, sort="SCORE"):
    """Trendyol API üzerinden ürün araması yapar."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Arama kelimesi boş olamaz.")

    if isinstance(page, bool) or not isinstance(page, int):
        raise ValueError("Sayfa numarası tam sayı olmalıdır.")

    if page < 1:
        raise ValueError("Sayfa numarası en az 1 olmalıdır.")

    if isinstance(page_size, bool) or not isinstance(page_size, int):
        raise ValueError("Sayfa başına ürün sayısı tam sayı olmalıdır.")

    if not 1 <= page_size <= 72:
        raise ValueError(
            "Sayfa başına ürün sayısı 1 ile 72 arasında olmalıdır."
        )

    api_token = get_api_token()

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    params = {
        "q": query.strip(),
        "page": page,
        "pageSize": page_size,
        "sort": sort
    }

    response = requests.get(
        API_URL,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def analyze_pagination(data, requested_page, requested_page_size):
    """
    API yanıtındaki sayfalama bilgilerini analiz eder.
    """

    if not isinstance(data, dict):
        raise ValueError("API yanıtı bir sözlük olmalıdır.")

    response_data = data.get("data")

    if not isinstance(response_data, dict):
        raise ValueError("API yanıtında data alanı bulunamadı.")

    products = response_data.get("products")

    if not isinstance(products, list):
        raise ValueError("API yanıtında products listesi bulunamadı.")

    actual_page = response_data.get("page")
    actual_page_size = response_data.get("pageSize")
    total_results = response_data.get("total")
    has_next_page = response_data.get("hasNextPage")

    report = {
        "requested_page": requested_page,
        "requested_page_size": requested_page_size,
        "actual_page": actual_page,
        "actual_page_size": actual_page_size,
        "returned_product_count": len(products),
        "total_results": total_results,
        "has_next_page": has_next_page,
        "page_size_mismatch": (
            len(products) != requested_page_size
        )
    }

    return report



def save_api_response(data, query):
    """API yanıtını zaman damgalı JSON dosyasına kaydeder."""

    if not isinstance(data, dict):
        raise ValueError("Kaydedilecek veri bir sözlük olmalıdır.")

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Arama kelimesi boş olamaz.")

    safe_query = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        query.strip()
    ).strip("_").lower()

    if not safe_query:
        raise ValueError(
            "Arama kelimesi geçerli bir dosya adı oluşturamadı."
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DATA_DIR / (
        f"trendyol_{safe_query}_{timestamp}.json"
    )

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return file_path


def collect_and_save(query, page=1, page_size=3, sort="SCORE"):
    """Ürünleri API'den alır ve ham yanıtı kaydeder."""

    data = search_products(
        query=query,
        page=page,
        page_size=page_size,
        sort=sort
    )

    file_path = save_api_response(
        data=data,
        query=query
    )

    return file_path
