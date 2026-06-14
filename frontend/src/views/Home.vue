<template>
  <div class="home">
    <NavBar />
    <el-main>
      <div class="container">
        <!-- Filter Bar -->
        <el-card class="filter-card" shadow="never">
          <el-form class="filter-form" :inline="true">
            <el-form-item label="搜索">
              <el-input
                v-model="filters.keyword"
                placeholder="请输入关键词"
                clearable
                @keyup.enter="handleSearch"
              />
            </el-form-item>
            <el-form-item label="分类">
              <el-select
                v-model="filters.category"
                placeholder="请选择分类"
                clearable
                @change="handleSearch"
              >
                <el-option label="数码" value="数码" />
                <el-option label="教材" value="教材" />
                <el-option label="服饰" value="服饰" />
                <el-option label="宿舍用品" value="宿舍用品" />
                <el-option label="运动" value="运动" />
                <el-option label="美妆" value="美妆" />
              </el-select>
            </el-form-item>
            <el-form-item label="成色">
              <el-select
                v-model="filters.condition"
                placeholder="请选择成色"
                clearable
                @change="handleSearch"
              >
                <el-option label="全新" value="全新" />
                <el-option label="几乎全新" value="几乎全新" />
                <el-option label="轻微使用痕迹" value="轻微使用痕迹" />
                <el-option label="明显使用痕迹" value="明显使用痕迹" />
              </el-select>
            </el-form-item>
            <el-form-item label="价格">
              <el-input-number
                v-model="filters.min_price"
                :min="0"
                placeholder="最低价"
                controls-position="right"
              />
              <span class="price-separator">-</span>
              <el-input-number
                v-model="filters.max_price"
                :min="0"
                placeholder="最高价"
                controls-position="right"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSearch">搜索</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>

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
import { reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'

const store = useProductStore()
const route = useRoute()

const filters = reactive({
  keyword: '',
  category: '',
  condition: '',
  min_price: undefined as number | undefined,
  max_price: undefined as number | undefined,
  seller_id: undefined as number | undefined,
})

function buildParams(): Record<string, any> {
  const params: Record<string, any> = {}
  if (filters.keyword) params.keyword = filters.keyword
  if (filters.category) params.category = filters.category
  if (filters.condition) params.condition = filters.condition
  if (filters.min_price !== undefined) params.min_price = filters.min_price
  if (filters.max_price !== undefined) params.max_price = filters.max_price
  if (filters.seller_id !== undefined) params.seller_id = filters.seller_id
  return params
}

async function handleSearch() {
  store.currentPage = 1
  await store.fetchProducts(buildParams())
}

async function handleReset() {
  filters.keyword = ''
  filters.category = ''
  filters.condition = ''
  filters.min_price = undefined
  filters.max_price = undefined
  store.currentPage = 1
  await store.fetchProducts(buildParams())
}

async function handlePageChange() {
  await store.fetchProducts(buildParams())
}

onMounted(async () => {
  if (route.query.seller_id) {
    filters.seller_id = Number(route.query.seller_id)
  }
  await store.fetchProducts(buildParams())
})
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 24px auto;
}

.filter-card {
  margin-bottom: 20px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.price-separator {
  margin: 0 8px;
  color: #909399;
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
</style>
