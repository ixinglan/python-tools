"""通知层：价格触达条件时通知用户。"""

import smtplib
from email.message import EmailMessage

import httpx
from rich.console import Console

from .config import Settings

console = Console()


def notify(message: str, settings: Settings) -> None:
    """发送通知：总是打印到终端；按配置额外发邮件 / Webhook。"""
    console.print(f"[bold yellow]{message}[/bold yellow]")
    if settings.email_enabled:
        send_email(message, settings)
    if settings.webhook_url:
        send_webhook(message, settings)


def send_email(message: str, settings: Settings) -> None:
    """使用 SMTP_SSL 发送邮件（Gmail/QQ 邮箱等常见配置都支持）。"""
    if not all([settings.smtp_host, settings.smtp_user, settings.smtp_password, settings.notify_to]):
        console.print("[red]邮件配置不完整，跳过发送[/red]")
        return

    email = EmailMessage()
    email["Subject"] = "价格监控提醒"
    email["From"] = settings.smtp_user
    email["To"] = settings.notify_to
    email.set_content(message)

    with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=20) as server:
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(email)
    console.print("[green]邮件已发送[/green]")


def send_webhook(message: str, settings: Settings) -> None:
    """发送 Webhook 通知。

    默认按企业微信机器人格式发送；其他平台可在 webhook_headers 里
    配置鉴权头，并在需要时扩展 payload 生成逻辑。
    """
    payload = {
        "msgtype": "text",
        "text": {"content": message},
    }
    response = httpx.post(
        settings.webhook_url,
        json=payload,
        headers=settings.webhook_headers,
        timeout=10,
    )
    response.raise_for_status()
    console.print("[green]Webhook 已发送[/green]")


def alert_reasons(
    item_name: str,
    current_price: float,
    previous_price: float | None,
    settings: Settings,
    recent: list[float],
) -> list[str]:
    """根据价格变化计算需要提醒的原因（纯函数，便于测试）。"""
    reasons: list[str] = []
    if previous_price is not None:
        drop_percent = (previous_price - current_price) / previous_price * 100
        if drop_percent >= settings.drop_alert_percent:
            reasons.append(f"{item_name} 较上次降价 {drop_percent:.1f}%，现价 ¥{current_price:.2f}")

    # 连续上涨判断：把最近记录里的相邻差价全部为正的次数统计出来
    consecutive_rises = 0
    for newer, older in zip(recent, recent[1:]):
        if newer > older:
            consecutive_rises += 1
        else:
            break
    if settings.rise_alert_days and consecutive_rises >= settings.rise_alert_days:
        reasons.append(f"{item_name} 已连续上涨 {consecutive_rises} 天，现价 ¥{current_price:.2f}，建议别等了")
    return reasons
