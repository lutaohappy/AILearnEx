<template>
  <div v-if="assignment">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>{{ assignment.title }}</h2>
      <el-button @click="$router.back()">返回</el-button>
    </div>

    <el-row :gutter="20">
      <el-col :span="authStore.isAdmin || authStore.isTeacher ? 12 : 24">
        <el-card>
          <template #header>作业信息</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="描述">{{ assignment.description || '无' }}</el-descriptions-item>
            <el-descriptions-item label="关联资料">
              <span v-if="assignment.material" style="color: #409eff; cursor: pointer" @click="$router.push(`/materials/${assignment.material.id}`)">
                {{ assignment.material.title }}
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="截止日期">
              {{ assignment.due_date ? formatDate(assignment.due_date) : '无期限' }}
            </el-descriptions-item>
            <el-descriptions-item label="最高分">{{ assignment.max_score }}</el-descriptions-item>
            <el-descriptions-item label="提交数">{{ assignment.submission_count }}</el-descriptions-item>
          </el-descriptions>

          <!-- Student submission area -->
          <div v-if="authStore.isStudent" style="margin-top: 20px">
            <el-divider>提交作业</el-divider>
            <div v-if="mySubmission && mySubmission.status">
              <el-descriptions :column="1" border>
                <el-descriptions-item label="提交状态">
                  <el-tag :type="mySubmission.status === 'graded' ? 'success' : 'warning'">
                    {{ mySubmission.status === 'graded' ? '已批改' : '已提交' }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="成绩">{{ mySubmission.score ?? '-' }} / {{ assignment.max_score }}</el-descriptions-item>
                <el-descriptions-item label="评语">{{ mySubmission.feedback || '-' }}</el-descriptions-item>
              </el-descriptions>
              <el-button type="primary" style="margin-top: 12px" @click="showSubmit = true">重新提交</el-button>
            </div>
            <el-button v-else type="primary" @click="showSubmit = true">提交作业</el-button>
          </div>
        </el-card>
      </el-col>

      <!-- Teacher: submission list -->
      <el-col v-if="authStore.isAdmin || authStore.isTeacher" :span="12">
        <el-card>
          <template #header>学生提交列表 ({{ submissions.length }})</template>
          <div v-if="submissions.length === 0" style="text-align: center; color: #999">暂无提交</div>
          <div v-for="s in submissions" :key="s.id" style="border-bottom: 1px solid #f0f0f0; padding: 12px 0">
            <div style="display: flex; justify-content: space-between">
              <strong>{{ s.student_name }}</strong>
              <el-tag :type="s.status === 'graded' ? 'success' : 'info'" size="small">
                {{ s.status === 'graded' ? `已批改 (${s.score})` : '已提交' }}
              </el-tag>
            </div>
            <div style="font-size: 12px; color: #999; margin: 4px 0">提交时间: {{ formatDate(s.submitted_at) }}</div>
            <el-row :gutter="8" style="margin-top: 8px">
              <el-col :span="8">
                <el-input-number v-model="s.score" :min="0" :max="assignment.max_score" size="small" placeholder="分数" style="width: 100%" />
              </el-col>
              <el-col :span="10">
                <el-input v-model="s.feedback" size="small" placeholder="评语" />
              </el-col>
              <el-col :span="6">
                <el-button size="small" type="primary" @click="handleGrade(s)">批改</el-button>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Submit dialog -->
    <el-dialog v-model="showSubmit" title="提交作业" width="500px">
      <el-upload :auto-upload="false" :limit="1" :on-change="handleFileChange" drag>
        <el-icon :size="40"><Upload /></el-icon>
        <div>拖放文件到此处，或点击选择</div>
      </el-upload>
      <template #footer>
        <el-button @click="showSubmit = false">取消</el-button>
        <el-button type="primary" :loading="submitting" :disabled="!submitFile" @click="handleSubmit">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import api from '../../api/index.js'
import { Upload } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const authStore = useAuthStore()
const assignment = ref(null)
const mySubmission = ref(null)
const submissions = ref([])
const showSubmit = ref(false)
const submitFile = ref(null)
const submitting = ref(false)

const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

const loadAssignment = async () => {
  const resp = await api.get(`/api/assignments/${route.params.id}`)
  assignment.value = resp.data
}

const loadSubmissions = async () => {
  if (authStore.isStudent) {
    const resp = await api.get(`/api/assignments/${route.params.id}/submissions/my`)
    mySubmission.value = resp.data.submission
  } else {
    const resp = await api.get(`/api/assignments/${route.params.id}/submissions`)
    submissions.value = resp.data.items || resp.data
  }
}

const handleFileChange = (file) => {
  submitFile.value = file.raw
}

const handleSubmit = async () => {
  if (!submitFile.value) return
  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('file', submitFile.value)
    await api.post(`/api/assignments/${route.params.id}/submissions`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    ElMessage.success('提交成功')
    showSubmit.value = false
    submitFile.value = null
    loadSubmissions()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

const handleGrade = async (s) => {
  try {
    await api.put(`/api/assignments/submissions/${s.id}/grade`, {
      score: s.score,
      feedback: s.feedback || '',
    })
    ElMessage.success('批改成功')
    loadSubmissions()
  } catch (e) {
    ElMessage.error('批改失败')
  }
}

onMounted(async () => {
  await loadAssignment()
  await loadSubmissions()
})
</script>
