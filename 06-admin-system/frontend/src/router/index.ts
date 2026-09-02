// 路由配置与登录守卫
import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      name: "login",
      component: () => import("../views/LoginView.vue"),
    },
    {
      path: "/",
      component: () => import("../layouts/AdminLayout.vue"),
      children: [
        { path: "", redirect: "/dashboard" },
        {
          path: "dashboard",
          name: "dashboard",
          component: () => import("../views/DashboardView.vue"),
          meta: { title: "仪表盘" },
        },
        {
          path: "system/orgs",
          name: "orgs",
          component: () => import("../views/OrgsView.vue"),
          meta: { title: "组织管理" },
        },
        {
          path: "system/users",
          name: "users",
          component: () => import("../views/UsersView.vue"),
          meta: { title: "用户管理" },
        },
        {
          path: "system/roles",
          name: "roles",
          component: () => import("../views/RolesView.vue"),
          meta: { title: "角色管理" },
        },
        {
          path: "system/menus",
          name: "menus",
          component: () => import("../views/MenusView.vue"),
          meta: { title: "菜单管理" },
        },
      ],
    },
  ],
});

// 全局前置守卫：没登录只能去登录页
router.beforeEach(async (to) => {
  const auth = useAuthStore();
  const token = localStorage.getItem("token");
  if (!token && to.path !== "/login") {
    return "/login";
  }
  if (token && to.path === "/login") {
    return "/";
  }
  // 已登录但还没拉权限：在进入页面之前补齐菜单与按钮权限，
  // 保证 v-permission 指令第一次渲染时就有正确的权限集合。
  if (token && !auth.permissions.length) {
    await Promise.all([auth.fetchMenus(), auth.fetchPermissions()]);
  }
  return true;
});

export default router;
