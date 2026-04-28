<template>
  <el-container style="height: 100vh">
    <el-aside :width="isCollapsed ? '64px' : '220px'" style="background-color: #1a1a2e; transition: width 0.3s">
      <div style="padding: 16px; text-align: center; color: #fff; font-weight: bold; font-size: 16px; min-height: 56px">
        <span v-if="!isCollapsed">AILearnEx</span>
        <span v-else>AI</span>
      </div>
      <el-menu
        :default-active="route.path"
        background-color="#1a1a2e"
        text-color="#a0a0b0"
        active-text-color="#409eff"
        :collapse="isCollapsed"
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-sub-menu index="materials">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>资料管理</span>
          </template>
          <el-menu-item index="/materials">资料列表</el-menu-item>
          <el-menu-item v-if="authStore.isAdmin || authStore.isTeacher" index="/materials/upload">上传资料</el-menu-item>
          <el-menu-item v-if="authStore.isAdmin || authStore.isTeacher" index="/materials/tags">标签管理</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="assignments">
          <template #title>
            <el-icon><EditPen /></el-icon>
            <span>作业管理</span>
          </template>
          <el-menu-item index="/assignments">作业列表</el-menu-item>
          <el-menu-item v-if="authStore.isAdmin || authStore.isTeacher" index="/assignments/create">创建作业</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="prompts">
          <template #title>
            <el-icon><ChatDotRound /></el-icon>
            <span>提示词管理</span>
          </template>
          <el-menu-item index="/prompts">提示词列表</el-menu-item>
          <el-menu-item index="/prompts/create">创建提示词</el-menu-item>
        </el-sub-menu>
        <el-menu-item v-if="authStore.isAdmin" index="/users">
          <el-icon><UserFilled /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #eee">
        <el-button text @click="isCollapsed = !isCollapsed">
          <el-icon><component :is="isCollapsed ? 'Expand' : 'Fold'" /></el-icon>
        </el-button>
        <div>
          <span style="margin-right: 16px">{{ authStore.user?.display_name || authStore.user?.username }}</span>
          <el-tag size="small">{{ roleLabel }}</el-tag>
          <el-button style="margin-left: 12px" size="small" text @click="handleLogout">退出</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { HomeFilled, Document, EditPen, ChatDotRound, UserFilled } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const isCollapsed = ref(false)

const roleLabel = computed(() => {
  const map = { admin: '管理员', teacher: '教师', student: '学生' }
  return map[authStore.user?.role] || authStore.user?.role
})

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.el-menu {
  border-right: none;
}
</style>
