<template>
  <div class="my-center">
    <NavBar />
    <el-main>
      <div class="container">
        <!-- 用户信息卡片 -->
        <el-card class="profile-card">
          <div class="profile-header">
            <el-avatar :size="80" :src="authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) || authStore.user?.username?.charAt(0) }}
            </el-avatar>
            <div class="profile-info">
              <h2>{{ authStore.user?.nickname || authStore.user?.username }}</h2>
              <p class="username">@{{ authStore.user?.username }}</p>
              <p class="bio">{{ authStore.user?.bio || '这个人很懒，什么都没写...' }}</p>
            </div>
            <el-button type="primary" @click="openEdit">编辑资料</el-button>
          </div>
        </el-card>

        <!-- Tab 切换 -->
        <div class="tabs-wrapper">
          <div class="tabs-header">
            <div
              v-for="tab in tabs"
              :key="tab.key"
              class="tab-item"
              :class="{ active: activeTab === tab.key }"
              @click="activeTab = tab.key"
            >
              <el-icon><component :is="tab.icon" /></el-icon>
              <span>{{ tab.label }}</span>
            </div>
          </div>

          <!-- 商品列表 -->
          <div class="tab-content" v-loading="loading">
            <div v-for="item in listItems" :key="item.id" class="product-item" @click="$router.push(`/product/${getItemProductId(item)}`)">
              <div class="product-cover" :class="{ 'no-cover': !getItemCover(item) }">
                <img v-if="getItemCover(item)" :src="getItemCover(item)" alt="" />
                <div v-else class="cover-placeholder">
                  <el-icon :size="24"><Picture /></el-icon>
                </div>
              </div>
              <div class="product-info">
                <h3 class="product-title">{{ getItemTitle(item) }}</h3>
                <p class="product-desc">{{ truncate(getItemDesc(item), 50) }}</p>
                <span class="product-price">¥{{ getItemPrice(item)?.toFixed(2) }}</span>
              </div>
              <el-tag :type="getStatusTagType(getItemStatus(item))" size="small" v-if="activeTab === 'products'">
                {{ getItemStatus(item) }}
              </el-tag>
            </div>
            <el-empty v-if="!loading && listItems.length === 0" :description="emptyText" />
          </div>

          <!-- 分页 -->
          <div v-if="total > pageSize" class="pagination-wrapper">
            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="total"
              layout="prev, pager, next"
              @current-change="fetchData"
            />
          </div>
        </div>
      </div>
    </el-main>

    <!-- 编辑资料弹窗 -->
    <el-dialog v-model="showEditDialog" title="编辑个人资料" width="450px">
      <el-form :model="editForm" label-position="top">
        <el-form-item label="头像">
          <div class="avatar-upload">
            <el-avatar :size="60" :src="avatarPreview || authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) }}
            </el-avatar>
            <el-button size="small" @click="triggerFileInput">选择图片</el-button>
            <input type="file" accept="image/*" @change="onAvatarChange" ref="fileInputRef" style="display:none" />
            <el-button v-if="selectedFile" size="small" type="primary" @click="uploadNewAvatar" :loading="uploading">
              上传头像
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="editForm.nickname" placeholder="输入昵称" maxlength="50" />
        </el-form-item>
        <el-form-item label="个人简介">
          <el-input v-model="editForm.bio" type="textarea" placeholder="介绍一下自己..." maxlength="200" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveProfile" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Goods, Star, Pointer, Picture } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { updateProfile, uploadAvatar } from '@/api/user'
import { getProducts } from '@/api/product'
import { getMyFavorites, getMyLikes } from '@/api/interaction'
import NavBar from '@/components/NavBar.vue'

const authStore = useAuthStore()

// Tab 配置
const tabs = [
  { key: 'products', label: '我的商品', icon: Goods },
  { key: 'likes', label: '我的喜欢', icon: Pointer },
  { key: 'favorites', label: '我的收藏', icon: Star },
]
const activeTab = ref('products')

// 列表状态
const loading = ref(false)
const listItems = ref<any[]>([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

const emptyText = computed(() => {
  const map: Record<string, string> = {
    products: '还没有发布过商品',
    likes: '还没有点赞过商品',
    favorites: '还没有收藏过商品',
  }
  return map[activeTab.value] || '暂无数据'
})

// 统一获取数据
async function fetchData() {
  loading.value = true
  const tab = activeTab.value
  try {
    let res: any
    if (tab === 'products') {
      // 用主页同样的接口，加 seller_id 筛选
      res = await getProducts({
        page: currentPage.value,
        page_size: pageSize.value,
        seller_id: authStore.user?.id,
      })
      listItems.value = res.data.items
    } else if (tab === 'likes') {
      res = await getMyLikes({ page: currentPage.value, page_size: pageSize.value })
      listItems.value = res.data.items
    } else {
      res = await getMyFavorites({ page: currentPage.value, page_size: pageSize.value })
      listItems.value = res.data.items
    }
    total.value = res.data.total
  } catch (err) {
    console.error(`[${tab}] error:`, err)
    listItems.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

// Tab 切换时重置分页并重新获取
watch(activeTab, () => {
  currentPage.value = 1
  listItems.value = []
  total.value = 0
  fetchData()
})

// 统一读取商品数据（我的商品直接是 product，我的喜欢/收藏是 item.product）
function getProduct(item: any) {
  return item.product || item
}
function getItemProductId(item: any) { return getProduct(item).id }
function getItemTitle(item: any) { return getProduct(item).title }
function getItemDesc(item: any) { return getProduct(item).description }
function getItemPrice(item: any) { return Number(getProduct(item).price) }
function getItemStatus(item: any) { return getProduct(item).status }
function getItemCover(item: any) {
  const p = getProduct(item)
  if (!p.images) return null
  const images = Array.isArray(p.images) ? p.images : JSON.parse(p.images || '[]')
  return images[0] || null
}

function truncate(text: string, len: number) {
  if (!text) return ''
  return text.length > len ? text.slice(0, len) + '...' : text
}

function getStatusTagType(status: string) {
  const map: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    '在售': 'success', '已预定': 'warning', '已售出': 'danger', '下架': 'info',
  }
  return map[status] || 'info'
}

// 编辑资料
const showEditDialog = ref(false)
const saving = ref(false)
const uploading = ref(false)
const selectedFile = ref<File | null>(null)
const avatarPreview = ref('')
const fileInputRef = ref<HTMLInputElement>()
const editForm = reactive({ nickname: '', bio: '' })

function openEdit() {
  editForm.nickname = authStore.user?.nickname || ''
  editForm.bio = authStore.user?.bio || ''
  selectedFile.value = null
  avatarPreview.value = ''
  showEditDialog.value = true
}

function triggerFileInput() { fileInputRef.value?.click() }

function onAvatarChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files && input.files[0]) {
    selectedFile.value = input.files[0]
    avatarPreview.value = URL.createObjectURL(input.files[0])
  }
}

async function uploadNewAvatar() {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const res = await uploadAvatar(selectedFile.value)
    authStore.user = res.data
    ElMessage.success('头像更新成功')
    selectedFile.value = null
  } catch {} finally { uploading.value = false }
}

async function saveProfile() {
  saving.value = true
  try {
    const res = await updateProfile({ nickname: editForm.nickname || undefined, bio: editForm.bio || undefined })
    authStore.user = res.data
    ElMessage.success('资料保存成功')
    showEditDialog.value = false
  } catch {} finally { saving.value = false }
}

onMounted(async () => {
  await authStore.fetchUser()
  fetchData()
})
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 24px auto;
}

/* 用户卡片 */
.profile-card {
  margin-bottom: 20px;
}
.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
}
.profile-info {
  flex: 1;
}
.profile-info h2 {
  margin: 0;
  font-size: 22px;
}
.username {
  color: #999;
  font-size: 14px;
  margin: 4px 0;
}
.bio {
  color: #666;
  margin: 8px 0 0;
}

/* Tab 区域 */
.tabs-wrapper {
  background: white;
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.tabs-header {
  display: flex;
  border-bottom: 1px solid var(--color-border-light);
}

.tab-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 14px 0;
  font-size: 14px;
  color: var(--color-muted);
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}

.tab-item:hover {
  color: var(--color-primary);
}

.tab-item.active {
  color: var(--color-primary);
  font-weight: 600;
  border-bottom-color: var(--color-primary);
}

/* 列表 */
.tab-content {
  min-height: 200px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border-light);
  cursor: pointer;
  transition: background 0.2s;
}

.product-item:hover {
  background: var(--color-primary-bg);
}

.product-item:last-child {
  border-bottom: none;
}

.product-cover {
  width: 72px;
  height: 72px;
  border-radius: var(--radius-sm);
  overflow: hidden;
  flex-shrink: 0;
  background: var(--color-border-light);
}

.product-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #FFF7ED 0%, #FED7AA 100%);
  color: #F97316;
}

.product-info {
  flex: 1;
  min-width: 0;
}

.product-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-foreground);
  margin: 0 0 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-desc {
  font-size: 13px;
  color: var(--color-muted);
  margin: 0 0 4px;
}

.product-price {
  font-size: 15px;
  font-weight: 700;
  color: var(--color-destructive);
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 16px;
}

/* 头像上传 */
.avatar-upload {
  display: flex;
  align-items: center;
  gap: 12px;
}

@media (max-width: 640px) {
  .profile-header {
    flex-direction: column;
    text-align: center;
  }
  .product-cover {
    width: 60px;
    height: 60px;
  }
}
</style>
