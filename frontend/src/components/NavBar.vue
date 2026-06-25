<template>
  <header class="navbar">
    <div class="navbar-inner">
      <!-- Logo -->
      <div class="logo" @click="goHome">
        <div class="logo-icon">
          <svg viewBox="0 0 32 32" width="28" height="28" fill="none">
            <circle cx="16" cy="16" r="15" fill="#F97316"/>
            <path d="M10 18c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="12" cy="13" r="1.5" fill="#fff"/>
            <circle cx="20" cy="13" r="1.5" fill="#fff"/>
            <path d="M8 20c1.5 2 4 3 8 3s6.5-1 8-3" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <span class="logo-text">校园二手</span>
      </div>

      <!-- Search -->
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

      <!-- User area -->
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
          <el-button class="btn-login" @click="$emit('show-login')">登录</el-button>
          <el-button class="btn-register" @click="$emit('show-register')">注册</el-button>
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

const emit = defineEmits<{
  'show-login': []
  'show-register': []
  'go-home': []
}>()

const router = useRouter()
const authStore = useAuthStore()
const { handleLogout } = useAuth()
const keyword = ref('')

onMounted(async () => {
  if (authStore.isLoggedIn && !authStore.user) {
    await authStore.fetchUser()
  }
})

function goHome() {
  emit('go-home')
  router.push('/')
}

function handleSearch() {
  router.push({ path: '/', query: keyword.value ? { keyword: keyword.value } : {} })
}

function handleCommand(cmd: string) {
  switch (cmd) {
    case 'me': router.push('/me'); break
    case 'publish': router.push('/publish'); break
    case 'chat': router.push('/chat'); break
    case 'logout': handleLogout(); break
  }
}
</script>

<style scoped>
.navbar {
  background: #fff;
  border-bottom: 1px solid var(--el-border-color-light);
  padding: 0 var(--spacing-lg);
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: var(--shadow-sm);
}

.navbar-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

/* Logo */
.logo {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  text-decoration: none;
  flex-shrink: 0;
  cursor: pointer;
}

.logo-icon {
  display: flex;
  align-items: center;
}

.logo-text {
  font-family: 'Poppins', sans-serif;
  font-size: 18px;
  font-weight: 700;
  color: var(--color-primary);
  white-space: nowrap;
}

/* Search */
.nav-search {
  flex: 1;
  max-width: 560px;
  margin: 0 var(--spacing-lg);
}

.nav-search :deep(.el-input__wrapper) {
  border-radius: var(--radius-full);
  box-shadow: 0 0 0 1px var(--color-primary-border) inset;
  transition: box-shadow 0.2s;
  padding-right: 0;
}

.nav-search :deep(.el-input__wrapper:hover),
.nav-search :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px var(--color-primary) inset;
}

.nav-search :deep(.el-input-group__append) {
  background: var(--color-primary);
  border-color: var(--color-primary);
  border-radius: 0 var(--radius-full) var(--radius-full) 0;
  color: #fff;
  padding: 0 20px;
  margin: 0;
}

.nav-search :deep(.el-input-group__append .el-button) {
  color: #fff;
  font-weight: 500;
  letter-spacing: 1px;
}

.nav-search :deep(.el-input-group__append:hover) {
  background: var(--el-color-primary-dark-2);
  border-color: var(--el-color-primary-dark-2);
}

/* Right */
.nav-right {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  flex-shrink: 0;
}

.user-avatar-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-sm);
  transition: background 0.2s;
}

.user-avatar-wrap:hover {
  background: var(--color-primary-bg);
}

.username {
  font-size: 14px;
  color: var(--color-foreground);
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.arrow {
  font-size: 12px;
  color: var(--color-muted);
}

.btn-login {
  border-color: var(--color-primary);
  color: var(--color-primary);
  border-radius: var(--radius-full);
  padding: var(--spacing-sm) var(--spacing-lg);
}

.btn-login:hover {
  background: var(--color-primary-bg);
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.btn-register {
  background: var(--color-primary);
  border-color: var(--color-primary);
  color: #fff;
  border-radius: var(--radius-full);
  padding: var(--spacing-sm) var(--spacing-lg);
}

.btn-register:hover {
  background: var(--el-color-primary-dark-2);
  border-color: var(--el-color-primary-dark-2);
  color: #fff;
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 var(--spacing-md);
  }

  .logo-text {
    display: none;
  }

  .nav-search {
    max-width: none;
    margin: 0 var(--spacing-sm);
  }

  .username {
    display: none;
  }
}
</style>
