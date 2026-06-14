<template>
  <div class="my-center">
    <NavBar />
    <el-main>
      <div class="container">
        <!-- 用户信息卡片 -->
        <el-card class="profile-card">
          <div class="profile-header">
            <el-avatar :size="80" :src="authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) || authStore.user?.username?.charAt(0) }}
            </el-avatar>
            <div class="profile-info">
              <h2>{{ authStore.user?.nickname || authStore.user?.username }}</h2>
              <p class="username">@{{ authStore.user?.username }}</p>
              <p class="bio">{{ authStore.user?.bio || '这个人很懒，什么都没写...' }}</p>
              <p class="join-date">注册时间：{{ formatDate(authStore.user?.created_at) }}</p>
            </div>
            <el-button type="primary" @click="openEdit">编辑资料</el-button>
          </div>
        </el-card>

        <!-- 快捷入口 -->
        <el-card class="links-card">
          <h3>快捷入口</h3>
          <div class="quick-links">
            <el-button @click="$router.push(`/?seller_id=${authStore.user?.id}`)">我的商品</el-button>
            <el-button @click="$router.push('/me/favorites')">我的收藏</el-button>
            <el-button @click="$router.push('/chat')">我的消息</el-button>
          </div>
        </el-card>
      </div>
    </el-main>

    <!-- 编辑资料弹窗 -->
    <el-dialog v-model="showEditDialog" title="编辑个人资料" width="450px">
      <el-form :model="editForm" label-position="top">
        <el-form-item label="头像">
          <div class="avatar-upload">
            <el-avatar :size="60" :src="avatarPreview || authStore.user?.avatar_url || undefined">
              {{ authStore.user?.nickname?.charAt(0) }}
            </el-avatar>
            <el-button size="small" @click="triggerFileInput">选择图片</el-button>
            <input
              type="file"
              accept="image/*"
              @change="onAvatarChange"
              ref="fileInputRef"
              style="display:none"
            />
            <el-button v-if="selectedFile" size="small" type="primary" @click="uploadNewAvatar" :loading="uploading">
              上传头像
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="editForm.nickname" placeholder="输入昵称" maxlength="50" />
        </el-form-item>
        <el-form-item label="个人简介">
          <el-input
            v-model="editForm.bio"
            type="textarea"
            placeholder="介绍一下自己..."
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveProfile" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { updateProfile, uploadAvatar } from '@/api/user'
import NavBar from '@/components/NavBar.vue'

const authStore = useAuthStore()
const showEditDialog = ref(false)
const saving = ref(false)
const uploading = ref(false)
const selectedFile = ref<File | null>(null)
const avatarPreview = ref('')
const fileInputRef = ref<HTMLInputElement>()

const editForm = reactive({
  nickname: '',
  bio: '',
})

function openEdit() {
  editForm.nickname = authStore.user?.nickname || ''
  editForm.bio = authStore.user?.bio || ''
  selectedFile.value = null
  avatarPreview.value = ''
  showEditDialog.value = true
}

onMounted(async () => {
  await authStore.fetchUser()
})

function formatDate(dateStr: string | undefined) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function triggerFileInput() {
  fileInputRef.value?.click()
}

function onAvatarChange(e: Event) {
  const input = e.target as HTMLInputElement
  if (input.files && input.files[0]) {
    selectedFile.value = input.files[0]
    avatarPreview.value = URL.createObjectURL(input.files[0])
  }
}

async function uploadNewAvatar() {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const res = await uploadAvatar(selectedFile.value)
    authStore.user = res.data
    ElMessage.success('头像更新成功')
    selectedFile.value = null
  } catch {
    // 错误在拦截器已处理
  } finally {
    uploading.value = false
  }
}

async function saveProfile() {
  saving.value = true
  try {
    const res = await updateProfile({
      nickname: editForm.nickname || undefined,
      bio: editForm.bio || undefined,
    })
    authStore.user = res.data
    ElMessage.success('资料保存成功')
    showEditDialog.value = false
  } catch {
    // 错误在拦截器已处理
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 24px auto;
}
.profile-card {
  margin-bottom: 20px;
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
.links-card h3 {
  margin-bottom: 16px;
}
.quick-links {
  display: flex;
  gap: 12px;
}
.avatar-upload {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
