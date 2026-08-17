"""角色模型：RBAC 权限模型里的"角色"部分。"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base
from .associations import role_menus, user_roles

if TYPE_CHECKING:
    from .menu import Menu
    from .user import User


class Role(Base):
    """角色，例如"超级管理员""普通用户"。"""

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, comment="角色显示名")
    code: Mapped[str] = mapped_column(String(50), unique=True, comment="角色编码，代码里用它判断权限")
    description: Mapped[str] = mapped_column(String(200), default="", comment="角色说明")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # 多对多：角色拥有哪些菜单
    menus: Mapped[list["Menu"]] = relationship(secondary=role_menus, back_populates="roles")
    # 多对多：哪些用户属于这个角色
    users: Mapped[list["User"]] = relationship(secondary=user_roles, back_populates="roles")
