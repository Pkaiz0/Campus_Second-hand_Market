import api from './index'

/** 创建或查找会话（点击「联系卖家」时调用） */
export function createConversation(productId: number) {
  return api.post('/conversations', { product_id: productId })
}

/** 获取我的会话列表 */
export function getConversations() {
  return api.get('/conversations')
}

/** 获取会话历史消息 */
export function getMessages(conversationId: number, params?: { page?: number; page_size?: number }) {
  return api.get(`/conversations/${conversationId}/messages`, { params })
}

/** 标记会话消息为已读 */
export function markRead(conversationId: number) {
  return api.put(`/conversations/${conversationId}/read`)
}
