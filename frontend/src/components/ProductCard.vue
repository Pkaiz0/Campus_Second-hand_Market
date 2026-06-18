<template>
  <div class="product-card" @click="navigate">
    <div class="card-cover">
      <img v-if="product.cover_image" :src="product.cover_image" alt="商品封面" loading="lazy" width="260" height="200" />
      <div v-else class="cover-placeholder">暂无图片</div>
      <el-tag
        v-if="product.status !== '在售'"
        class="status-tag"
        :type="statusTagType(product.status)"
        size="small"
      >
        {{ product.status }}
      </el-tag>
    </div>
    <div class="card-body">
      <h3 class="card-title">{{ product.title }}</h3>
      <p class="card-desc">{{ truncate(product.description, 60) }}</p>
      <div class="card-tags">
        <el-tag v-if="product.category" size="small" type="info">{{ product.category }}</el-tag>
        <el-tag v-if="product.condition" size="small" type="info">{{ product.condition }}</el-tag>
      </div>
      <div class="card-footer">
        <span class="price">&yen;{{ product.price }}</span>
        <div class="footer-right">
          <span v-if="product.like_count" class="like-badge">
            <el-icon :size="12"><Pointer /></el-icon> {{ product.like_count }}
          </span>
          <div class="seller-row">
            <el-avatar :size="20" :src="product.seller?.avatar_url">
              {{ product.seller?.nickname?.[0] || product.seller?.username?.[0] || '?' }}
            </el-avatar>
            <span class="seller-name">{{ product.seller?.nickname || product.seller?.username || '未知用户' }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Pointer } from '@element-plus/icons-vue'

const props = defineProps<{ product: Record<string, any> }>()

const router = useRouter()

function navigate() {
  router.push(`/product/${props.product.id}`)
}

function truncate(text: string, len: number): string {
  if (!text) return ''
  return text.length > len ? text.slice(0, len) + '...' : text
}

function statusTagType(status: string): '' | 'success' | 'warning' | 'info' | 'danger' {
  const map: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    '在售': '',
    '已预定': 'warning',
    '已售出': 'danger',
    '下架': 'info',
  }
  return map[status] || 'info'
}
</script>

<style scoped>
.product-card {
  background: #fff;
  border-radius: 12px;
  border: 1px solid #F0F0F0;
  overflow: hidden;
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s, border-color 0.2s;
}

.product-card:hover {
  box-shadow: 0 4px 16px rgba(255, 106, 0, 0.08);
  border-color: #FFD5A8;
  transform: translateY(-2px);
}

.card-cover {
  position: relative;
  overflow: hidden;
  height: 200px;
  background: #f5f7fa;
}

.card-cover img {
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
  color: #909399;
  font-size: 14px;
  background: #f5f7fa;
}

.status-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.card-body {
  padding: 12px;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
  margin: 0 0 8px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #303133;
}

.card-desc {
  font-size: 13px;
  color: #909399;
  margin: 0 0 10px 0;
  line-height: 1.4;
}

.card-tags {
  display: flex;
  gap: 6px;
  margin-bottom: 8px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.price {
  color: #DC2626;
  font-weight: bold;
  font-size: 18px;
  font-variant-numeric: tabular-nums;
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.like-badge {
  font-size: 12px;
  color: #FF6A00;
  white-space: nowrap;
  display: flex;
  align-items: center;
  gap: 2px;
}

.seller-row {
  display: flex;
  align-items: center;
  gap: 4px;
}

.seller-name {
  font-size: 12px;
  color: #909399;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
