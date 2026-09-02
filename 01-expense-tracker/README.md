# 01 记账助手（Expense Tracker）

一个命令行记账工具：输入一句 `expense add 午餐 25 -c 餐饮`，它就能把消费存进 SQLite，并帮你按月份和分类做统计。这是你学会"把一个真实可用的产品做出来"的起点。

## 技术栈

- [Typer](https://typer.tiangolo.com/)：当前 Python 社区最流行的 CLI 框架，靠类型标注自动生成命令行参数
- [SQLModel](https://sqlmodel.tiangolo.com/)：FastAPI 作者写的 ORM，用 Python 类直接描述数据库表
- [Rich](https://rich.readthedocs.io/)：在终端里渲染漂亮的表格和颜色
- SQLite：零配置的文件型数据库，一个 `.db` 文件就是整个数据库

## 快速开始

```bash
cd 01-expense-tracker
uv sync
uv run expense add 午餐 25 -c 餐饮
uv run expense add 地铁 6 -c 交通
uv run expense list
uv run expense summary
uv run expense report               # 生成月度图表
uv run expense export               # 导出月度 CSV
uv run expense budget set 2026-08 3000
uv run expense budget show
```

网页仪表盘：

```bash
uv run uvicorn expense_tracker.web:app --reload
# 打开 http://127.0.0.1:8000
```

## 阶段路线图

每个阶段都以"能运行、能使用"为完成标准，学完一阶段再进入下一阶段。

### 阶段 0：项目骨架（已完成）

- 学习目标：`pyproject.toml` 是什么、虚拟环境是什么、一个 Python 包如何组织
- 产出：可以运行 `uv run expense --help` 的命令行框架

### 阶段 1：记账核心（已完成）

- 学习目标：ORM 建模、增删改查、命令行参数
- 产出：`add` / `list` / `summary` 三个真实可用的命令
- 尝试练习：给 `list` 增加按日期范围过滤

### 阶段 2：数据可视化（已完成）

- 学习目标：把数据变成图表（matplotlib / Plotly），文件导出
- 产出：`expense report --month 8` 生成月度消费柱状图，`expense export` 导出 CSV
- 产出：`expense budget set 2026-08 3000` 设置预算，超支时 `summary` 和 Web 页面都会红色提醒

### 阶段 3：网页仪表盘（已完成）

- 学习目标：FastAPI 路由、模板渲染、把已有存储层复用到 Web
- 产出：浏览器访问 `http://127.0.0.1:8000` 查看统计仪表盘
- 关键点：你会发现 `storage.py` 基本不用改，这就是分层的价值

### 阶段 4：打磨与发布（已完成）

- 学习目标：单元测试、异常处理、打包发布
- 产出：覆盖存储、预算、报表、Web 接口的 pytest 测试；`uv build` 可打包分发
- 尝试练习：用 `rich` 给表格加颜色，或把数据库换成 PostgreSQL

## 项目结构

```text
expense_tracker/
  __init__.py   包说明
  models.py     数据模型（Expense 表）
  storage.py    数据库读写
  budget.py     每月预算
  reporting.py  图表与 CSV
  web.py        FastAPI 网页仪表盘
  cli.py        命令行入口
templates/      Web 仪表盘 HTML
tests/          单元测试
data/           运行后自动生成，存放 expenses.db
```

## 复杂逻辑流程图

[查看 AST 自动生成的流程图](docs/flowcharts.md)，覆盖 `monthly_summary` 的聚合统计流程。
