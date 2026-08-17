<template>
  <div class="page">
    <div class="toolbar">
      <h2>仪表盘</h2>
    </div>
    <el-row :gutter="16">
      <el-col v-for="card in cards" :key="card.label" :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ card.value }}</div>
          <div class="stat-label">{{ card.label }}</div>
        </el-card>
      </el-col>
    </el-row>
    <el-card class="tip-card">
      <p>当前登录：{{ auth.user?.display_name || auth.user?.username }}</p>
      <p>角色：{{ auth.user?.roles.map((role) => role.name).join("、") || "无" }}</p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { menusApi, orgsApi, rolesApi, usersApi } from "../api/system";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const cards = ref([
  { label: "用户数", value: "-" },
  { label: "组织数", value: "-" },
  { label: "角色数", value: "-" },
  { label: "菜单数", value: "-" },
]);

function countNodes(nodes: any[]): number {
  return nodes.reduce((total, node) => total + 1 + countNodes(node.children || []), 0);
}

onMounted(async () => {
  const [users, orgs, roles, menus] = await Promise.all([
    usersApi.list(),
    orgsApi.tree(),
    rolesApi.list(),
    menusApi.tree(),
  ]);
  cards.value = [
    { label: "用户数", value: String(users.data.length) },
    { label: "组织数", value: String(countNodes(orgs.data)) },
    { label: "角色数", value: String(roles.data.length) },
    { label: "菜单数", value: String(countNodes(menus.data)) },
  ];
});
</script>

<style scoped>
.stat-card {
  text-align: center;
  margin-bottom: 16px;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #1e3a5f;
}

.stat-label {
  color: #7b8794;
  margin-top: 4px;
}

.tip-card {
  margin-top: 8px;
}
</style>
