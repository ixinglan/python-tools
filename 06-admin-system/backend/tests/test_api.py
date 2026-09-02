"""API 集成测试：登录、分页用户列表、按钮权限。"""

from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.testclient import TestClient

import app.models  # noqa: F401
from app.api.v1.auth import get_db
from app.core.security import hash_password
from app.db.base import Base
from app.main import app
from app.models.menu import Menu
from app.models.role import Role
from app.models.user import User


def make_admin(engine) -> None:
    """在临时数据库里写入管理员与一条按钮权限。"""
    with Session(engine) as db:
        role = Role(name="超级管理员", code="admin", description="admin")
        db.add(role)
        db.flush()
        menu = Menu(
            title="用户管理",
            path="/system/users",
            icon="User",
            type="menu",
            sort_order=1,
        )
        button = Menu(
            title="新建用户",
            path="/system/users",
            type="button",
            permission="system:user:create",
            parent_id=None,
        )
        db.add_all([menu, button])
        role.menus = [menu, button]
        db.add(User(username="admin", password_hash=hash_password("admin123"), display_name="管理员", roles=[role]))
        db.commit()


def test_login_and_permissions(tmp_path):
    from sqlalchemy import create_engine

    engine = create_engine(f"sqlite:///{tmp_path}/api.db")
    Base.metadata.create_all(engine)
    make_admin(engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    login = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    users = client.get("/api/v1/users", headers=headers)
    assert users.status_code == 200
    body = users.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1

    permissions = client.get("/api/v1/auth/permissions", headers=headers).json()
    assert "system:user:create" in permissions

    app.dependency_overrides.clear()


def test_permission_denied_for_ordinary_user(tmp_path):
    from sqlalchemy import create_engine

    engine = create_engine(f"sqlite:///{tmp_path}/deny.db")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        role = Role(name="普通用户", code="user", description="user")
        db.add(role)
        db.add(User(username="alice", password_hash=hash_password("secret123"), display_name="Alice", roles=[role]))
        db.commit()

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    login = client.post("/api/v1/auth/login", json={"username": "alice", "password": "secret123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    denied = client.post("/api/v1/users", headers=headers, json={"username": "bob", "password": "secret123"})
    assert denied.status_code == 403
    app.dependency_overrides.clear()
