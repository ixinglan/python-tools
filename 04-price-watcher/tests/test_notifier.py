"""通知模块测试：趋势提醒与 Webhook。"""

import httpx

from price_watcher.config import Settings
from price_watcher.notifier import alert_reasons, notify, send_webhook


def make_settings(**overrides) -> Settings:
    defaults = {
        "watch_items_json": "[]",
        "drop_alert_percent": 5.0,
        "rise_alert_days": 2,
        "webhook_url": "",
    }
    defaults.update(overrides)
    return Settings(**defaults)


def test_big_drop_triggers_alert():
    settings = make_settings()
    reasons = alert_reasons("键盘", current_price=90, previous_price=100, settings=settings, recent=[])
    assert any("降价" in reason for reason in reasons)


def test_small_drop_no_alert():
    settings = make_settings()
    reasons = alert_reasons("键盘", current_price=98, previous_price=100, settings=settings, recent=[])
    assert reasons == []


def test_consecutive_rise_alert():
    settings = make_settings(rise_alert_days=2)
    # recent 按时间从新到旧，[200, 190, 180] 表示连续两天上涨
    reasons = alert_reasons("键盘", current_price=210, previous_price=200, settings=settings, recent=[200, 190, 180])
    assert any("连续上涨" in reason for reason in reasons)


def test_webhook_post_called(monkeypatch):
    calls = []

    class FakeResponse:
        def raise_for_status(self):
            return None

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse()

    monkeypatch.setattr(httpx, "post", fake_post)
    settings = make_settings(webhook_url="https://example.com/hook")
    send_webhook("测试消息", settings)
    assert calls[0][0] == "https://example.com/hook"
    assert calls[0][1]["json"]["text"]["content"] == "测试消息"


def test_notify_skips_email_when_disabled(monkeypatch):
    monkeypatch.setattr("price_watcher.notifier.send_webhook", lambda *a, **k: None)
    settings = make_settings(email_enabled=False)
    notify("普通提示", settings)  # 不应抛异常
