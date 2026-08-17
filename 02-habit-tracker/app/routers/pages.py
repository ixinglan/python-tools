"""页面路由：处理浏览器访问的 HTML 页面和表单提交。"""

from datetime import date

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from ..db import engine
from ..models import CheckIn, Habit
from ..services.streaks import compute_streak, recent_days

# 模板目录是项目根目录下的 templates 文件夹
templates = Jinja2Templates(directory="templates")

router = APIRouter()


def get_session():
    """FastAPI 依赖：每个请求自动打开一个数据库会话，结束后自动关闭。"""
    with Session(engine) as session:
        yield session


@router.get("/")
def home(request: Request, session: Session = Depends(get_session)):
    """首页：展示所有习惯。"""
    habits = session.exec(select(Habit).order_by(Habit.created_at.desc())).all()
    return templates.TemplateResponse(
        request,
        "index.html",
        {"habits": habits},
    )


@router.post("/habits")
def create_habit(
    name: str = Form(..., min_length=1, max_length=50),
    description: str = Form("", max_length=200),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """新建习惯。"""
    habit = Habit(name=name.strip(), description=description.strip())
    session.add(habit)
    session.commit()
    # 使用 303 让浏览器重定向，防止刷新页面时重复提交表单
    return RedirectResponse(url="/", status_code=303)


@router.post("/habits/{habit_id}/toggle")
def toggle_check_in(habit_id: int, session: Session = Depends(get_session)) -> RedirectResponse:
    """今天打卡/取消打卡（再点一次就是取消）。"""
    today = date.today()
    existing = session.exec(
        select(CheckIn).where(CheckIn.habit_id == habit_id, CheckIn.check_date == today),
    ).first()
    if existing:
        session.delete(existing)
    else:
        session.add(CheckIn(habit_id=habit_id, check_date=today))
    session.commit()
    return RedirectResponse(url=f"/habits/{habit_id}", status_code=303)


@router.get("/habits/{habit_id}")
def habit_detail(habit_id: int, request: Request, session: Session = Depends(get_session)):
    """习惯详情页：显示连续天数与最近打卡记录。"""
    habit = session.get(Habit, habit_id)
    if habit is None:
        # 习惯不存在时返回首页（真实项目通常会返回 404 页面）
        return RedirectResponse(url="/", status_code=303)

    checked_dates = {
        check.check_date for check in session.exec(select(CheckIn).where(CheckIn.habit_id == habit_id))
    }
    return templates.TemplateResponse(
        request,
        "detail.html",
        {
            "habit": habit,
            "streak": compute_streak(checked_dates),
            "days": recent_days(checked_dates),
            "checked_count": len(checked_dates),
        },
    )


@router.post("/habits/{habit_id}/delete")
def delete_habit(habit_id: int, session: Session = Depends(get_session)) -> RedirectResponse:
    """删除习惯及其全部打卡记录。"""
    habit = session.get(Habit, habit_id)
    if habit:
        session.delete(habit)
        session.commit()
    return RedirectResponse(url="/", status_code=303)
