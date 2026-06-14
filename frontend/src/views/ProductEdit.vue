<template>
  <div class="edit-page">
    <NavBar />
    <el-main>
      <div class="container" v-loading="loading">
        <!-- Product exists -->
        <el-card v-if="product">
          <template #header>
            <div class="card-header">
              <h2>编辑商品</h2>
              <el-button
                type="danger"
                @click="handleDelete"
                :loading="deleting"
                :disabled="product.status === '已售出'"
              >
                删除商品
              </el-button>
            </div>
          </template>

          <!-- Edit Form -->
          <el-form :model="form" label-position="top">
            <el-form-item label="商品标题">
              <el-input
                v-model="form.title"
                maxlength="100"
                show-word-limit
              />
            </el-form-item>
            <el-form-item label="商品描述">
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="5"
                maxlength="2000"
                show-word-limit
              />
            </el-form-item>
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="价格">
                  <el-input-number
                    v-model="form.price"
                    :min="0.01"
                    :precision="2"
                    controls-position="right"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="分类">
                  <el-select v-model="form.category" style="width: 100%">
                    <el-option label="数码" value="数码" />
                    <el-option label="教材" value="教材" />
                    <el-option label="服饰" value="服饰" />
                    <el-option label="宿舍用品" value="宿舍用品" />
                    <el-option label="运动" value="运动" />
                    <el-option label="美妆" value="美妆" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="成色">
                  <el-select v-model="form.condition" style="width: 100%">
                    <el-option label="全新" value="全新" />
                    <el-option label="几乎全新" value="几乎全新" />
                    <el-option label="轻微使用痕迹" value="轻微使用痕迹" />
                    <el-option label="明显使用痕迹" value="明显使用痕迹" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item>
              <el-button type="primary" @click="handleSave" :loading="saving">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <!-- Image Management -->
          <div class="image-section" v-if="product.status !== '已售出'">
            <h3>商品图片</h3>
            <div class="image-list">
              <div
                v-for="(img, idx) in (product.images || [])"
                :key="'existing-' + idx"
                class="image-item"
              >
                <img :src="img" alt="product image" />
              </div>
              <div
                v-if="(product.images || []).length < 6"
                class="upload-trigger"
                @click="triggerUpload"
              >
                <el-icon :size="28"><Plus /></el-icon>
                <span>添加</span>
              </div>
              <input
                type="file"
                accept="image/*"
                ref="fileInputRef"
                hidden
                @change="onFileSelected"
              />
            </div>
            <p class="image-hint">已上传 {{ (product.images || []).length }}/6 张</p>
          </div>

          <el-divider />

          <!-- Status Management -->
          <div class="status-section">
            <h3>商品状态管理</h3>
            <div class="status-controls">
              <el-select v-model="currentStatus" style="width: 200px">
                <el-option
                  v-for="s in availableStatuses"
                  :key="s"
                  :label="s"
                  :value="s"
                  :disabled="s === product.status"
                />
              </el-select>
              <el-button
                type="warning"
                @click="handleStatusChange"
                :loading="statusChanging"
                :disabled="currentStatus === product.status"
              >
                变更状态
              </el-button>
            </div>
            <el-alert
              v-if="product.status === '已售出'"
              type="warning"
              title="商品已售出，信息不可再修改"
              :closable="false"
              show-icon
              style="margin-top: 16px"
            />
          </div>
        </el-card>

        <!-- Not found / No permission -->
        <el-result
          v-if="!loading && !product"
          icon="error"
          title="商品不存在或无权编辑"
        >
          <template #extra>
            <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
          </template>
        </el-result>
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'

const route = useRoute()
const router = useRouter()
const store = useProductStore()

const product = computed(() => store.currentProduct)
const loading = ref(true)
const saving = ref(false)
const deleting = ref(false)
const statusChanging = ref(false)
const currentStatus = ref('')
const fileInputRef = ref<HTMLInputElement>()

const form = reactive({
  title: '',
  description: '',
  price: 0,
  category: '',
  condition: '',
})

const availableStatuses = ['在售', '已预定', '已售出', '下架']

onMounted(async () => {
  const productId = Number(route.params.id)
  await store.fetchProductDetail(productId)
  if (store.currentProduct) {
    form.title = store.currentProduct.title
    form.description = store.currentProduct.description
    form.price = store.currentProduct.price
    form.category = store.currentProduct.category
    form.condition = store.currentProduct.condition
    currentStatus.value = store.currentProduct.status
  }
  loading.value = false
})

async function handleSave() {
  saving.value = true
  try {
    await store.editProduct(product.value!.id, {
      title: form.title,
      description: form.description,
      price: form.price,
      category: form.category,
      condition: form.condition,
    })
    ElMessage.success('商品信息已更新')
  } catch {
    // 错误已在拦截器处理
  } finally {
    saving.value = false
  }
}

function triggerUpload() {
  fileInputRef.value?.click()
}

async function onFileSelected(e: Event) {
  const input = e.target as HTMLInputElement
  if (!input.files || input.files.length === 0) return
  const file = input.files[0]
  input.value = ''

  const currentCount = (product.value?.images || []).length
  if (currentCount >= 6) {
    ElMessage.warning('最多 6 张图片')
    return
  }

  try {
    await store.uploadImage(product.value!.id, file)
    ElMessage.success('图片上传成功')
    // 刷新详情以获取最新 images
    await store.fetchProductDetail(product.value!.id)
  } catch {
    ElMessage.error('图片上传失败')
  }
}

async function handleStatusChange() {
  statusChanging.value = true
  try {
    await store.changeStatus(product.value!.id, currentStatus.value)
    ElMessage.success('商品状态已变更')
  } catch {
    // 错误已在拦截器处理
  } finally {
    statusChanging.value = false
  }
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm(
      '删除后无法恢复，评论、收藏、点赞数据也将一并删除。确定要删除吗？',
      '确认删除',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
    )
  } catch {
    return
  }

  deleting.value = true
  try {
    await store.removeProduct(product.value!.id)
    ElMessage.success('商品已删除')
    router.push('/')
  } catch {
    // 错误已在拦截器处理
  } finally {
    deleting.value = false
  }
}
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 24px auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
}

.status-section h3,
.image-section h3 {
  margin: 0 0 12px;
}

.image-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.image-item {
  width: 100px;
  height: 100px;
  border-radius: 4px;
  overflow: hidden;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.upload-trigger {
  width: 100px;
  height: 100px;
  border: 2px dashed #c0c4cc;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #c0c4cc;
  transition: border-color 0.3s;
}

.upload-trigger:hover {
  border-color: #409eff;
}

.image-hint {
  margin-top: 8px;
  font-size: 13px;
  color: #909399;
}

.status-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}
</style>
