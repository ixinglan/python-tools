"""角色管理接口。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...models.menu import Menu
from ...models.role import Role
from ...models.user import User
from ...schemas import RoleCreate, RoleOut, RoleUpdate
from ...core.cache import cache
from .deps import require_admin, require_permission

router = APIRouter(prefix="/roles", tags=["角色管理"])


def role_to_out(role: Role) -> RoleOut:
    """转成输出 Schema，附带菜单 ID 列表。"""
    return RoleOut(
        id=role.id,
        name=role.name,
        code=role.code,
        description=role.description,
        created_at=role.created_at,
        menu_ids=[menu.id for menu in role.menus],
    )


def set_menus(db: Session, role: Role, menu_ids: list[int]) -> None:
    """替换角色的菜单集合。"""
    role.menus = list(db.scalars(select(Menu).where(Menu.id.in_(menu_ids))).all())


@router.get("", response_model=list[RoleOut])
def list_roles(db: Session = Depends(get_db), _: User = Depends(require_admin)) -> list[RoleOut]:
    """角色列表。"""
    roles = db.scalars(select(Role).order_by(Role.id)).all()
    return [role_to_out(role) for role in roles]


@router.post("", response_model=RoleOut, status_code=status.HTTP_201_CREATED)
def create_role(payload: RoleCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("system:role:create"))) -> RoleOut:
    """新增角色。"""
    if db.scalar(select(Role).where((Role.name == payload.name) | (Role.code == payload.code))):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称或编码已存在")
    role = Role(name=payload.name, code=payload.code, description=payload.description)
    set_menus(db, role, payload.menu_ids)
    db.add(role)
    db.commit()
    cache.delete_prefix("menus:")
    return role_to_out(role)


@router.put("/{role_id}", response_model=RoleOut)
def update_role(
    role_id: int,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("system:role:update")),
) -> RoleOut:
    """修改角色及其菜单。"""
    role = db.get(Role, role_id)
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在")
    role.name = payload.name
    role.code = payload.code
    role.description = payload.description
    set_menus(db, role, payload.menu_ids)
    db.commit()
    cache.delete_prefix("menus:")
    return role_to_out(role)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(role_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("system:role:delete"))) -> None:
    """删除角色。"""
    role = db.get(Role, role_id)
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在")
    if role.code == "admin":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="内置管理员角色不能删除")
    db.delete(role)
    db.commit()
    cache.delete_prefix("menus:")
