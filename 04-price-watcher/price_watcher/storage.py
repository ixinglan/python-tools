"""历史价格存储：用标准库 sqlite3，不引入额外依赖。"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

# 数据库文件放在项目根目录 data 文件夹
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "prices.db"


def get_connection() -> sqlite3.Connection:
    """创建数据库连接。

    row_factory=sqlite3.Row 让查询结果可以按列名访问（row["price"]）。
    """
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """建表（不存在才创建）。"""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                price REAL NOT NULL,
                checked_at TEXT NOT NULL
            )
            """,
        )


def save_reading(item_name: str, price: float) -> None:
    """保存一次价格读数。"""
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO price_history (item_name, price, checked_at) VALUES (?, ?, ?)",
            (item_name, price, datetime.now().isoformat(timespec="seconds")),
        )


def get_latest_price(item_name: str) -> float | None:
    """返回某商品最近一次价格；还没有记录时返回 None。"""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT price FROM price_history WHERE item_name = ? ORDER BY id DESC LIMIT 1",
            (item_name,),
        ).fetchone()
    return row["price"] if row else None


def get_history(item_name: str, limit: int = 30) -> list[dict[str, Any]]:
    """返回某商品最近的价格记录，供展示或画图。"""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT price, checked_at FROM price_history WHERE item_name = ? ORDER BY id DESC LIMIT ?",
            (item_name, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def recent_prices(item_name: str, limit: int = 10) -> list[float]:
    """返回某商品最近的价格列表（按时间从新到旧）。"""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT price FROM price_history WHERE item_name = ? ORDER BY id DESC LIMIT ?",
            (item_name, limit),
        ).fetchall()
    return [row["price"] for row in rows]
