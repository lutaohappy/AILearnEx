<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>作业列表</h2>
      <el-button v-if="authStore.isAdmin || authStore.isTeacher" type="primary" @click="$router.push('/assignments/create')">
        <el-icon><Plus /></el-icon> 创建作业
      </el-button>
    </div>

    <el-table :data="assignments" stripe>
      <el-table-column prop="title" label="标题" min-width="200">
        <template #default="{ row }">
          <span style="cursor: pointer; color: #409eff" @click="$router.push(`/assignments/${row.id}`)">{{ row.title }}</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.is_active" type="success" size="small">进行中</el-tag>
          <el-tag v-else type="info" size="small">已结束</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="截止日期" width="160">
        <template #default="{ row }">
          <span v-if="row.due_date">{{ formatDate(row.due_date) }}</span>
          <span v-else>无期限</span>
        </template>
      </el-table-column>
      <el-table-column label="提交数" width="100">
        <template #default="{ row }">{{ row.submission_count || 0 }}</template>
      </el-table-column>
      <el-table-column label="最高分" width="80">
        <template #default="{ row }">{{ row.max_score }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button text size="small" type="primary" @click="$router.push(`/assignments/${row.id}`)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import api from '../../api/index.js'
import { Plus } from '@element-plus/icons-vue'

const authStore = useAuthStore()
const assignments = ref([])

const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

onMounted(async () => {
  const resp = await api.get('/api/assignments')
  assignments.value = resp.data.items
})
</script>
