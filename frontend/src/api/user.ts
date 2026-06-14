import api from './index'

/** 用户注册 */
export function registerUser(username: string, password: string) {
  return api.post('/users/register', { username, password })
}

/** 用户登录 */
export function loginUser(username: string, password: string) {
  return api.post('/users/login', { username, password })
}

/** 获取当前用户信息 */
export function getCurrentUser() {
  return api.get('/users/me')
}

/** 修改个人资料 */
export function updateProfile(data: { nickname?: string; bio?: string }) {
  return api.put('/users/me', data)
}

/** 上传头像 */
export function uploadAvatar(file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/users/me/avatar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取用户公开信息 */
export function getUserById(userId: number) {
  return api.get(`/users/${userId}`)
}
