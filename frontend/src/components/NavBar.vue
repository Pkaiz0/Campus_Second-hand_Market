<template>
  <el-header class="navbar">
    <div class="navbar-inner">
      <router-link to="/" class="logo">校园二手</router-link>
      <div class="nav-right">
        <template v-if="authStore.isLoggedIn">
          <span class="welcome">你好，{{ authStore.user?.nickname || authStore.user?.username }}</span>
          <el-button type="success" size="small" @click="$router.push('/publish')">发布商品</el-button>
          <el-button size="small" @click="$router.push('/me')">个人中心</el-button>
          <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
        </template>
        <template v-else>
          <el-button size="small" @click="$router.push('/login')">登录</el-button>
          <el-button type="primary" size="small" @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </div>
  </el-header>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useAuth } from '@/composables/useAuth'

const authStore = useAuthStore()
const { handleLogout } = useAuth()

onMounted(async () => {
  if (authStore.isLoggedIn && !authStore.user) {
    await authStore.fetchUser()
  }
})
</script>

<style scoped>
.navbar {
  background: #fff;
  border-bottom: 1px solid #EDE9FE;
  padding: 0 20px;
  position: sticky;
  top: 0;
  z-index: 100;
}
.navbar-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}
.logo {
  font-size: 20px;
  font-weight: bold;
  color: #7C3AED;
  text-decoration: none;
}
.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.welcome {
  color: #606266;
  font-size: 14px;
}
</style>
