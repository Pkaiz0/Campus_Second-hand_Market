<template>
  <div class="product-detail-page">
    <NavBar />
    <el-main>
      <div class="container" v-loading="store.detailLoading">
        <!-- Not Found -->
        <el-result
          v-if="!store.detailLoading && !store.currentProduct"
          icon="error"
          title="商品不存在或已下架"
        >
          <template #extra>
            <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
          </template>
        </el-result>

        <!-- Product Content -->
        <template v-if="store.currentProduct">
          <el-alert
            v-if="store.currentProduct.status === '已售出'"
            type="warning"
            title="该商品已售出，仅供浏览"
            show-icon
            :closable="false"
            style="margin-bottom: 16px"
          />

          <div class="detail-layout">
            <!-- Left: Image Gallery -->
            <div class="gallery-section">
              <div class="main-image">
                <img
                  v-if="currentImage"
                  :src="currentImage"
                  alt="商品图片"
                  loading="lazy"
                />
                <div v-else class="no-image">暂无图片</div>
              </div>
              <div v-if="store.currentProduct.images && store.currentProduct.images.length > 1" class="thumbnail-list">
                <img
                  v-for="(img, index) in store.currentProduct.images"
                  :key="index"
                  :src="img"
                  :class="{ active: currentImage === img }"
                  @click="currentImage = img"
                  alt="缩略图"
                  loading="lazy"
                  width="72"
                  height="72"
                />
              </div>
            </div>

            <!-- Right: Info Section -->
            <div class="info-section">
              <h1 class="product-title">{{ store.currentProduct.title }}</h1>

              <div class="price-box">
                <span class="price">&yen;{{ store.currentProduct.price }}</span>
                <el-tag :type="statusTagType" size="large">{{ store.currentProduct.status }}</el-tag>
              </div>

              <div class="meta-row">
                <el-tag type="info">{{ store.currentProduct.category }}</el-tag>
                <el-tag type="info">{{ store.currentProduct.condition }}</el-tag>
              </div>

              <el-divider />

              <div class="description">
                <h3>商品描述</h3>
                <p>{{ store.currentProduct.description || '暂无描述' }}</p>
              </div>

              <el-divider />

              <!-- Seller Card -->
              <div class="seller-card">
                <router-link
                  class="seller-link"
                  :to="`/user/${store.currentProduct.seller?.id}`"
                >
                  <el-avatar :size="48" :src="store.currentProduct.seller?.avatar_url || undefined">
                    {{ store.currentProduct.seller?.nickname?.charAt(0) || store.currentProduct.seller?.username?.charAt(0) }}
                  </el-avatar>
                  <div class="seller-info">
                    <span class="seller-name">{{ store.currentProduct.seller?.nickname || store.currentProduct.seller?.username }}</span>
                    <span class="seller-username">@{{ store.currentProduct.seller?.username }}</span>
                  </div>
                </router-link>
              </div>

              <!-- Action Buttons -->
              <div class="action-buttons">
                <!-- Owner: edit button -->
                <el-button
                  v-if="isOwner"
                  type="primary"
                  size="large"
                  :disabled="store.currentProduct.status === '已售出'"
                  @click="$router.push(`/edit/${store.currentProduct.id}`)"
                >
                  编辑商品
                </el-button>

                <!-- Non-owner logged in: like + favorite -->
                <template v-if="!isOwner && authStore.isLoggedIn">
                  <el-button
                    size="large"
                    :type="store.currentProduct.is_liked ? 'danger' : 'default'"
                    :icon="Pointer"
                    @click="handleLike"
                  >
                    {{ store.currentProduct.is_liked ? '已赞' : '点赞' }}
                    <span v-if="store.currentProduct.like_count">({{ store.currentProduct.like_count }})</span>
                  </el-button>

                  <el-button
                    size="large"
                    :type="store.currentProduct.is_favorited ? 'warning' : 'default'"
                    :icon="Star"
                    @click="handleFavorite"
                  >
                    {{ store.currentProduct.is_favorited ? '已收藏' : '收藏' }}
                  </el-button>

                  <!-- Contact seller -->
                  <el-button
                    size="large"
                    type="primary"
                    :icon="ChatDotRound"
                    :disabled="contacting"
                    @click="handleContactSeller"
                  >
                    联系卖家
                  </el-button>
                </template>

                <!-- Not logged in: prompt -->
                <el-button v-if="!authStore.isLoggedIn" size="large" disabled>
                  登录后即可互动
                </el-button>
              </div>

              <el-divider />
              <div class="comment-section">
                <h3>评论 {{ store.currentProduct.comment_count ? `(${store.currentProduct.comment_count})` : '' }}</h3>

                <!-- Comment input -->
                <div v-if="authStore.isLoggedIn && store.currentProduct.status !== '已售出'" class="comment-input">
                  <el-input
                    v-model="commentContent"
                    type="textarea"
                    :rows="3"
                    maxlength="500"
                    show-word-limit
                    placeholder="写下你的评论..."
                  />
                  <el-button
                    type="primary"
                    :disabled="!commentContent.trim()"
                    :loading="commentSending"
                    @click="handleSubmitComment"
                    style="margin-top: 8px"
                  >
                    发表评论
                  </el-button>
                </div>
                <div v-else-if="store.currentProduct.status === '已售出'" class="no-comments">
                  商品已售出，不再接受评论
                </div>

                <!-- Comments list -->
                <div v-loading="store.commentsLoading" class="comments-list">
                  <div v-if="store.comments.length === 0 && !store.commentsLoading" class="no-comments">
                    暂无评论
                  </div>
                  <div v-for="comment in store.comments" :key="comment.id" class="comment-item">
                    <el-avatar :size="36" :src="comment.user?.avatar_url || undefined">
                      {{ comment.user?.nickname?.charAt(0) || comment.user?.username?.charAt(0) || '?' }}
                    </el-avatar>
                    <div class="comment-body">
                      <div class="comment-header">
                        <span class="comment-username">{{ comment.user?.nickname || comment.user?.username }}</span>
                        <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
                      </div>
                      <p class="comment-content">{{ comment.content }}</p>
                    </div>
                    <el-button
                      v-if="canDelete(comment)"
                      type="danger"
                      size="small"
                      text
                      @click="handleDeleteComment(comment.id)"
                    >
                      删除
                    </el-button>
                  </div>
                </div>

                <!-- Pagination -->
                <div v-if="store.commentTotal > 20" class="comment-pagination">
                  <el-pagination
                    small
                    layout="prev, pager, next"
                    :total="store.commentTotal"
                    :page-size="20"
                    :current-page="store.commentPage"
                    @current-change="(p: number) => store.fetchComments(store.currentProduct!.id, p)"
                  />
                </div>
              </div>

              <div class="publish-time">发布于 {{ formatDate(store.currentProduct.created_at) }}</div>
            </div>
          </div>
        </template>
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useProductStore } from '@/stores/product'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Pointer, Star, ChatDotRound } from '@element-plus/icons-vue'
import NavBar from '@/components/NavBar.vue'

const route = useRoute()
const router = useRouter()
const store = useProductStore()
const authStore = useAuthStore()

const currentImage = ref<string | null>(null)
const commentContent = ref('')
const commentSending = ref(false)

const isOwner = computed(() =>
  authStore.isLoggedIn && store.currentProduct?.seller_id === authStore.user?.id
)

const statusTagType = computed(() => {
  switch (store.currentProduct?.status) {
    case '在售':
      return 'success'
    case '已预定':
      return 'warning'
    case '已售出':
      return 'danger'
    case '下架':
      return 'info'
    default:
      return ''
  }
})

onMounted(async () => {
  const productId = Number(route.params.id)
  await store.fetchProductDetail(productId)
  if (store.currentProduct?.images?.length > 0) {
    currentImage.value = store.currentProduct.images[0]
  }
  await store.fetchComments(productId)
})

function formatDate(dateStr: string | undefined): string {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function canDelete(comment: any): boolean {
  if (!authStore.isLoggedIn) return false
  if (comment.user_id === authStore.user?.id) return true
  if (store.currentProduct?.seller_id === authStore.user?.id) return true
  return false
}

async function handleSubmitComment() {
  if (!commentContent.value.trim()) return
  commentSending.value = true
  try {
    await store.addComment(store.currentProduct!.id, commentContent.value.trim())
    commentContent.value = ''
    ElMessage.success('评论发表成功')
  } catch {
    // interceptor handles
  } finally {
    commentSending.value = false
  }
}

async function handleDeleteComment(commentId: number) {
  try {
    await ElMessageBox.confirm('确定要删除这条评论吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await store.removeComment(commentId)
    ElMessage.success('评论已删除')
  } catch {
    // user cancelled or error
  }
}

async function handleFavorite() {
  if (!authStore.isLoggedIn) { ElMessage.warning('请先登录'); return }
  await store.toggleFavorite(store.currentProduct!.id)
}

async function handleLike() {
  if (!authStore.isLoggedIn) { ElMessage.warning('请先登录'); return }
  await store.toggleLike(store.currentProduct!.id)
}

const contacting = ref(false)

async function handleContactSeller() {
  contacting.value = true
  try {
    const { useChatStore } = await import('@/stores/chat')
    const chatStore = useChatStore()
    const convId = await chatStore.startConversation(store.currentProduct!.id)
    router.push(`/chat/${convId}`)
  } catch {
    // handled by interceptor
  } finally {
    contacting.value = false
  }
}
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: var(--spacing-lg) auto;
  padding: 0 var(--spacing-lg);
}

.detail-layout {
  display: flex;
  gap: var(--spacing-xl);
}

.gallery-section {
  flex: 0 0 480px;
}

.main-image {
  width: 480px;
  height: 480px;
  border-radius: var(--radius-sm);
  overflow: hidden;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  color: var(--color-muted);
  font-size: 16px;
}

.thumbnail-list {
  display: flex;
  gap: var(--spacing-sm);
  margin-top: var(--spacing-md);
}

.thumbnail-list img {
  width: 72px;
  height: 72px;
  object-fit: cover;
  border-radius: 4px;
  cursor: pointer;
  border: 2px solid transparent;
  transition: border-color 0.2s;
}

.thumbnail-list img.active {
  border-color: var(--color-primary);
}

.thumbnail-list img:hover {
  border-color: var(--color-primary-light);
}

.info-section {
  flex: 1;
  min-width: 0;
}

.product-title {
  font-family: 'Poppins', sans-serif;
  font-size: 24px;
  font-weight: 600;
  margin: 0 0 var(--spacing-md) 0;
  color: var(--color-foreground);
}

.price-box {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
}

.price {
  font-size: 28px;
  color: var(--color-destructive);
  font-weight: bold;
  font-variant-numeric: tabular-nums;
}

.meta-row {
  display: flex;
  gap: var(--spacing-sm);
}

.description h3 {
  font-size: 16px;
  margin: 0 0 var(--spacing-sm) 0;
  color: var(--color-foreground);
}

.description p {
  color: var(--color-muted);
  line-height: 1.8;
  white-space: pre-wrap;
  margin: 0;
}

.seller-card {
  padding: var(--spacing-md);
  background: var(--color-primary-bg);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-primary-border);
}

.seller-link {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  text-decoration: none;
  color: inherit;
}

.seller-info {
  display: flex;
  flex-direction: column;
}

.seller-name {
  font-size: 15px;
  font-weight: 500;
  color: var(--color-foreground);
}

.seller-username {
  font-size: 13px;
  color: var(--color-muted);
  margin-top: 2px;
}

.action-buttons {
  display: flex;
  gap: var(--spacing-md);
  margin-top: var(--spacing-md);
}

.publish-time {
  margin-top: var(--spacing-md);
  color: var(--color-muted);
  font-size: 13px;
}

.comment-section {
  margin-top: 0;
}
.comment-section h3 {
  font-size: 16px;
  margin: 0 0 var(--spacing-md);
}
.comment-input {
  margin-bottom: var(--spacing-lg);
}
.comments-list {
  min-height: 60px;
}
.no-comments {
  text-align: center;
  color: var(--color-muted);
  padding: var(--spacing-lg) 0;
}
.comment-item {
  display: flex;
  gap: 10px;
  padding: var(--spacing-md) 0;
  border-bottom: 1px solid var(--el-border-color-light);
  align-items: flex-start;
}
.comment-body {
  flex: 1;
}
.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.comment-username {
  font-weight: 500;
  color: var(--color-foreground);
  font-size: 14px;
}
.comment-time {
  font-size: 12px;
  color: var(--color-muted);
}
.comment-content {
  margin: 0;
  color: var(--color-muted);
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
.comment-pagination {
  margin-top: var(--spacing-md);
  display: flex;
  justify-content: center;
}

/* Responsive */
@media (max-width: 768px) {
  .detail-layout {
    flex-direction: column;
    gap: var(--spacing-lg);
  }

  .gallery-section {
    flex: none;
  }

  .main-image {
    width: 100%;
    height: auto;
    aspect-ratio: 1;
  }

  .product-title {
    font-size: 20px;
  }

  .price {
    font-size: 24px;
  }

  .action-buttons {
    flex-wrap: wrap;
  }

  .container {
    padding: 0 var(--spacing-md);
  }
}
</style>
