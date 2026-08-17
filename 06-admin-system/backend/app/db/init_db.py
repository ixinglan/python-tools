"""初始化数据库：建表 + 写入初始数据。"""

from sqlalchemy import select

from ..core.security import hash_password
from ..db.base import Base
from ..db.session import SessionLocal, engine
from ..models.menu import Menu
from ..models.org import Organization
from ..models.role import Role
from ..models.user import User


def seed_data() -> None:
    """写入初始数据（幂等：已存在则跳过）。"""
    with SessionLocal() as db:
        # 已经初始化过就直接返回
        if db.scalar(select(User).where(User.username == "admin")):
            return

        # 默认组织：总部
        headquarters = Organization(name="总部", sort_order=1)
        db.add(headquarters)
        db.flush()  # flush 让数据库分配 ID，后面可以引用

        # 两个内置角色
        admin_role = Role(name="超级管理员", code="admin", description="拥有全部权限")
        user_role = Role(name="普通用户", code="user", description="基础用户")
        db.add_all([admin_role, user_role])
        db.flush()

        # 示例菜单（和前端页面一一对应）。
        # 先建"系统管理"一级菜单并 flush，拿到 ID 后再给二级菜单设置 parent_id
        dashboard = Menu(title="仪表盘", path="/dashboard", icon="DataBoard", sort_order=1)
        system_menu = Menu(title="系统管理", path="/system", icon="Setting", sort_order=2)
        db.add_all([dashboard, system_menu])
        db.flush()
        menu_items = [
            dashboard,
            system_menu,
            Menu(title="组织管理", path="/system/orgs", icon="OfficeBuilding", parent_id=system_menu.id, sort_order=1),
            Menu(title="用户管理", path="/system/users", icon="User", parent_id=system_menu.id, sort_order=2),
            Menu(title="角色管理", path="/system/roles", icon="Avatar", parent_id=system_menu.id, sort_order=3),
            Menu(title="菜单管理", path="/system/menus", icon="Menu", parent_id=system_menu.id, sort_order=4),
        ]
        db.add_all(menu_items[2:])
        db.flush()

        # 管理员拥有全部菜单
        admin_role.menus = menu_items
        # 普通用户只看仪表盘
        user_role.menus = [menu_items[0]]

        # 默认账号：admin / admin123（第一次登录后请修改密码）
        admin_user = User(
            username="admin",
            password_hash=hash_password("admin123"),
            display_name="系统管理员",
            email="admin@example.com",
            org_id=headquarters.id,
            roles=[admin_role],
        )
        db.add(admin_user)
        db.commit()


def init_db() -> None:
    """建表并写入初始数据。"""
    Base.metadata.create_all(engine)
    seed_data()


if __name__ == "__main__":
    init_db()
    print("数据库初始化完成，默认账号：admin / admin123")
