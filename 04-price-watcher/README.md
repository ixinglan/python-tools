# 04 价格监控（Price Watcher）

一个自动化小助手：定时访问商品页面，提取价格存进 SQLite，价格低于你的目标价时在终端提醒（也可以配置成发邮件）。它会教你 Python 里最实用的三个方向：网络请求、HTML 解析、定时任务。

## 技术栈

- [httpx](https://www.python-httpx.org/)：现代 HTTP 客户端（requests 的继任者）
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/)：Python 最经典的 HTML 解析库
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)：用 `.env` 文件管理配置
- SQLite 标准库模块：不额外安装数据库

## 快速开始

```bash
cd 04-price-watcher
uv sync

# 1. 复制示例配置，把商品换成你想监控的页面
cp .env.example .env

# 2. 手动检查一轮
uv run price-watcher check

# 3. 持续监控（Ctrl+C 停止）
uv run price-watcher watch
```

Docker 持续运行：

```bash
docker compose up -d
```

## 阶段路线图

### 阶段 0：项目骨架（已完成）

- 学习目标：配置驱动的项目结构、.env 的作用

### 阶段 1：抓取与解析（已完成）

- 学习目标：HTTP 请求、User-Agent、BeautifulSoup 选择器、正则提取数字
- 产出：能对任意 CSS 选择器定位的价格做提取，配套单元测试
- 尝试练习：增加"商品名称"解析，页面标题变化时也提醒

### 阶段 2：历史记录与对比（已完成）

- 学习目标：SQLite 增删改查、历史趋势数据
- 产出：每次价格都入库，输出"上次价格/涨跌状态"

### 阶段 3：提醒升级（已完成）

- 学习目标：SMTP 邮件、Webhook（企业微信/Telegram/自定义）
- 产出：目标价、降价百分比、连续上涨三种提醒

### 阶段 4：稳定运行（已完成）

- 学习目标：异常重试、限速、Docker
- 产出：抓取失败指数退避自动重试、请求间隔限速、`docker compose up -d` 运行

## 项目结构

```text
price_watcher/
  config.py     .env 配置
  fetcher.py    网络请求
  parser.py     HTML 解析
  storage.py    SQLite 存储
  notifier.py   通知
  cli.py        命令行入口
tests/          单元测试
```

## 复杂逻辑流程图

[查看 AST 自动生成的流程图](docs/flowcharts.md)（检查链路）+ [趋势提醒判定](docs/flowcharts-notifier.md)。
