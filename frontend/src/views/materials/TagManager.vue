<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>标签管理</h2>
      <el-button type="primary" @click="showDialog(null)">
        <el-icon><Plus /></el-icon> 新建标签
      </el-button>
    </div>

    <el-table :data="treeData" row-key="id" :tree-props="{ children: 'children' }" stripe border>
      <el-table-column prop="name" label="标签名称" min-width="200" />
      <el-table-column prop="description" label="描述" min-width="250" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button text size="small" type="primary" @click="showDialog(row)">编辑</el-button>
          <el-button text size="small" type="primary" @click="showDialog(null, row.id)">添加子标签</el-button>
          <el-button text size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingTag ? '编辑标签' : '新建标签'" width="500px">
      <el-form :model="form" label-position="top">
        <el-form-item label="标签名称" required>
          <el-input v-model="form.name" placeholder="请输入标签名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="父标签">
          <el-select v-model="form.parent_id" placeholder="无（顶级标签）" clearable style="width: 100%">
            <el-option v-for="t in flatTags" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" :disabled="!form.name" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import api from '../../api/index.js'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const tags = ref([])
const dialogVisible = ref(false)
const editingTag = ref(null)
const saving = ref(false)
const form = reactive({ name: '', description: '', parent_id: null })

const treeData = computed(() => {
  const map = {}
  const roots = []
  tags.value.forEach((t) => {
    map[t.id] = { ...t, children: [] }
  })
  tags.value.forEach((t) => {
    if (t.parent_id && map[t.parent_id]) {
      map[t.parent_id].children.push(map[t.id])
    } else if (!t.parent_id) {
      roots.push(map[t.id])
    }
  })
  return roots
})

const flatTags = computed(() => tags.value)

const loadTags = async () => {
  const resp = await api.get('/api/tags')
  tags.value = resp.data
}

const showDialog = (tag, parentId) => {
  if (tag) {
    editingTag.value = tag
    form.name = tag.name
    form.description = tag.description
    form.parent_id = tag.parent_id
  } else {
    editingTag.value = null
    form.name = ''
    form.description = ''
    form.parent_id = parentId || null
  }
  dialogVisible.value = true
}

const handleSave = async () => {
  if (!form.name) return
  saving.value = true
  try {
    if (editingTag.value) {
      await api.put(`/api/tags/${editingTag.value.id}`, form)
      ElMessage.success('已更新')
    } else {
      await api.post('/api/tags', form)
      ElMessage.success('已创建')
    }
    dialogVisible.value = false
    loadTags()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  } finally {
    saving.value = false
  }
}

const handleDelete = async (tag) => {
  await ElMessageBox.confirm('确认删除该标签？关联的资料-标签关系也会被清理。', '确认删除', { type: 'warning' })
  await api.delete(`/api/tags/${tag.id}`)
  ElMessage.success('已删除')
  loadTags()
}

onMounted(loadTags)
</script>
