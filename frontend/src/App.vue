<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">

</script>

<style>
:root {
  /* Custom tokens — Xianyu orange */
  --color-primary: #FF6A00;
  --color-primary-light: #FF9A4D;
  --color-primary-bg: #FFF7ED;
  --color-primary-border: #FFEDD5;
  --color-accent: #16A34A;
  --color-destructive: #DC2626;
  --color-foreground: #1F2937;
  --color-muted: #6B7280;

  /* Element Plus theme override — Xianyu orange */
  --el-color-primary: #FF6A00;
  --el-color-primary-light-3: #FF9A4D;
  --el-color-primary-light-5: #FFB87A;
  --el-color-primary-light-7: #FFD5A8;
  --el-color-primary-light-8: #FFE8D0;
  --el-color-primary-light-9: #FFF5EB;
  --el-color-primary-dark-2: #E55D00;

  --el-color-success: #16A34A;
  --el-color-danger: #DC2626;
  --el-color-warning: #D97706;

  --el-border-color-light: #F0F0F0;
  --el-bg-color-page: #FFF7ED;
  --el-font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #1F2937;
}

a {
  color: var(--color-primary);
}
</style>
