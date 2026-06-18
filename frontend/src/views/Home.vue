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
            :style="{ background: cat.bg }"
            @click="selectCategory(cat)"
          >
            <div class="card-icon" :style="{ color: cat.iconColor }">{{ cat.icon }}</div>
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
import { Search } from '@element-plus/icons-vue'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'
import FloatingPanel from '@/components/FloatingPanel.vue'

const store = useProductStore()
const route = useRoute()
const keyword = ref('')

const categories = [
  { label: '数码', value: '数码', icon: '💻', iconColor: '#409eff', bg: '#ecf5ff' },
  { label: '教材', value: '教材', icon: '📚', iconColor: '#67c23a', bg: '#f0f9eb' },
  { label: '服饰', value: '服饰', icon: '👗', iconColor: '#e6a23c', bg: '#fdf6ec' },
  { label: '宿舍用品', value: '宿舍用品', icon: '🏠', iconColor: '#f56c6c', bg: '#fef0f0' },
  { label: '运动', value: '运动', icon: '⚽', iconColor: '#909399', bg: '#f4f4f5' },
  { label: '美妆', value: '美妆', icon: '💄', iconColor: '#e91e8c', bg: '#fdf2f8' },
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
  padding-right: 80px;
}

/* Search Bar */
.search-bar {
  margin-bottom: 24px;
}

.search-bar :deep(.el-input--large) {
  border-radius: 8px;
}

.search-bar :deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* Category Cards */
.category-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.category-card {
  border-radius: 12px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  user-select: none;
}

.category-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.category-card:active {
  transform: scale(0.97);
}

.card-icon {
  font-size: 28px;
  line-height: 1;
}

.card-label {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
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
  }

  .card-icon {
    font-size: 24px;
  }

  .card-label {
    font-size: 12px;
  }
}
</style>
