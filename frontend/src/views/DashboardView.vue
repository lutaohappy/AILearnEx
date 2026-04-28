<template>
  <div>
    <h2 style="margin-bottom: 20px">首页概览</h2>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" style="cursor: pointer" @click="$router.push('/materials')">
          <div style="text-align: center">
            <el-icon :size="40" color="#409eff"><Document /></el-icon>
            <div style="font-size: 28px; font-weight: bold; margin: 8px 0">{{ stats.materials }}</div>
            <div style="color: #666">资料总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="cursor: pointer" @click="$router.push('/assignments')">
          <div style="text-align: center">
            <el-icon :size="40" color="#67c23a"><EditPen /></el-icon>
            <div style="font-size: 28px; font-weight: bold; margin: 8px 0">{{ stats.assignments }}</div>
            <div style="color: #666">作业总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="cursor: pointer" @click="$router.push('/prompts')">
          <div style="text-align: center">
            <el-icon :size="40" color="#e6a23c"><ChatDotRound /></el-icon>
            <div style="font-size: 28px; font-weight: bold; margin: 8px 0">{{ stats.prompts }}</div>
            <div style="color: #666">提示词总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" style="cursor: pointer" @click="authStore.isAdmin && $router.push('/users')">
          <div style="text-align: center">
            <el-icon :size="40" color="#f56c6c"><UserFilled /></el-icon>
            <div style="font-size: 28px; font-weight: bold; margin: 8px 0">{{ stats.users }}</div>
            <div style="color: #666">用户总数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center">
              <span>最近资料</span>
              <el-button text size="small" @click="$router.push('/materials')">查看更多</el-button>
            </div>
          </template>
          <div v-if="recentMaterials.length === 0" style="text-align: center; color: #999; padding: 20px">暂无资料</div>
          <div v-for="m in recentMaterials" :key="m.id" style="padding: 8px 0; border-bottom: 1px solid #f0f0f0; cursor: pointer" @click="$router.push(`/materials/${m.id}`)">
            <el-tag size="small" :type="fileTypeColor(m.file_type)">{{ m.file_type }}</el-tag>
            <span style="margin-left: 8px">{{ m.title }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center">
              <span>最近提示词</span>
              <el-button text size="small" @click="$router.push('/prompts')">查看更多</el-button>
            </div>
          </template>
          <div v-if="recentPrompts.length === 0" style="text-align: center; color: #999; padding: 20px">暂无提示词</div>
          <div v-for="p in recentPrompts" :key="p.id" style="padding: 8px 0; border-bottom: 1px solid #f0f0f0; cursor: pointer" @click="$router.push(`/prompts/${p.id}`)">
            <el-tag size="small">{{ p.category || '未分类' }}</el-tag>
            <span style="margin-left: 8px">{{ p.title }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import api from '../api/index.js'
import { Document, EditPen, ChatDotRound, UserFilled } from '@element-plus/icons-vue'

const authStore = useAuthStore()
const stats = ref({ materials: 0, assignments: 0, prompts: 0, users: 0 })
const recentMaterials = ref([])
const recentPrompts = ref([])

const fileTypeColor = (type) => {
  const map = { video: 'danger', pdf: 'success', ppt: 'warning', word: '', unknown: 'info' }
  return map[type] || ''
}

onMounted(async () => {
  try {
    const [matRes, assignRes, promptRes, userRes] = await Promise.all([
      api.get('/api/materials?page=1&size=5&sort=created_at&order=desc'),
      api.get('/api/assignments?page=1&size=1'),
      api.get('/api/prompts?page=1&size=5'),
      authStore.isAdmin ? api.get('/api/users?page=1&size=1') : Promise.resolve({ data: { total: 0 } }),
    ])
    stats.value = {
      materials: matRes.data?.total || 0,
      assignments: assignRes.data?.total || 0,
      prompts: promptRes.data?.total || 0,
      users: userRes.data?.total || 0,
    }
    recentMaterials.value = matRes.data?.items || []
    recentPrompts.value = promptRes.data?.items || []
  } catch (e) {
    console.error(e)
  }
})
</script>
