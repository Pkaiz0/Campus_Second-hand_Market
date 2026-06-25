<template>
  <div class="moment-card">
    <!-- 左侧头像 -->
    <div class="avatar-section" @click="goToSeller">
      <el-avatar :size="44" :src="product.seller?.avatar_url">
        {{ product.seller?.nickname?.[0] || product.seller?.username?.[0] || '?' }}
      </el-avatar>
    </div>

    <!-- 右侧内容 -->
    <div class="content-section">
      <!-- 用户名 -->
      <div class="seller-name" @click="goToSeller">
        {{ product.seller?.nickname || product.seller?.username || '未知用户' }}
      </div>

      <!-- 标题 -->
      <h3 class="product-title" @click="goToDetail">{{ product.title }}</h3>

      <!-- 描述（截断） -->
      <p class="product-desc" @click="goToDetail">
        {{ truncate(product.description, 80) }}
        <span v-if="product.description && product.description.length > 80" class="more-link">...展开</span>
      </p>

      <!-- 用户主页：只显示1张封面图或占位 -->
      <template v-if="showPlaceholder">
        <div v-if="productImages.length > 0" class="image-grid grid-1" @click="goToDetail">
          <div class="grid-item">
            <img :src="productImages[0]" alt="商品图片" loading="lazy" />
          </div>
        </div>
        <div v-else class="image-placeholder" @click="goToDetail">
          <el-icon :size="32"><Picture /></el-icon>
          <span>暂无图片</span>
        </div>
      </template>
      <!-- 主页：最多显示3张 -->
      <div v-else-if="productImages.length > 0" class="image-grid" :class="'grid-' + Math.min(productImages.length, 3)">
        <div
          v-for="(img, idx) in displayImages"
          :key="idx"
          class="grid-item"
          @click="goToDetail"
        >
          <img :src="img" alt="商品图片" loading="lazy" />
          <div v-if="idx === 2 && productImages.length > 3" class="more-images">
            +{{ productImages.length - 3 }}
          </div>
        </div>
      </div>

      <!-- 标签 -->
      <div class="tag-row">
        <el-tag v-if="product.category" size="small" type="info">{{ product.category }}</el-tag>
        <el-tag v-if="product.condition" size="small" type="info">{{ product.condition }}</el-tag>
        <el-tag v-if="product.status && product.status !== '在售'" size="small" :type="statusTagType">
          {{ product.status }}
        </el-tag>
      </div>

      <!-- 价格 -->
      <div class="price-row">
        <span class="price">&yen;{{ product.price }}</span>
      </div>

      <!-- 互动按钮 -->
      <div class="action-bar">
        <div class="action-btn" :class="{ active: product.is_liked }" @click.stop="$emit('like', product.id)">
          <el-icon :size="18"><Pointer /></el-icon>
          <span>{{ product.like_count || '点赞' }}</span>
        </div>
        <div class="action-btn" @click.stop="goToDetail">
          <el-icon :size="18"><ChatDotRound /></el-icon>
          <span>{{ product.comment_count || '评论' }}</span>
        </div>
        <div class="action-btn fav-btn" :class="{ active: product.is_favorited }" @click.stop="$emit('favorite', product.id)">
          <el-icon :size="18"><Star /></el-icon>
          <span>{{ product.is_favorited ? '已收藏' : '收藏' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { Pointer, ChatDotRound, Star, Picture } from '@element-plus/icons-vue'

const props = withDefaults(defineProps<{
  product: Record<string, any>
  showPlaceholder?: boolean
}>(), {
  showPlaceholder: false,
})

defineEmits<{
  like: [id: number]
  favorite: [id: number]
}>()

const router = useRouter()

// 解析图片数组
const productImages = computed(() => {
  if (!props.product.images) return []
  if (Array.isArray(props.product.images)) return props.product.images
  try {
    return JSON.parse(props.product.images)
  } catch {
    return []
  }
})

// 最多显示3张
const displayImages = computed(() => productImages.value.slice(0, 3))

const statusTagType = computed(() => {
  const map: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    '在售': '',
    '已预定': 'warning',
    '已售出': 'danger',
    '下架': 'info',
  }
  return map[props.product.status] || 'info'
})

function truncate(text: string, len: number): string {
  if (!text) return ''
  return text.length > len ? text.slice(0, len) : text
}

function goToSeller() {
  if (props.product.seller?.id) {
    router.push(`/user/${props.product.seller.id}`)
  }
}

function goToDetail() {
  router.push(`/product/${props.product.id}`)
}
</script>

<style scoped>
.moment-card {
  display: flex;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  background: #fff;
  border-bottom: 1px solid var(--el-border-color-light);
}

.moment-card:first-child {
  border-top-left-radius: var(--radius-md);
  border-top-right-radius: var(--radius-md);
}

.moment-card:last-child {
  border-bottom-left-radius: var(--radius-md);
  border-bottom-right-radius: var(--radius-md);
  border-bottom: none;
}

/* 头像 */
.avatar-section {
  flex-shrink: 0;
  cursor: pointer;
  padding: 2px;
  border-radius: 50%;
  transition: opacity 0.2s;
}

.avatar-section:hover {
  opacity: 0.8;
}

/* 内容区 */
.content-section {
  flex: 1;
  min-width: 0;
}

.seller-name {
  font-size: 14px;
  font-weight: 500;
  color: #576B95;
  cursor: pointer;
  margin-bottom: var(--spacing-xs);
}

.seller-name:hover {
  color: var(--color-primary);
}

.product-title {
  font-family: 'Poppins', sans-serif;
  font-size: 16px;
  font-weight: 600;
  color: var(--color-foreground);
  margin: 0 0 var(--spacing-sm) 0;
  cursor: pointer;
  line-height: 1.4;
}

.product-title:hover {
  color: var(--color-primary);
}

.product-desc {
  font-size: 14px;
  color: var(--color-foreground);
  line-height: 1.7;
  margin: 0 0 var(--spacing-md) 0;
  cursor: pointer;
}

.more-link {
  color: #576B95;
  font-size: 14px;
}

/* 无图片占位 */
.image-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  width: 120px;
  height: 120px;
  background: linear-gradient(135deg, #FFF7ED 0%, #FED7AA 100%);
  border-radius: var(--radius-sm);
  margin-bottom: var(--spacing-md);
  cursor: pointer;
  color: #F97316;
  font-size: 13px;
  transition: all 0.2s;
}

.image-placeholder:hover {
  background: linear-gradient(135deg, #FED7AA 0%, #FDBA74 100%);
  transform: scale(1.02);
}

/* 图片网格 */
.image-grid {
  display: grid;
  gap: 4px;
  margin-bottom: var(--spacing-md);
  border-radius: var(--radius-sm);
  overflow: hidden;
  max-width: 400px;
}

.grid-1 {
  grid-template-columns: 1fr;
  max-width: 120px;
  height: 120px;
}

.grid-2 {
  grid-template-columns: repeat(2, 1fr);
  max-width: 340px;
}

.grid-3 {
  grid-template-columns: repeat(3, 1fr);
  max-width: 400px;
}

.grid-item {
  position: relative;
  aspect-ratio: 1;
  overflow: hidden;
  cursor: pointer;
}

.grid-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.2s;
}

.grid-item:hover img {
  transform: scale(1.05);
}

.more-images {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
}

/* 标签 */
.tag-row {
  display: flex;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);
}

/* 价格 */
.price-row {
  margin-bottom: var(--spacing-md);
}

.price {
  font-size: 20px;
  font-weight: 700;
  color: var(--color-destructive);
  font-variant-numeric: tabular-nums;
}

/* 互动按钮 - 横向平均排布 */
.action-bar {
  display: flex;
  align-items: center;
  border-top: 1px solid var(--el-border-color-light);
  padding-top: var(--spacing-sm);
  margin-top: var(--spacing-md);
}

.action-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  color: var(--color-muted);
  font-size: 14px;
  transition: color 0.2s;
  padding: var(--spacing-sm) 0;
  min-height: 44px;
  user-select: none;
}

.action-btn:hover {
  color: var(--color-primary);
}

.action-btn:active {
  opacity: 0.7;
}

/* 点赞激活 - 红色 */
.action-btn.active {
  color: #FF4D4F;
}

.action-btn.active :deep(.el-icon) {
  color: #FF4D4F;
}

/* 收藏激活 - 黄色 */
.fav-btn.active {
  color: #F59E0B;
}

.fav-btn.active :deep(.el-icon) {
  color: #F59E0B;
}

.action-btn .el-icon {
  font-size: 18px;
}

/* 响应式 */
@media (max-width: 768px) {
  .moment-card {
    padding: var(--spacing-md);
  }

  .image-grid {
    max-width: 100%;
  }

  .grid-1,
  .grid-2,
  .grid-3 {
    max-width: 100%;
  }
}
</style>
