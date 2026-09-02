# 06 管理后台（前后端分离）

一个参考 GitHub 主流开源后台（如 ruoyi-vue、vue-element-admin 等）思路搭建的 RBAC 权限管理系统：组织架构管理、用户管理、角色管理、菜单管理。

## 技术选型

这是当前 Python + Vue 前后端分离项目的主流组合：

| 端 | 技术 | 为什么选它 |
| --- | --- | --- |
| 后端 | FastAPI | 目前最流行的 Python Web 框架，自动文档、类型安全 |
| 后端 | SQLAlchemy 2.0 + SQLite | 最主流的 Python ORM；以后可平滑换 PostgreSQL |
| 后端 | PyJWT + bcrypt | 登录态与密码安全的标准方案 |
| 前端 | Vue 3 + Vite + TypeScript | 当前社区最主流的前端工程组合 |
| 前端 | Element Plus | 国内后台管理系统事实标准组件库 |
| 前端 | Pinia + Vue Router + Axios | 状态管理、路由、HTTP 请求 |

## 架构

```mermaid
flowchart LR
    A[Vue 3 前端 :5173] -->|axios /api 代理| B[FastAPI :8000]
    B --> C[JWT 鉴权依赖]
    B --> D[SQLAlchemy ORM]
    D --> E[(SQLite)]
    C --> D
```

## 快速开始

```bash
# 1. 启动后端
cd 06-admin-system/backend
cp .env.example .env
uv sync
uv run admin-server

# 2. 另开一个终端启动前端
cd ../frontend
npm install
npm run dev
```

打开 <http://localhost:5173>，账号 `admin / admin123` 登录。接口文档见 <http://127.0.0.1:8000/docs>。

生产部署（Docker Compose，前端在 8080）：

```bash
docker compose up -d --build
# 打开 http://localhost:8080
```

## 学习建议

先看后端代码：`app/core/security.py`（JWT 登录）-> `app/api/v1/auth.py`（登录接口）-> `app/models`（表结构）-> `app/api/v1/users.py`（CRUD 示例）。

再看前端代码：`src/api/client.ts`（请求封装）-> `src/stores/auth.ts`（登录态）-> `src/layouts/AdminLayout.vue`（动态菜单）-> `src/views/UsersView.vue`（页面示例）。

## 流程文档

- 后端认证与菜单流程：[backend/docs/flowcharts.md](backend/docs/flowcharts.md)
- 后端权限校验流程：[backend/docs/flowcharts-security.md](backend/docs/flowcharts-security.md)
- 各项目详细阶段路线：`backend/README.md`、`frontend/README.md`
