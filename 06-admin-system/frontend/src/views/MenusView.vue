<template>
  <div class="page">
    <div class="toolbar">
      <h2>菜单管理</h2>
      <el-button type="primary" @click="openCreate">新增菜单</el-button>
    </div>

    <el-card>
      <el-table :data="menus" row-key="id" :tree-props="{ children: 'children' }" v-loading="loading">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="path" label="路径" />
        <el-table-column prop="icon" label="图标" width="120" />
        <el-table-column prop="sort_order" label="排序" width="90" />
        <el-table-column label="显示" width="90">
          <template #default="{ row }">
            <el-tag :type="row.visible ? 'success' : 'info'" size="small">{{ row.visible ? "显示" : "隐藏" }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新增菜单" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="路径"><el-input v-model="form.path" placeholder="/system/users" /></el-form-item>
        <el-form-item label="图标"><el-input v-model="form.icon" placeholder="User" /></el-form-item>
        <el-form-item label="上级菜单">
          <el-select v-model="form.parent_id" clearable placeholder="不选则为顶级" style="width: 100%">
            <el-option v-for="menu in flatMenus" :key="menu.id" :label="menu.label" :value="menu.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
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
import { menusApi } from "../api/system";
import type { MenuNode } from "../types";

const menus = ref<MenuNode[]>([]);
const loading = ref(false);
const dialogVisible = ref(false);
const form = reactive({ title: "", path: "", icon: "", parent_id: null as number | null, sort_order: 0 });

function flatten(nodes: MenuNode[], depth = 0): { id: number; label: string }[] {
  return nodes.flatMap((node) => [
    { id: node.id, label: `${"　".repeat(depth)}${node.title}` },
    ...flatten(node.children || [], depth + 1),
  ]);
}

const flatMenus = computed(() => flatten(menus.value));

async function loadData() {
  loading.value = true;
  try {
    const { data } = await menusApi.tree();
    menus.value = data;
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  Object.assign(form, { title: "", path: "", icon: "", parent_id: null, sort_order: 0 });
  dialogVisible.value = true;
}

async function handleCreate() {
  await menusApi.create(form);
  ElMessage.success("创建成功");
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
