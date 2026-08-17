"""认证接口：登录、获取当前用户信息。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ...core.security import create_access_token, get_current_user, verify_password
from ...db.session import get_db
from ...models.role import Role
from ...models.user import User
from ...schemas import LoginRequest, TokenResponse, UserOut
from ...utils.tree import build_tree
from .serializers import user_to_out

router = APIRouter(prefix="/auth", tags=["认证"])


def load_user_with_relations(db: Session, user_id: int) -> User | None:
    """查询用户并预加载角色、组织、菜单，避免后续懒加载。"""
    statement = (
        select(User)
        .options(selectinload(User.roles).selectinload(Role.menus), selectinload(User.org))
        .where(User.id == user_id)
    )
    return db.scalar(statement)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """用户名 + 密码登录，成功返回 JWT。"""
    user = db.scalar(select(User).where(User.username == payload.username))
    # 统一报错信息，避免泄露"用户名不存在"还是"密码错误"
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号已被禁用")

    token = create_access_token(subject=str(user.id))
    # 重新查询一次，带出角色/组织等关联信息
    user = load_user_with_relations(db, user.id)
    return TokenResponse(access_token=token, user=user_to_out(user))


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> UserOut:
    """返回当前登录用户的信息。"""
    return user_to_out(current_user)


@router.get("/menus")
def my_menus(current_user: User = Depends(get_current_user)) -> list[dict]:
    """返回当前用户有权访问的菜单树，前端用它渲染侧边栏。

    实现：把所有角色的菜单合并去重，再拼成树。
    """
    menus: dict[int, dict] = {}
    for role in current_user.roles:
        for menu in role.menus:
            if not menu.visible:
                continue
            menus[menu.id] = {
                "id": menu.id,
                "title": menu.title,
                "path": menu.path,
                "icon": menu.icon,
                "parent_id": menu.parent_id,
                "sort_order": menu.sort_order,
            }
    items = list(menus.values())
    return build_tree(items)
