<template>
  <div>
    <TopBar title="📚 故事列表" />

    <div class="page-container">
      <div class="inner">
        <!-- Search -->
        <div class="search-wrap">
          <input v-model="searchText" class="search-input" placeholder="搜索故事标题..." @input="onSearch" />
        </div>

        <!-- Series filter -->
        <div class="series-bar">
          <button class="chip" :class="{ active: !activeSeries }" @click="setSeries(null)">全部</button>
          <button v-for="s in seriesList" :key="s" class="chip" :class="{ active: activeSeries === s }" @click="setSeries(s)">{{ s }}</button>
        </div>

        <!-- List -->
        <div v-if="loading && stories.length === 0" class="empty-state"><div class="spinner" /></div>
        <div v-else-if="stories.length === 0" class="empty-state">
          <span class="icon">🌙</span>
          <span>{{ searchText ? '没有找到相关故事' : '还没有故事~' }}</span>
        </div>

        <StoryCard v-for="s in stories" :key="s.id" :story="s" />

        <!-- Infinite scroll sentinel -->
        <div ref="sentinel" class="sentinel" />
        <div v-if="loading && stories.length > 0" class="loading-more"><div class="spinner" /></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import TopBar from '@/components/common/TopBar.vue'
import StoryCard from '@/components/story/StoryCard.vue'
import { getStories } from '@/api/index.js'
import { debounce } from '@/utils/index.js'

const stories = ref([])
const loading = ref(false)
const page = ref(1)
const hasMore = ref(true)
const searchText = ref('')
const activeSeries = ref(null)
const seriesList = ref([])
const sentinel = ref(null)
let observer = null

async function loadMore() {
  if (loading.value || !hasMore.value) return
  loading.value = true
  try {
    const data = await getStories({
      page: page.value,
      page_size: 20,
      search: searchText.value || undefined,
      series: activeSeries.value || undefined,
    })
    if (page.value === 1) stories.value = data.data
    else stories.value.push(...data.data)
    hasMore.value = stories.value.length < data.total
    page.value++

    // Build series list from loaded stories
    const allSeries = [...new Set(stories.value.map(s => s.series).filter(Boolean))]
    seriesList.value = allSeries
  } finally {
    loading.value = false
  }
}

function reset() {
  page.value = 1
  hasMore.value = true
  stories.value = []
  loadMore()
}

const onSearch = debounce(reset, 350)

function setSeries(s) {
  activeSeries.value = s
  reset()
}

onMounted(() => {
  loadMore()
  observer = new IntersectionObserver(
    ([entry]) => { if (entry.isIntersecting) loadMore() },
    { threshold: 0.1 }
  )
  if (sentinel.value) observer.observe(sentinel.value)
})

onUnmounted(() => observer?.disconnect())
</script>

<style scoped>
.inner { padding: 68px 0 0; }

.search-wrap { padding: 8px 16px; }
.search-input {
  width: 100%; background: var(--bg-card);
  border: 1px solid var(--border-color); border-radius: 24px;
  color: var(--text-primary); font-size: 14px; padding: 10px 16px;
}

.series-bar {
  display: flex; gap: 8px; overflow-x: auto;
  padding: 8px 16px; scrollbar-width: none;
}
.series-bar::-webkit-scrollbar { display: none; }

.sentinel { height: 1px; }
.loading-more { display: flex; justify-content: center; padding: 16px; }
</style>
