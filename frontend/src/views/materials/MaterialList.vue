<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>资料列表</h2>
      <el-button v-if="authStore.isAdmin || authStore.isTeacher" type="primary" @click="$router.push('/materials/upload')">
        <el-icon><Upload /></el-icon> 上传资料
      </el-button>
    </div>

    <el-row :gutter="16" style="margin-bottom: 16px">
      <el-col :span="6">
        <el-input v-model="search" placeholder="搜索标题" clearable @change="loadMaterials" />
      </el-col>
      <el-col :span="4">
        <el-select v-model="filterType" placeholder="类型" clearable @change="loadMaterials" style="width: 100%">
          <el-option label="视频" value="video" />
          <el-option label="PDF" value="pdf" />
          <el-option label="PPT" value="ppt" />
          <el-option label="Word" value="word" />
          <el-option label="图片" value="image" />
        </el-select>
      </el-col>
      <el-col :span="4">
        <el-input v-model="filterCategory" placeholder="分类" clearable @change="loadMaterials" />
      </el-col>
      <el-col :span="4">
        <el-select v-model="filterTag" placeholder="标签" clearable @change="loadMaterials" style="width: 100%">
          <el-option v-for="t in tags" :key="t.id" :label="t.name" :value="t.id" />
        </el-select>
      </el-col>
    </el-row>

    <el-table :data="materials" stripe style="width: 100%">
      <el-table-column prop="title" label="标题" min-width="200">
        <template #default="{ row }">
          <span style="cursor: pointer; color: #409eff" @click="$router.push(`/materials/${row.id}`)">{{ row.title }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="file_type" label="类型" width="80">
        <template #default="{ row }">
          <el-tag :type="fileTypeColor(row.file_type)" size="small">{{ fileTypeLabel(row.file_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column label="标签" width="200">
        <template #default="{ row }">
          <el-tag v-for="tag in row.tags" :key="tag.id" size="small" style="margin: 2px">{{ tag.name }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="大小" width="100">
        <template #default="{ row }">{{ formatSize(row.file_size) }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="上传时间" width="160">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button text size="small" type="primary" @click="$router.push(`/materials/${row.id}`)">查看</el-button>
          <el-button v-if="authStore.isAdmin || authStore.isTeacher" text size="small" type="primary" @click="$router.push(`/materials/${row.id}/edit`)">编辑</el-button>
          <el-button v-if="authStore.isAdmin || authStore.isTeacher" text size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 16px; text-align: right">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadMaterials"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import api from '../../api/index.js'
import { Upload } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const materials = ref([])
const tags = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const search = ref('')
const filterType = ref('')
const filterCategory = ref('')
const filterTag = ref('')

const fileTypeColor = (type) => ({ video: 'danger', pdf: 'success', ppt: 'warning', word: '', image: '', unknown: 'info' }[type] || '')
const fileTypeLabel = (type) => ({ video: '视频', pdf: 'PDF', ppt: 'PPT', word: 'Word', image: '图片', unknown: '未知' }[type] || type)
const formatSize = (bytes) => {
  if (!bytes) return '-'
  if (bytes < 1024 * 1024) return (bytes / 1024 / 1024).toFixed(1) + ' MB'
  return (bytes / 1024 / 1024 / 1024).toFixed(2) + ' GB'
}
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

const loadMaterials = async () => {
  const params = { page: page.value, size: pageSize.value, sort: 'created_at', order: 'desc' }
  if (search.value) params.search = search.value
  if (filterType.value) params.file_type = filterType.value
  if (filterCategory.value) params.category = filterCategory.value
  if (filterTag.value) params.tag_id = filterTag.value
  const resp = await api.get('/api/materials', { params })
  materials.value = resp.data.items
  total.value = resp.data.total
}

const loadTags = async () => {
  const resp = await api.get('/api/tags')
  tags.value = resp.data
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确认删除该资料？此操作不可恢复。', '确认删除', { type: 'warning' })
  await api.delete(`/api/materials/${row.id}`)
  ElMessage.success('已删除')
  loadMaterials()
}

onMounted(() => {
  loadMaterials()
  loadTags()
})
</script>
