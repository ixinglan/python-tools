"""菜单模型：前端侧边栏和权限控制的依据。"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base
from .associations import role_menus

if TYPE_CHECKING:
    from .role import Role


class Menu(Base):
    """菜单节点，parent_id 形成树（一级菜单、二级菜单）。"""

    __tablename__ = "menus"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(50), comment="菜单标题")
    path: Mapped[str] = mapped_column(String(100), default="", comment="前端路由路径")
    icon: Mapped[str] = mapped_column(String(50), default="", comment="图标名（Element Plus 图标）")
    # type: menu=导航菜单，button=按钮级操作（用户管理-新建 等）
    type: Mapped[str] = mapped_column(String(20), default="menu", comment="menu / button")
    # 按钮级权限编码，例如 system:user:create；菜单也可以留空
    permission: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, unique=True, comment="权限编码")
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("menus.id"), nullable=True)
    sort_order: Mapped[int] = mapped_column(default=0)
    visible: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否显示")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    children: Mapped[list["Menu"]] = relationship(back_populates="parent")
    parent: Mapped[Optional["Menu"]] = relationship(back_populates="children", remote_side=[id])
    roles: Mapped[list["Role"]] = relationship(secondary=role_menus, back_populates="menus")
