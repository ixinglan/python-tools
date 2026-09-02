<template>
  <div class="page">
    <div class="toolbar">
      <h2>用户管理</h2>
      <el-button v-permission="'system:user:create'" type="primary" @click="openCreate">新建用户</el-button>
    </div>

    <el-card>
      <div class="filter-bar">
        <el-input v-model="keyword" placeholder="搜索用户名 / 显示名" clearable style="width: 260px" @change="loadData" />
      </div>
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
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button v-permission="'system:user:update'" type="primary" link @click="openEdit(row)">编辑</el-button>
            <el-button v-permission="'system:user:delete'" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        class="pagination"
        layout="total, prev, pager, next"
        :total="total"
        :page-size="pageSize"
        :current-page="page"
        @current-change="changePage"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑用户' : '新建用户'" width="460px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" :disabled="Boolean(editingId)" />
        </el-form-item>
        <el-form-item :label="editingId ? '新密码' : '密码'">
          <el-input v-model="form.password" type="password" :placeholder="editingId ? '不修改请留空' : ''" />
        </el-form-item>
        <el-form-item label="显示名"><el-input v-model="form.display_name" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role_ids" multiple placeholder="选择角色" style="width: 100%">
            <el-option v-for="role in roles" :key="role.id" :label="role.name" :value="role.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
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
const total = ref(0);
const page = ref(1);
const pageSize = 20;
const keyword = ref("");
const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const form = reactive({
  username: "",
  password: "",
  display_name: "",
  email: "",
  is_active: true,
  role_ids: [] as number[],
});

async function loadData() {
  loading.value = true;
  try {
    const [userRes, roleRes] = await Promise.all([
      usersApi.list({ keyword: keyword.value || undefined, page: page.value, page_size: pageSize }),
      rolesApi.list(),
    ]);
    users.value = userRes.data.items;
    total.value = userRes.data.total;
    roles.value = roleRes.data;
  } finally {
    loading.value = false;
  }
}

function resetForm() {
  Object.assign(form, {
    username: "",
    password: "",
    display_name: "",
    email: "",
    is_active: true,
    role_ids: [],
  });
}

function openCreate() {
  editingId.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEdit(row: User) {
  editingId.value = row.id;
  Object.assign(form, {
    username: row.username,
    password: "",
    display_name: row.display_name,
    email: row.email || "",
    is_active: row.is_active,
    role_ids: row.roles.map((role) => role.id),
  });
  dialogVisible.value = true;
}

async function handleSave() {
  if (editingId.value) {
    const payload: Record<string, unknown> = { ...form };
    delete payload.username;
    if (!payload.password) delete payload.password;
    await usersApi.update(editingId.value, payload);
    ElMessage.success("更新成功");
  } else {
    await usersApi.create(form);
    ElMessage.success("创建成功");
  }
  dialogVisible.value = false;
  loadData();
}

async function handleDelete(row: User) {
  await ElMessageBox.confirm(`确定删除用户 ${row.username}？`, "提示", { type: "warning" });
  await usersApi.remove(row.id);
  ElMessage.success("已删除");
  loadData();
}

function changePage(next: number) {
  page.value = next;
  loadData();
}

onMounted(loadData);
</script>

<style scoped>
.filter-bar {
  margin-bottom: 12px;
}

.pagination {
  margin-top: 12px;
  justify-content: flex-end;
}

.role-tag {
  margin-right: 4px;
}
</style>
