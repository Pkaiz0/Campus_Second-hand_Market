<template>
  <div class="floating-panel" v-if="authStore.isLoggedIn">
    <div class="floating-btn publish-btn" @click="$router.push('/publish')" role="button" aria-label="发布闲置">
      <el-icon :size="24"><Plus /></el-icon>
      <span>卖闲置</span>
    </div>
    <div class="floating-btn" @click="$router.push('/chat')" role="button" aria-label="查看消息">
      <el-icon :size="20"><ChatDotRound /></el-icon>
      <span>消息</span>
    </div>
    <div class="floating-btn" @click="showFinder = true" role="button" aria-label="寻物小助手">
      <el-icon :size="20"><Search /></el-icon>
      <span>寻物助手</span>
    </div>

    <FinderChat v-model="showFinder" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Plus, ChatDotRound, Search } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import FinderChat from './FinderChat.vue'

const authStore = useAuthStore()
const showFinder = ref(false)
</script>

<style scoped>
.floating-panel {
  position: fixed;
  right: var(--spacing-lg);
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-sm);
  z-index: 90;
}

.floating-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-xs);
  padding: 10px var(--spacing-sm);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
  background: #fff;
  border: 1px solid var(--el-border-color-light);
  box-shadow: var(--shadow-sm);
  min-width: 56px;
}

.floating-btn:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.floating-btn:active {
  transform: scale(0.96);
  box-shadow: var(--shadow-sm);
}

.floating-btn .el-icon {
  color: var(--color-muted);
}

.floating-btn span {
  font-size: 11px;
  color: var(--color-muted);
  white-space: nowrap;
}

/* Publish button - 主色调 */
.publish-btn {
  background: var(--color-primary);
  border-color: var(--color-primary);
  box-shadow: 0 4px 12px rgba(249, 115, 22, 0.3);
  margin-bottom: 4px;
}

.publish-btn .el-icon {
  color: #fff;
}

.publish-btn span {
  color: #fff;
  font-weight: 600;
}

.publish-btn:hover {
  background: var(--el-color-primary-dark-2);
  border-color: var(--el-color-primary-dark-2);
  box-shadow: 0 6px 20px rgba(249, 115, 22, 0.4);
  transform: translateY(-2px);
}

.publish-btn:active {
  background: #C2410C;
  transform: scale(0.96);
}

@media (max-width: 768px) {
  .floating-panel {
    right: var(--spacing-md);
    gap: 6px;
  }

  .floating-btn {
    min-width: 48px;
    padding: var(--spacing-sm) 6px;
  }

  .floating-btn span {
    font-size: 10px;
  }
}
</style>
