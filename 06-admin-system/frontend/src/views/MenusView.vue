<template>
  <div class="page">
    <div class="toolbar">
      <h2>菜单管理</h2>
      <el-button v-permission="'system:menu:create'" type="primary" @click="openCreate">新增菜单</el-button>
    </div>

    <el-card>
      <div class="filter-bar">
        <el-input v-model="keyword" placeholder="搜索标题 / 路径 / 权限" clearable style="width: 260px" />
      </div>
      <el-table :data="filteredMenus" row-key="id" :tree-props="{ children: 'children' }" v-loading="loading">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="path" label="路径" />
        <el-table-column prop="icon" label="图标" width="110" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'button' ? 'warning' : 'primary'" size="small">
              {{ row.type === "button" ? "按钮权限" : "导航菜单" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="permission" label="权限编码" width="190" />
        <el-table-column prop="sort_order" label="排序" width="70" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button v-permission="'system:menu:update'" type="primary" link @click="openEdit(row)">编辑</el-button>
            <el-button v-permission="'system:menu:delete'" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑菜单' : '新增菜单'" width="460px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="类型">
          <el-radio-group v-model="form.type">
            <el-radio value="menu">导航菜单</el-radio>
            <el-radio value="button">按钮权限</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="路径"><el-input v-model="form.path" placeholder="/system/users" /></el-form-item>
        <el-form-item label="图标"><el-input v-model="form.icon" placeholder="User" /></el-form-item>
        <el-form-item label="权限编码">
          <el-input v-model="form.permission" placeholder="例如 system:user:create" />
        </el-form-item>
        <el-form-item label="上级">
          <el-select v-model="form.parent_id" clearable placeholder="不选则为顶级" style="width: 100%">
            <el-option v-for="menu in parentOptions" :key="menu.id" :label="menu.label" :value="menu.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
        <el-form-item label="显示"><el-switch v-model="form.visible" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { menusApi } from "../api/system";
import type { MenuNode } from "../types";

const menus = ref<MenuNode[]>([]);
const loading = ref(false);
const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const keyword = ref("");
const form = reactive({
  title: "",
  path: "",
  icon: "",
  type: "menu",
  permission: "",
  parent_id: null as number | null,
  sort_order: 0,
  visible: true,
});

function flatten(nodes: MenuNode[], depth = 0): { id: number; label: string }[] {
  return nodes.flatMap((node) => [
    { id: node.id, label: `${"　".repeat(depth)}${node.title}` },
    ...flatten(node.children || [], depth + 1),
  ]);
}

function filterTree(nodes: MenuNode[]): MenuNode[] {
  const value = keyword.value.trim().toLowerCase();
  if (!value) return nodes;
  return nodes
    .map((node) => ({ ...node, children: filterTree(node.children || []) }))
    .filter(
      (node) =>
        node.title.toLowerCase().includes(value) ||
        node.path.toLowerCase().includes(value) ||
        (node.permission || "").toLowerCase().includes(value) ||
        (node.children?.length ?? 0) > 0,
    );
}

const filteredMenus = computed(() => filterTree(menus.value));
const parentOptions = computed(() =>
  flatten(menus.value).filter((item) => item.id !== editingId.value),
);

async function loadData() {
  loading.value = true;
  try {
    const { data } = await menusApi.tree();
    menus.value = data;
  } finally {
    loading.value = false;
  }
}

function resetForm() {
  Object.assign(form, {
    title: "",
    path: "",
    icon: "",
    type: "menu",
    permission: "",
    parent_id: null,
    sort_order: 0,
    visible: true,
  });
}

function openCreate() {
  editingId.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEdit(row: MenuNode) {
  editingId.value = row.id;
  Object.assign(form, {
    title: row.title,
    path: row.path,
    icon: row.icon,
    type: row.type,
    permission: row.permission || "",
    parent_id: row.parent_id,
    sort_order: row.sort_order,
    visible: row.visible,
  });
  dialogVisible.value = true;
}

async function handleSave() {
  const payload = { ...form, permission: form.permission || null };
  if (editingId.value) {
    await menusApi.update(editingId.value, payload);
    ElMessage.success("更新成功");
  } else {
    await menusApi.create(payload);
    ElMessage.success("创建成功");
  }
  dialogVisible.value = false;
  loadData();
}

async function handleDelete(row: MenuNode) {
  await ElMessageBox.confirm(`确定删除菜单 ${row.title}？`, "提示", { type: "warning" });
  await menusApi.remove(row.id);
  ElMessage.success("已删除");
  loadData();
}

onMounted(loadData);
</script>

<style scoped>
.filter-bar {
  margin-bottom: 12px;
}
</style>
