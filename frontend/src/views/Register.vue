<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-header">
        <div class="auth-logo">
          <svg viewBox="0 0 32 32" width="40" height="40" fill="none">
            <circle cx="16" cy="16" r="15" fill="#FF6A00"/>
            <path d="M10 18c0-3.3 2.7-6 6-6s6 2.7 6 6" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="12" cy="13" r="1.5" fill="#fff"/>
            <circle cx="20" cy="13" r="1.5" fill="#fff"/>
            <path d="M8 20c1.5 2 4 3 8 3s6.5-1 8-3" stroke="#fff" stroke-width="1.5" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <h2>注册校园二手</h2>
        <p class="subtitle">加入校园二手交易社区</p>
      </div>

      <el-form :model="form" :rules="rules" ref="formRef" label-position="top" size="large">
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="3-50个字符"
            :prefix-icon="User"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="至少6个字符"
            show-password
            :prefix-icon="Lock"
            @keyup.enter="onSubmit"
          />
        </el-form-item>
        <el-form-item>
          <el-button
            class="btn-submit"
            type="primary"
            @click="onSubmit"
            :loading="loading"
          >
            注 册
          </el-button>
        </el-form-item>
      </el-form>

      <div class="auth-footer">
        已有帐号？<router-link to="/login">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { User, Lock } from '@element-plus/icons-vue'
import { useAuth } from '@/composables/useAuth'
import type { FormInstance, FormRules } from 'element-plus'

const form = reactive({ username: '', password: '' })
const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度 3-50', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' },
  ],
}
const formRef = ref<FormInstance>()
const loading = ref(false)
const { handleRegister } = useAuth()

async function onSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  await handleRegister(form.username, form.password)
  loading.value = false
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #FFF7ED;
  background-image:
    radial-gradient(circle at 20% 80%, rgba(255, 106, 0, 0.06) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 106, 0, 0.04) 0%, transparent 50%);
}

.auth-card {
  width: 420px;
  padding: 40px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  border: 1px solid #F0F0F0;
}

.auth-header {
  text-align: center;
  margin-bottom: 32px;
}

.auth-logo {
  margin-bottom: 16px;
}

.auth-header h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1F2937;
  margin: 0 0 6px;
}

.subtitle {
  font-size: 14px;
  color: #9CA3AF;
  margin: 0;
}

.btn-submit {
  width: 100%;
  height: 44px;
  background: #FF6A00;
  border-color: #FF6A00;
  border-radius: 22px;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 4px;
}

.btn-submit:hover {
  background: #E55D00;
  border-color: #E55D00;
}

.auth-footer {
  text-align: center;
  color: #9CA3AF;
  font-size: 14px;
  margin-top: 20px;
}

.auth-footer a {
  color: #FF6A00;
  font-weight: 500;
}

@media (max-width: 480px) {
  .auth-card {
    width: 100%;
    margin: 16px;
    padding: 32px 24px;
  }
}
</style>
