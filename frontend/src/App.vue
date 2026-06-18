<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">

</script>

<style>
:root {
  /* Custom tokens */
  --color-primary: #7C3AED;
  --color-primary-light: #A78BFA;
  --color-primary-bg: #FAF5FF;
  --color-primary-border: #EDE9FE;
  --color-accent: #16A34A;
  --color-destructive: #DC2626;
  --color-foreground: #1F2937;
  --color-muted: #6B7280;

  /* Element Plus theme override — purple */
  --el-color-primary: #7C3AED;
  --el-color-primary-light-3: #9F67FF;
  --el-color-primary-light-5: #B794F6;
  --el-color-primary-light-7: #D6C5F7;
  --el-color-primary-light-8: #E9DBFA;
  --el-color-primary-light-9: #F3EDFE;
  --el-color-primary-dark-2: #6D28D9;

  --el-color-success: #16A34A;
  --el-color-danger: #DC2626;
  --el-color-warning: #D97706;

  --el-border-color-light: #EDE9FE;
  --el-bg-color-page: #FAF5FF;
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
