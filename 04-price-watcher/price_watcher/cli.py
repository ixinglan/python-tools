"""命令行入口：检查一次 / 持续监控。"""

import time
from datetime import datetime

from rich.console import Console
from rich.table import Table
import typer

from .config import Settings
from .fetcher import fetch_html
from .notifier import alert_reasons, notify
from .parser import parse_price
from . import storage
from .storage import recent_prices

app = typer.Typer(help="价格监控：定时抓取网页价格，触达目标价时提醒")
console = Console()


def check_once(settings: Settings) -> None:
    """执行一轮检查：抓取所有监控商品、解析价格、保存并比较。"""
    storage.init_db()
    table = Table(title=f"检查时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    table.add_column("商品")
    table.add_column("当前价格", justify="right")
    table.add_column("上次价格", justify="right")
    table.add_column("状态")

    for item in settings.watch_items:
        try:
            html = fetch_html(item.url)
            price = parse_price(html, item.price_selector)
        except Exception as exc:  # 网络或解析失败不能中断整个任务
            table.add_row(item.name, "-", "-", f"[red]失败: {exc}[/red]")
            continue

        if price is None:
            table.add_row(item.name, "-", "-", "[red]解析不到价格[/red]")
            continue

        previous = storage.get_latest_price(item.name)
        recent = recent_prices(item.name, limit=10) if previous is not None else []
        # 注意：recent_prices 不包含本次价格；取完历史后再保存当前读数
        storage.save_reading(item.name, price)
        status = "无历史"
        if previous is not None:
            status = "上涨" if price > previous else "下降" if price < previous else "持平"

        # 触达目标价（比目标价低或等于）时通知
        if item.target_price is not None and price <= item.target_price:
            message = f"{item.name} 当前 ¥{price:.2f}，已达到目标价 ¥{item.target_price:.2f}"
            notify(message, settings)
            status += " [bold green]目标达成[/bold green]"

        # 降价/连续上涨趋势提醒
        for reason in alert_reasons(item.name, price, previous, settings, recent):
            notify(reason, settings)

        table.add_row(item.name, f"¥{price:.2f}", f"¥{previous:.2f}" if previous else "-", status)
        time.sleep(settings.request_delay_seconds)

    console.print(table)


@app.command()
def check() -> None:
    """检查一轮后退出（适合手动运行或配合系统 cron）。"""
    check_once(Settings())


@app.command()
def watch() -> None:
    """持续监控：按 interval_minutes 配置的间隔循环检查。"""
    settings = Settings()
    console.print(f"[green]开始监控 {len(settings.watch_items)} 个商品，间隔 {settings.interval_minutes} 分钟[/green]")
    while True:
        try:
            check_once(settings)
        except Exception as exc:
            # 整轮失败也不能让进程退出，记录后等待下一轮
            console.print(f"[red]本轮检查失败：{exc}[/red]")
        time.sleep(settings.interval_minutes * 60)


if __name__ == "__main__":
    app()
