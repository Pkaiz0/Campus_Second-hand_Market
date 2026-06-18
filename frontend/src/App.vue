<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">

</script>

<style>
:root {
  --color-primary: #7C3AED;
  --color-primary-light: #A78BFA;
  --color-primary-bg: #FAF5FF;
  --color-primary-border: #EDE9FE;
  --color-accent: #16A34A;
  --color-destructive: #DC2626;
  --color-foreground: #1F2937;
  --color-muted: #6B7280;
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
