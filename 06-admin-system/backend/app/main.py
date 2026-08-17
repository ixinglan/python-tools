"""FastAPI 应用入口。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .api.v1 import auth, menus, orgs, roles, users
from .core.config import settings
from .db.init_db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """服务启动时初始化数据库。"""
    init_db()
    yield


app = FastAPI(title="管理后台 API", version="0.1.0", lifespan=lifespan)

# CORS：允许前端开发服务器跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 所有接口统一挂在 /api/v1 前缀下，方便以后升级 v2
api_prefix = "/api/v1"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(users.router, prefix=api_prefix)
app.include_router(orgs.router, prefix=api_prefix)
app.include_router(menus.router, prefix=api_prefix)
app.include_router(roles.router, prefix=api_prefix)


@app.get("/")
def root() -> dict:
    """入口提示。"""
    return {"name": "管理后台 API", "docs": "/docs"}


@app.get("/health")
def health() -> dict:
    """健康检查。"""
    return {"status": "ok"}


def run() -> None:
    """命令行入口：uv run admin-server。"""
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    run()
