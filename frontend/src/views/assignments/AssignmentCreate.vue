<template>
  <div>
    <h2 style="margin-bottom: 20px">创建作业</h2>
    <el-card style="max-width: 700px">
      <el-form :model="form" label-position="top" @submit.prevent="handleCreate">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="请输入作业标题" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="4" placeholder="请输入作业要求" />
        </el-form-item>
        <el-form-item label="关联资料" required>
          <el-select v-model="form.material_id" placeholder="选择关联的资料" filterable style="width: 100%">
            <el-option v-for="m in materials" :key="m.id" :label="m.title" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="截止日期">
              <el-date-picker v-model="form.due_date" type="datetime" placeholder="选择截止日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最高分">
              <el-input-number v-model="form.max_score" :min="0" :max="100" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" :loading="creating" @click="handleCreate">创建</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../api/index.js'
import { ElMessage } from 'element-plus'

const router = useRouter()
const materials = ref([])
const creating = ref(false)
const form = reactive({ title: '', description: '', material_id: null, due_date: null, max_score: 100 })

onMounted(async () => {
  const resp = await api.get('/api/materials?page=1&size=100')
  materials.value = resp.data.items
})

const handleCreate = async () => {
  if (!form.title || !form.material_id) {
    ElMessage.warning('请填写标题并选择关联资料')
    return
  }
  creating.value = true
  try {
    const payload = { ...form }
    if (payload.due_date) {
      if (typeof payload.due_date === 'object') {
        payload.due_date = payload.due_date.toISOString()
      }
    }
    await api.post('/api/assignments', payload)
    ElMessage.success('作业创建成功')
    router.push('/assignments')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '创建失败')
  } finally {
    creating.value = false
  }
}
</script>
