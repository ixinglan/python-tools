# 06 管理后台 - 后端

基于当前主流技术栈搭建的 RBAC 权限管理系统后端，包含组织架构、用户、角色、菜单四大模块的完整 REST API。

## 技术栈

- [FastAPI](https://fastapi.tiangolo.com/)：现代异步 Web 框架，自动生成 OpenAPI 文档
- [SQLAlchemy 2.0](https://www.sqlalchemy.org/)：Python 最主流的 ORM，使用新版 `Mapped` 声明式写法
- [Pydantic v2](https://docs.pydantic.dev/)：接口数据校验
- [PyJWT](https://pyjwt.readthedocs.io/) + bcrypt：JWT 登录态 + 密码哈希
- SQLite（生产可平滑切换 PostgreSQL，只需改 `DATABASE_URL`）

## 架构分层

```text
请求 -> api 路由 -> serializers 转换 -> schemas 校验
                       |
                       v
                    models ORM -> 数据库
                       |
                    core.security（JWT / 密码）
```

## 快速开始

```bash
cd 06-admin-system/backend
cp .env.example .env
uv sync
uv run admin-server
```

启动后访问：

- API 文档：<http://127.0.0.1:8000/docs>
- 健康检查：<http://127.0.0.1:8000/health>
- 默认账号：`admin / admin123`

## 阶段路线图

### 阶段 0：项目骨架（已完成）

- 学习目标：分层架构、配置管理、数据库会话

### 阶段 1：认证与核心模型（已完成）

- 学习目标：bcrypt 密码哈希、JWT 签发与校验、FastAPI 依赖注入
- 产出：登录、`/auth/me`、按角色过滤菜单

### 阶段 2：四大模块 CRUD（已完成）

- 学习目标：ORM 关联查询、树形结构、接口校验
- 产出：组织/用户/角色/菜单的增删改查

### 阶段 3：工程化（已完成）

- 学习目标：Alembic 数据库迁移、结构化日志、异常统一处理
- 产出：启动时自动 `alembic upgrade head`；请求日志中间件；422/500 统一 JSON

### 阶段 4：生产化（已完成）

- 学习目标：PostgreSQL、Redis 缓存、接口级权限校验（按钮级）
- 产出：`system:user:create` 等按钮权限码 + `require_permission` 依赖；可选 Redis 缓存；Dockerfile

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/v1/auth/login` | 登录 |
| GET | `/api/v1/auth/me` | 当前用户 |
| GET | `/api/v1/auth/menus` | 当前用户菜单树 |
| GET/POST | `/api/v1/users` | 用户列表/新建 |
| PUT/DELETE | `/api/v1/users/{id}` | 更新/删除用户 |
| GET | `/api/v1/orgs/tree` | 组织树 |
| GET | `/api/v1/menus/tree` | 菜单树 |
| GET/POST | `/api/v1/roles` | 角色列表/新建 |

### 常用命令

```bash
# 手动执行数据库迁移
uv run alembic upgrade head

# 用 PostgreSQL 启动（需在 .env 设置 DATABASE_URL）
uv run pip install ".[postgres]"

# 查看某个用户的按钮权限
curl http://127.0.0.1:8000/api/v1/auth/permissions \
  -H "Authorization: Bearer <token>"
```

## 复杂逻辑流程图

- [认证与当前用户菜单](docs/flowcharts.md)：登录、获取当前用户、菜单树
- [JWT 权限校验](docs/flowcharts-security.md)：`get_current_user` / `require_admin` 依赖
- [按钮权限依赖](docs/flowcharts-permission.md)：`require_permission` 判定流程
