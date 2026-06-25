<template>
  <div class="my-products-page">
    <el-header class="page-header">
      <div class="header-content">
        <el-button text @click="router.back()">
          <el-icon :size="20"><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1 class="page-title">我的商品</h1>
        <div style="width: 60px"></div>
      </div>
    </el-header>

    <el-main class="page-main">
      <!-- 状态标签页 -->
      <div class="status-tabs">
        <div
          v-for="tab in statusTabs"
          :key="tab.value"
          class="status-tab"
          :class="{ active: currentStatus === tab.value }"
          @click="switchStatus(tab.value)"
        >
          <span class="tab-label">{{ tab.label }}</span>
          <span v-if="tab.count > 0" class="tab-count">{{ tab.count }}</span>
        </div>
      </div>

      <!-- 商品列表 -->
      <div v-loading="loading" class="product-list">
        <div v-for="product in products" :key="product.id" class="product-item" @click="router.push(`/product/${product.id}`)">
          <!-- 商品封面 -->
          <div class="product-cover">
            <img :src="getProductCover(product)" alt="" />
          </div>

          <!-- 商品信息 -->
          <div class="product-info">
            <h3 class="product-title">{{ product.title }}</h3>
            <p class="product-desc">{{ truncate(product.description, 50) }}</p>
            <div class="product-meta">
              <span class="product-price">¥{{ product.price?.toFixed(2) }}</span>
              <span class="product-stats">
                <span><el-icon><View /></el-icon> {{ product.view_count || 0 }}</span>
                <span><el-icon><Pointer /></el-icon> {{ product.like_count || 0 }}</span>
                <span><el-icon><Star /></el-icon> {{ product.favorite_count || 0 }}</span>
              </span>
            </div>
          </div>

          <!-- 状态标签 + 操作 -->
          <div class="product-actions">
            <el-tag :type="getStatusTagType(product.status)" size="small" class="status-tag">
              {{ product.status }}
            </el-tag>
            <el-dropdown trigger="click" @command="(cmd: string) => handleCommand(cmd, product)">
              <el-button text size="small" @click.stop>
                <el-icon><MoreFilled /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item v-if="product.status === '在售'" command="sold">
                    <el-icon><CircleCheck /></el-icon>标记已售出
                  </el-dropdown-item>
                  <el-dropdown-item v-if="product.status === '在售'" command="unshelve">
                    <el-icon><Remove /></el-icon>下架
                  </el-dropdown-item>
                  <el-dropdown-item v-if="product.status !== '在售'" command="relist">
                    <el-icon><RefreshRight /></el-icon>重新上架
                  </el-dropdown-item>
                  <el-dropdown-item command="edit">
                    <el-icon><Edit /></el-icon>编辑
                  </el-dropdown-item>
                  <el-dropdown-item command="delete" divided>
                    <el-icon><Delete /></el-icon>删除
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>

        <!-- 空状态 -->
        <el-empty v-if="!loading && products.length === 0" :description="emptyText" />
      </div>

      <!-- 加载更多 -->
      <div v-if="hasMore" class="load-more">
        <el-button text :loading="loading" @click="loadMore">加载更多</el-button>
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowLeft, View, Pointer, Star, MoreFilled,
  CircleCheck, Remove, RefreshRight, Edit, Delete
} from '@element-plus/icons-vue'
import { getMyProducts, updateProductStatus, deleteProduct } from '@/api/product'

const router = useRouter()

const loading = ref(false)
const products = ref<any[]>([])
const currentStatus = ref('')
const page = ref(1)
const hasMore = ref(false)

const statusTabs = computed(() => {
  const all = products.value.length
  const onSale = products.value.filter(p => p.status === '在售').length
  const offShelf = products.value.filter(p => p.status === '下架').length
  const sold = products.value.filter(p => p.status === '已售出').length
  return [
    { label: '全部', value: '', count: all },
    { label: '在售', value: '在售', count: onSale },
    { label: '已下架', value: '下架', count: offShelf },
    { label: '已售出', value: '已售出', count: sold },
  ]
})

const emptyText = computed(() => {
  if (currentStatus.value === '') return '还没有发布过商品'
  return `没有${currentStatus.value}的商品`
})

function truncate(text: string, len: number) {
  if (!text) return ''
  return text.length > len ? text.slice(0, len) + '...' : text
}

function getProductCover(product: any) {
  if (!product.images) return '/placeholder.png'
  const images = Array.isArray(product.images) ? product.images : JSON.parse(product.images || '[]')
  return images[0] || '/placeholder.png'
}

function getStatusTagType(status: string) {
  const map: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    '在售': 'success',
    '已预定': 'warning',
    '已售出': 'danger',
    '下架': 'info',
  }
  return map[status] || 'info'
}

async function fetchProducts(reset = false) {
  if (reset) {
    page.value = 1
    products.value = []
  }
  loading.value = true
  try {
    const params: any = {
      page: page.value,
      page_size: 20,
    }
    if (currentStatus.value) params.status = currentStatus.value
    const res = await getMyProducts(params)
    const items = res.data?.items || []
    if (reset) {
      products.value = items
    } else {
      products.value.push(...items)
    }
    hasMore.value = items.length === 20
  } catch (err) {
    console.error('加载商品失败:', err)
    ElMessage.error('加载商品失败')
  } finally {
    loading.value = false
  }
}

function switchStatus(status: string) {
  currentStatus.value = status
  fetchProducts(true)
}

function loadMore() {
  page.value++
  fetchProducts()
}

async function handleCommand(command: string, product: any) {
  switch (command) {
    case 'sold':
      await changeStatus(product, '已售出')
      break
    case 'unshelve':
      await changeStatus(product, '下架')
      break
    case 'relist':
      await changeStatus(product, '在售')
      break
    case 'edit':
      router.push(`/edit/${product.id}`)
      break
    case 'delete':
      await handleDelete(product)
      break
  }
}

async function changeStatus(product: any, status: string) {
  try {
    await updateProductStatus(product.id, status)
    product.status = status
    ElMessage.success(`已${status === '在售' ? '重新上架' : status}`)
  } catch {
    ElMessage.error('操作失败')
  }
}

async function handleDelete(product: any) {
  try {
    await ElMessageBox.confirm('确定要删除这个商品吗？删除后不可恢复。', '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await deleteProduct(product.id)
    products.value = products.value.filter(p => p.id !== product.id)
    ElMessage.success('已删除')
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  fetchProducts(true)
})
</script>

<style scoped>
.my-products-page {
  min-height: 100vh;
  background: var(--color-bg);
}

.page-header {
  background: white;
  border-bottom: 1px solid var(--color-border-light);
  padding: 0 16px;
  height: 56px;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
}

.page-title {
  font-size: 17px;
  font-weight: 600;
  color: var(--color-foreground);
  margin: 0;
}

.page-main {
  padding: 0;
  max-width: 800px;
  margin: 0 auto;
}

/* 状态标签页 */
.status-tabs {
  display: flex;
  background: white;
  border-bottom: 1px solid var(--color-border-light);
  padding: 0 16px;
  position: sticky;
  top: 0;
  z-index: 10;
}

.status-tab {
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

.status-tab:hover {
  color: var(--color-primary);
}

.status-tab.active {
  color: var(--color-primary);
  font-weight: 600;
  border-bottom-color: var(--color-primary);
}

.tab-count {
  background: var(--color-primary-bg);
  color: var(--color-primary);
  font-size: 12px;
  padding: 1px 6px;
  border-radius: 10px;
  font-weight: 600;
}

/* 商品列表 */
.product-list {
  padding: 8px 16px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 12px;
  background: white;
  border-radius: var(--radius-md);
  padding: 12px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: box-shadow 0.2s;
}

.product-item:hover {
  box-shadow: var(--shadow-sm);
}

/* 商品封面 */
.product-cover {
  width: 90px;
  height: 90px;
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

/* 商品信息 */
.product-info {
  flex: 1;
  min-width: 0;
}

.product-title {
  font-size: 15px;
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
  margin: 0 0 8px;
  line-height: 1.4;
}

.product-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.product-price {
  font-size: 17px;
  font-weight: 700;
  color: var(--color-destructive);
}

.product-stats {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--color-muted);
}

.product-stats span {
  display: flex;
  align-items: center;
  gap: 2px;
}

/* 操作区 */
.product-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
  flex-shrink: 0;
}

.status-tag {
  font-size: 12px;
}

/* 加载更多 */
.load-more {
  text-align: center;
  padding: 16px;
}

/* 响应式 */
@media (max-width: 640px) {
  .product-cover {
    width: 72px;
    height: 72px;
  }

  .product-title {
    font-size: 14px;
  }

  .product-price {
    font-size: 15px;
  }
}
</style>
