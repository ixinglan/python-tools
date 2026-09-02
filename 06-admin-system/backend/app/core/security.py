"""安全相关：密码哈希、JWT 签发与校验、登录态依赖。"""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.menu import Menu
from ..models.role import Role
from ..models.user import User
from .config import settings

# HTTPBearer 负责从请求头 Authorization: Bearer <token> 里取出 token
bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """用 bcrypt 生成密码哈希。

    bcrypt 自带随机盐：即使两个人密码相同，哈希值也不同。
    """
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """校验明文密码是否与哈希匹配。"""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(subject: str, extra: dict | None = None) -> str:
    """签发 JWT。

    sub 是标准字段，表示"这个 token 属于谁"，这里存用户 ID。
    exp 是过期时间，JWT 库会拒绝过期的 token。
    """
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes),
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict | None:
    """解析并校验 JWT；无效或过期返回 None。"""
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.PyJWTError:
        return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """FastAPI 依赖：从 token 恢复当前登录用户。

    任何接口只要把 get_current_user 写进参数，就自动带上登录校验。
    """
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    payload = decode_access_token(credentials.credentials)
    if payload is None or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已过期，请重新登录")

    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在或已被禁用")
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """管理接口依赖：只有拥有 admin 角色编码的用户才能访问。"""
    if not any(role.code == "admin" for role in current_user.roles):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="没有管理员权限")
    return current_user


def require_permission(permission: str):
    """按钮级权限依赖：管理员放行；其他人需要拥有对应权限编码的菜单。

    用法：Depends(require_permission("system:user:create"))
    """

    def checker(current_user: User = Depends(get_current_user)) -> User:
        # 超级管理员拥有全部权限
        if any(role.code == "admin" for role in current_user.roles):
            return current_user
        # 普通用户遍历自己角色关联的菜单，找权限编码
        for role in current_user.roles:
            for menu in role.menus:
                if menu.permission == permission:
                    return current_user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"缺少权限: {permission}")

    return checker
