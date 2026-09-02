"""初始化数据库：执行 Alembic 迁移并写入初始数据。"""

from sqlalchemy import select

from ..core.security import hash_password
from ..db.session import SessionLocal
from ..models.menu import Menu
from ..models.org import Organization
from ..models.role import Role
from ..models.user import User
from .migrations import run_migrations


def _create_builtin_menus(db, admin_role: Role, user_role: Role) -> None:
    """创建/补齐示例菜单与按钮级权限。重复执行不会产生重复数据。"""

    def get_or_create_menu(**fields) -> Menu:
        menu = db.scalar(select(Menu).where(Menu.path == fields["path"]))
        if menu is None:
            menu = Menu(**fields)
            db.add(menu)
            db.flush()
        return menu

    dashboard = get_or_create_menu(title="仪表盘", path="/dashboard", icon="DataBoard", sort_order=1)
    system_menu = get_or_create_menu(title="系统管理", path="/system", icon="Setting", sort_order=2)

    modules = {
        "orgs": get_or_create_menu(title="组织管理", path="/system/orgs", icon="OfficeBuilding", parent_id=system_menu.id, sort_order=1),
        "users": get_or_create_menu(title="用户管理", path="/system/users", icon="User", parent_id=system_menu.id, sort_order=2),
        "roles": get_or_create_menu(title="角色管理", path="/system/roles", icon="Avatar", parent_id=system_menu.id, sort_order=3),
        "menus": get_or_create_menu(title="菜单管理", path="/system/menus", icon="Menu", parent_id=system_menu.id, sort_order=4),
    }

    buttons_spec = [
        (modules["orgs"], "新增组织", "system:org:create", 1),
        (modules["orgs"], "编辑组织", "system:org:update", 2),
        (modules["orgs"], "删除组织", "system:org:delete", 3),
        (modules["users"], "新建用户", "system:user:create", 1),
        (modules["users"], "编辑用户", "system:user:update", 2),
        (modules["users"], "删除用户", "system:user:delete", 3),
        (modules["roles"], "新建角色", "system:role:create", 1),
        (modules["roles"], "编辑角色", "system:role:update", 2),
        (modules["roles"], "删除角色", "system:role:delete", 3),
        (modules["menus"], "新增菜单", "system:menu:create", 1),
        (modules["menus"], "编辑菜单", "system:menu:update", 2),
        (modules["menus"], "删除菜单", "system:menu:delete", 3),
    ]

    all_menus = [dashboard, system_menu, *modules.values()]
    for parent, title, permission, sort_order in buttons_spec:
        existing = db.scalar(select(Menu).where(Menu.permission == permission))
        if existing is None:
            button = Menu(
                title=title,
                path=parent.path,
                icon="",
                type="button",
                permission=permission,
                parent_id=parent.id,
                sort_order=sort_order,
                visible=True,
            )
            db.add(button)
            db.flush()
            all_menus.append(button)

    admin_role.menus = all_menus
    user_role.menus = [dashboard]


def seed_data() -> None:
    """写入初始数据（幂等）。"""
    with SessionLocal() as db:
        admin_role = db.scalar(select(Role).where(Role.code == "admin"))
        user_role = db.scalar(select(Role).where(Role.code == "user"))
        if admin_role is None or user_role is None:
            admin_role = Role(name="超级管理员", code="admin", description="拥有全部权限")
            user_role = Role(name="普通用户", code="user", description="基础用户")
            db.add_all([admin_role, user_role])
            db.flush()

        headquarters = db.scalar(select(Organization).where(Organization.name == "总部"))
        if headquarters is None:
            headquarters = Organization(name="总部", sort_order=1)
            db.add(headquarters)
            db.flush()

        _create_builtin_menus(db, admin_role, user_role)

        admin_user = db.scalar(select(User).where(User.username == "admin"))
        if admin_user is None:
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
    """执行迁移 + 初始数据。"""
    run_migrations()
    seed_data()


if __name__ == "__main__":
    init_db()
    print("数据库初始化完成，默认账号：admin / admin123")
