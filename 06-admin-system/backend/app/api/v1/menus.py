"""菜单管理接口。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...models.menu import Menu
from ...models.user import User
from ...schemas import MenuCreate, MenuOut, MenuUpdate
from ...utils.tree import build_tree
from ...core.cache import cache
from .deps import require_admin, require_permission

router = APIRouter(prefix="/menus", tags=["菜单管理"])


def menu_to_dict(menu: Menu) -> dict:
    """把 ORM 对象转成可组树的字典。"""
    return {
        "id": menu.id,
        "title": menu.title,
        "path": menu.path,
        "icon": menu.icon,
        "parent_id": menu.parent_id,
        "sort_order": menu.sort_order,
        "visible": menu.visible,
        "type": menu.type,
        "permission": menu.permission,
        "created_at": menu.created_at,
    }


@router.get("/tree", response_model=list[MenuOut])
def menu_tree(db: Session = Depends(get_db), _: User = Depends(require_admin)) -> list[MenuOut]:
    """全部菜单树（管理员用）。"""
    menus = db.scalars(select(Menu).order_by(Menu.sort_order)).all()
    tree = build_tree([menu_to_dict(menu) for menu in menus])
    return [MenuOut.model_validate(node) for node in tree]


@router.post("", response_model=MenuOut, status_code=status.HTTP_201_CREATED)
def create_menu(payload: MenuCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("system:menu:create"))) -> MenuOut:
    """新增菜单。"""
    menu = Menu(**payload.model_dump())
    db.add(menu)
    db.commit()
    cache.delete_prefix("menus:")
    return MenuOut.model_validate(menu_to_dict(menu))


@router.put("/{menu_id}", response_model=MenuOut)
def update_menu(
    menu_id: int,
    payload: MenuUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("system:menu:update")),
) -> MenuOut:
    """修改菜单。"""
    menu = db.get(Menu, menu_id)
    if menu is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="菜单不存在")
    for field, value in payload.model_dump().items():
        setattr(menu, field, value)
    db.commit()
    cache.delete_prefix("menus:")
    return MenuOut.model_validate(menu_to_dict(menu))


@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu(menu_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("system:menu:delete"))) -> None:
    """删除菜单：有子菜单时禁止删除。"""
    menu = db.get(Menu, menu_id)
    if menu is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="菜单不存在")
    if db.scalar(select(Menu).where(Menu.parent_id == menu_id)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先删除子菜单")
    db.delete(menu)
    db.commit()
    cache.delete_prefix("menus:")
