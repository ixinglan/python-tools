"""数据模型：习惯（Habit）和打卡记录（CheckIn）。"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel


class Habit(SQLModel, table=True):
    """一个习惯，例如"每天阅读 30 分钟"。"""

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, max_length=50, description="习惯名称")
    description: str = Field(default="", max_length=200, description="补充说明")
    created_at: datetime = Field(default_factory=datetime.now)

    # Relationship 建立两个模型之间的关联：
    # 这里表示"一个习惯拥有很多条打卡记录"
    check_ins: list["CheckIn"] = Relationship(back_populates="habit")


class CheckIn(SQLModel, table=True):
    """某一天对某个习惯完成的一次打卡。"""

    id: Optional[int] = Field(default=None, primary_key=True)
    habit_id: int = Field(foreign_key="habit.id", index=True)
    check_date: date = Field(default_factory=date.today, index=True)

    # 一个习惯同一天只能打一次卡：habit_id + check_date 组成唯一约束
    __table_args__ = (UniqueConstraint("habit_id", "check_date"),)

    habit: Habit = Relationship(back_populates="check_ins")
