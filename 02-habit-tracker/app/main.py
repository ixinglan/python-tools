"""FastAPI 应用入口。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
import uvicorn

from .db import init_db
from .routers import auth, pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动时执行一次：建表。关闭时（当前无需要）留空。"""
    init_db()
    yield


app = FastAPI(title="习惯打卡", lifespan=lifespan)

# 会话中间件：用带签名的 Cookie 保存登录状态。
# SECRET 在生产环境必须改成随机长字符串（从环境变量读取更安全）。
app.add_middleware(
    SessionMiddleware,
    secret_key="habit-tracker-dev-secret-change-me",
    session_cookie="habit_session",
    max_age=60 * 60 * 24 * 7,  # 7 天
    same_site="lax",
    https_only=False,
)

# /static 路径映射到项目根目录的 static 文件夹
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(auth.router)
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
