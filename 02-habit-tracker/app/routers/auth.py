"""注册 / 登录 / 退出路由。"""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from ..models import User
from ..services.security import hash_password, verify_password
from .pages import get_session, templates

router = APIRouter()


def _render(request: Request, template: str, **context):
    """登录相关页面统一渲染，模板里始终能拿到 current_user=None。"""
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"current_user": None, **context},
    )


@router.get("/register")
def register_page(request: Request):
    error = request.query_params.get("error", "")
    return _render(request, "register.html", error=error)


@router.post("/register")
def register(
    request: Request,
    username: str = Form(..., min_length=3, max_length=50),
    password: str = Form(..., min_length=6, max_length=128),
    display_name: str = Form("", max_length=50),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """创建账号并直接登录。"""
    username = username.strip()
    if session.exec(select(User).where(User.username == username)).first():
        return RedirectResponse(url="/register?error=用户名已存在", status_code=303)

    user = User(
        username=username,
        password_hash=hash_password(password),
        display_name=display_name.strip() or username,
    )
    session.add(user)
    session.commit()

    # 注册成功即登录：把用户 ID 写进签名 Cookie
    request.session["user_id"] = user.id
    return RedirectResponse(url="/", status_code=303)


@router.get("/login")
def login_page(request: Request):
    error = request.query_params.get("error", "")
    return _render(request, "login.html", error=error)


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """校验账号密码，成功则写入会话。"""
    user = session.exec(select(User).where(User.username == username.strip())).first()
    if user is None or not verify_password(password, user.password_hash):
        return RedirectResponse(url="/login?error=用户名或密码错误", status_code=303)
    request.session["user_id"] = user.id
    return RedirectResponse(url="/", status_code=303)


@router.post("/logout")
def logout(request: Request) -> RedirectResponse:
    """清除会话并返回登录页。"""
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
