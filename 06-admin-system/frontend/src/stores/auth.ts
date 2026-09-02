// Pinia 登录态 store：集中管理 token 和当前用户
import { computed, ref } from "vue";
import { defineStore } from "pinia";
import { authApi } from "../api/system";
import type { MenuNode, User } from "../types";

export const useAuthStore = defineStore("auth", () => {
  // 从 localStorage 恢复登录态，刷新页面后不丢失
  const token = ref<string | null>(localStorage.getItem("token"));
  const user = ref<User | null>(JSON.parse(localStorage.getItem("user") || "null"));
  const menus = ref<MenuNode[]>([]);
  const permissions = ref<string[]>([]);

  const isLoggedIn = computed(() => Boolean(token.value));

  async function login(username: string, password: string) {
    const { data } = await authApi.login(username, password);
    token.value = data.access_token;
    user.value = data.user;
    localStorage.setItem("token", data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));
  }

  async function fetchMenus() {
    const { data } = await authApi.menus();
    menus.value = data;
  }

  async function fetchPermissions() {
    const { data } = await authApi.permissions();
    permissions.value = data;
  }

  function logout() {
    token.value = null;
    user.value = null;
    menus.value = [];
    permissions.value = [];
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  }

  return { token, user, menus, permissions, isLoggedIn, login, fetchMenus, fetchPermissions, logout };
});
