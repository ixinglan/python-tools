"""网络请求重试测试：不访问真实网络，用假客户端模拟失败。"""

import httpx
import pytest

from price_watcher import fetcher


class FakeClient:
    """前两次连接失败，第三次成功。"""

    attempts = 0

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def get(self, url, headers=None):
        FakeClient.attempts += 1
        if FakeClient.attempts < 3:
            raise httpx.ConnectError("network down")

        class FakeResponse:
            def raise_for_status(self):
                return None

            text = "<html>ok</html>"

        return FakeResponse()


def test_fetch_retries_until_success(monkeypatch):
    monkeypatch.setattr(fetcher.httpx, "Client", FakeClient)
    monkeypatch.setattr(fetcher.time, "sleep", lambda seconds: None)
    html = fetcher.fetch_html("https://example.com/item", retries=3)
    assert html == "<html>ok</html>"


def test_fetch_gives_up_after_retries(monkeypatch):
    class AlwaysFail(FakeClient):
        def get(self, url, headers=None):
            raise httpx.ConnectError("always down")

    monkeypatch.setattr(fetcher.httpx, "Client", AlwaysFail)
    monkeypatch.setattr(fetcher.time, "sleep", lambda seconds: None)
    with pytest.raises(RuntimeError):
        fetcher.fetch_html("https://example.com/item", retries=2)
