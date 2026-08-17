"""HTML 解析层：用 BeautifulSoup 从网页里提取价格。"""

import re

from bs4 import BeautifulSoup


def parse_price(html: str, selector: str) -> float | None:
    """按 CSS 选择器找到价格元素并转成数字。

    解析失败（页面结构变了、元素不存在）时返回 None，
    调用方决定怎么处理，而不是在这里崩溃。
    """
    soup = BeautifulSoup(html, "html.parser")
    element = soup.select_one(selector)
    if element is None:
        return None
    text = element.get_text(" ", strip=True)
    return extract_number(text)


def extract_number(text: str) -> float | None:
    """从类似 '¥1,299.00'、'价格：299' 的文本中提取数字。"""
    # 先去掉千位分隔符逗号，再找第一个数字（支持小数点）
    cleaned = text.replace(",", "")
    match = re.search(r"\d+(?:\.\d+)?", cleaned)
    if match is None:
        return None
    return float(match.group())
