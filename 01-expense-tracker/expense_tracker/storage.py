"""存储层：封装所有 SQLite 数据库操作。"""

import calendar
from datetime import date
from pathlib import Path
from typing import Optional

from sqlalchemy import func, select
from sqlmodel import Session, SQLModel, create_engine

from .models import Expense

# 数据库文件放在项目根目录下的 data 文件夹里
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "expenses.db"


def get_engine():
    """创建并返回数据库引擎。

    引擎是 SQLAlchemy 的核心对象，负责管理连接。
    check_same_thread=False 允许后续做网页时被多个线程使用。
    """
    return create_engine(
        f"sqlite:///{DB_PATH}",
        connect_args={"check_same_thread": False},
    )


engine = get_engine()


def init_db() -> None:
    """根据模型自动建表。

    第一次运行时会生成 expenses 表；表已经存在则什么都不做。
    真实项目后期会改用 Alembic 做数据库迁移（见阶段规划），
    前期用这个简单方式可以让项目先跑起来。
    """
    SQLModel.metadata.create_all(engine)


def add_expense(amount: float, category: str, note: str, spend_date: date) -> Expense:
    """新增一笔消费，返回刚创建的记录（带数据库分配的 ID）。"""
    expense = Expense(amount=amount, category=category, note=note, spend_date=spend_date)
    with Session(engine) as session:
        session.add(expense)
        session.commit()
        # refresh 把数据库生成的字段（比如 id）重新读回 Python 对象
        session.refresh(expense)
    return expense


def list_expenses(
    limit: Optional[int] = 20,
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> list[Expense]:
    """按时间倒序返回消费记录，可按分类、日期范围过滤。"""
    with Session(engine) as session:
        statement = select(Expense).order_by(Expense.spend_date.desc(), Expense.id.desc())
        if category:
            statement = statement.where(Expense.category == category)
        if start_date:
            statement = statement.where(Expense.spend_date >= start_date)
        if end_date:
            statement = statement.where(Expense.spend_date <= end_date)
        if limit:
            statement = statement.limit(limit)
        # scalars() 直接返回模型对象列表；exec() 在部分 SQLModel 版本里返回 Row
        return list(session.scalars(statement))


def monthly_summary(year: int, month: int) -> dict:
    """统计某年某月的总支出和分类占比。

    func.sum / func.count 会生成 SQL 的 SUM() / COUNT() 聚合查询，
    把"求和"这件事交给数据库完成，而不是把所有数据读进 Python 再累加。
    """
    with Session(engine) as session:
        # 按分类分组求和
        by_category = session.exec(
            select(Expense.category, func.sum(Expense.amount).label("total"))
            .where(func.strftime("%Y-%m", Expense.spend_date) == f"{year:04d}-{month:02d}")
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount).desc())
        ).all()

        total = sum(row[1] for row in by_category)
        return {
            "year": year,
            "month": month,
            "total": total,
            "count": len(by_category),
            "by_category": [{"category": row[0], "total": row[1]} for row in by_category],
        }


def month_boundaries(year: int, month: int) -> tuple[date, date]:
    """返回某个月的第一天和最后一天，用于日期范围查询。"""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)
