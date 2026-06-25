<template>
  <div class="chat-page">
    <NavBar />
    <div class="chat-container">
      <!-- 左侧：会话列表 -->
      <div class="chat-sidebar">
        <div class="sidebar-header">
          <h3>消息</h3>
        </div>
        <div v-loading="chatStore.conversationsLoading" class="conversation-list">
          <div
            v-for="conv in chatStore.conversations"
            :key="conv.id"
            :class="['conv-item', { active: chatStore.activeConversationId === conv.id }]"
            @click="selectConversation(conv.id)"
          >
            <el-avatar :size="44" :src="conv.other_user?.avatar_url || undefined">
              {{ conv.other_user?.nickname?.charAt(0) || conv.other_user?.username?.charAt(0) || '?' }}
            </el-avatar>
            <div class="conv-info">
              <div class="conv-top">
                <span class="conv-name">{{ conv.other_user?.nickname || conv.other_user?.username }}</span>
                <span class="conv-time">{{ formatTime(conv.last_message_time) }}</span>
              </div>
              <div class="conv-bottom">
                <span class="conv-preview">{{ conv.last_message || '暂无消息' }}</span>
                <el-badge v-if="conv.unread_count > 0" :value="conv.unread_count" class="unread-badge" />
              </div>
            </div>
          </div>
          <el-empty v-if="!chatStore.conversationsLoading && chatStore.conversations.length === 0" description="暂无会话" />
        </div>
      </div>

      <!-- 右侧：聊天窗口 -->
      <div class="chat-main">
        <!-- 未选择会话 -->
        <div v-if="!chatStore.activeConversationId" class="chat-empty">
          <el-empty description="选择一个会话开始聊天" />
        </div>

        <!-- 聊天窗口 -->
        <template v-else>
          <!-- 顶部：对方信息 -->
          <div class="chat-header">
            <div class="chat-header-user">
              <el-avatar :size="36" :src="activeConversation?.other_user?.avatar_url || undefined" class="chat-header-avatar">
                {{ activeConversation?.other_user?.nickname?.charAt(0) || activeConversation?.other_user?.username?.charAt(0) || '?' }}
              </el-avatar>
              <span class="chat-header-name">{{ activeConversation?.other_user?.nickname || activeConversation?.other_user?.username || '未知用户' }}</span>
            </div>
          </div>

          <!-- 消息列表 -->
          <div class="chat-messages" ref="messagesContainer">
            <div v-if="chatStore.messagesLoading" v-loading="true" style="min-height: 200px"></div>
            <template v-else>
              <div
                v-for="msg in chatStore.messages"
                :key="msg.id"
                :class="['message-row', msg.sender_id === authStore.user?.id ? 'message-self' : 'message-other']"
              >
                <div class="message-bubble">
                  {{ msg.content }}
                </div>
              </div>
            </template>
          </div>

          <!-- 底部：输入框 -->
          <div class="chat-input-area">
            <el-input
              v-model="inputText"
              type="textarea"
              :rows="2"
              maxlength="500"
              placeholder="输入消息..."
              @keydown.enter.exact.prevent="handleSend"
            />
            <el-button type="primary" :disabled="!inputText.trim()" @click="handleSend" style="margin-top: 8px">
              发送
            </el-button>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useChatStore } from '@/stores/chat'
import { useAuthStore } from '@/stores/auth'
import NavBar from '@/components/NavBar.vue'

const route = useRoute()
const chatStore = useChatStore()
const authStore = useAuthStore()

const inputText = ref('')
const messagesContainer = ref<HTMLElement>()

// 当前活跃会话的完整信息（从 conversations 列表中查找）
const activeConversation = computed(() => {
  if (!chatStore.activeConversationId) return null
  return chatStore.conversations.find((c: any) => c.id === chatStore.activeConversationId) || null
})

onMounted(async () => {
  await chatStore.fetchConversations()

  // 如果 URL 带了 conversationId，直接进入
  const convId = route.params.conversationId
  if (convId) {
    await selectConversation(Number(convId))
  }
})

// 监听路由变化（从「联系卖家」跳转过来时）
watch(() => route.params.conversationId, async (newId) => {
  if (newId) {
    await selectConversation(Number(newId))
  }
})

async function selectConversation(convId: number) {
  await chatStore.enterConversation(convId)
  scrollToBottom()
}

function handleSend() {
  const text = inputText.value.trim()
  if (!text) return
  chatStore.sendMessage(text)
  inputText.value = ''
  nextTick(() => scrollToBottom())
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// 新消息到达时滚动到底部
watch(() => chatStore.messages.length, () => {
  scrollToBottom()
})

function formatTime(dateStr: string | null): string {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  if (diff < 86400000) {
    return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  return d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}
</script>

<style scoped>
.chat-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.chat-container {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.chat-sidebar {
  width: 320px;
  border-right: 1px solid #ebeef5;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #ebeef5;
}

.sidebar-header h3 {
  margin: 0;
  font-size: 18px;
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
}

.conv-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f5f5f5;
  transition: background 0.2s;
}

.conv-item:hover {
  background: #f5f7fa;
}

.conv-item.active {
  background: #ecf5ff;
}

.conv-info {
  flex: 1;
  min-width: 0;
}

.conv-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.conv-name {
  font-weight: 500;
  font-size: 14px;
}

.conv-time {
  font-size: 12px;
  color: #c0c4cc;
}

.conv-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.conv-preview {
  font-size: 13px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.chat-empty {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chat-header {
  padding: 12px 20px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  align-items: center;
}

.chat-header-user {
  display: flex;
  align-items: center;
  gap: 8px;
}

.chat-header-avatar {
  flex-shrink: 0;
}

.chat-header-name {
  font-weight: 500;
  font-size: 15px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
}

.message-row {
  margin-bottom: 16px;
  display: flex;
}

.message-self {
  justify-content: flex-end;
}

.message-other {
  justify-content: flex-start;
}

.message-bubble {
  max-width: 60%;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
  word-break: break-word;
}

.message-self .message-bubble {
  background: #409eff;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message-other .message-bubble {
  background: #fff;
  color: #303133;
  border-bottom-left-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.chat-input-area {
  padding: 16px 20px;
  border-top: 1px solid #ebeef5;
  background: #fff;
}
</style>
