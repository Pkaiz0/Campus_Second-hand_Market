<template>
  <div class="floating-panel" v-if="authStore.isLoggedIn">
    <div class="floating-btn" @click="$router.push('/publish')" title="发闲置">
      <el-icon :size="22"><Plus /></el-icon>
      <span>发闲置</span>
    </div>
    <div class="floating-btn" @click="$router.push('/chat')" title="消息">
      <el-icon :size="22"><ChatDotRound /></el-icon>
      <span>消息</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Plus, ChatDotRound } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
</script>

<style scoped>
.floating-panel {
  position: fixed;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  gap: 10px;
  z-index: 90;
}

.floating-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 12px 8px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  background: #fff;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  min-width: 64px;
}

.floating-btn:hover {
  transform: scale(1.08);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.floating-btn:active {
  transform: scale(0.96);
}

.floating-btn .el-icon {
  font-size: 22px;
}

.floating-btn span {
  font-size: 11px;
  color: #606266;
  white-space: nowrap;
}

.floating-btn:first-child .el-icon {
  color: #e6a23c;
}

.floating-btn:last-child .el-icon {
  color: #409eff;
}

@media (max-width: 768px) {
  .floating-panel {
    display: none;
  }
}
</style>
