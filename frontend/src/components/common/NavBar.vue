<template>
  <nav class="navbar">
    <RouterLink to="/" class="nav-item" :class="{ active: route.path === '/' }">
      <span class="nav-icon">🏠</span>
      <span class="nav-label">首页</span>
    </RouterLink>
    <RouterLink to="/list" class="nav-item" :class="{ active: route.path === '/list' }">
      <span class="nav-icon">📚</span>
      <span class="nav-label">故事</span>
    </RouterLink>
    <RouterLink to="/board" class="nav-item" :class="{ active: route.path === '/board' }">
      <span class="nav-icon">💬</span>
      <span class="nav-label">留言</span>
      <span v-if="unreadCount > 0" class="badge">{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
    </RouterLink>
    <RouterLink to="/ai-story" class="nav-item" :class="{ active: route.path === '/ai-story' }">
      <span class="nav-icon">✨</span>
      <span class="nav-label">AI创作</span>
    </RouterLink>
    <RouterLink to="/upload" class="nav-item" :class="{ active: route.path === '/upload' }">
      <span class="nav-icon">⬆️</span>
      <span class="nav-label">上传</span>
    </RouterLink>
  </nav>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import { getUnreadCount } from '@/api/index.js'

const route = useRoute()
const authStore = useAuthStore()
const unreadCount = ref(0)

onMounted(async () => {
  if (authStore.isAuthenticated) {
    try {
      const data = await getUnreadCount()
      unreadCount.value = data.count
    } catch {}
  }
})
</script>

<style scoped>
.navbar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: var(--navbar-height);
  padding-bottom: var(--safe-bottom);
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  z-index: 100;
}

.nav-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 8px 4px;
  color: var(--text-muted);
  transition: color 0.2s;
  position: relative;
  text-decoration: none;
}
.nav-item.active { color: var(--accent-moon); }
.nav-icon { font-size: 20px; }
.nav-label { font-size: 10px; }

.badge {
  position: absolute;
  top: 4px;
  right: 12px;
  background: #e57373;
  color: #fff;
  font-size: 9px;
  font-weight: 700;
  min-width: 16px;
  height: 16px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 4px;
}
</style>
