<template>
  <div v-if="material">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>{{ material.title }}</h2>
      <div>
        <el-button @click="$router.back()">返回</el-button>
        <el-button v-if="authStore.isAdmin || authStore.isTeacher" type="primary" @click="$router.push(`/materials/${route.params.id}/edit`)">编辑</el-button>
        <el-button type="primary" :href="downloadUrl" target="_blank">下载</el-button>
      </div>
    </div>

    <el-card style="margin-bottom: 16px">
      <template #header>在线预览</template>
      <div v-if="previewLoading" style="text-align: center; padding: 40px">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <div style="margin-top: 12px">正在准备预览...</div>
      </div>
      <div v-else-if="material.file_type === 'video'" style="background: #000; text-align: center; height: 75vh; display: flex; align-items: center; justify-content: center">
        <video :src="streamUrl" controls style="width: 100%; max-height: 75vh" />
      </div>
      <div v-else-if="material.file_type === 'image'" style="text-align: center; height: 75vh; display: flex; align-items: center; justify-content: center">
        <img :src="previewUrl" style="max-width: 100%; max-height: 75vh; object-fit: contain" />
      </div>
      <div v-else-if="material.file_type === 'pdf'" style="height: 80vh">
        <iframe :src="previewUrl" style="width: 100%; height: 100%; border: none" />
      </div>
      <div v-else-if="material.file_type === 'ppt' || material.file_type === 'word'" style="height: 80vh">
        <div v-if="previewLoading" style="text-align: center; padding: 40px">
          <el-icon class="is-loading" :size="40"><Loading /></el-icon>
          <div style="margin-top: 12px">正在转换文档...</div>
        </div>
        <iframe v-else :src="previewUrl" style="width: 100%; height: 100%; border: none" />
      </div>
      <div v-else style="text-align: center; padding: 40px; color: #999">暂不支持该类型预览，请下载查看</div>
    </el-card>

    <el-collapse v-model="activePanels">
      <el-collapse-item title="资料信息" name="info">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="类型">
            <el-tag :type="fileTypeColor(material.file_type)">{{ fileTypeLabel(material.file_type) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="大小">{{ formatSize(material.file_size) }}</el-descriptions-item>
          <el-descriptions-item label="分类">{{ material.category || '-' }}</el-descriptions-item>
          <el-descriptions-item label="标签">
            <el-tag v-for="tag in material.tags" :key="tag.id" size="small" style="margin: 2px">{{ tag.name }}</el-tag>
            <span v-if="!material.tags || material.tags.length === 0">-</span>
          </el-descriptions-item>
          <el-descriptions-item label="上传时间">{{ formatDate(material.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatDate(material.updated_at) }}</el-descriptions-item>
          <el-descriptions-item label="描述">
            <span style="white-space: pre-wrap">{{ material.description || '暂无描述' }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </el-collapse-item>
    </el-collapse>
  </div>
  <div v-else style="text-align: center; padding: 40px">
    <el-icon class="is-loading" :size="40"><Loading /></el-icon>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import api from '../../api/index.js'
import { Loading } from '@element-plus/icons-vue'

const route = useRoute()
const authStore = useAuthStore()
const material = ref(null)
const previewLoading = ref(false)
const activePanels = ref(['info'])

const downloadUrl = computed(() => `/api/materials/${route.params.id}/download?token=${authStore.token || ''}`)
const streamUrl = computed(() => `/api/materials/${route.params.id}/stream?token=${authStore.token || ''}`)
const previewUrl = computed(() => `/api/materials/${route.params.id}/preview?token=${authStore.token || ''}`)

const fileTypeColor = (type) => ({ video: 'danger', pdf: 'success', ppt: 'warning', word: '', image: '', unknown: 'info' }[type] || '')
const fileTypeLabel = (type) => ({ video: '视频', pdf: 'PDF', ppt: 'PPT', word: 'Word', image: '图片', unknown: '未知' }[type] || type)
const formatSize = (bytes) => {
  if (!bytes) return '-'
  if (bytes < 1024 * 1024) return (bytes / 1024 / 1024).toFixed(1) + ' MB'
  return (bytes / 1024 / 1024 / 1024).toFixed(2) + ' GB'
}
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

onMounted(async () => {
  const resp = await api.get(`/api/materials/${route.params.id}`)
  material.value = resp.data
  if (['ppt', 'word'].includes(material.value.file_type)) {
    previewLoading.value = true
    // Trigger preview conversion, wait for it before showing iframe
    try {
      await api.get(`/api/materials/${route.params.id}/preview`)
    } catch (e) {
      console.error(e)
    }
    previewLoading.value = false
  }
})
</script>
