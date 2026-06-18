<template>
  <header class="navbar">
    <div class="navbar-inner">
      <!-- Left: Logo -->
      <router-link to="/" class="logo">
        <div class="logo-icon">
          <svg viewBox="0 0 32 32" width="28" height="28" fill="none">
            <circle cx="16" cy="16" r="15" fill="#FF6A00"/>
            <path d="M10 18c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="12" cy="13" r="1.5" fill="#fff"/>
            <circle cx="20" cy="13" r="1.5" fill="#fff"/>
            <path d="M8 20c1.5 2 4 3 8 3s6.5-1 8-3" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <span class="logo-text">校园二手</span>
      </router-link>

      <!-- Center: Search -->
      <div class="nav-search">
        <el-input
          v-model="keyword"
          placeholder="搜索你想要的宝贝"
          clearable
          size="large"
          aria-label="搜索商品"
          @keyup.enter="handleSearch"
        >
          <template #append>
            <el-button :icon="Search" @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>

      <!-- Right: User area -->
      <div class="nav-right">
        <template v-if="authStore.isLoggedIn">
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-avatar-wrap">
              <el-avatar :size="32" :src="authStore.user?.avatar_url">
                {{ authStore.user?.nickname?.[0] || authStore.user?.username?.[0] || '?' }}
              </el-avatar>
              <span class="username">{{ authStore.user?.nickname || authStore.user?.username }}</span>
              <el-icon class="arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="me">
                  <el-icon><User /></el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item command="publish">
                  <el-icon><Plus /></el-icon>发布商品
                </el-dropdown-item>
                <el-dropdown-item command="favorites">
                  <el-icon><Star /></el-icon>我的收藏
                </el-dropdown-item>
                <el-dropdown-item command="chat">
                  <el-icon><ChatDotRound /></el-icon>消息
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button class="btn-login" @click="$router.push('/login')">登录</el-button>
          <el-button class="btn-register" @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAuth } from '@/composables/useAuth'
import {
  Search,
  ArrowDown,
  User,
  Plus,
  Star,
  ChatDotRound,
  SwitchButton,
} from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const { handleLogout } = useAuth()
const keyword = ref('')

onMounted(async () => {
  if (authStore.isLoggedIn && !authStore.user) {
    await authStore.fetchUser()
  }
})

function handleSearch() {
  router.push({ path: '/', query: keyword.value ? { keyword: keyword.value } : {} })
}

function handleCommand(cmd: string) {
  switch (cmd) {
    case 'me': router.push('/me'); break
    case 'publish': router.push('/publish'); break
    case 'favorites': router.push('/me/favorites'); break
    case 'chat': router.push('/chat'); break
    case 'logout': handleLogout(); break
  }
}
</script>

<style scoped>
.navbar {
  background: #fff;
  border-bottom: 1px solid #F0F0F0;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.navbar-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 24px;
  height: 60px;
}

/* Logo */
.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  flex-shrink: 0;
}

.logo-icon {
  display: flex;
  align-items: center;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  color: #FF6A00;
  white-space: nowrap;
}

/* Search */
.nav-search {
  flex: 1;
  max-width: 520px;
}

.nav-search :deep(.el-input__wrapper) {
  border-radius: 20px;
  box-shadow: 0 0 0 1px #FFD9B3 inset;
  transition: box-shadow 0.2s;
}

.nav-search :deep(.el-input__wrapper:hover),
.nav-search :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #FF6A00 inset;
}

.nav-search :deep(.el-input-group__append) {
  background: #FF6A00;
  border-color: #FF6A00;
  border-radius: 0 20px 20px 0;
  color: #fff;
}

.nav-search :deep(.el-input-group__append .el-button) {
  color: #fff;
}

.nav-search :deep(.el-input-group__append:hover) {
  background: #E55D00;
  border-color: #E55D00;
}

/* Right */
.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.user-avatar-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 8px;
  transition: background 0.2s;
}

.user-avatar-wrap:hover {
  background: #FFF7ED;
}

.username {
  font-size: 14px;
  color: #333;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.arrow {
  font-size: 12px;
  color: #999;
}

.btn-login {
  border-color: #FF6A00;
  color: #FF6A00;
  border-radius: 20px;
  padding: 8px 20px;
}

.btn-login:hover {
  background: #FFF7ED;
  border-color: #FF6A00;
  color: #FF6A00;
}

.btn-register {
  background: #FF6A00;
  border-color: #FF6A00;
  color: #fff;
  border-radius: 20px;
  padding: 8px 20px;
}

.btn-register:hover {
  background: #E55D00;
  border-color: #E55D00;
  color: #fff;
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 12px;
  }

  .navbar-inner {
    gap: 12px;
  }

  .logo-text {
    display: none;
  }

  .nav-search {
    max-width: none;
  }

  .username {
    display: none;
  }
}
</style>
