"""网络请求层：负责把网页 HTML 下载下来。"""

import time

import httpx

# 很多网站会拒绝没有浏览器标识的请求，所以带上常见的 User-Agent
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
    ),
}


def fetch_html(url: str, timeout: float = 15.0, retries: int = 3, backoff_seconds: float = 1.0) -> str:
    """下载网页并返回 HTML 文本；失败自动重试。

    httpx 是 requests 的现代替代品，接口更清晰，也支持异步。
    raise_for_status() 会在 4xx/5xx 时抛异常，避免把错误页面当正常数据。

    retries: 最多尝试次数（包含第一次）。
    backoff_seconds: 每次失败后等待的秒数，指数退避让服务器有时间恢复。
    """
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with httpx.Client(follow_redirects=True, timeout=timeout) as client:
                response = client.get(url, headers=HEADERS)
                response.raise_for_status()
                return response.text
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(backoff_seconds * (2**attempt))
    raise RuntimeError(f"请求 {url} 连续失败 {retries} 次: {last_error}") from last_error
