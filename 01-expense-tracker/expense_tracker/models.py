"""数据模型层：定义"一笔消费"长什么样。"""

from datetime import date, datetime
from typing import Optional

# SQLModel 是 FastAPI 作者写的 ORM（对象关系映射）库：
# 你只需要用 Python 类描述数据，它负责自动生成 SQL 建表语句、
# 插入数据、查询数据，这样新手不需要先学 SQL 就能写数据库程序。
from sqlmodel import Field, SQLModel


class Expense(SQLModel, table=True):
    """一笔消费记录。

    table=True 表示这个类对应数据库里的一张真实表。
    类的每个属性对应表里的一列，类型标注对应列的类型。
    """

    # 显式指定表名；不写的话 SQLModel 会默认用类名小写 "expense"
    __tablename__ = "expenses"

    # SQLModel 的惯例：主键写成 Optional[int]，None 表示"还没分配 ID"
    id: Optional[int] = Field(default=None, primary_key=True)

    # 金额：用 float 就够了；真正的金融项目会建议用 Decimal 避免精度问题
    amount: float = Field(gt=0, description="消费金额，必须大于 0")

    # 分类：加上 index=True 表示给这一列建索引，
    # 以后按分类查询会更快（小项目影响不大，但这是正确习惯）
    category: str = Field(default="其他", index=True)

    # 备注：记录"买了什么"
    note: str = Field(default="", max_length=200)

    # 消费日期：默认值是"今天"；default_factory 表示每次创建都重新调用 date.today()
    spend_date: date = Field(default_factory=date.today, index=True)

    # 记录创建时间：datetime.now 没有括号，表示传"函数本身"而不是"调用结果"
    created_at: datetime = Field(default_factory=datetime.now)
