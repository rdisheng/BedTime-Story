<template>
  <div>
    <TopBar title="💬 记录板">
      <template #right>
        <button v-if="unreadCount > 0" class="mark-all-btn" @click="markAllRead">全部已读</button>
      </template>
    </TopBar>

    <div class="page-container">
      <div class="inner">
        <!-- Story filter -->
        <div class="filter-bar">
          <select v-model="filterStoryId" class="select" @change="loadComments">
            <option :value="null">全部故事</option>
            <option v-for="s in stories" :key="s.id" :value="s.id">{{ s.title }}</option>
          </select>
        </div>

        <div v-if="loading" class="empty-state"><div class="spinner" /></div>
        <div v-else-if="comments.length === 0" class="empty-state">
          <span class="icon">💬</span><span>暂无记录</span>
        </div>

        <div v-for="c in comments" :key="c.id" class="comment-item" :class="{ unread: !c.is_read }">
          <div class="comment-header">
            <span class="unread-dot" v-if="!c.is_read" />
            <span class="nickname">{{ c.nickname }}</span>
            <span class="story-name" v-if="storyMap[c.story_id]">— {{ storyMap[c.story_id] }}</span>
            <span class="time">{{ formatRelative(c.created_at) }}</span>
          </div>
          <p class="content">{{ c.content }}</p>
          <button v-if="!c.is_read" class="read-btn" @click="markRead(c)">标记已读</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import TopBar from '@/components/common/TopBar.vue'
import { getAllComments, getStories, markCommentRead } from '@/api/index.js'
import { formatRelative } from '@/utils/index.js'

const comments = ref([])
const stories = ref([])
const filterStoryId = ref(null)
const loading = ref(false)

const storyMap = computed(() => {
  const m = {}
  stories.value.forEach(s => { m[s.id] = s.title })
  return m
})

const unreadCount = computed(() => comments.value.filter(c => !c.is_read).length)

async function loadComments() {
  loading.value = true
  try {
    comments.value = await getAllComments(filterStoryId.value)
  } finally {
    loading.value = false
  }
}

async function markRead(comment) {
  await markCommentRead(comment.id)
  comment.is_read = true
}

async function markAllRead() {
  const unread = comments.value.filter(c => !c.is_read)
  await Promise.all(unread.map(c => markCommentRead(c.id)))
  comments.value.forEach(c => { c.is_read = true })
}

onMounted(async () => {
  const data = await getStories({ page_size: 100 })
  stories.value = data.data
  await loadComments()
})
</script>

<style scoped>
.inner { padding: 68px 16px 0; display: flex; flex-direction: column; gap: 12px; }

.filter-bar { }
.select {
  width: 100%; background: var(--bg-card); border: 1px solid var(--border-color);
  border-radius: 10px; color: var(--text-primary); font-size: 14px; padding: 10px 12px;
}

.comment-item {
  padding: 14px;
  background: var(--bg-card);
  border-radius: 14px;
  border: 1px solid var(--border-color);
  display: flex; flex-direction: column; gap: 6px;
  transition: border-color 0.2s;
}
.comment-item.unread { border-color: var(--accent-soft); }

.comment-header {
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
}
.unread-dot {
  width: 8px; height: 8px; border-radius: 50%; background: var(--accent-soft); flex-shrink: 0;
}
.nickname { font-size: 13px; font-weight: 600; color: var(--accent-soft); }
.story-name { font-size: 12px; color: var(--text-muted); flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.time { font-size: 11px; color: var(--text-muted); margin-left: auto; }

.content { font-size: 14px; color: var(--text-primary); line-height: 1.6; }

.read-btn {
  background: none; color: var(--text-muted); font-size: 12px;
  text-decoration: underline; align-self: flex-end;
}

.mark-all-btn {
  background: none; color: var(--accent-soft); font-size: 13px;
}
</style>
