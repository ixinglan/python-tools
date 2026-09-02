"""报表模块测试：CSV 导出和图表生成。"""

from datetime import date

from sqlmodel import Session, SQLModel, create_engine

from expense_tracker import reporting, storage
from expense_tracker.models import Expense


def make_engine(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    SQLModel.metadata.create_all(engine)
    return engine


def test_export_csv(tmp_path):
    engine = make_engine(tmp_path)
    storage.engine = engine
    with Session(engine) as session:
        session.add_all(
            [
                Expense(amount=10, category="交通", note="地铁", spend_date=date(2026, 8, 1)),
                Expense(amount=20, category="餐饮", note="午餐", spend_date=date(2026, 8, 2)),
            ],
        )
        session.commit()

    output = tmp_path / "august.csv"
    reporting.export_csv(2026, 8, output)
    lines = output.read_text(encoding="utf-8-sig").strip().splitlines()
    assert len(lines) == 3  # 表头 + 2 行
    assert "午餐" in lines[1]
    assert "地铁" in lines[2]


def test_make_bar_chart(tmp_path):
    engine = make_engine(tmp_path)
    storage.engine = engine
    with Session(engine) as session:
        session.add(Expense(amount=25, category="餐饮", note="午餐", spend_date=date(2026, 8, 1)))
        session.add(Expense(amount=6, category="交通", note="地铁", spend_date=date(2026, 8, 2)))
        session.commit()

    summary = storage.monthly_summary(2026, 8)
    output = tmp_path / "chart.png"
    reporting.make_bar_chart(summary, output)
    assert output.exists()
    assert output.stat().st_size > 1000  # 有实际图片内容
