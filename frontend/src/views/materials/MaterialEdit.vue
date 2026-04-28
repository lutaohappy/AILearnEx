<template>
  <div>
    <h2 style="margin-bottom: 20px">编辑资料</h2>
    <el-card style="max-width: 700px">
      <el-form :model="form" label-position="top" @submit.prevent="handleSave">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="例如: AI, 数学, 编程" />
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="form.tagIds" multiple placeholder="选择标签" style="width: 100%">
            <el-option v-for="t in tags" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-tag>当前文件: {{ material ? material.title : '' }}</el-tag>
          <el-tag :type="fileTypeColor(material?.file_type)" size="small">{{ fileTypeLabel(material?.file_type) }}</el-tag>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" :disabled="!form.title">保存</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../../api/index.js'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const tags = ref([])
const material = ref(null)
const saving = ref(false)
const form = reactive({ title: '', description: '', category: '', tagIds: [] })

const fileTypeColor = (type) => ({ video: 'danger', pdf: 'success', ppt: 'warning', word: '', image: '', unknown: 'info' }[type] || '')
const fileTypeLabel = (type) => ({ video: '视频', pdf: 'PDF', ppt: 'PPT', word: 'Word', image: '图片', unknown: '未知' }[type] || type)

onMounted(async () => {
  try {
    const [materialResp, tagsResp] = await Promise.all([
      api.get(`/api/materials/${route.params.id}`),
      api.get('/api/tags'),
    ])
    material.value = materialResp.data
    tags.value = tagsResp.data
    form.title = material.value.title
    form.description = material.value.description
    form.category = material.value.category
    form.tagIds = (material.value.tags || []).map(t => t.id)
  } catch (e) {
    ElMessage.error('加载资料失败')
    router.back()
  }
})

const handleSave = async () => {
  if (!form.title) {
    ElMessage.warning('请填写标题')
    return
  }
  saving.value = true
  try {
    const formData = new FormData()
    formData.append('title', form.title)
    formData.append('description', form.description)
    formData.append('category', form.category)
    formData.append('tag_ids', JSON.stringify(form.tagIds))

    await api.put(`/api/materials/${route.params.id}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    ElMessage.success('已保存')
    router.push(`/materials/${route.params.id}`)
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}
</script>
