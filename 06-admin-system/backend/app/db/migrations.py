"""用 Alembic 以编程方式执行数据库迁移。"""

from pathlib import Path

from alembic import command
from alembic.config import Config

from ..core.config import settings

BACKEND_DIR = Path(__file__).resolve().parents[2]


def run_migrations() -> None:
    """把数据库升级到最新版本。"""
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    config.set_main_option("sqlalchemy.url", settings.database_url)
    command.upgrade(config, "head")
