<template>
  <div>
    <h2 style="margin-bottom: 20px">{{ isEdit ? '编辑提示词' : '创建提示词' }}</h2>
    <el-card style="max-width: 700px">
      <el-form :model="form" label-position="top" @submit.prevent="handleSave">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="请输入提示词标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="form.content" type="textarea" :rows="8" placeholder="请输入提示词内容" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="例如: 学习辅助, 编程" />
        </el-form-item>
        <el-form-item label="标签">
          <el-select v-model="selectedTagIds" multiple filterable placeholder="选择标签" style="width: 100%">
            <el-option v-for="t in tags" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="form.is_public" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSave">{{ isEdit ? '保存' : '创建' }}</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '../../api/index.js'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const isEdit = computed(() => !!route.params.id)
const saving = ref(false)
const tags = ref([])
const selectedTagIds = ref([])
const form = reactive({ title: '', content: '', category: '', is_public: true })

const handleSave = async () => {
  if (!form.title || !form.content) {
    ElMessage.warning('请填写标题和内容')
    return
  }
  saving.value = true
  try {
    const tagNames = selectedTagIds.value.map((id) => tags.value.find((t) => t.id === id)?.name).filter(Boolean)
    const payload = { ...form, tags: tagNames }
    if (isEdit.value) {
      await api.put(`/api/prompts/${route.params.id}`, payload)
      ElMessage.success('已更新')
    } else {
      await api.post('/api/prompts', payload)
      ElMessage.success('已创建')
    }
    router.push('/prompts')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  const resp = await api.get('/api/tags')
  tags.value = resp.data
  if (isEdit.value) {
    const resp2 = await api.get(`/api/prompts/${route.params.id}`)
    const p = resp2.data
    form.title = p.title
    form.content = p.content
    form.category = p.category
    form.is_public = p.is_public
    if (p.tags && Array.isArray(p.tags)) {
      selectedTagIds.value = p.tags.map((tagName) => tags.value.find((t) => t.name === tagName)?.id).filter(Boolean)
    }
  }
})
</script>
