"""SQLAlchemy 2.0 的声明式基类。"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """所有 ORM 模型的父类。

    只需要继承它，SQLAlchemy 就能识别出这是数据库表模型。
    """
