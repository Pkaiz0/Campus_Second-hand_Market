import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginUser, registerUser, getCurrentUser } from '@/api/user'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(null)
  const isLoggedIn = computed(() => !!token.value)

  /** 登录 */
  async function login(username: string, password: string) {
    const res = await loginUser(username, password)
    token.value = res.data.access_token
    user.value = res.data.user
    localStorage.setItem('token', token.value)
    return res.data.user
  }

  /** 注册 */
  async function register(username: string, password: string) {
    const res = await registerUser(username, password)
    token.value = res.data.access_token
    user.value = res.data.user
    localStorage.setItem('token', token.value)
    return res.data.user
  }

  /** 登出 */
  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  /** 获取当前用户信息（token 有效期内恢复登录态） */
  async function fetchUser() {
    if (!token.value) return
    try {
      const res = await getCurrentUser()
      user.value = res.data
    } catch {
      // token 已过期或无效，清空状态
      logout()
    }
  }

  return { token, user, isLoggedIn, login, register, logout, fetchUser }
})
