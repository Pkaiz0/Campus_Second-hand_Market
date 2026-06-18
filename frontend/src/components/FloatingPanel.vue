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
    <div class="floating-btn" @click="$router.push('/me/favorites')" role="button" aria-label="我的收藏">
      <el-icon :size="20"><Star /></el-icon>
      <span>收藏</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Plus, ChatDotRound, Star } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
</script>

<style scoped>
.floating-panel {
  position: fixed;
  right: 24px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  z-index: 90;
}

.floating-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 8px;
  border-radius: 12px;
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
  background: #fff;
  border: 1px solid #F0F0F0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  min-width: 56px;
}

.floating-btn:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.floating-btn:active {
  transform: scale(0.96);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.floating-btn .el-icon {
  color: #666;
}

.floating-btn span {
  font-size: 11px;
  color: #666;
  white-space: nowrap;
}

/* Publish button - Xianyu signature yellow/orange */
.publish-btn {
  background: #FF6A00;
  border-color: #FF6A00;
  box-shadow: 0 4px 12px rgba(255, 106, 0, 0.3);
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
  background: #E55D00;
  border-color: #E55D00;
  box-shadow: 0 6px 20px rgba(255, 106, 0, 0.4);
  transform: translateY(-2px);
}

.publish-btn:active {
  background: #CC5200;
  transform: scale(0.96);
}

@media (max-width: 768px) {
  .floating-panel {
    right: 12px;
    gap: 6px;
  }

  .floating-btn {
    min-width: 48px;
    padding: 8px 6px;
  }

  .floating-btn span {
    font-size: 10px;
  }
}
</style>
