
from src.product_spec_analysis import extract_screen_size


def test_extract_screen_sizes():
    """Birim belirtilmiş ekran boyutlarını kontrol eder."""

    assert extract_screen_size('Laptop 16" IPS') == 16.0
    assert extract_screen_size('Laptop 15.6" FHD') == 15.6
    assert extract_screen_size("Laptop 15,3 inç WUXGA") == 15.3
    assert extract_screen_size("Laptop 14 İnç IPS") == 14.0
    assert extract_screen_size("Laptop 13.3 Inç") == 13.3
    assert extract_screen_size("Laptop 16' FHD+") == 16.0


def test_extract_screen_size_from_context():
    """Ekran özelliğiyle birlikte yazılmış boyutları kontrol eder."""

    assert extract_screen_size("Laptop 15.6 FHD") == 15.6
    assert extract_screen_size("Laptop 16 WUXGA") == 16.0
    assert extract_screen_size("Laptop 14 FULL HD") == 14.0
    assert extract_screen_size("Laptop 15 QHD") == 15.0


def test_unrelated_numbers_are_not_screen_sizes():
    """RAM ve depolama değerlerinin ekran boyutu sanılmasını önler."""

    assert extract_screen_size("Laptop 16GB RAM") is None
    assert extract_screen_size("Laptop 512GB SSD") is None
    assert extract_screen_size("Laptop 1920x1200 FHD") is None


def test_missing_screen_size_returns_none():
    assert extract_screen_size("Lenovo IdeaPad Slim 3") is None


def test_invalid_product_name_returns_none():
    assert extract_screen_size(None) is None
    assert extract_screen_size(12345) is None
