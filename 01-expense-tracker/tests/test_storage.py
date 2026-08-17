"""存储层单元测试。

测试用临时 SQLite 文件，避免污染真实数据。
"""

from datetime import date

from sqlmodel import Session, SQLModel, create_engine

from expense_tracker import storage
from expense_tracker.models import Expense


def make_temp_engine(tmp_path):
    """每个测试使用独立的内存数据库。"""
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    SQLModel.metadata.create_all(engine)
    return engine


def test_add_and_query(tmp_path):
    engine = make_temp_engine(tmp_path)
    # 临时替换模块里的 engine，让函数操作测试数据库
    storage.engine = engine
    storage.add_expense(25.0, "餐饮", "午餐", date(2026, 8, 1))
    records = storage.list_expenses()
    assert len(records) == 1
    assert records[0].amount == 25.0


def test_monthly_summary(tmp_path):
    engine = make_temp_engine(tmp_path)
    storage.engine = engine
    with Session(engine) as session:
        session.add_all(
            [
                Expense(amount=10, category="交通", note="地铁", spend_date=date(2026, 8, 1)),
                Expense(amount=20, category="餐饮", note="午餐", spend_date=date(2026, 8, 2)),
                Expense(amount=99, category="餐饮", note="晚餐", spend_date=date(2026, 7, 31)),
            ],
        )
        session.commit()
    result = storage.monthly_summary(2026, 8)
    assert result["total"] == 30
    assert {row["category"] for row in result["by_category"]} == {"交通", "餐饮"}
