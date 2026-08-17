"""通知层：价格触达条件时通知用户。"""

import smtplib
from email.message import EmailMessage

from rich.console import Console

from .config import Settings

console = Console()


def notify(message: str, settings: Settings) -> None:
    """发送通知：总是打印到终端；配置了邮箱时额外发邮件。"""
    console.print(f"[bold yellow]{message}[/bold yellow]")
    if settings.email_enabled:
        send_email(message, settings)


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
