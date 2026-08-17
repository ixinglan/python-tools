// 路由配置与登录守卫
import { createRouter, createWebHistory } from "vue-router";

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
        { path: "dashboard", name: "dashboard", component: () => import("../views/DashboardView.vue") },
        { path: "system/orgs", name: "orgs", component: () => import("../views/OrgsView.vue") },
        { path: "system/users", name: "users", component: () => import("../views/UsersView.vue") },
        { path: "system/roles", name: "roles", component: () => import("../views/RolesView.vue") },
        { path: "system/menus", name: "menus", component: () => import("../views/MenusView.vue") },
      ],
    },
  ],
});

// 全局前置守卫：没登录只能去登录页
router.beforeEach((to) => {
  const token = localStorage.getItem("token");
  if (!token && to.path !== "/login") {
    return "/login";
  }
  if (token && to.path === "/login") {
    return "/";
  }
  return true;
});

export default router;
