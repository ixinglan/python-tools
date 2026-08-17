"""FastAPI 应用入口。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn

from .db import init_db
from .routers import pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动时执行一次：建表。关闭时（当前无需要）留空。"""
    init_db()
    yield


app = FastAPI(title="习惯打卡", lifespan=lifespan)

# /static 路径映射到项目根目录的 static 文件夹
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(pages.router)


@app.get("/health")
def health() -> dict:
    """健康检查：方便确认服务是否启动。"""
    return {"status": "ok"}


def run() -> None:
    """命令行入口：uv run habit-server 启动开发服务器。"""
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    run()
