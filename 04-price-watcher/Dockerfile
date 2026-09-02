FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir .

COPY price_watcher ./price_watcher
COPY .env.example .env

# 默认持续监控；也可在 compose 里覆盖为 price-watcher check
CMD ["price-watcher", "watch"]
