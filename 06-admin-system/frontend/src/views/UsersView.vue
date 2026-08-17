<template>
  <div class="page">
    <div class="toolbar">
      <h2>用户管理</h2>
      <el-button type="primary" @click="openCreate">新建用户</el-button>
    </div>

    <el-card>
      <el-table :data="users" row-key="id" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="display_name" label="显示名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column label="角色">
          <template #default="{ row }">
            <el-tag v-for="role in row.roles" :key="role.id" size="small" class="role-tag">{{ role.name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? "启用" : "禁用" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新建用户" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" /></el-form-item>
        <el-form-item label="显示名"><el-input v-model="form.display_name" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role_ids" multiple placeholder="选择角色" style="width: 100%">
            <el-option v-for="role in roles" :key="role.id" :label="role.name" :value="role.id" />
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
import { onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { rolesApi, usersApi } from "../api/system";
import type { Role, User } from "../types";

const users = ref<User[]>([]);
const roles = ref<Role[]>([]);
const loading = ref(false);
const dialogVisible = ref(false);
const form = reactive({ username: "", password: "", display_name: "", role_ids: [] as number[] });

async function loadData() {
  loading.value = true;
  try {
    const [userRes, roleRes] = await Promise.all([usersApi.list(), rolesApi.list()]);
    users.value = userRes.data;
    roles.value = roleRes.data;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  Object.assign(form, { username: "", password: "", display_name: "", role_ids: [] });
  dialogVisible.value = true;
}

async function handleCreate() {
  await usersApi.create(form);
  ElMessage.success("创建成功");
  dialogVisible.value = false;
  loadData();
}

async function handleDelete(row: User) {
  await ElMessageBox.confirm(`确定删除用户 ${row.username}？`, "提示", { type: "warning" });
  await usersApi.remove(row.id);
  ElMessage.success("已删除");
  loadData();
}

onMounted(loadData);
</script>

<style scoped>
.role-tag {
  margin-right: 4px;
}
</style>
