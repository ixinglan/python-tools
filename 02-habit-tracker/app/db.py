"""数据库连接与建表。"""

from pathlib import Path

from sqlalchemy import inspect, text
from sqlmodel import SQLModel, create_engine

# 数据库文件放在项目根目录 data 文件夹
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DATA_DIR / 'habits.db'}",
    connect_args={"check_same_thread": False},
)


def init_db() -> None:
    """启动时调用：根据模型自动建表，并兼容旧版本数据库。"""
    SQLModel.metadata.create_all(engine)

    # 轻量级迁移：旧版本 habits 表没有 user_id 列，
    # 检测到缺失就 ALTER TABLE 补上，避免升级后程序崩溃。
    # 正式项目会使用 Alembic 迁移工具（06 管理后台里就是这么做的）。
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    if "habit" in table_names:
        columns = {column["name"] for column in inspector.get_columns("habit")}
        if "user_id" not in columns:
            with engine.begin() as connection:
                connection.execute(text("ALTER TABLE habit ADD COLUMN user_id INTEGER REFERENCES user(id)"))
