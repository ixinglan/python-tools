"""解析器单元测试：用固定 HTML 验证提取逻辑。"""

from price_watcher.parser import extract_number, parse_price


SAMPLE_HTML = """
<html>
  <body>
    <span class="price">¥1,299.00</span>
    <div class="old-price">原价 1599</div>
  </body>
</html>
"""


def test_parse_price_from_selector():
    assert parse_price(SAMPLE_HTML, ".price") == 1299.00


def test_parse_price_missing_selector():
    assert parse_price(SAMPLE_HTML, ".not-exist") is None


def test_extract_number_with_currency():
    assert extract_number("价格：¥299.50") == 299.5


def test_extract_number_no_digits():
    assert extract_number("无货") is None
