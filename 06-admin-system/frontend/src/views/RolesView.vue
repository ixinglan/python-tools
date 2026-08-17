<template>
  <div class="page">
    <div class="toolbar">
      <h2>角色管理</h2>
      <el-button type="primary" @click="openCreate">新建角色</el-button>
    </div>

    <el-card>
      <el-table :data="roles" row-key="id" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="code" label="编码" />
        <el-table-column prop="description" label="说明" />
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button type="danger" link :disabled="row.code === 'admin'" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新建角色" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" /></el-form-item>
        <el-form-item label="菜单权限">
          <el-select v-model="form.menu_ids" multiple placeholder="选择菜单" style="width: 100%">
            <el-option v-for="menu in flatMenus" :key="menu.id" :label="menu.label" :value="menu.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { menusApi, rolesApi } from "../api/system";
import type { MenuNode, Role } from "../types";

const roles = ref<Role[]>([]);
const menus = ref<MenuNode[]>([]);
const loading = ref(false);
const dialogVisible = ref(false);
const form = reactive({ name: "", code: "", description: "", menu_ids: [] as number[] });

function flattenMenus(nodes: MenuNode[], depth = 0): { id: number; label: string }[] {
  return nodes.flatMap((node) => [
    { id: node.id, label: `${"　".repeat(depth)}${node.title}` },
    ...flattenMenus(node.children || [], depth + 1),
  ]);
}

const flatMenus = computed(() => flattenMenus(menus.value));

async function loadData() {
  loading.value = true;
  try {
    const [roleRes, menuRes] = await Promise.all([rolesApi.list(), menusApi.tree()]);
    roles.value = roleRes.data;
    menus.value = menuRes.data;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  Object.assign(form, { name: "", code: "", description: "", menu_ids: [] });
  dialogVisible.value = true;
}

async function handleCreate() {
  await rolesApi.create(form);
  ElMessage.success("创建成功");
  dialogVisible.value = false;
  loadData();
}

async function handleDelete(row: Role) {
  await ElMessageBox.confirm(`确定删除角色 ${row.name}？`, "提示", { type: "warning" });
  await rolesApi.remove(row.id);
  ElMessage.success("已删除");
  loadData();
}

onMounted(loadData);
</script>
