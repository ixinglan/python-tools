"""Pydantic Schema：接口的输入输出模型。

ORM 模型管"数据库"，Schema 管"接口数据"，
两者分开是前后端分离项目的标准做法。
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    """所有 Schema 的公共配置。"""

    model_config = ConfigDict(from_attributes=True)


# ---------- 认证 ----------


class LoginRequest(BaseSchema):
    """登录请求体。"""

    username: str
    password: str


class RoleBrief(BaseSchema):
    """角色摘要（登录后返回给前端）。"""

    id: int
    name: str
    code: str


class UserOut(BaseSchema):
    """用户信息（输出）。"""

    id: int
    username: str
    display_name: str
    email: Optional[str] = None
    is_active: bool = True
    org_id: Optional[int] = None
    org_name: Optional[str] = None
    roles: list[RoleBrief] = []
    created_at: datetime


class TokenResponse(BaseSchema):
    """登录成功的返回值。"""

    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- 用户 ----------


class UserCreate(BaseSchema):
    """创建用户。"""

    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)
    display_name: str = ""
    email: Optional[str] = None
    is_active: bool = True
    org_id: Optional[int] = None
    role_ids: list[int] = []


class UserUpdate(BaseSchema):
    """更新用户（所有字段都可选，None 表示不修改）。"""

    password: Optional[str] = None
    display_name: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    org_id: Optional[int] = None
    role_ids: Optional[list[int]] = None


# ---------- 组织 ----------


class OrgBase(BaseSchema):
    name: str
    parent_id: Optional[int] = None
    sort_order: int = 0


class OrgCreate(OrgBase):
    pass


class OrgUpdate(OrgBase):
    pass


class OrgOut(OrgBase):
    id: int
    created_at: datetime
    children: list["OrgOut"] = []


# ---------- 菜单 ----------


class MenuBase(BaseSchema):
    title: str
    path: str = ""
    icon: str = ""
    type: str = "menu"
    permission: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = 0
    visible: bool = True


class MenuCreate(MenuBase):
    pass


class MenuUpdate(MenuBase):
    pass


class MenuOut(MenuBase):
    id: int
    created_at: datetime
    children: list["MenuOut"] = []


class UserPage(BaseSchema):
    """用户列表分页返回。"""

    items: list[UserOut]
    total: int
    page: int
    page_size: int


# ---------- 角色 ----------


class RoleBase(BaseSchema):
    name: str
    code: str
    description: str = ""


class RoleCreate(RoleBase):
    menu_ids: list[int] = []


class RoleUpdate(RoleBase):
    menu_ids: list[int] = []


class RoleOut(RoleBase):
    id: int
    created_at: datetime
    menu_ids: list[int] = []


# 递归类型（树形结构）需要调用 model_rebuild 让 Pydantic 解析前向引用
OrgOut.model_rebuild()
MenuOut.model_rebuild()
UserPage.model_rebuild()
