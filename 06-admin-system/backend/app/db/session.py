"""数据库引擎与会话管理。"""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ..core.config import settings

# SQLite 的库文件放在 backend/data 下
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 默认配置是相对路径 sqlite:///./data/admin.db，保证在 backend 目录下运行时正确
engine = create_engine(
    settings.database_url,
    # SQLite 默认不允许跨线程使用连接，加这个参数允许 FastAPI 多线程处理请求
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)

# sessionmaker 是一个"会话工厂"：每次调用返回一个新的数据库会话
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    """FastAPI 依赖：每个请求一个会话，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
