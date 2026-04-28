<template>
  <div v-if="prompt">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>{{ prompt.title }}</h2>
      <div>
        <el-button @click="copyToClipboard">复制到剪贴板</el-button>
        <el-button v-if="canEdit" type="primary" @click="$router.push(`/prompts/${prompt.id}/edit`)">编辑</el-button>
      </div>
    </div>

    <el-card>
      <el-descriptions :column="1" border style="margin-bottom: 16px">
        <el-descriptions-item label="分类">{{ prompt.category || '未分类' }}</el-descriptions-item>
        <el-descriptions-item label="标签">
          <el-tag v-for="t in prompt.tags" :key="t" size="small" style="margin: 2px">{{ t }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="使用次数">{{ prompt.usage_count }} 次</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(prompt.created_at) }}</el-descriptions-item>
      </el-descriptions>

      <el-divider>提示词内容</el-divider>
      <div style="background: #f5f7fa; padding: 16px; border-radius: 4px; white-space: pre-wrap; font-family: monospace; line-height: 1.8">
        {{ prompt.content }}
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import api from '../../api/index.js'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const prompt = ref(null)

const canEdit = computed(() => prompt.value && (prompt.value.created_by === authStore.user?.id || authStore.isAdmin))

const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

const copyToClipboard = async () => {
  try {
    await navigator.clipboard.writeText(prompt.value.content)
    await api.post(`/api/prompts/${prompt.value.id}/copy`)
    ElMessage.success('已复制到剪贴板')
    loadPrompt()
  } catch {
    ElMessage.error('复制失败')
  }
}

const loadPrompt = async () => {
  const resp = await api.get(`/api/prompts/${route.params.id}`)
  prompt.value = resp.data
}

onMounted(loadPrompt)
</script>
