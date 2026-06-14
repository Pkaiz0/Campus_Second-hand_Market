import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

export function useAuth() {
  const store = useAuthStore()
  const router = useRouter()

  async function handleLogin(username: string, password: string) {
    try {
      await store.login(username, password)
      ElMessage.success('登录成功')
      router.push('/')
    } catch {
      // 错误已在拦截器中处理
    }
  }

  async function handleRegister(username: string, password: string) {
    try {
      await store.register(username, password)
      ElMessage.success('注册成功')
      router.push('/')
    } catch {
      // 错误已在拦截器中处理
    }
  }

  function handleLogout() {
    store.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  }

  return { handleLogin, handleRegister, handleLogout }
}
