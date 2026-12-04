
from pathlib import Path

from src.data_collector import collect_and_save
from src.process_api_response import process_api_response
from src.collection_config import get_all_queries
from src.price_snapshot import (
    SNAPSHOT_CSV_PATH,
    create_price_snapshots,
    save_price_snapshots,
)
from src.price_history import calculate_price_history


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

PRICE_HISTORY_PATH = PROCESSED_DATA_DIR / "price_history.csv"


def run_pipeline(query, page=1, page_size=3, sort="SCORE"):
    """
    Tek bir arama sorgusunu toplar, işler ve fiyat geçmişine ekler.

    Returns:
        dict: Dosya yolları ve işlenen ürün/gözlem sayıları.
    """

    # 1. API'den verileri al ve ham JSON dosyasına kaydet.
    raw_json_path = collect_and_save(
        query=query,
        page=page,
        page_size=page_size,
        sort=sort
    )

    # 2. JSON dosyasını ürün CSV'sine dönüştür.
    csv_path = PROCESSED_DATA_DIR / (
        f"{raw_json_path.stem}_products.csv"
    )

    products_df = process_api_response(
        input_path=raw_json_path,
        output_path=csv_path
    )

    # 3. Ürün tablosundan fiyat snapshot'larını oluştur.
    new_snapshots_df = create_price_snapshots(products_df)

    # 4. Yeni snapshot'ları mevcut kayıtlarla birleştir ve kaydet.
    snapshots_df = save_price_snapshots(
        new_snapshots_df,
        SNAPSHOT_CSV_PATH
    )

    # 5. Birikmiş bütün snapshot'lardan fiyat geçmişini hesapla.
    history_df = calculate_price_history(snapshots_df)

    # 6. Güncel fiyat geçmişini CSV dosyasına kaydet.
    history_df.to_csv(
        PRICE_HISTORY_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    return {
        "raw_json_path": raw_json_path,
        "csv_path": csv_path,
        "product_count": len(products_df),
        "snapshot_path": SNAPSHOT_CSV_PATH,
        "snapshot_count": len(snapshots_df),
        "history_path": PRICE_HISTORY_PATH,
    }


def run_multi_brand_pipeline(page=1, page_size=3, sort="SCORE"):
    """
    Yapılandırılmış bütün marka sorgularını sırayla çalıştırır.

    Bir sorgu başarısız olursa diğer sorgulara devam eder.

    Returns:
        dict: Başarılı ve başarısız sorguların sonuçları.
    """

    queries = get_all_queries()

    successful_results = []
    failed_results = []

    for item in queries:
        brand = item["brand"]
        query = item["query"]

        try:
            result = run_pipeline(
                query=query,
                page=page,
                page_size=page_size,
                sort=sort
            )

            successful_results.append({
                "brand": brand,
                "query": query,
                **result
            })

        except Exception as error:
            failed_results.append({
                "brand": brand,
                "query": query,
                "error": str(error)
            })

    total_products = sum(
        result["product_count"]
        for result in successful_results
    )

    return {
        "total_queries": len(queries),
        "successful_queries": len(successful_results),
        "failed_queries": len(failed_results),
        "total_products": total_products,
        "successful_results": successful_results,
        "failed_results": failed_results
    }
