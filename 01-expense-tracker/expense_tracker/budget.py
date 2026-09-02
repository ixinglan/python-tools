"""预算管理：为每个月设置一个消费预算，超支时提醒。"""

import json
from pathlib import Path
from typing import Optional

from .storage import DATA_DIR

# 预算存在 data/budgets.json：{"2026-08": 3000.0, ...}
BUDGET_FILE = DATA_DIR / "budgets.json"


def load_budgets() -> dict[str, float]:
    """读取全部预算；文件不存在时返回空字典。"""
    if not BUDGET_FILE.exists():
        return {}
    return json.loads(BUDGET_FILE.read_text(encoding="utf-8"))


def save_budget(year_month: str, amount: float) -> None:
    """设置某个月份的预算。year_month 形如 '2026-08'。"""
    budgets = load_budgets()
    budgets[year_month] = amount
    BUDGET_FILE.write_text(json.dumps(budgets, ensure_ascii=False, indent=2), encoding="utf-8")


def get_budget(year: int, month: int) -> Optional[float]:
    """查询某个月份的预算；没设置过返回 None。"""
    return load_budgets().get(f"{year:04d}-{month:02d}")
