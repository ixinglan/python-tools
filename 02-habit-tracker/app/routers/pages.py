"""页面路由：习惯列表、打卡、数据图表。"""

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from ..db import engine
from ..models import CheckIn, Habit, User
from ..services.streaks import compute_streak, recent_days

# 模板目录是项目根目录下的 templates 文件夹
templates = Jinja2Templates(directory="templates")

router = APIRouter()


def get_session():
    """FastAPI 依赖：每个请求自动打开一个数据库会话，结束后自动关闭。"""
    with Session(engine) as session:
        yield session


def current_user(request: Request, session: Session = Depends(get_session)) -> User | None:
    """从签名 Cookie 中恢复当前登录用户；未登录返回 None。"""
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    return session.get(User, user_id)


def _redirect_if_anonymous(user: User | None) -> RedirectResponse | None:
    """统一处理未登录跳转，减少每个路由里的重复判断。"""
    if user is None:
        return RedirectResponse(url="/login", status_code=303)
    return None


def _render(request: Request, template: str, user: User | None, **context):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"current_user": user, **context},
    )


def _get_owned_habit(habit_id: int, user: User, session: Session) -> Habit | None:
    """查询属于当前用户的习惯；别人的习惯对当前用户不可见。"""
    return session.exec(
        select(Habit).where(Habit.id == habit_id, Habit.user_id == user.id),
    ).first()


@router.get("/")
def home(request: Request, user: User | None = Depends(current_user), session: Session = Depends(get_session)):
    """首页：只展示当前用户自己的习惯。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    habits = session.exec(select(Habit).where(Habit.user_id == user.id).order_by(Habit.created_at.desc())).all()
    return _render(request, "index.html", user, habits=habits)


@router.post("/habits")
def create_habit(
    request: Request,
    name: str = Form(..., min_length=1, max_length=50),
    description: str = Form("", max_length=200),
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """新建习惯（归属当前用户）。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    habit = Habit(name=name.strip(), description=description.strip(), user_id=user.id)
    session.add(habit)
    session.commit()
    return RedirectResponse(url="/", status_code=303)


def _toggle_date(habit_id: int, check_date: date, user: User, session: Session) -> Habit | None:
    """在指定日期打卡/取消打卡，返回习惯对象；无权限返回 None。"""
    habit = _get_owned_habit(habit_id, user, session)
    if habit is None:
        return None
    existing = session.exec(
        select(CheckIn).where(CheckIn.habit_id == habit_id, CheckIn.check_date == check_date),
    ).first()
    if existing:
        session.delete(existing)
    else:
        session.add(CheckIn(habit_id=habit_id, check_date=check_date))
    session.commit()
    return habit


@router.post("/habits/{habit_id}/toggle")
def toggle_check_in(
    habit_id: int,
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """今天打卡/取消打卡（再点一次就是取消）。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    habit = _toggle_date(habit_id, date.today(), user, session)
    if habit is None:
        return RedirectResponse(url="/", status_code=303)
    return RedirectResponse(url=f"/habits/{habit_id}", status_code=303)


@router.post("/habits/{habit_id}/checkin")
def check_in_on_date(
    habit_id: int,
    check_date: str = Form(...),
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """补卡：给过去 7 天内（或今天）的指定日期打卡/取消。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    try:
        target = date.fromisoformat(check_date)
    except ValueError:
        return RedirectResponse(url=f"/habits/{habit_id}", status_code=303)
    # 只允许补最近 7 天，避免任意修改历史
    if not (date.today() - timedelta(days=7) <= target <= date.today()):
        return RedirectResponse(url=f"/habits/{habit_id}", status_code=303)
    _toggle_date(habit_id, target, user, session)
    return RedirectResponse(url=f"/habits/{habit_id}", status_code=303)


@router.get("/habits/{habit_id}")
def habit_detail(
    habit_id: int,
    request: Request,
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
):
    """习惯详情页：连续天数、最近记录、补卡表单。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    habit = _get_owned_habit(habit_id, user, session)
    if habit is None:
        return RedirectResponse(url="/", status_code=303)

    checked_dates = {
        check.check_date
        for check in session.exec(select(CheckIn).where(CheckIn.habit_id == habit_id))
    }
    today = date.today()
    return _render(
        request,
        "detail.html",
        user,
        habit=habit,
        streak=compute_streak(checked_dates),
        days=recent_days(checked_dates, days=30),
        checked_count=len(checked_dates),
        today_iso=today.isoformat(),
        min_date_iso=(today - timedelta(days=7)).isoformat(),
    )


@router.get("/habits/{habit_id}/chart-data")
def habit_chart_data(
    habit_id: int,
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
) -> JSONResponse:
    """返回最近 30 天打卡数据，供 Chart.js 折线图使用。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        # JSON 接口里无法"重定向页面"，直接返回空数据
        return JSONResponse({"labels": [], "values": []})
    habit = _get_owned_habit(habit_id, user, session)
    if habit is None:
        return JSONResponse({"labels": [], "values": []})

    checked_dates = {
        check.check_date
        for check in session.exec(select(CheckIn).where(CheckIn.habit_id == habit_id))
    }
    days = recent_days(checked_dates, days=30)
    # 日期从旧到新排列，折线图更易读
    days.reverse()
    return JSONResponse(
        {
            "labels": [day["date"].strftime("%m-%d") for day in days],
            "values": [1 if day["checked"] else 0 for day in days],
        },
    )


@router.post("/habits/{habit_id}/delete")
def delete_habit(
    habit_id: int,
    user: User | None = Depends(current_user),
    session: Session = Depends(get_session),
) -> RedirectResponse:
    """删除自己的习惯及其全部打卡记录。"""
    redirect = _redirect_if_anonymous(user)
    if redirect:
        return redirect
    habit = _get_owned_habit(habit_id, user, session)
    if habit:
        session.delete(habit)
        session.commit()
    return RedirectResponse(url="/", status_code=303)
