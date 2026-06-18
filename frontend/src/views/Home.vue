<template>
  <div class="home">
    <NavBar />
    <el-main>
      <FloatingPanel />
      <div class="container">
        <!-- Top Search Bar -->
        <div class="search-bar">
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

        <!-- Product Grid -->
        <div v-loading="store.loading" class="product-grid">
          <ProductCard
            v-for="product in store.products"
            :key="product.id"
            :product="product"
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import {
  Search,
  Monitor,
  Reading,
  Goods,
  House,
  Football,
  Brush,
} from '@element-plus/icons-vue'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'
import FloatingPanel from '@/components/FloatingPanel.vue'

const store = useProductStore()
const route = useRoute()
const keyword = ref('')

const categories = [
  { label: '数码', value: '数码', icon: Monitor, color: '#7C3AED', bg: '#F3E8FF', bgActive: '#EDE9FE' },
  { label: '教材', value: '教材', icon: Reading, color: '#16A34A', bg: '#DCFCE7', bgActive: '#BBF7D0' },
  { label: '服饰', value: '服饰', icon: Goods, color: '#D97706', bg: '#FEF3C7', bgActive: '#FDE68A' },
  { label: '宿舍用品', value: '宿舍用品', icon: House, color: '#DC2626', bg: '#FEE2E2', bgActive: '#FECACA' },
  { label: '运动', value: '运动', icon: Football, color: '#0891B2', bg: '#CFFAFE', bgActive: '#A5F3FC' },
  { label: '美妆', value: '美妆', icon: Brush, color: '#DB2777', bg: '#FCE7F3', bgActive: '#FBCFE8' },
]

const selectedCategory = ref('')

async function handleSearch() {
  store.currentPage = 1
  await store.fetchProducts({
    keyword: keyword.value || undefined,
    category: selectedCategory.value || undefined,
  })
}

function selectCategory(cat: (typeof categories)[number]) {
  selectedCategory.value = selectedCategory.value === cat.value ? '' : cat.value
  store.currentPage = 1
  handleSearch()
}

async function handlePageChange() {
  await store.fetchProducts({
    keyword: keyword.value || undefined,
    category: selectedCategory.value || undefined,
  })
}

onMounted(async () => {
  if (route.query.seller_id) {
    // seller filter still supported via query param
    await store.fetchProducts({ seller_id: Number(route.query.seller_id) })
  } else {
    await store.fetchProducts()
  }
})
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 24px auto;
  padding: 0 20px;
}

/* Search Bar */
.search-bar {
  margin-bottom: 24px;
}

.search-bar :deep(.el-input--large) {
  border-radius: 12px;
}

.search-bar :deep(.el-input__wrapper) {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(124, 58, 237, 0.08);
  transition: box-shadow 0.2s;
}

.search-bar :deep(.el-input__wrapper:hover),
.search-bar :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 2px 16px rgba(124, 58, 237, 0.16);
}

.search-bar :deep(.el-input-group__append) {
  background: #7C3AED;
  border-color: #7C3AED;
  color: #fff;
}

.search-bar :deep(.el-input-group__append .el-button) {
  color: #fff;
}

.search-bar :deep(.el-input-group__append:hover) {
  background: #6D28D9;
  border-color: #6D28D9;
}

/* Category Cards */
.category-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.category-card {
  border-radius: 12px;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s, background 0.2s, border-color 0.2s;
  user-select: none;
  background: var(--cat-bg);
  border: 2px solid transparent;
  min-height: 80px;
}

.category-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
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
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  white-space: nowrap;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}

@media (max-width: 768px) {
  .category-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .category-card {
    padding: 12px 8px;
    min-height: 64px;
  }

  .card-label {
    font-size: 12px;
  }
}
</style>
