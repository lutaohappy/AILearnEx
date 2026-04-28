<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>提示词列表</h2>
      <el-button type="primary" @click="$router.push('/prompts/create')">
        <el-icon><Plus /></el-icon> 创建提示词
      </el-button>
    </div>

    <el-row :gutter="16" style="margin-bottom: 16px">
      <el-col :span="6">
        <el-input v-model="search" placeholder="搜索提示词" clearable @change="loadPrompts" />
      </el-col>
      <el-col :span="4">
        <el-input v-model="filterCategory" placeholder="分类" clearable @change="loadPrompts" />
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col v-for="p in prompts" :key="p.id" :xs="24" :sm="12" :md="8" style="margin-bottom: 16px">
        <el-card shadow="hover" :body-style="{ padding: '16px' }">
          <div style="display: flex; justify-content: space-between; align-items: start">
            <div style="flex: 1">
              <h3 style="margin: 0 0 8px; font-size: 16px; cursor: pointer; color: #409eff" @click="$router.push(`/prompts/${p.id}`)">
                {{ p.title }}
              </h3>
              <p style="color: #666; font-size: 13px; margin: 0 0 8px; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; white-space: pre-wrap">
                {{ p.content }}
              </p>
              <div style="display: flex; justify-content: space-between; align-items: center">
                <el-tag size="small">{{ p.category || '未分类' }}</el-tag>
                <span style="font-size: 12px; color: #999">使用 {{ p.usage_count }} 次</span>
              </div>
            </div>
          </div>
          <div style="margin-top: 12px; display: flex; gap: 8px">
            <el-button size="small" @click="copyPrompt(p)">复制内容</el-button>
            <el-button size="small" text @click="$router.push(`/prompts/${p.id}`)">详情</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div v-if="prompts.length === 0" style="text-align: center; color: #999; padding: 40px">暂无提示词</div>

    <div style="text-align: right; margin-top: 16px">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadPrompts"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api/index.js'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const prompts = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const search = ref('')
const filterCategory = ref('')

const loadPrompts = async () => {
  const params = { page: page.value, size: pageSize.value }
  if (search.value) params.search = search.value
  if (filterCategory.value) params.category = filterCategory.value
  const resp = await api.get('/api/prompts', { params })
  prompts.value = resp.data.items
  total.value = resp.data.total
}

const copyPrompt = async (p) => {
  try {
    await navigator.clipboard.writeText(p.content)
    await api.post(`/api/prompts/${p.id}/copy`)
    ElMessage.success('已复制到剪贴板')
    loadPrompts()
  } catch {
    ElMessage.error('复制失败')
  }
}

onMounted(loadPrompts)
</script>
