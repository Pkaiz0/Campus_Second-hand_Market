<template>
  <Teleport to="body">
    <!-- 遮罩 -->
    <Transition name="fade">
      <div v-if="visible || showDetail" class="finder-overlay" @click="visible = false; showDetail = false"></div>
    </Transition>

    <!-- 对话弹窗 -->
    <Transition name="scale-up">
      <div v-if="visible" class="finder-modal" :class="{ 'behind-detail': showDetail }" @wheel.stop>
        <!-- 标题栏 -->
        <div class="finder-header">
          <div class="finder-title">
            <span class="finder-icon">🔍</span>
            <span>寻物小助手</span>
          </div>
          <div class="finder-close" @click="visible = false">
            <el-icon :size="18"><Close /></el-icon>
          </div>
        </div>

        <!-- 消息列表 -->
        <div class="message-list" ref="messageListRef">
          <!-- 欢迎消息 -->
          <div class="message ai">
            <div class="message-bubble">
              你好{{ userName }}！我是寻物小助手 🔍<br/>
              我可以帮你找商品、解答问题，也可以陪你聊天哦～<br/><br/>
              试试告诉我：<br/>
              • "有没有500块以内的二手耳机"<br/>
              • "帮我推荐一些教材"<br/>
              • "今天心情不好"
            </div>
          </div>

          <!-- 聊天消息 -->
          <div
            v-for="(msg, index) in messages"
            :key="index"
            class="message"
            :class="msg.role"
          >
            <div class="message-bubble">
              <div v-if="msg.role === 'ai'" v-html="msg.content"></div>
              <div v-else>{{ msg.content }}</div>
            </div>
          </div>

          <!-- 加载中 -->
          <div v-if="loading" class="message ai">
            <div class="message-bubble loading-bubble">
              <span class="dot-typing"></span>
            </div>
          </div>
        </div>

        <!-- 商品结果 -->
        <div v-if="latestProducts.length > 0" class="product-results">
          <div
            v-for="p in latestProducts"
            :key="p.id"
            class="product-item"
            @click="goToProduct(p.id)"
          >
            <div class="product-cover">
              <img v-if="getCover(p)" :src="getCover(p)" alt="" />
              <div v-else class="no-cover">
                <el-icon :size="20"><Picture /></el-icon>
              </div>
            </div>
            <div class="product-info">
              <div class="product-title">{{ p.title }}</div>
              <div class="product-meta">
                <span class="product-price">¥{{ p.price?.toFixed(2) }}</span>
                <span class="product-tag">{{ p.category }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 输入框 -->
        <div class="input-area">
          <el-input
            v-model="inputText"
            placeholder="描述你想找的商品或随便聊聊..."
            :disabled="loading"
            @keydown.enter.exact.prevent="sendMessage"
            clearable
          >
            <template #append>
              <el-button :icon="Promotion" @click="sendMessage" :loading="loading" />
            </template>
          </el-input>
        </div>
      </div>
    </Transition>

    <!-- 商品详情弹窗 -->
    <Transition name="scale-up">
      <div v-if="showDetail" class="detail-modal" @wheel.stop>
        <div class="detail-header">
          <div class="detail-back" @click="showDetail = false">
            <el-icon :size="18"><ArrowLeft /></el-icon>
            <span>返回</span>
          </div>
          <span class="detail-title">商品详情</span>
          <div style="width: 60px"></div>
        </div>

        <div class="detail-body" v-if="detailProduct">
          <!-- 图片轮播 -->
          <div class="detail-images" v-if="detailImages.length > 0">
            <img :src="detailImages[detailImageIndex]" alt="" class="detail-main-img" />
            <!-- 左右箭头 -->
            <div v-if="detailImages.length > 1" class="img-arrow img-arrow-left" @click="prevImage">
              <el-icon :size="20"><ArrowLeft /></el-icon>
            </div>
            <div v-if="detailImages.length > 1" class="img-arrow img-arrow-right" @click="nextImage">
              <el-icon :size="20"><ArrowRight /></el-icon>
            </div>
            <!-- 指示点 -->
            <div v-if="detailImages.length > 1" class="detail-img-dots">
              <span
                v-for="(_, i) in detailImages"
                :key="i"
                class="dot"
                :class="{ active: i === detailImageIndex }"
                @click="detailImageIndex = i"
              ></span>
            </div>
          </div>

          <!-- 价格 -->
          <div class="detail-price-row">
            <span class="detail-price">¥{{ Number(detailProduct.price).toFixed(2) }}</span>
            <el-tag size="small" type="info">{{ detailProduct.condition }}</el-tag>
          </div>

          <!-- 标题和描述 -->
          <h2 class="detail-name">{{ detailProduct.title }}</h2>
          <p class="detail-desc">{{ detailProduct.description }}</p>

          <!-- 标签 -->
          <div class="detail-tags">
            <el-tag size="small">{{ detailProduct.category }}</el-tag>
            <el-tag size="small" v-if="detailProduct.status !== '在售'" :type="detailProduct.status === '已售出' ? 'danger' : 'warning'">
              {{ detailProduct.status }}
            </el-tag>
          </div>

          <!-- 卖家信息 -->
          <div class="detail-seller" v-if="detailProduct.seller">
            <el-avatar :size="36" :src="detailProduct.seller.avatar_url">
              {{ detailProduct.seller.nickname?.charAt(0) || detailProduct.seller.username?.charAt(0) }}
            </el-avatar>
            <div class="seller-info">
              <span class="seller-name">{{ detailProduct.seller.nickname || detailProduct.seller.username }}</span>
              <span class="seller-label">卖家</span>
            </div>
            <!-- 联系卖家按钮（非自己的商品才显示） -->
            <el-button
              v-if="!isMyProduct"
              type="primary"
              size="small"
              class="contact-btn"
              @click="contactSeller"
            >
              联系卖家
            </el-button>
          </div>

          <!-- 统计 -->
          <div class="detail-stats">
            <span>👁 {{ detailProduct.view_count || 0 }} 浏览</span>
            <span>❤️ {{ detailProduct.favorite_count || 0 }} 收藏</span>
            <span>👍 {{ detailProduct.like_count || 0 }} 点赞</span>
          </div>
        </div>

        <div v-else class="detail-loading">
          <el-icon class="is-loading" :size="24"><Loading /></el-icon>
          <span>加载中...</span>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onUnmounted } from 'vue'
import { Promotion, Picture, Close, ArrowLeft, ArrowRight, Loading } from '@element-plus/icons-vue'
import { searchProducts } from '@/api/ai'
import { getProductDetail } from '@/api/product'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const userName = computed(() => {
  const name = authStore.user?.nickname || authStore.user?.username
  return name ? `，${name}` : ''
})

const props = defineProps<{ modelValue: boolean }>()
const emit = defineEmits<{ 'update:modelValue': [value: boolean] }>()

const visible = ref(false)
const inputText = ref('')
const loading = ref(false)
const messages = ref<{ role: 'user' | 'ai'; content: string }[]>([])
const latestProducts = ref<any[]>([])
const messageListRef = ref<HTMLElement>()

// 商品详情弹窗
const showDetail = ref(false)
const detailProduct = ref<any>(null)
const detailImages = ref<string[]>([])
const detailImageIndex = ref(0)

// 判断是否是自己的商品
const isMyProduct = computed(() => {
  if (!detailProduct.value || !authStore.user) return false
  return detailProduct.value.seller_id === authStore.user.id
})

watch(() => props.modelValue, (val) => { visible.value = val })
watch(visible, (val) => {
  emit('update:modelValue', val)
  document.body.style.overflow = val ? 'hidden' : ''
})
watch(showDetail, (val) => {
  document.body.style.overflow = val ? 'hidden' : ''
})

onUnmounted(() => {
  document.body.style.overflow = ''
})

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  latestProducts.value = []
  scrollToBottom()

  loading.value = true
  try {
    const history = messages.value.slice(-6).map(m => ({
      role: m.role === 'user' ? 'user' : 'assistant',
      content: m.content,
    }))

    const res = await searchProducts(text, history)
    const data = res.data

    messages.value.push({ role: 'ai', content: data.reply })
    latestProducts.value = data.products || []
    scrollToBottom()
  } catch {
    messages.value.push({ role: 'ai', content: '抱歉，出了点问题，请稍后再试。' })
    scrollToBottom()
  } finally {
    loading.value = false
  }
}

function getCover(product: any) {
  if (!product.images) return null
  const images = Array.isArray(product.images) ? product.images : []
  return images[0] || null
}

async function goToProduct(id: number) {
  showDetail.value = true
  detailProduct.value = null
  detailImageIndex.value = 0
  try {
    const res = await getProductDetail(id)
    const product = res.data
    detailProduct.value = product
    detailImages.value = Array.isArray(product.images) ? product.images : []
  } catch (err) {
    console.error('加载商品详情失败:', err)
    detailProduct.value = null
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

function prevImage() {
  if (detailImageIndex.value > 0) {
    detailImageIndex.value--
  } else {
    detailImageIndex.value = detailImages.value.length - 1
  }
}

function nextImage() {
  if (detailImageIndex.value < detailImages.value.length - 1) {
    detailImageIndex.value++
  } else {
    detailImageIndex.value = 0
  }
}

function contactSeller() {
  if (!detailProduct.value) return
  showDetail.value = false
  visible.value = false
  const sellerId = detailProduct.value.seller_id
  window.location.href = `/user/${sellerId}`
}
</script>

<style scoped>
/* 遮罩 */
.finder-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  z-index: 2000;
}

/* 对话弹窗 */
.finder-modal {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 460px;
  height: 600px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  z-index: 2001;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: z-index 0s;
}

.finder-modal.behind-detail {
  z-index: 2000;
}

/* 动画：从小变大 */
.scale-up-enter-active {
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

.scale-up-leave-active {
  transition: all 0.2s ease-in;
}

.scale-up-enter-from {
  opacity: 0;
  transform: translate(-50%, -50%) scale(0.5);
}

.scale-up-leave-to {
  opacity: 0;
  transform: translate(-50%, -50%) scale(0.8);
}

/* 遮罩动画 */
.fade-enter-active {
  transition: opacity 0.3s ease;
}

.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 标题栏 */
.finder-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid #F0F0F0;
  background: linear-gradient(135deg, #FFF7ED 0%, #FFFBEB 100%);
}

.finder-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 700;
  color: #1A1A1A;
}

.finder-icon {
  font-size: 20px;
}

.finder-close {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #999;
  transition: all 0.2s;
}

.finder-close:hover {
  background: rgba(0, 0, 0, 0.06);
  color: #333;
}

/* 消息列表 */
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message {
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message-bubble {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}

.message.ai .message-bubble {
  background: #F5F5F5;
  color: #333;
  border-bottom-left-radius: 4px;
}

.message.user .message-bubble {
  background: #F97316;
  color: #fff;
  border-bottom-right-radius: 4px;
}

/* 加载动画 */
.loading-bubble {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 12px 16px;
}

.dot-typing {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #999;
  animation: dot-typing 1.2s infinite;
}

@keyframes dot-typing {
  0%, 60%, 100% { opacity: 0.3; transform: scale(0.8); }
  30% { opacity: 1; transform: scale(1); }
}

/* 商品结果 */
.product-results {
  padding: 0 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-top: 1px solid #F0F0F0;
  padding-top: 12px;
  max-height: 180px;
  overflow-y: auto;
}

.product-item {
  display: flex;
  gap: 10px;
  padding: 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
}

.product-item:hover {
  background: #FFF7ED;
}

.product-cover {
  width: 56px;
  height: 56px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
  background: #F5F5F5;
}

.product-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-cover {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #CCC;
}

.product-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.product-title {
  font-size: 13px;
  font-weight: 600;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}

.product-price {
  font-size: 14px;
  font-weight: 700;
  color: #FF4D4F;
}

.product-tag {
  font-size: 11px;
  color: #999;
  background: #F5F5F5;
  padding: 1px 6px;
  border-radius: 4px;
}

/* 输入框 */
.input-area {
  padding: 12px 16px;
  border-top: 1px solid #F0F0F0;
}

.input-area :deep(.el-input-group__append) {
  background: #F97316;
  border-color: #F97316;
  color: #fff;
}

.input-area :deep(.el-input-group__append:hover) {
  background: #EA580C;
  border-color: #EA580C;
}

/* ── 商品详情弹窗 ── */
.detail-modal {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 460px;
  height: 600px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  z-index: 2002;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid #F0F0F0;
  background: #FAFAFA;
}

.detail-back {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #F97316;
  font-size: 14px;
  font-weight: 500;
}

.detail-back:hover {
  opacity: 0.8;
}

.detail-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.detail-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  -webkit-overflow-scrolling: touch;
}

/* 图片 */
.detail-images {
  position: relative;
  margin-bottom: 16px;
}

.detail-main-img {
  width: 100%;
  height: 280px;
  object-fit: contain;
  border-radius: 10px;
  background: #F5F5F5;
}

.img-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.4);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.img-arrow:hover {
  background: rgba(0, 0, 0, 0.7);
}

.img-arrow-left {
  left: 8px;
}

.img-arrow-right {
  right: 8px;
}

.detail-img-dots {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-top: 10px;
}

.detail-img-dots .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #DDD;
  cursor: pointer;
  transition: all 0.2s;
}

.detail-img-dots .dot.active {
  background: #F97316;
  width: 18px;
  border-radius: 3px;
}

/* 价格 */
.detail-price-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.detail-price {
  font-size: 24px;
  font-weight: 700;
  color: #FF4D4F;
}

/* 标题描述 */
.detail-name {
  font-size: 18px;
  font-weight: 600;
  color: #1A1A1A;
  margin: 0 0 10px;
  line-height: 1.4;
}

.detail-desc {
  font-size: 14px;
  color: #666;
  line-height: 1.7;
  margin: 0 0 14px;
}

/* 标签 */
.detail-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

/* 卖家 */
.detail-seller {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: #F9F9F9;
  border-radius: 10px;
  margin-bottom: 14px;
}

.seller-info {
  display: flex;
  flex-direction: column;
}

.seller-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.seller-label {
  font-size: 12px;
  color: #999;
}

.contact-btn {
  margin-left: auto;
  border-radius: 20px;
}

/* 统计 */
.detail-stats {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #999;
}

/* 加载 */
.detail-loading {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: #999;
}

/* 响应式 */
@media (max-width: 520px) {
  .finder-modal {
    width: calc(100vw - 32px);
    height: calc(100vh - 100px);
  }
}
</style>
