<template>
  <div>
    <h2 style="margin-bottom: 20px">上传资料</h2>
    <el-card style="max-width: 700px">
      <el-form :model="form" label-position="top" @submit.prevent="handleUpload">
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
        <el-form-item label="文件" required>
          <el-upload
            :auto-upload="false"
            :show-file-list="true"
            :limit="1"
            :on-change="handleFileChange"
            drag
          >
            <el-icon :size="40"><Upload /></el-icon>
            <div>将文件拖到此处，或点击上传</div>
            <div style="color: #999; font-size: 12px; margin-top: 4px">
              支持: MP4, AVI, MOV, MKV, WebM, PPT, PPTX, PDF, DOC, DOCX, JPG, PNG, GIF (最大 500MB)
            </div>
          </el-upload>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="uploading" :disabled="!form.file || !form.title" @click="handleUpload">
            上传
          </el-button>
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
import { Upload } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const tags = ref([])
const uploading = ref(false)
const form = reactive({ title: '', description: '', category: '', tagIds: [], file: null })

const handleFileChange = (file) => {
  form.file = file.raw
}

onMounted(async () => {
  try {
    const resp = await api.get('/api/tags')
    tags.value = resp.data
  } catch (e) {
    console.error(e)
  }
})

const handleUpload = async () => {
  if (!form.title || !form.file) {
    ElMessage.warning('请填写标题并选择文件')
    return
  }
  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', form.file)
    formData.append('title', form.title)
    formData.append('description', form.description)
    formData.append('category', form.category)
    formData.append('tag_ids', JSON.stringify(form.tagIds))

    await api.post('/api/materials', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000,
    })
    ElMessage.success('上传成功')
    router.push('/materials')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}
</script>
