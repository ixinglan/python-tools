"""配置管理：使用 pydantic-settings 读取 .env 文件和环境变量。"""

import json

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class WatchItem(BaseModel):
    """一个要监控的商品。"""

    name: str  # 商品名称，会显示在通知里
    url: str  # 商品页面地址
    price_selector: str = "span.price"  # CSS 选择器，定位价格元素
    target_price: float | None = None  # 期望价格，低于它就提醒


class Settings(BaseSettings):
    """应用配置。

    pydantic-settings 会自动读取同目录下的 .env 文件，
    也会读取系统环境变量，例如 WATCH_ITEMS_JSON=...
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 监控列表用 JSON 字符串配置，例如：
    # [{"name": "键盘", "url": "https://example.com/kb", "price_selector": ".price", "target_price": 199}]
    watch_items_json: str = "[]"

    # 定时检查间隔（分钟）
    interval_minutes: int = 60

    # 邮件通知（可选的 SMTP 配置，不需要时留空即可）
    email_enabled: bool = False
    smtp_host: str = ""
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_password: str = ""
    notify_to: str = ""

    @property
    def watch_items(self) -> list[WatchItem]:
        """把 JSON 字符串解析成 WatchItem 对象列表。"""
        data = json.loads(self.watch_items_json)
        return [WatchItem.model_validate(item) for item in data]
