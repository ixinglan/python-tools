FROM python:3.12-slim

WORKDIR /app

# 安装依赖（含 PostgreSQL 驱动，生产可切换数据库）
COPY pyproject.toml ./
RUN pip install --no-cache-dir ".[postgres]"

# 复制应用与迁移脚本
COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
