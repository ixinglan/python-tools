"""组织架构模型（部门/公司）。"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base


class Organization(Base):
    """组织节点，通过 parent_id 形成树形结构。"""

    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, comment="组织名称")
    # parent_id 指向自己的表（自引用外键），顶层组织为 None
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("organizations.id"), nullable=True)
    sort_order: Mapped[int] = mapped_column(default=0, comment="排序，小的在前")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # 父子关系：children 和 parent 相互对应
    # remote_side 告诉 SQLAlchemy 哪一侧是"父"（主键侧）
    children: Mapped[list["Organization"]] = relationship(back_populates="parent")
    parent: Mapped[Optional["Organization"]] = relationship(back_populates="children", remote_side=[id])

    # 这个组织下的用户
    users: Mapped[list["User"]] = relationship(back_populates="org")
