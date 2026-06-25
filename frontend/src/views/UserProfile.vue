<template>
  <div class="user-profile-page">
    <NavBar />
    <el-main>
      <div class="container" v-loading="loading">
        <el-card v-if="user" class="profile-card">
          <div class="profile-header">
            <el-avatar :size="80" :src="user.avatar_url || undefined">
              {{ user.nickname?.charAt(0) || user.username?.charAt(0) }}
            </el-avatar>
            <div class="profile-info">
              <h2>{{ user.nickname || user.username }}</h2>
              <p class="username">@{{ user.username }}</p>
              <p class="bio">{{ user.bio || '这个人很懒，什么都没写...' }}</p>
              <p class="join-date">注册时间：{{ formatDate(user.created_at) }}</p>
            </div>
          </div>
        </el-card>

        <!-- 卖家发布的商品 -->
        <div v-if="user" class="products-section">
          <h3 class="section-title">TA 的在售商品</h3>
          <div v-loading="productsLoading" class="products-grid">
            <ProductCard
              v-for="product in products"
              :key="product.id"
              :product="product"
              show-placeholder
            />
          </div>
          <el-empty v-if="!productsLoading && products.length === 0" description="该用户暂无在售商品" />
        </div>

        <el-empty v-if="!loading && !user" description="用户不存在" />
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getUserById } from '@/api/user'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'
import ProductCard from '@/components/ProductCard.vue'

const route = useRoute()
const user = ref<any>(null)
const loading = ref(true)
const productStore = useProductStore()
const productsLoading = ref(false)
const products = ref<any[]>([])

onMounted(async () => {
  const userId = Number(route.params.id)
  if (userId) {
    try {
      const res = await getUserById(userId)
      user.value = res.data
    } catch {
      user.value = null
    }
  }
  loading.value = false

  // 加载该用户的在售商品
  if (user.value) {
    productsLoading.value = true
    try {
      await productStore.fetchProducts({ seller_id: userId })
      products.value = productStore.products
    } catch {
      products.value = []
    } finally {
      productsLoading.value = false
    }
  }
})

function formatDate(dateStr: string | undefined) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.container {
  max-width: 1000px;
  margin: 24px auto;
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
  margin: 8px 0;
}
.join-date {
  color: #bbb;
  font-size: 13px;
}
.products-section {
  margin-top: 24px;
}
.section-title {
  font-size: 18px;
  margin: 0 0 16px;
}
.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  min-height: 100px;
}
</style>
