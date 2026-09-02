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


def test_list_by_date_range(tmp_path):
    engine = make_temp_engine(tmp_path)
    storage.engine = engine
    with Session(engine) as session:
        session.add_all(
            [
                Expense(amount=1, category="测试", note="a", spend_date=date(2026, 7, 31)),
                Expense(amount=2, category="测试", note="b", spend_date=date(2026, 8, 1)),
                Expense(amount=3, category="测试", note="c", spend_date=date(2026, 8, 2)),
            ],
        )
        session.commit()
    records = storage.list_expenses(limit=None, start_date=date(2026, 8, 1), end_date=date(2026, 8, 1))
    assert [record.note for record in records] == ["b"]


def test_month_boundaries():
    start, end = storage.month_boundaries(2026, 2)
    assert start.isoformat() == "2026-02-01"
    assert end.isoformat() == "2026-02-28"
