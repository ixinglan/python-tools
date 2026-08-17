"""数据库连接与建表。"""

from pathlib import Path

from sqlmodel import SQLModel, create_engine

# 数据库文件放在项目根目录 data 文件夹
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DATA_DIR / 'habits.db'}",
    connect_args={"check_same_thread": False},
)


def init_db() -> None:
    """启动时调用：根据模型自动建表。"""
    SQLModel.metadata.create_all(engine)
