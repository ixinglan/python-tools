"""数据模型：用户（User）、习惯（Habit）和打卡记录（CheckIn）。"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    """一个注册用户。密码只保存哈希值，绝不保存明文。"""

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(min_length=3, max_length=50, unique=True, index=True)
    password_hash: str = Field(min_length=10, max_length=200)
    display_name: str = Field(default="", max_length=50)
    created_at: datetime = Field(default_factory=datetime.now)

    habits: list["Habit"] = Relationship(back_populates="user")


class Habit(SQLModel, table=True):
    """一个习惯，例如"每天阅读 30 分钟"。"""

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, max_length=50, description="习惯名称")
    description: str = Field(default="", max_length=200, description="补充说明")
    created_at: datetime = Field(default_factory=datetime.now)
    # 习惯属于创建它的用户；用于"每个人只能看到自己的习惯"
    user_id: Optional[int] = Field(default=None, foreign_key="user.id", index=True)

    # Relationship 建立两个模型之间的关联：
    # 这里表示"一个习惯拥有很多条打卡记录"
    check_ins: list["CheckIn"] = Relationship(back_populates="habit")
    user: Optional["User"] = Relationship(back_populates="habits")


class CheckIn(SQLModel, table=True):
    """某一天对某个习惯完成的一次打卡。"""

    id: Optional[int] = Field(default=None, primary_key=True)
    habit_id: int = Field(foreign_key="habit.id", index=True)
    check_date: date = Field(default_factory=date.today, index=True)

    # 一个习惯同一天只能打一次卡：habit_id + check_date 组成唯一约束
    __table_args__ = (UniqueConstraint("habit_id", "check_date"),)

    habit: Habit = Relationship(back_populates="check_ins")
