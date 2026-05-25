<template>
  <header class="topbar">
    <button v-if="showBack" class="back-btn" @click="handleBack">‹</button>
    <h1 class="topbar-title">{{ title }}</h1>
    <div class="topbar-right">
      <slot name="right" />
    </div>
  </header>
</template>

<script setup>
import { useRouter } from 'vue-router'

const props = defineProps({
  title: { type: String, default: '只给你听' },
  showBack: { type: Boolean, default: false },
})

const router = useRouter()

function handleBack() {
  if (window.history.length > 1) router.back()
  else router.push('/')
}
</script>

<style scoped>
.topbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--topbar-height);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  padding: 0 16px;
  z-index: 99;
  gap: 12px;
}

.back-btn {
  background: none;
  color: var(--text-primary);
  font-size: 28px;
  line-height: 1;
  padding: 0 4px;
  flex-shrink: 0;
}

.topbar-title {
  flex: 1;
  font-size: 17px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
</style>
