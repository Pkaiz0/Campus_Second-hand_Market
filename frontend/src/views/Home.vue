<template>
  <div class="home">
    <NavBar @show-login="showLoginDialog = true" @show-register="showRegisterDialog = true" @go-home="resetCategory" />
    <el-main>
      <FloatingPanel />
      <div class="container">
        <!-- Category Cards Grid -->
        <div class="category-grid">
          <div
            v-for="cat in categories"
            :key="cat.value"
            class="category-card"
            :class="{ active: selectedCategory === cat.value }"
            :style="{
              '--cat-color': cat.color,
              '--cat-bg': cat.bg,
              '--cat-bg-active': cat.bgActive,
            }"
            @click="selectCategory(cat)"
          >
            <el-icon class="card-icon" :size="28"><component :is="cat.icon" /></el-icon>
            <div class="card-label">{{ cat.label }}</div>
          </div>
        </div>

        <!-- 朋友圈样式产品列表 -->
        <div v-loading="store.loading" class="product-feed">
          <ProductCard
            v-for="product in store.products"
            :key="product.id"
            :product="product"
            @like="handleLike"
            @favorite="handleFavorite"
          />
        </div>
        <el-empty v-if="!store.loading && store.products.length === 0" description="暂无商品" />

        <!-- Pagination -->
        <div v-if="store.total > 0" class="pagination-wrapper">
          <el-pagination
            v-model:current-page="store.currentPage"
            :page-size="store.pageSize"
            :total="store.total"
            layout="prev, pager, next, total"
            @current-change="handlePageChange"
          />
        </div>
      </div>
    </el-main>

    <!-- 登录弹窗 -->
    <el-dialog
      v-model="showLoginDialog"
      title=""
      width="420px"
      :show-close="true"
      center
      class="auth-dialog"
    >
      <div class="auth-header">
        <div class="auth-logo">
          <svg viewBox="0 0 32 32" width="40" height="40" fill="none">
            <circle cx="16" cy="16" r="15" fill="#F97316"/>
            <path d="M10 18c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="12" cy="13" r="1.5" fill="#fff"/>
            <circle cx="20" cy="13" r="1.5" fill="#fff"/>
            <path d="M8 20c1.5 2 4 3 8 3s6.5-1 8-3" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <h2>登录校园二手</h2>
        <p class="subtitle">发现校园里的好物</p>
      </div>

      <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-position="top" size="large">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            show-password
            :prefix-icon="Lock"
            @keyup.enter="onLogin"
          />
        </el-form-item>
        <el-form-item>
          <el-button class="btn-submit" type="primary" @click="onLogin" :loading="loginLoading">
            登 录
          </el-button>
        </el-form-item>
      </el-form>

      <div class="auth-footer">
        还没有帐号？<span class="auth-link" @click="showLoginDialog = false; showRegisterDialog = true">立即注册</span>
      </div>
    </el-dialog>

    <!-- 注册弹窗 -->
    <el-dialog
      v-model="showRegisterDialog"
      title=""
      width="420px"
      :show-close="true"
      center
      class="auth-dialog"
    >
      <div class="auth-header">
        <div class="auth-logo">
          <svg viewBox="0 0 32 32" width="40" height="40" fill="none">
            <circle cx="16" cy="16" r="15" fill="#F97316"/>
            <path d="M10 18c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="12" cy="13" r="1.5" fill="#fff"/>
            <circle cx="20" cy="13" r="1.5" fill="#fff"/>
            <path d="M8 20c1.5 2 4 3 8 3s6.5-1 8-3" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <h2>注册校园二手</h2>
        <p class="subtitle">加入校园二手交易社区</p>
      </div>

      <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-position="top" size="large">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="registerForm.username" placeholder="3-50个字符" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="至少6个字符"
            show-password
            :prefix-icon="Lock"
            @keyup.enter="onRegister"
          />
        </el-form-item>
        <el-form-item>
          <el-button class="btn-submit" type="primary" @click="onRegister" :loading="registerLoading">
            注 册
          </el-button>
        </el-form-item>
      </el-form>

      <div class="auth-footer">
        已有帐号？<span class="auth-link" @click="showRegisterDialog = false; showLoginDialog = true">立即登录</span>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, reactive } from 'vue'
import { useRoute } from 'vue-router'
import {
  Monitor,
  Reading,
  Goods,
  House,
  Football,
  Brush,
  More,
  User,
  Lock,
} from '@element-plus/icons-vue'
import { useProductStore } from '@/stores/product'
import { useAuthStore } from '@/stores/auth'
import { useAuth } from '@/composables/useAuth'
import { ElMessage } from 'element-plus'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'
import FloatingPanel from '@/components/FloatingPanel.vue'
import type { FormInstance, FormRules } from 'element-plus'

const store = useProductStore()
const authStore = useAuthStore()
const route = useRoute()
const { handleLogin, handleRegister } = useAuth()

// 弹窗状态
const showLoginDialog = ref(false)
const showRegisterDialog = ref(false)

// 登录表单
const loginForm = reactive({ username: '', password: '' })
const loginRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}
const loginFormRef = ref<FormInstance>()
const loginLoading = ref(false)

// 注册表单
const registerForm = reactive({ username: '', password: '' })
const registerRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度 3-50', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' },
  ],
}
const registerFormRef = ref<FormInstance>()
const registerLoading = ref(false)

const categories = [
  { label: '数码', value: '数码', icon: Monitor, color: '#F97316', bg: '#FFF7ED', bgActive: '#FFEDD5' },
  { label: '教材', value: '教材', icon: Reading, color: '#059669', bg: '#DCFCE7', bgActive: '#BBF7D0' },
  { label: '服饰', value: '服饰', icon: Goods, color: '#D97706', bg: '#FEF3C7', bgActive: '#FDE68A' },
  { label: '宿舍用品', value: '宿舍用品', icon: House, color: '#DC2626', bg: '#FEE2E2', bgActive: '#FECACA' },
  { label: '运动', value: '运动', icon: Football, color: '#0891B2', bg: '#CFFAFE', bgActive: '#A5F3FC' },
  { label: '美妆', value: '美妆', icon: Brush, color: '#DB2777', bg: '#FCE7F3', bgActive: '#FBCFE8' },
  { label: '其他', value: '其他', icon: More, color: '#6B7280', bg: '#F3F4F6', bgActive: '#E5E7EB' },
]

const selectedCategory = ref('')
const keyword = ref('')

async function doSearch() {
  store.currentPage = 1
  await store.fetchProducts({
    keyword: keyword.value || undefined,
    category: selectedCategory.value || undefined,
  })
}

function selectCategory(cat: (typeof categories)[number]) {
  selectedCategory.value = selectedCategory.value === cat.value ? '' : cat.value
  doSearch()
}

function resetCategory() {
  selectedCategory.value = ''
  doSearch()
}

async function handlePageChange() {
  await store.fetchProducts({
    keyword: keyword.value || undefined,
    category: selectedCategory.value || undefined,
  })
}

// 登录
async function onLogin() {
  const valid = await loginFormRef.value?.validate().catch(() => false)
  if (!valid) return
  loginLoading.value = true
  await handleLogin(loginForm.username, loginForm.password)
  loginLoading.value = false
  showLoginDialog.value = false
}

// 注册
async function onRegister() {
  const valid = await registerFormRef.value?.validate().catch(() => false)
  if (!valid) return
  registerLoading.value = true
  await handleRegister(registerForm.username, registerForm.password)
  registerLoading.value = false
  showRegisterDialog.value = false
}

// 点赞
async function handleLike(productId: number) {
  if (!authStore.isLoggedIn) {
    showLoginDialog.value = true
    return
  }
  await store.toggleLike(productId)
}

// 收藏
async function handleFavorite(productId: number) {
  if (!authStore.isLoggedIn) {
    showLoginDialog.value = true
    return
  }
  await store.toggleFavorite(productId)
}

// Sync keyword from route query (set by NavBar search)
watch(() => route.query.keyword, (val) => {
  keyword.value = (val as string) || ''
  doSearch()
}, { immediate: false })

onMounted(async () => {
  // Read keyword from query on initial load
  if (route.query.keyword) {
    keyword.value = route.query.keyword as string
  }
  if (route.query.seller_id) {
    await store.fetchProducts({ seller_id: Number(route.query.seller_id) })
  } else {
    await doSearch()
  }
})
</script>

<style scoped>
.container {
  max-width: 900px;
  margin: var(--spacing-lg) auto;
  padding: 0 var(--spacing-lg);
}

/* Category Cards */
.category-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-lg);
}

.category-card {
  border-radius: var(--radius-md);
  padding: var(--spacing-sm) var(--spacing-xs);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s, background 0.2s, border-color 0.2s;
  user-select: none;
  background: var(--cat-bg);
  border: 2px solid transparent;
  min-height: 64px;
}

.category-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.category-card:active {
  transform: scale(0.97);
}

.category-card.active {
  background: var(--cat-bg-active);
  border-color: var(--cat-color);
  box-shadow: 0 2px 12px color-mix(in srgb, var(--cat-color) 20%, transparent);
}

.category-card .card-icon {
  color: var(--cat-color);
  transition: transform 0.2s;
}

.category-card:hover .card-icon {
  transform: scale(1.1);
}

.category-card.active .card-icon {
  transform: scale(1.15);
}

.card-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--color-foreground);
  white-space: nowrap;
}

/* 产品列表 */
.product-feed {
  background: #fff;
  border-radius: var(--radius-md);
  overflow: hidden;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: var(--spacing-lg);
}

/* 弹窗样式 */
.auth-dialog {
  border-radius: var(--radius-lg);
}

.auth-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.auth-logo {
  margin-bottom: var(--spacing-md);
}

.auth-header h2 {
  font-family: 'Poppins', sans-serif;
  font-size: 22px;
  font-weight: 700;
  color: var(--color-foreground);
  margin: 0 0 6px;
}

.subtitle {
  font-size: 14px;
  color: var(--color-muted);
  margin: 0;
}

.btn-submit {
  width: 100%;
  height: 44px;
  background: var(--color-primary);
  border-color: var(--color-primary);
  border-radius: var(--radius-full);
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 4px;
}

.btn-submit:hover {
  background: var(--el-color-primary-dark-2);
  border-color: var(--el-color-primary-dark-2);
}

.auth-footer {
  text-align: center;
  color: var(--color-muted);
  font-size: 14px;
  margin-top: var(--spacing-md);
}

.auth-link {
  color: var(--color-primary);
  font-weight: 500;
  cursor: pointer;
}

.auth-link:hover {
  text-decoration: underline;
}

@media (max-width: 768px) {
  .category-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .card-label {
    font-size: 11px;
  }
}
</style>
