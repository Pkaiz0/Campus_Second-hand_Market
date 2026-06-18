<template>
  <div class="publish-page">
    <NavBar />
    <el-main>
      <div class="container">
        <el-card>
          <template #header>
            <h2>发布商品</h2>
          </template>

          <el-form
            :model="form"
            :rules="rules"
            ref="formRef"
            label-position="top"
          >
            <!-- Title -->
            <el-form-item label="商品标题" prop="title">
              <el-input
                v-model="form.title"
                maxlength="100"
                show-word-limit
                placeholder="请输入商品标题"
              />
            </el-form-item>

            <!-- Description -->
            <el-form-item label="商品描述" prop="description">
              <el-input
                type="textarea"
                :rows="5"
                v-model="form.description"
                maxlength="2000"
                show-word-limit
                placeholder="请详细描述商品的使用情况、购买时间等信息"
              />
            </el-form-item>

            <!-- Price + Category + Condition row -->
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="价格" prop="price">
                  <el-input-number
                    v-model="form.price"
                    :min="0.01"
                    :precision="2"
                    controls-position="right"
                    placeholder="请输入价格"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="分类" prop="category">
                  <el-select
                    v-model="form.category"
                    placeholder="请选择分类"
                    style="width: 100%"
                  >
                    <el-option label="数码" value="数码" />
                    <el-option label="教材" value="教材" />
                    <el-option label="服饰" value="服饰" />
                    <el-option label="宿舍用品" value="宿舍用品" />
                    <el-option label="运动" value="运动" />
                    <el-option label="美妆" value="美妆" />
                    <el-option label="其他" value="其他" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="成色" prop="condition">
                  <el-select
                    v-model="form.condition"
                    placeholder="请选择成色"
                    style="width: 100%"
                  >
                    <el-option label="全新" value="全新" />
                    <el-option label="几乎全新" value="几乎全新" />
                    <el-option label="轻微使用痕迹" value="轻微使用痕迹" />
                    <el-option label="明显使用痕迹" value="明显使用痕迹" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <!-- Image Upload (always visible) -->
            <el-form-item label="商品图片">
              <div class="upload-hint-text">支持 jpg/png/webp，最多 6 张，首张为封面</div>
              <div class="image-upload-area">
                <div
                  v-for="(preview, idx) in imagePreviews"
                  :key="idx"
                  class="image-preview-item"
                >
                  <img :src="preview" alt="preview" />
                  <div class="upload-status">
                    <el-icon v-if="uploadedIdx.has(idx)" class="check-icon"><Check /></el-icon>
                    <el-icon v-else class="loading-icon"><Loading /></el-icon>
                  </div>
                  <el-button
                    class="remove-btn"
                    type="danger"
                    circle
                    size="small"
                    @click="removeImage(idx)"
                  >
                    <el-icon><Close /></el-icon>
                  </el-button>
                </div>
                <div
                  v-if="imagePreviews.length < 6"
                  class="upload-trigger"
                  @click="triggerUpload"
                >
                  <el-icon :size="32"><Plus /></el-icon>
                  <span>添加图片</span>
                </div>
                <input
                  type="file"
                  accept="image/*"
                  ref="fileInputRef"
                  hidden
                  multiple
                  @change="onFileSelected"
                />
              </div>
              <p class="upload-hint">已选择 {{ imagePreviews.length }}/6 张（发布后自动上传）</p>
            </el-form-item>

            <!-- Submit -->
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="creating"
                @click="handlePublish"
              >
                发布商品
              </el-button>
              <el-button size="large" @click="$router.push('/')">
                取消
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </el-main>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Close, Check, Loading } from '@element-plus/icons-vue'
import { useProductStore } from '@/stores/product'
import NavBar from '@/components/NavBar.vue'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const store = useProductStore()
const formRef = ref<FormInstance>()
const creating = ref(false)
const imagePreviews = ref<string[]>([])
const pendingFiles = ref<File[]>([])
const fileInputRef = ref<HTMLInputElement>()
const uploadedIdx = ref(new Set<number>())

const form = reactive({
  title: '',
  description: '',
  price: undefined as number | undefined,
  category: '',
  condition: '',
})

const rules: FormRules = {
  title: [
    { required: true, message: '请输入商品标题', trigger: 'blur' },
    { min: 1, max: 100, message: '标题长度 1-100', trigger: 'blur' },
  ],
  description: [{ required: true, message: '请输入商品描述', trigger: 'blur' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  condition: [{ required: true, message: '请选择成色', trigger: 'change' }],
}

async function handlePublish() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  creating.value = true
  try {
    // 1. 创建商品
    const product = await store.publishProduct({
      title: form.title,
      description: form.description,
      price: form.price!,
      category: form.category,
      condition: form.condition,
    })

    // 2. 上传已选择的图片
    for (let i = 0; i < pendingFiles.value.length; i++) {
      try {
        await store.uploadImage(product.id, pendingFiles.value[i])
        uploadedIdx.value.add(i)
      } catch {
        ElMessage.warning(`第 ${i + 1} 张图片上传失败`)
      }
    }

    ElMessage.success('商品发布成功！')
    router.push(`/product/${product.id}`)
  } catch {
    // handled by interceptor
  } finally {
    creating.value = false
  }
}

function triggerUpload() {
  fileInputRef.value?.click()
}

function onFileSelected(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files) {
    for (let i = 0; i < input.files.length; i++) {
      const file = input.files[i]
      if (imagePreviews.value.length >= 6) {
        ElMessage.warning('最多上传 6 张图片')
        break
      }
      // 校验类型
      if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
        ElMessage.warning(`不支持的文件类型: ${file.name}`)
        continue
      }
      imagePreviews.value.push(URL.createObjectURL(file))
      pendingFiles.value.push(file)
    }
    input.value = ''
  }
}

function removeImage(idx: number) {
  imagePreviews.value.splice(idx, 1)
  pendingFiles.value.splice(idx, 1)
  // 重建 uploadedIdx
  const next = new Set<number>()
  uploadedIdx.value.forEach((i) => {
    if (i < idx) next.add(i)
    else if (i > idx) next.add(i - 1)
  })
  uploadedIdx.value = next
}
</script>

<style scoped>
.publish-page {
  min-height: 100vh;
}

.container {
  max-width: 800px;
  margin: 24px auto;
}

.container h2 {
  margin: 0;
  font-size: 20px;
}

.image-upload-area {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.image-preview-item {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 4px;
  overflow: hidden;
}

.image-preview-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.remove-btn {
  position: absolute;
  top: 4px;
  right: 4px;
}

.upload-status {
  position: absolute;
  top: 4px;
  left: 4px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}

.check-icon {
  color: #67c23a;
  font-size: 14px;
}

.loading-icon {
  color: #e6a23c;
  font-size: 14px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.upload-trigger {
  width: 120px;
  height: 120px;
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

.upload-hint {
  margin-top: 8px;
  font-size: 13px;
  color: #909399;
}
</style>
