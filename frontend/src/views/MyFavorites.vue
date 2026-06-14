<template>
  <div class="my-favorites">
    <NavBar />
    <el-main>
      <div class="container">
        <h2>我的收藏</h2>
        <el-divider />

        <div v-loading="loading" class="favorites-grid">
          <ProductCard
            v-for="item in favorites"
            :key="item.id"
            :product="item.product"
          />
        </div>

        <el-empty v-if="!loading && favorites.length === 0" description="暂无收藏" />

        <div v-if="total > pageSize" class="pagination-wrapper">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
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
import { getMyFavorites } from '@/api/interaction'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'

const favorites = ref<any[]>([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

async function fetchFavorites() {
  loading.value = true
  try {
    const res = await getMyFavorites({
      page: currentPage.value,
      page_size: pageSize.value,
    })
    favorites.value = res.data.items
    total.value = res.data.total
  } catch {
    favorites.value = []
  } finally {
    loading.value = false
  }
}

async function handlePageChange() {
  await fetchFavorites()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  fetchFavorites()
})
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 24px auto;
}
.container h2 {
  font-size: 20px;
  margin: 0;
}
.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
  min-height: 200px;
}
.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
