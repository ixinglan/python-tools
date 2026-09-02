"""网页仪表盘：FastAPI 应用，复用 storage / reporting 层。"""

from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi import Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

from . import reporting, storage
from .budget import get_budget

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@asynccontextmanager
async def lifespan(_: FastAPI):
    """启动时先确保数据库表存在。"""
    storage.init_db()
    yield


app = FastAPI(title="记账助手 Web 仪表盘", version="0.1.0", lifespan=lifespan)


def _monthly_context(year: int, month: int) -> dict:
    """组装模板需要的数据：汇总 + 预算信息。"""
    summary = storage.monthly_summary(year, month)
    budget = get_budget(year, month)
    remaining = None
    over_by = None
    if budget is not None:
        remaining = budget - summary["total"]
        over_by = max(0.0, summary["total"] - budget)
    return {
        "summary": summary,
        "budget": budget,
        "remaining": remaining,
        "over_by": over_by,
        "chart_url": f"/chart?year={year}&month={month}",
    }


@app.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    year: int = Query(default_factory=lambda: date.today().year),
    month: int = Query(default_factory=lambda: date.today().month),
):
    """首页：月度统计仪表盘。"""
    today = date.today()
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "today": today,
            "year": year,
            "month": month,
            **_monthly_context(year, month),
        },
    )


@app.get("/chart")
def chart(year: int = Query(...), month: int = Query(...)) -> FileResponse:
    """返回月度柱状图 PNG。"""
    summary = storage.monthly_summary(year, month)
    image_path = storage.DATA_DIR / f"report-{year}-{month:02d}.png"
    reporting.make_bar_chart(summary, image_path)
    return FileResponse(image_path, media_type="image/png")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
