"""用户管理接口（需要管理员权限）。"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ...core.security import hash_password
from ...db.session import get_db
from ...models.role import Role
from ...models.user import User
from ...schemas import UserCreate, UserOut, UserUpdate
from .deps import require_admin
from .serializers import user_to_out

router = APIRouter(prefix="/users", tags=["用户管理"])


def load_user(db: Session, user_id: int) -> User:
    """查询单个用户并预加载角色/组织。"""
    user = db.scalar(
        select(User).options(selectinload(User.roles), selectinload(User.org)).where(User.id == user_id),
    )
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return user


def set_roles(db: Session, user: User, role_ids: list[int]) -> None:
    """把用户的角色替换为指定角色列表。"""
    roles = db.scalars(select(Role).where(Role.id.in_(role_ids))).all()
    user.roles = list(roles)


@router.get("", response_model=list[UserOut])
def list_users(
    keyword: Optional[str] = Query(None, description="按用户名/显示名模糊搜索"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[UserOut]:
    """用户列表。"""
    statement = select(User).options(selectinload(User.roles), selectinload(User.org))
    if keyword:
        # ilike 是 SQL 的模糊匹配，且不区分大小写；% 表示任意字符
        pattern = f"%{keyword}%"
        statement = statement.where(User.username.ilike(pattern) | User.display_name.ilike(pattern))
    users = db.scalars(statement.order_by(User.id)).all()
    return [user_to_out(user) for user in users]


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)) -> UserOut:
    """创建用户。"""
    if db.scalar(select(User).where(User.username == payload.username)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
        email=payload.email,
        is_active=payload.is_active,
        org_id=payload.org_id,
    )
    set_roles(db, user, payload.role_ids)
    db.add(user)
    db.commit()
    return user_to_out(load_user(db, user.id))


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)) -> UserOut:
    """用户详情。"""
    return user_to_out(load_user(db, user_id))


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> UserOut:
    """更新用户：只修改传入的字段。"""
    user = load_user(db, user_id)
    if payload.password:
        user.password_hash = hash_password(payload.password)
    if payload.display_name is not None:
        user.display_name = payload.display_name
    if payload.email is not None:
        user.email = payload.email
    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.org_id is not None:
        user.org_id = payload.org_id
    if payload.role_ids is not None:
        set_roles(db, user, payload.role_ids)
    db.commit()
    return user_to_out(load_user(db, user_id))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> None:
    """删除用户（不能删除自己）。"""
    if user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除当前登录账号")
    user = load_user(db, user_id)
    db.delete(user)
    db.commit()
