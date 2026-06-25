<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">

</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Open+Sans:wght@300;400;500;600;700&display=swap');

:root {
  /* ==================== 配色系统 ==================== */
  /* 主色调 - 活力橙 */
  --color-primary: #F97316;
  --color-primary-light: #FB923C;
  --color-primary-bg: #FFF7ED;
  --color-primary-border: #FED7AA;

  /* 功能色 */
  --color-accent: #059669;      /* 成功/确认 */
  --color-destructive: #DC2626; /* 危险/删除 */
  --color-warning: #D97706;     /* 警告 */

  /* 文字色 */
  --color-foreground: #1E293B;
  --color-muted: #64748B;

  /* ==================== 间距系统 (8dp网格) ==================== */
  --spacing-xs: 4px;
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --spacing-lg: 24px;
  --spacing-xl: 32px;
  --spacing-2xl: 48px;

  /* ==================== 圆角系统 ==================== */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-full: 9999px;

  /* ==================== 阴影系统 ==================== */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);

  /* ==================== Element Plus 主题覆盖 ==================== */
  --el-color-primary: #F97316;
  --el-color-primary-light-3: #FB923C;
  --el-color-primary-light-5: #FDBA74;
  --el-color-primary-light-7: #FED7AA;
  --el-color-primary-light-8: #FFE8D0;
  --el-color-primary-light-9: #FFF5EB;
  --el-color-primary-dark-2: #EA580C;

  --el-color-success: #059669;
  --el-color-danger: #DC2626;
  --el-color-warning: #D97706;

  --el-border-color-light: #F0F0F0;
  --el-bg-color-page: #FFF7ED;
  --el-font-family: 'Poppins', 'Open Sans', 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Open Sans', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: var(--color-foreground);
  line-height: 1.6;
}

h1, h2, h3, h4, h5, h6 {
  font-family: 'Poppins', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  font-weight: 600;
  line-height: 1.3;
}

a {
  color: var(--color-primary);
  text-decoration: none;
  transition: color 0.2s ease;
}

a:hover {
  color: var(--color-primary-light);
}
</style>
