<template>
  <div class="page">
    <div class="toolbar">
      <h2>组织架构</h2>
      <el-button v-permission="'system:org:create'" type="primary" @click="openCreate">新增组织</el-button>
    </div>

    <el-card>
      <div class="filter-bar">
        <el-input v-model="keyword" placeholder="搜索组织名称" clearable style="width: 260px" />
      </div>
      <el-table :data="filteredOrgs" row-key="id" :tree-props="{ children: 'children' }" v-loading="loading">
        <el-table-column prop="name" label="组织名称" />
        <el-table-column prop="sort_order" label="排序" width="90" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button v-permission="'system:org:update'" type="primary" link @click="openEdit(row)">编辑</el-button>
            <el-button v-permission="'system:org:delete'" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑组织' : '新增组织'" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="上级组织">
          <el-select v-model="form.parent_id" clearable placeholder="不选则为顶级" style="width: 100%">
            <el-option v-for="node in flatOrgs" :key="node.id" :label="node.name" :value="node.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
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
import { orgsApi } from "../api/system";
import type { OrgNode } from "../types";

const orgs = ref<OrgNode[]>([]);
const loading = ref(false);
const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const keyword = ref("");
const form = reactive({ name: "", parent_id: null as number | null, sort_order: 0 });

function flatten(nodes: OrgNode[], depth = 0): { id: number; name: string; depth: number }[] {
  return nodes.flatMap((node) => [
    { id: node.id, name: node.name, depth },
    ...flatten(node.children || [], depth + 1),
  ]);
}

function filterTree(nodes: OrgNode[]): OrgNode[] {
  const keywordValue = keyword.value.trim().toLowerCase();
  if (!keywordValue) return nodes;
  return nodes
    .map((node) => ({ ...node, children: filterTree(node.children || []) }))
    .filter((node) => node.name.toLowerCase().includes(keywordValue) || (node.children?.length ?? 0) > 0);
}

const filteredOrgs = computed(() => filterTree(orgs.value));
const flatOrgs = computed(() => flatten(orgs.value));

async function loadData() {
  loading.value = true;
  try {
    const { data } = await orgsApi.tree();
    orgs.value = data;
  } finally {
    loading.value = false;
  }
}

function resetForm() {
  Object.assign(form, { name: "", parent_id: null, sort_order: 0 });
}

function openCreate() {
  editingId.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEdit(row: OrgNode) {
  editingId.value = row.id;
  Object.assign(form, { name: row.name, parent_id: row.parent_id, sort_order: row.sort_order });
  dialogVisible.value = true;
}

async function handleSave() {
  if (editingId.value) {
    await orgsApi.update(editingId.value, form);
    ElMessage.success("更新成功");
  } else {
    await orgsApi.create(form);
    ElMessage.success("创建成功");
  }
  dialogVisible.value = false;
  loadData();
}

async function handleDelete(row: OrgNode) {
  await ElMessageBox.confirm(`确定删除组织 ${row.name}？`, "提示", { type: "warning" });
  await orgsApi.remove(row.id);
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
