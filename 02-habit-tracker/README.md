# 02 习惯打卡（Habit Tracker）

一个可以真实使用的 Web 应用：创建习惯、每天打卡、查看连续天数和最近 14 天的记录。它让你第一次体验"完整 Web 应用"：浏览器发请求，FastAPI 处理，SQLite 存数据，Jinja2 渲染页面。

## 技术栈

- [FastAPI](https://fastapi.tiangolo.com/)：目前最流行的 Python Web 框架之一，靠类型标注自动生成 API 文档
- [Jinja2](https://jinja.palletsprojects.com/)：Python 最经典的模板引擎，用来生成 HTML 页面
- SQLModel + SQLite：数据库建模与存储
- Uvicorn：ASGI 服务器，负责真正跑起 FastAPI

## 快速开始

```bash
cd 02-habit-tracker
uv sync
uv run habit-server
```

然后打开 <http://127.0.0.1:8000>。

## 阶段路线图

### 阶段 0：Web 项目骨架（已完成）

- 学习目标：FastAPI 应用如何启动、路由是什么、模板如何渲染
- 产出：能访问 `/health` 和首页的应用

### 阶段 1：核心打卡功能（已完成）

- 学习目标：表单提交、数据库增删改查、重定向、纯函数与测试
- 产出：创建/删除习惯、今天打卡/取消、连续天数统计
- 尝试练习：把"最近 14 天"改成日历视图

### 阶段 2：数据可视化（已完成）

- 学习目标：前端引入 Chart.js，把打卡数据画成折线图
- 产出：详情页出现最近 30 天打卡走势图 + 补卡表单
- 产出：`/habits/{id}/chart-data` JSON 数据接口

### 阶段 3：用户系统（已完成）

- 学习目标：注册登录、PBKDF2 密码哈希、签名 Cookie Session、数据隔离
- 产出：每个用户只能看到自己的习惯

### 阶段 4：打磨与部署（已完成）

- 学习目标：完整测试、Docker 容器化
- 产出：`docker compose up` 一键启动，`pytest` 全量通过

## 项目结构

```text
app/
  main.py           FastAPI 入口
  db.py             数据库连接与建表
  models.py         数据模型
  routers/pages.py  习惯页面与打卡
  routers/auth.py   注册登录
  services/streaks.py  连续打卡计算（纯函数）
  services/security.py  密码哈希
templates/          Jinja2 模板
static/             CSS 静态文件
tests/              单元测试
```

## 复杂逻辑流程图

[查看 AST 自动生成的流程图](docs/flowcharts.md)（连续天数）+ [页面登录与补卡流程](docs/flowcharts-pages.md)。
