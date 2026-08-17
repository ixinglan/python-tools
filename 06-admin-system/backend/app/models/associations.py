"""多对多关联表。

一个用户可以有多个角色，一个角色也可以属于多个用户，
这种关系需要一张中间表来记录。SQLAlchemy 里用 Table 定义。
"""

from sqlalchemy import Column, ForeignKey, Table

from ..db.base import Base

# 用户 <-> 角色
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role_id", ForeignKey("roles.id"), primary_key=True),
)

# 角色 <-> 菜单（角色能看哪些菜单）
role_menus = Table(
    "role_menus",
    Base.metadata,
    Column("role_id", ForeignKey("roles.id"), primary_key=True),
    Column("menu_id", ForeignKey("menus.id"), primary_key=True),
)
