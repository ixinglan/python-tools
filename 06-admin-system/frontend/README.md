# 06 管理后台 - 前端

使用当前主流的前端工程化方案搭建：Vue 3 组合式 API + Vite + TypeScript + Element Plus + Pinia + Vue Router。

## 快速开始

先启动后端（见 `../backend/README.md`），再执行：

```bash
cd 06-admin-system/frontend
npm install
npm run dev
```

打开 <http://localhost:5173>，使用 `admin / admin123` 登录。

Vite 开发服务器会把 `/api` 请求代理到 `http://127.0.0.1:8000`，所以前端代码里没有出现后端地址。

## 项目结构

```text
src/
  api/          axios 封装和各模块接口
  stores/       Pinia 登录态
  router/       路由与登录守卫
  layouts/      后台布局（侧边栏 + 顶栏）
  views/        页面
  types/        TypeScript 类型
```

## 阶段路线图

### 阶段 0：工程骨架（已完成）

- 学习目标：Vite 项目结构、TypeScript、开发代理

### 阶段 1：登录与布局（已完成）

- 学习目标：Pinia 状态管理、路由守卫、axios 拦截器、动态菜单
- 产出：登录后可进入后台，侧边栏由后端菜单数据渲染

### 阶段 2：四大管理页面（已完成）

- 学习目标：Element Plus 表格/表单/弹窗、树形表格
- 产出：用户/组织/角色/菜单的新增、列表、删除

### 阶段 3：完整 CRUD（已完成）

- 学习目标：编辑弹窗、搜索过滤、分页
- 产出：用户（服务端分页）、角色（客户端分页）、组织树、菜单树均支持编辑与搜索

### 阶段 4：体验打磨（已完成）

- 学习目标：按钮级权限、面包屑、主题切换、单元测试
- 产出：`v-permission` 指令控制按钮；面包屑 + 深浅色主题；Vitest 覆盖权限判断
