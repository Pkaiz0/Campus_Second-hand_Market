import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { createConversation, getConversations, getMessages, markRead } from '@/api/chat'
import { useWebSocket } from '@/composables/useWebSocket'
import { useAuthStore } from '@/stores/auth'

export const useChatStore = defineStore('chat', () => {
  // 会话列表
  const conversations = ref<any[]>([])
  const conversationsLoading = ref(false)

  // 当前活跃聊天
  const activeConversationId = ref<number | null>(null)
  const messages = ref<any[]>([])
  const messagesLoading = ref(false)

  // WebSocket
  const { connected, connect: wsConnect, send: wsSend, onMessage, disconnect: wsDisconnect } = useWebSocket()

  // 总未读数
  const totalUnread = computed(() => {
    return conversations.value.reduce((sum: number, c: any) => sum + (c.unread_count || 0), 0)
  })

  /** 获取会话列表 */
  async function fetchConversations() {
    conversationsLoading.value = true
    try {
      const res = await getConversations()
      conversations.value = res.data || []
    } catch {
      conversations.value = []
    } finally {
      conversationsLoading.value = false
    }
  }

  /** 创建或查找会话，返回 conversation_id */
  async function startConversation(productId: number): Promise<number> {
    const res = await createConversation(productId)
    return res.data.conversation_id
  }

  /** 进入会话：加载历史消息 + 建立 WebSocket + 标记已读 */
  async function enterConversation(conversationId: number) {
    const authStore = useAuthStore()
    activeConversationId.value = conversationId

    // 加载历史消息
    messagesLoading.value = true
    try {
      const res = await getMessages(conversationId, { page_size: 100 })
      messages.value = res.data.items || []
      // API 返回的是时间正序（旧→新），无需反转
    } catch {
      messages.value = []
    } finally {
      messagesLoading.value = false
    }

    // 调用后端标记已读
    await markRead(conversationId).catch(() => {})

    // 清除左侧列表的未读红点
    const conv = conversations.value.find((c: any) => c.id === conversationId)
    if (conv) {
      conv.unread_count = 0
    }

    // 刷新会话列表以同步未读数（防止刷新页面后仍显示未读）
    fetchConversations().catch(() => {})

    // 建立 WebSocket
    wsConnect(conversationId)

    // 监听消息
    onMessage((data) => {
      if (data.type === 'message') {
        // 收到新消息（排除自己发的，自己的消息已乐观更新）
        if (data.sender_id !== authStore.user?.id) {
          messages.value.push({
            id: data.id,
            conversation_id: data.conversation_id,
            sender_id: data.sender_id,
            content: data.content,
            is_read: true,
            created_at: data.created_at,
          })
          // 实时标记已读（防止刷新后显示未读）
          markRead(conversationId).catch(() => {})
        }
        // 更新会话列表中的最后消息
        const c = conversations.value.find((item: any) => item.id === conversationId)
        if (c) {
          c.last_message = data.content
          c.last_message_time = data.created_at
        }
      }
    })
  }

  /** 发送消息 */
  function sendMessage(content: string) {
    if (!connected.value) return
    const authStore = useAuthStore()
    wsSend({ type: 'message', content })
    // 乐观更新：本地先显示在右边
    messages.value.push({
      id: Date.now(),
      conversation_id: activeConversationId.value,
      sender_id: authStore.user?.id,
      content,
      is_read: true,
      created_at: new Date().toISOString(),
    })
  }

  /** 离开会话 */
  function leaveConversation() {
    wsDisconnect()
    activeConversationId.value = null
    messages.value = []
  }

  return {
    conversations, conversationsLoading,
    activeConversationId, messages, messagesLoading,
    connected, totalUnread,
    fetchConversations, startConversation, enterConversation,
    sendMessage, leaveConversation,
  }
})
