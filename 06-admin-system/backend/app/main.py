"""FastAPI 应用入口。"""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .api.v1 import auth, menus, orgs, roles, users
from .core.config import settings
from .db.init_db import init_db

logger = logging.getLogger("admin")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """服务启动时执行数据库迁移并写入初始数据。"""
    init_db()
    yield


app = FastAPI(title="管理后台 API", version="0.2.0", lifespan=lifespan)

# CORS：允许前端开发服务器跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    """记录每个请求的方法、路径、耗时和状态码。"""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info("%s %s -> %s (%.0f ms)", request.method, request.url.path, response.status_code, duration_ms)
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """参数校验失败统一返回简洁 JSON。"""
    logger.warning("参数校验失败 %s %s: %s", request.method, request.url.path, exc.errors())
    return JSONResponse(status_code=422, content={"detail": "请求参数不合法", "errors": exc.errors()})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTPException 原样透出（业务接口已经给出合适状态码）。"""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """兜底异常：避免把堆栈泄露给前端，同时记录日志。"""
    logger.exception("未处理异常 %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误，请稍后重试"})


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
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    run()
