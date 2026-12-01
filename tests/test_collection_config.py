
from src.collection_config import COLLECTION_QUERIES, get_all_queries


def test_collection_config_has_seven_brands():
    assert len(COLLECTION_QUERIES) == 7


def test_collection_config_has_eight_queries():
    all_queries = get_all_queries()

    assert len(all_queries) == 8


def test_every_query_has_brand_and_query():
    all_queries = get_all_queries()

    for item in all_queries:
        assert "brand" in item
        assert "query" in item
        assert isinstance(item["brand"], str)
        assert isinstance(item["query"], str)
        assert item["brand"].strip() != ""
        assert item["query"].strip() != ""


def test_apple_has_two_separate_queries():
    all_queries = get_all_queries()

    apple_queries = [
        item["query"]
        for item in all_queries
        if item["brand"] == "Apple"
    ]

    assert len(apple_queries) == 2
    assert "Apple MacBook Air" in apple_queries
    assert "Apple MacBook Pro" in apple_queries


def test_all_queries_have_unique_search_text():
    all_queries = get_all_queries()

    query_texts = [item["query"] for item in all_queries]

    assert len(query_texts) == len(set(query_texts))


def test_get_all_queries_returns_a_list():
    assert isinstance(get_all_queries(), list)
