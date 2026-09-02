FROM python:3.12-slim

WORKDIR /app

# 先复制依赖声明，利用 Docker 缓存加快构建
COPY pyproject.toml ./
RUN pip install --no-cache-dir .

# 再复制应用代码、模板和静态文件
COPY app ./app
COPY templates ./templates
COPY static ./static

EXPOSE 8000

# 容器里固定主机和端口，不开 reload
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
