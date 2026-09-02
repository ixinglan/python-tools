"""初始基线：建表 + 菜单按钮权限列。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect

from app.db.base import Base

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # 全新数据库：按当前模型建出全部表（已存在的表会被跳过）
    Base.metadata.create_all(bind)

    # 旧数据库升级：menus 表缺少按钮权限列时补齐
    tables = set(inspect(bind).get_table_names())
    if "menus" in tables:
        columns = {column["name"] for column in inspect(bind).get_columns("menus")}
        if "type" not in columns:
            op.add_column("menus", sa.Column("type", sa.String(20), nullable=False, server_default="menu"))
        if "permission" not in columns:
            op.add_column("menus", sa.Column("permission", sa.String(100), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())
    if "menus" in tables:
        columns = {column["name"] for column in inspect(bind).get_columns("menus")}
        if "permission" in columns:
            op.drop_column("menus", "permission")
        if "type" in columns:
            op.drop_column("menus", "type")
