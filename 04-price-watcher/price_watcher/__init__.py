"""价格监控包。

分层说明：
  config.py   配置（监控哪些商品、多久查一次、邮件通知）
  fetcher.py  网络请求（下载网页 HTML）
  parser.py   解析网页（从 HTML 里提取价格）
  storage.py  历史价格存储
  notifier.py 通知（终端打印 / 邮件）
  cli.py      命令行入口
"""

__version__ = "0.1.0"
