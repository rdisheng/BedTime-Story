<template>
  <RouterLink :to="`/story/${story.id}`" class="story-card">
    <div class="cover-wrap">
      <img v-if="story.cover_url" :src="story.cover_url" class="cover-img" alt="封面" />
      <div v-else class="cover-placeholder">🌙</div>
    </div>
    <div class="info">
      <span class="series">{{ story.series }}</span>
      <h3 class="title">{{ story.title }}</h3>
      <p v-if="story.description" class="desc">{{ story.description }}</p>
      <div class="meta">
        <span v-if="story.duration">🎵 {{ formatDuration(story.duration) }}</span>
        <span>▶ {{ story.play_count }}</span>
        <span>{{ formatRelative(story.created_at) }}</span>
      </div>
    </div>
  </RouterLink>
</template>

<script setup>
import { formatDuration, formatRelative } from '@/utils/index.js'
defineProps({ story: { type: Object, required: true } })
</script>

<style scoped>
.story-card {
  display: flex;
  gap: 14px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-color);
  text-decoration: none;
  transition: background 0.15s;
}
.story-card:active { background: var(--bg-secondary); }

.cover-wrap {
  flex-shrink: 0;
  width: 64px; height: 64px;
  border-radius: 12px;
  overflow: hidden;
  background: var(--bg-card);
  display: flex; align-items: center; justify-content: center;
}
.cover-img { width: 100%; height: 100%; object-fit: cover; }
.cover-placeholder { font-size: 28px; }

.info { flex: 1; display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.series { font-size: 11px; color: var(--accent-soft); }
.title { font-size: 15px; font-weight: 600; color: var(--text-primary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.desc { font-size: 12px; color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meta { display: flex; gap: 10px; font-size: 11px; color: var(--text-muted); }
</style>
