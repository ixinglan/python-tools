<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">管理后台</div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="#1e2a3a"
        text-color="#cbd5e1"
        active-text-color="#ffffff"
      >
        <template v-for="menu in auth.menus" :key="menu.id">
          <el-sub-menu v-if="menu.children?.length" :index="menu.path">
            <template #title>
              <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
              <span>{{ menu.title }}</span>
            </template>
            <el-menu-item v-for="child in menu.children" :key="child.id" :index="child.path">
              <el-icon v-if="child.icon"><component :is="child.icon" /></el-icon>
              <span>{{ child.title }}</span>
            </el-menu-item>
          </el-sub-menu>
          <el-menu-item v-else :index="menu.path">
            <el-icon v-if="menu.icon"><component :is="menu.icon" /></el-icon>
            <span>{{ menu.title }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ $route.meta.title || "" }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-switch v-model="isDark" inline-prompt active-text="深色" inactive-text="浅色" @change="applyTheme" />
          <span>欢迎，{{ auth.user?.display_name || auth.user?.username }}</span>
          <el-button type="danger" plain size="small" @click="handleLogout">退出登录</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();
const isDark = ref(localStorage.getItem("theme") === "dark");

onMounted(async () => {
  if (!auth.menus.length) {
    await auth.fetchMenus();
  }
  if (!auth.permissions.length) {
    await auth.fetchPermissions();
  }
  applyTheme();
});

function applyTheme() {
  document.documentElement.classList.toggle("dark", isDark.value);
  localStorage.setItem("theme", isDark.value ? "dark" : "light");
}

function handleLogout() {
  auth.logout();
  router.push("/login");
}
</script>

<style scoped>
.layout {
  height: 100vh;
}

.aside {
  background: var(--aside-bg, #1e2a3a);
}

.aside :deep(.el-menu) {
  border-right: none;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  background: #17202e;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--header-bg, #fff);
  border-bottom: 1px solid var(--border-color, #e5e9ef);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 14px;
}
</style>
