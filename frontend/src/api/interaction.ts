import api from './index'

/** 获取商品评论列表 */
export function getComments(
  productId: number,
  params?: { page?: number; page_size?: number }
) {
  return api.get(`/products/${productId}/comments`, { params })
}

/** 发表评论 */
export function createComment(productId: number, content: string) {
  return api.post(`/products/${productId}/comments`, { content })
}

/** 删除评论 */
export function deleteComment(commentId: number) {
  return api.delete(`/comments/${commentId}`)
}

/** 切换收藏状态 */
export function toggleFavorite(productId: number) {
  return api.post(`/products/${productId}/favorite`)
}

/** 获取我的收藏 */
export function getMyFavorites(params?: { page?: number; page_size?: number }) {
  return api.get('/users/me/favorites', { params })
}

/** 切换点赞状态 */
export function toggleLike(productId: number) {
  return api.post(`/products/${productId}/like`)
}

/** 获取我的点赞 */
export function getMyLikes(params?: { page?: number; page_size?: number }) {
  return api.get('/users/me/likes', { params })
}
