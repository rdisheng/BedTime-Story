<template>
  <div>
    <TopBar title="🌙 只给你听">
      <template #right>
        <span v-if="unreadCount > 0" class="unread-dot">{{ unreadCount }}</span>
      </template>
    </TopBar>

    <div class="page-container" style="padding: 0 0 80px">
      <div class="inner">
        <!-- Calendar -->
        <MonthCalendar @select="onCalendarSelect" class="section" />

        <!-- Streak -->
        <div class="streak-card card section">
          <span class="streak-icon">🔥</span>
          <div>
            <div class="streak-num">{{ streak }} 天</div>
            <div class="streak-label">连续收听</div>
          </div>
        </div>

        <!-- Today's story or latest -->
        <div class="section">
          <h2 class="section-title">{{ selectedDate ? `${selectedDate} 的故事` : '最近故事' }}</h2>
          <div v-if="loading" class="empty-state"><div class="spinner" /></div>
          <div v-else-if="stories.length === 0" class="empty-state">
            <span class="icon">🌙</span>
            <span>还没有故事，快去录一个吧~</span>
          </div>
          <StoryCard v-for="s in stories" :key="s.id" :story="s" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import TopBar from '@/components/common/TopBar.vue'
import MonthCalendar from '@/components/calendar/MonthCalendar.vue'
import StoryCard from '@/components/story/StoryCard.vue'
import { getStories, getUnreadCount } from '@/api/index.js'
import { useAuthStore } from '@/stores/auth.js'
import { formatDate } from '@/utils/index.js'

const authStore = useAuthStore()
const stories = ref([])
const loading = ref(false)
const unreadCount = ref(0)
const streak = ref(0)
const selectedDate = ref(null)

async function loadStories(params = {}) {
  loading.value = true
  try {
    const data = await getStories({ page_size: 5, ...params })
    stories.value = data.data
  } finally {
    loading.value = false
  }
}

function onCalendarSelect(date) {
  selectedDate.value = date
  // Filter stories by date (just load all and show the ones matching)
  loadStories({ page_size: 20 }).then(() => {
    stories.value = stories.value.filter(s => formatDate(s.created_at) === date)
  })
}

onMounted(async () => {
  await loadStories()
  if (authStore.isAuthenticated) {
    try {
      const data = await getUnreadCount()
      unreadCount.value = data.count
    } catch {}
  }
  // Compute streak from recent stories
  const dates = [...new Set(stories.value.map(s => formatDate(s.created_at)))].sort().reverse()
  let s = 0
  const today = formatDate(new Date().toISOString())
  for (let i = 0; i < dates.length; i++) {
    const d = new Date(dates[i])
    const expected = new Date(today)
    expected.setDate(expected.getDate() - i)
    if (formatDate(d.toISOString()) === formatDate(expected.toISOString())) s++
    else break
  }
  streak.value = s
})
</script>

<style scoped>
.inner { padding: 72px 16px 0; }
.section { margin-bottom: 16px; }
.section-title { font-size: 16px; font-weight: 600; color: var(--text-secondary); margin-bottom: 8px; }

.streak-card {
  display: flex; align-items: center; gap: 14px;
}
.streak-icon { font-size: 32px; }
.streak-num { font-size: 24px; font-weight: 700; color: var(--accent-moon); }
.streak-label { font-size: 12px; color: var(--text-muted); }

.unread-dot {
  background: #e57373; color: #fff; font-size: 11px; font-weight: 700;
  min-width: 18px; height: 18px; border-radius: 9px;
  display: flex; align-items: center; justify-content: center; padding: 0 4px;
}
</style>
