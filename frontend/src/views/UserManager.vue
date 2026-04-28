<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2>用户管理</h2>
      <el-button type="primary" @click="showDialog(null)">
        <el-icon><Plus /></el-icon> 添加用户
      </el-button>
    </div>

    <el-table :data="users" stripe>
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="display_name" label="显示名称" width="150" />
      <el-table-column prop="email" label="邮箱" min-width="200" />
      <el-table-column label="角色" width="100">
        <template #default="{ row }">
          <el-tag :type="roleColor(row.role)" size="small">{{ roleLabel(row.role) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? '活跃' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text size="small" type="primary" @click="showDialog(row)">编辑</el-button>
          <el-button text size="small" type="danger" @click="handleToggle(row)">{{ row.is_active ? '停用' : '启用' }}</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 16px; text-align: right">
      <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total" layout="total, prev, pager, next" @current-change="loadUsers" />
    </div>

    <!-- Add/Edit dialog -->
    <el-dialog v-model="dialogVisible" :title="editingUser ? '编辑用户' : '添加用户'" width="500px">
      <el-form :model="form" label-position="top">
        <el-form-item v-if="!editingUser" label="用户名" required>
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item v-if="!editingUser" label="邮箱" required>
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item v-if="!editingUser" label="密码" required>
          <el-input v-model="form.password" type="password" placeholder="请输入密码" />
        </el-form-item>
        <el-form-item label="显示名称">
          <el-input v-model="form.display_name" placeholder="请输入显示名称" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">{{ editingUser ? '保存' : '添加' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../api/index.js'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const users = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const dialogVisible = ref(false)
const editingUser = ref(null)
const form = reactive({ username: '', email: '', password: '', display_name: '', role: 'student' })

const roleLabel = (r) => ({ admin: '管理员', teacher: '教师', student: '学生' }[r] || r)
const roleColor = (r) => ({ admin: 'danger', teacher: 'success', student: '' }[r] || '')
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN') : ''

const loadUsers = async () => {
  const resp = await api.get('/api/users', { params: { page: page.value, size: pageSize.value } })
  users.value = resp.data.items
  total.value = resp.data.total
}

const showDialog = (user) => {
  if (user) {
    editingUser.value = user
    form.username = ''
    form.email = ''
    form.password = ''
    form.display_name = user.display_name
    form.role = user.role
  } else {
    editingUser.value = null
    form.username = ''
    form.email = ''
    form.password = ''
    form.display_name = ''
    form.role = 'student'
  }
  dialogVisible.value = true
}

const handleSave = async () => {
  try {
    if (editingUser.value) {
      await api.put(`/api/users/${editingUser.value.id}`, {
        display_name: form.display_name,
        role: form.role,
      })
      ElMessage.success('已更新')
    } else {
      if (!form.username || !form.email || !form.password) {
        ElMessage.warning('请填写必填字段')
        return
      }
      await api.post('/api/users', form)
      ElMessage.success('已添加')
    }
    dialogVisible.value = false
    loadUsers()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  }
}

const handleToggle = async (user) => {
  await api.put(`/api/users/${user.id}`, { is_active: !user.is_active })
  ElMessage.success(user.is_active ? '已停用' : '已启用')
  loadUsers()
}

onMounted(loadUsers)
</script>
