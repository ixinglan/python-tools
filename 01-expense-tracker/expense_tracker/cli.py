"""命令行入口：用户所有操作都从这里开始。"""

from datetime import date
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
import typer

from . import reporting, storage
from .budget import get_budget, load_budgets, save_budget

# Typer 是当前最流行的 Python CLI 框架之一（FastAPI 作者开发）：
# 通过函数参数的类型标注，自动生成 --help、参数校验等能力。
app = typer.Typer(help="个人记账助手：记一笔、查账单、看统计")
budget_app = typer.Typer(help="设置/查看每月预算")
app.add_typer(budget_app, name="budget")
console = Console()


def _print_budget_status(year: int, month: int, total: float) -> None:
    """输出预算状态：没超支显示剩余，超支用红色警告。"""
    budget = get_budget(year, month)
    if budget is None:
        return
    remaining = budget - total
    if remaining >= 0:
        console.print(f"[green]预算剩余: ¥{remaining:.2f}[/green]（预算 ¥{budget:.2f}）")
    else:
        console.print(f"[bold red]预算超支: ¥{-remaining:.2f}[/bold red]（预算 ¥{budget:.2f}）")


@app.command()
def add(
    note: str = typer.Argument(..., help="消费内容，例如：午餐"),
    amount: float = typer.Argument(..., help="消费金额，例如：25.5"),
    category: str = typer.Option("其他", "--category", "-c", help="消费分类"),
    # Typer 不直接支持 datetime.date 类型，这里先用字符串接收，再手动解析
    spend_date_str: Optional[str] = typer.Option(None, "--date", "-d", help="消费日期，格式 YYYY-MM-DD，默认今天"),
) -> None:
    """记录一笔消费。"""
    spend_date = date.fromisoformat(spend_date_str) if spend_date_str else date.today()
    expense = storage.add_expense(amount, category, note, spend_date)
    console.print(
        f"[green]已记录[/green] {expense.spend_date} "
        f"{expense.category} - {expense.note} ¥{expense.amount:.2f}",
    )


@app.command()
def list_records(
    limit: int = typer.Option(20, "--limit", "-l", help="显示最近多少条"),
    category: Optional[str] = typer.Option(None, "--category", "-c", help="只显示某个分类"),
) -> None:
    """查看最近的消费记录。"""
    records = storage.list_expenses(limit=limit, category=category)
    table = Table(title="消费记录")
    table.add_column("日期", justify="center")
    table.add_column("分类")
    table.add_column("内容")
    table.add_column("金额", justify="right")
    for item in records:
        table.add_row(str(item.spend_date), item.category, item.note, f"¥{item.amount:.2f}")
    console.print(table)


@app.command()
def summary(
    year: int = typer.Option(date.today().year, "--year", "-y", help="年份"),
    month: int = typer.Option(date.today().month, "--month", "-m", help="月份"),
) -> None:
    """查看某个月的消费汇总。"""
    result = storage.monthly_summary(year, month)
    console.print(
        f"[bold]{result['year']} 年 {result['month']} 月[/bold] "
        f"总支出: [red]¥{result['total']:.2f}[/red]",
    )
    table = Table(title="分类统计")
    table.add_column("分类")
    table.add_column("金额", justify="right")
    table.add_column("占比", justify="right")
    for row in result["by_category"]:
        percent = row["total"] / result["total"] * 100 if result["total"] else 0
        table.add_row(row["category"], f"¥{row['total']:.2f}", f"{percent:.1f}%")
    console.print(table)
    _print_budget_status(year, month, result["total"])


@app.command()
def report(
    year: int = typer.Option(date.today().year, "--year", "-y", help="年份"),
    month: int = typer.Option(date.today().month, "--month", "-m", help="月份"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="图片保存路径"),
) -> None:
    """生成月度分类柱状图（PNG）。"""
    result = storage.monthly_summary(year, month)
    target = output or storage.DATA_DIR / f"report-{year}-{month:02d}.png"
    reporting.make_bar_chart(result, target)
    console.print(f"[green]图表已生成:[/green] {target}")


@app.command()
def export(
    year: int = typer.Option(date.today().year, "--year", "-y", help="年份"),
    month: int = typer.Option(date.today().month, "--month", "-m", help="月份"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="CSV 保存路径"),
) -> None:
    """把某个月的消费记录导出成 CSV。"""
    target = output or storage.DATA_DIR / f"expenses-{year}-{month:02d}.csv"
    reporting.export_csv(year, month, target)
    console.print(f"[green]CSV 已导出:[/green] {target}")


@budget_app.command("set")
def budget_set(
    year_month: str = typer.Argument(..., help="月份，格式 YYYY-MM，例如 2026-08"),
    amount: float = typer.Argument(..., help="预算金额"),
) -> None:
    """设置某个月的预算。"""
    try:
        year, month = (int(part) for part in year_month.split("-"))
        if not (1 <= month <= 12):
            raise ValueError
    except ValueError:
        console.print("[red]月份格式错误，请使用 YYYY-MM，例如 2026-08[/red]")
        raise typer.Exit(code=1)
    save_budget(year_month, amount)
    console.print(f"[green]已设置 {year_month} 月预算: ¥{amount:.2f}[/green]")


@budget_app.command("show")
def budget_show() -> None:
    """查看所有预算。"""
    budgets = load_budgets()
    if not budgets:
        console.print("还没有设置预算")
        return
    table = Table(title="预算列表")
    table.add_column("月份")
    table.add_column("预算金额", justify="right")
    for key, value in sorted(budgets.items()):
        table.add_row(key, f"¥{value:.2f}")
    console.print(table)


def main() -> None:
    """入口函数：先保证表存在，再把控制权交给 Typer。"""
    storage.init_db()
    app()


if __name__ == "__main__":
    main()
