
# src/collection_config.py

# TrueDeal için marka bazlı ürün arama sorguları

COLLECTION_QUERIES = {
    "Lenovo": [
        "Lenovo IdeaPad laptop"
    ],
    "ASUS": [
        "ASUS VivoBook laptop"
    ],
    "HP": [
        "HP Pavilion laptop"
    ],
    "Acer": [
        "Acer Aspire laptop"
    ],
    "MSI": [
        "MSI Modern laptop"
    ],
    "Dell": [
        "Dell Inspiron laptop"
    ],
    "Apple": [
        "Apple MacBook Air",
        "Apple MacBook Pro"
    ]
}


def get_all_queries():
    """
    Bütün markaların arama sorgularını tek listede toplar.
    Marka bilgisini de korur.
    """
    all_queries = []

    for brand, queries in COLLECTION_QUERIES.items():
        for query in queries:
            all_queries.append({
                "brand": brand,
                "query": query
            })

    return all_queries
