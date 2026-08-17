# Python 实战学习项目仓库

这个仓库不是教程，而是一套"边做边学"的实战项目。你选择产品方向，我用"阶段化"的方式带你一步步实现：每个项目都有自己的阶段规划（README 里叫 **阶段路线图**），每一阶段结束都是一个能运行、能真实使用的版本。

## 项目一览

| 序号 | 项目 | 类型 | 核心技术栈 | 学习重点 |
| --- | --- | --- | --- | --- |
| 01 | 记账助手 | 命令行工具 | Python + Typer + SQLModel + Rich | 变量、函数、数据结构、文件与数据库、CLI 设计 |
| 02 | 习惯打卡 | Web 应用 | FastAPI + SQLModel + Jinja2 + SQLite | Web 路由、表单、模板渲染、会话流程 |
| 03 | 文件管家 | 命令行工具 | Python + Typer + pathlib + pytest | 文件系统操作、参数解析、单元测试、打包 |
| 04 | 价格监控 | 自动化任务 | httpx + BeautifulSoup + SQLite + 定时任务 | 网络请求、HTML 解析、配置管理、通知 |
| 05 | 2048 游戏 | 桌面游戏 | pygame + 纯 Python 逻辑 | 类设计、状态管理、算法逻辑、事件循环 |
| 06 | 管理后台 | 前后端分离 | FastAPI + SQLAlchemy + JWT + Vue3 + Vite + Element Plus | 架构分层、REST API、RBAC 权限、前端工程 |

## 怎么学习

1. 从 `01-expense-tracker` 开始，按每个项目 README 里的阶段路线图走。
2. 每个阶段先读 README 的目标说明，再读代码注释，最后自己动手改一个小功能。
3. 代码注释使用详细的中文说明，不只写"是什么"，还会写"为什么这样做"。
4. 复杂逻辑都配有 Mermaid 流程图，位于各项目 README 中；你也可以用根目录的 `tools/make_flowchart.py` 从任意 Python 源码自动生成流程图。

## 运行方式

推荐使用 [uv](https://docs.astral.sh/uv/)（目前 Python 社区最流行的项目/依赖管理工具），进入任一项目后执行：

```bash
uv sync          # 根据 pyproject.toml 安装依赖
uv run <命令>    # 在项目虚拟环境中运行命令
```

如果你更习惯 pip，也可以：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

> 提示：本机当前是 Python 3.14。部分第三方库（如 pygame、pandas）对最新版 Python 的适配可能滞后，如果安装报错，建议用 `uv python install 3.12` 或 pyenv 安装 Python 3.12 再运行。

## 流程图工具

`tools/make_flowchart.py` 会读取 Python 源码的抽象语法树（AST），自动为指定函数生成 Mermaid 流程图：

```bash
python3 tools/make_flowchart.py 02-habit-tracker/app/services/streaks.py compute_streak --markdown
```

生成的流程图可以直接粘贴到支持 Mermaid 的 Markdown 阅读器中查看（本仓库各 README 已内置这些图）。
