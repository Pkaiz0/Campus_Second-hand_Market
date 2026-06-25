<template>
  <div class="publish-page">
    <NavBar @go-home="router.push('/')" />

    <el-main class="publish-main">
      <div class="publish-container">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-position="top"
          size="large"
          class="publish-form"
        >
          <!-- 图片上传区域 -->
          <div class="upload-section">
            <div class="upload-header">
              <span class="upload-title">商品图片</span>
              <span class="upload-count">{{ imagePreviews.length }}/6</span>
            </div>

            <div class="upload-grid">
              <!-- 上传按钮（左边） -->
              <div v-if="imagePreviews.length < 6" class="upload-item upload-trigger" @click="triggerUpload">
                <div class="trigger-content">
                  <div class="trigger-icon">
                    <el-icon :size="28"><Plus /></el-icon>
                  </div>
                  <span class="trigger-text">添加图片</span>
                </div>
              </div>

              <!-- 已选择的图片 -->
              <div
                v-for="(url, index) in imagePreviews"
                :key="index"
                class="upload-item uploaded"
              >
                <img :src="url" class="upload-preview" />
                <div class="upload-actions">
                  <span v-if="index === 0" class="cover-tag">封面</span>
                  <div class="delete-btn" @click="removeImage(index)">
                    <el-icon :size="14"><Close /></el-icon>
                  </div>
                </div>
              </div>
            </div>

            <input
              ref="fileInputRef"
              type="file"
              accept="image/*"
              multiple
              hidden
              @change="onFileSelected"
            />

            <p class="upload-tip">支持 jpg/png/webp，最多 6 张，首张为封面</p>

            <!-- AI 帮我填写 -->
            <el-button
              v-if="imagePreviews.length > 0"
              class="ai-btn"
              :loading="aiLoading"
              @click="showAiDialog = true"
            >
              <el-icon v-if="!aiLoading"><MagicStick /></el-icon>
              {{ aiLoading ? 'AI 分析中...' : '✨ AI 帮我填写' }}
            </el-button>
          </div>

          <!-- 基本信息 -->
          <div class="form-section">
            <el-form-item label="商品标题" prop="title">
              <el-input
                v-model="form.title"
                placeholder="请输入商品标题"
                maxlength="50"
                show-word-limit
              />
            </el-form-item>

            <el-form-item label="商品描述" prop="description">
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="4"
                placeholder="请详细描述商品的品牌、型号、购买时间、使用情况等"
                maxlength="500"
                show-word-limit
              />
            </el-form-item>
          </div>

          <!-- 价格和分类 -->
          <div class="form-section">
            <div class="form-row">
              <el-form-item label="售价" prop="price" class="form-col">
                <el-input
                  v-model.number="form.price"
                  placeholder="0.00"
                  type="number"
                  min="0"
                  step="0.01"
                >
                  <template #prefix>¥</template>
                </el-input>
              </el-form-item>

              <el-form-item label="商品分类" prop="category" class="form-col">
                <el-select v-model="form.category" placeholder="选择分类" style="width: 100%">
                  <el-option
                    v-for="cat in categories"
                    :key="cat.value"
                    :label="cat.label"
                    :value="cat.value"
                  />
                </el-select>
              </el-form-item>
            </div>

            <div class="form-row">
              <el-form-item label="成色" prop="condition" class="form-col">
                <el-select v-model="form.condition" placeholder="选择成色" style="width: 100%">
                  <el-option
                    v-for="cond in conditions"
                    :key="cond.value"
                    :label="cond.label"
                    :value="cond.value"
                  />
                </el-select>
              </el-form-item>
            </div>
          </div>

          <!-- 提交按钮 -->
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            class="submit-btn"
            @click="handleSubmit"
          >
            {{ loading ? '发布中...' : '发布商品' }}
          </el-button>
        </el-form>
      </div>
    </el-main>

    <!-- AI 智能填写弹窗 -->
    <el-dialog
      v-model="showAiDialog"
      title="AI 智能填写"
      width="420px"
      :close-on-click-modal="false"
    >
      <div class="ai-dialog-content">
        <p class="ai-dialog-desc">上传图片后，AI 会自动识别商品并填写信息。你可以输入商品名称让识别更准确。</p>
        <el-input
          v-model="aiHint"
          placeholder="例如：iPhone 15 Pro Max、AirPods Pro（可选）"
          clearable
          size="large"
        />
      </div>
      <template #footer>
        <el-button @click="showAiDialog = false">取消</el-button>
        <el-button type="primary" :loading="aiLoading" @click="handleAiSuggest">
          {{ aiLoading ? '分析中...' : '开始识别' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import type { FormInstance } from 'element-plus'
import { Plus, Close, MagicStick } from '@element-plus/icons-vue'
import NavBar from '@/components/NavBar.vue'
import { createProduct, uploadProductImage } from '@/api/product'
import { suggestProduct } from '@/api/ai'

const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)
const aiLoading = ref(false)
const showAiDialog = ref(false)
const aiHint = ref('')
const fileInputRef = ref<HTMLInputElement>()

const categories = [
  { value: '数码', label: '数码' },
  { value: '教材', label: '教材' },
  { value: '服饰', label: '服饰' },
  { value: '宿舍用品', label: '宿舍用品' },
  { value: '运动', label: '运动' },
  { value: '美妆', label: '美妆' },
  { value: '其他', label: '其他' },
]

const conditions = [
  { value: '全新', label: '全新' },
  { value: '几乎全新', label: '几乎全新' },
  { value: '轻微使用痕迹', label: '轻微使用' },
  { value: '明显使用痕迹', label: '明显使用' },
]

const form = reactive({
  title: '',
  description: '',
  price: null as number | null,
  category: '',
  condition: '',
})
const imageFiles = ref<File[]>([])
const imagePreviews = ref<string[]>([])

const rules = {
  title: [{ required: true, message: '请输入商品标题', trigger: 'blur' }],
  description: [{ required: true, message: '请输入商品描述', trigger: 'blur' }],
  price: [
    { required: true, message: '请输入售价', trigger: 'blur' },
    { type: 'number', min: 0.01, message: '价格必须大于0', trigger: 'blur' }
  ],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  condition: [{ required: true, message: '请选择成色', trigger: 'change' }],
}

function triggerUpload() {
  fileInputRef.value?.click()
}

function onFileSelected(e: Event) {
  const input = e.target as HTMLInputElement
  if (!input.files) return
  for (let i = 0; i < input.files.length; i++) {
    if (imagePreviews.value.length >= 6) {
      ElMessage.warning('最多上传 6 张图片')
      break
    }
    const file = input.files[i]
    if (!file.type.startsWith('image/')) continue
    if (file.size > 5 * 1024 * 1024) {
      ElMessage.warning('图片大小不能超过 5MB')
      continue
    }
    imagePreviews.value.push(URL.createObjectURL(file))
    imageFiles.value.push(file)
  }
  input.value = ''
}

function removeImage(index: number) {
  URL.revokeObjectURL(imagePreviews.value[index])
  imagePreviews.value.splice(index, 1)
  imageFiles.value.splice(index, 1)
}

async function handleAiSuggest() {
  if (imageFiles.value.length === 0) {
    ElMessage.warning('请先上传图片')
    return
  }
  showAiDialog.value = false
  aiLoading.value = true
  try {
    // 将图片转为 base64
    const file = imageFiles.value[0]
    const base64 = await new Promise<string>((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => resolve(reader.result as string)
      reader.onerror = reject
      reader.readAsDataURL(file)
    })

    // 调用 AI 分析（带文字提示）
    const aiRes = await suggestProduct(base64, aiHint.value)
    const data = aiRes.data

    // 填充表单
    if (data.title) form.title = data.title
    if (data.description) form.description = data.description
    if (data.category) form.category = data.category
    if (data.condition) form.condition = data.condition

    ElMessage.success('AI 已帮你填写完成，请检查并修改')
  } catch (err: any) {
    ElMessage.error(err.message || 'AI 分析失败，请手动填写')
  } finally {
    aiLoading.value = false
  }
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  if (imageFiles.value.length === 0) {
    ElMessage.warning('请至少上传一张图片')
    return
  }
  loading.value = true
  try {
    // 1. 创建商品
    const res = await createProduct({
      title: form.title,
      description: form.description,
      price: form.price!,
      category: form.category,
      condition: form.condition,
    })
    const productId = res.data.id

    // 2. 逐张上传图片
    for (const file of imageFiles.value) {
      await uploadProductImage(productId, file)
    }

    ElMessage.success('发布成功！')
    router.push('/')
  } catch (err: any) {
    ElMessage.error(err.message || '发布失败')
  } finally {
    loading.value = false
  }
}

</script>

<style scoped>
.publish-page {
  min-height: 100vh;
  background: #F5F5F5;
}

.publish-main {
  padding: 20px 16px 60px;
}

.publish-container {
  max-width: 680px;
  margin: 0 auto;
}

/* 表单卡片 */
.publish-form {
  background: white;
  border-radius: 12px;
  padding: 24px;
}

/* ── 图片上传区域 ── */
.upload-section {
  margin-bottom: 28px;
}

.upload-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.upload-title {
  font-size: 16px;
  font-weight: 600;
  color: #1A1A1A;
}

.upload-count {
  font-size: 13px;
  color: #999;
}

.upload-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.upload-item {
  position: relative;
  aspect-ratio: 1;
  border-radius: 10px;
  overflow: hidden;
}

/* 已上传图片 */
.uploaded {
  background: #000;
}

.upload-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.upload-actions {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 6px;
  pointer-events: none;
}

.cover-tag {
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  pointer-events: none;
}

.delete-btn {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.5);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  pointer-events: auto;
  transition: all 0.2s;
  margin-left: auto;
}

.delete-btn:hover {
  background: rgba(220, 38, 38, 0.9);
}

/* 上传触发器 */
.upload-trigger {
  border: 2px dashed #E5E5E5;
  background: #FAFAFA;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-trigger:hover {
  border-color: #F97316;
  background: #FFF7ED;
}

.upload-dragger {
  width: 100%;
  height: 100%;
}

.upload-dragger :deep(.el-upload) {
  width: 100%;
  height: 100%;
}

.trigger-content {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.trigger-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #F0F0F0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  transition: all 0.2s;
}

.upload-trigger:hover .trigger-icon {
  background: #FED7AA;
  color: #F97316;
}

.trigger-text {
  font-size: 13px;
  color: #999;
}

.upload-trigger:hover .trigger-text {
  color: #F97316;
}

.upload-tip {
  font-size: 12px;
  color: #BBB;
  margin: 10px 0 0;
}

.ai-btn {
  margin-top: 12px;
  width: 100%;
  height: 40px;
  border-radius: 8px;
  border: 1px solid #F97316;
  color: #F97316;
  background: #FFF7ED;
  font-weight: 600;
  font-size: 14px;
  transition: all 0.2s;
}

.ai-btn:hover {
  background: #FED7AA;
  border-color: #F97316;
  color: #EA580C;
}

.ai-dialog-desc {
  font-size: 14px;
  color: #666;
  margin: 0 0 16px;
  line-height: 1.5;
}

.ai-dialog-content {
  padding: 8px 0;
}

/* ── 表单区域 ── */
.form-section {
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #F0F0F0;
}

.form-section:last-of-type {
  border-bottom: none;
  margin-bottom: 20px;
  padding-bottom: 0;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-col {
  margin-bottom: 4px;
}

/* 表单项间距，防止错误提示重叠 */
.publish-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.publish-form :deep(.el-form-item__error) {
  padding-top: 2px;
}

/* 表单标签 */
.publish-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: #333;
}

/* 输入框圆角 */
.publish-form :deep(.el-input__wrapper),
.publish-form :deep(.el-textarea__inner) {
  border-radius: 8px;
}

/* 价格输入框 */
.publish-form :deep(.el-input__prefix) {
  color: #F97316;
  font-weight: 700;
  font-size: 16px;
}

/* ── 提交按钮 ── */
.submit-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 10px;
  background: linear-gradient(135deg, #F97316 0%, #FB923C 100%);
  border: none;
  margin-top: 8px;
}

.submit-btn:hover {
  background: linear-gradient(135deg, #EA580C 0%, #F97316 100%);
}

/* 响应式 */
@media (max-width: 640px) {
  .publish-form {
    padding: 16px;
  }

  .upload-grid {
    gap: 8px;
  }

  .form-row {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
