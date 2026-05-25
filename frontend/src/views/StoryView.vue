<template>
  <div>
    <TopBar :title="story?.title || '加载中...'" :show-back="true" />

    <div class="page-container">
      <div v-if="loading" class="empty-state"><div class="spinner" /></div>
      <div v-else-if="!story" class="empty-state">
        <span class="icon">😢</span><span>故事不存在</span>
      </div>
      <div v-else class="inner">
        <!-- Cover with spinning animation -->
        <div class="cover-section">
          <div class="cover-wrap" :class="{ spinning: playerStore.isPlaying }">
            <img v-if="story.cover_url" :src="story.cover_url" class="cover-img" alt="封面" />
            <div v-else class="cover-placeholder">🌙</div>
          </div>
          <div class="story-meta">
            <span class="series">{{ story.series }}</span>
            <h1 class="title">{{ story.title }}</h1>
            <p v-if="story.description" class="desc">{{ story.description }}</p>
          </div>
        </div>

        <!-- Player -->
        <div class="section">
          <AudioPlayer :audio-src="story.audio_url" :story-id="story.id" />
        </div>

        <!-- Reactions -->
        <div class="section">
          <div class="reactions">
            <button
              v-for="emoji in availableEmojis"
              :key="emoji"
              class="reaction-btn"
              @click="doReaction(emoji)"
            >
              <span class="emoji">{{ emoji }}</span>
              <span class="count">{{ reactionMap[emoji] || 0 }}</span>
            </button>
          </div>
        </div>

        <!-- Comments -->
        <div class="section">
          <h2 class="section-title">留言</h2>
          <div class="comment-input-wrap">
            <input v-model="commentText" class="comment-input" placeholder="说点什么..." maxlength="500" @keydown.enter="submitComment" />
            <button class="send-btn btn btn-primary" @click="submitComment">发送</button>
          </div>
          <div v-if="comments.length === 0" class="empty-state" style="padding:20px">
            <span>还没有留言，来留下第一条~</span>
          </div>
          <div v-for="c in comments" :key="c.id" class="comment-item">
            <div class="comment-header">
              <span class="nickname">{{ c.nickname }}</span>
              <span class="time">{{ formatRelative(c.created_at) }}</span>
            </div>
            <p class="comment-content">{{ c.content }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import TopBar from '@/components/common/TopBar.vue'
import AudioPlayer from '@/components/story/AudioPlayer.vue'
import { usePlayerStore } from '@/stores/player.js'
import { getStory, getReactions, addReaction, getComments, createComment, incrementPlay } from '@/api/index.js'
import { formatRelative } from '@/utils/index.js'

const route = useRoute()
const playerStore = usePlayerStore()

const story = ref(null)
const loading = ref(true)
const reactionMap = ref({})
const comments = ref([])
const commentText = ref('')

const availableEmojis = ['❤️', '🥰', '😴', '🌙', '✨', '😭']

onMounted(async () => {
  const id = Number(route.params.id)
  try {
    story.value = await getStory(id)
    playerStore.loadStory(story.value)
    await incrementPlay(id)
    const [reactions, comts] = await Promise.all([getReactions(id), getComments(id)])
    reactions.forEach(r => { reactionMap.value[r.emoji] = r.count })
    comments.value = comts
  } finally {
    loading.value = false
  }
})

async function doReaction(emoji) {
  await addReaction(story.value.id, emoji)
  reactionMap.value[emoji] = (reactionMap.value[emoji] || 0) + 1
}

async function submitComment() {
  if (!commentText.value.trim()) return
  const c = await createComment(story.value.id, { content: commentText.value })
  comments.value.unshift(c)
  commentText.value = ''
}
</script>

<style scoped>
.inner { padding: 72px 16px 0; display: flex; flex-direction: column; gap: 16px; }
.section { }
.section-title { font-size: 16px; font-weight: 600; color: var(--text-secondary); margin-bottom: 10px; }

.cover-section {
  display: flex; flex-direction: column; align-items: center; gap: 16px;
  padding: 16px 0;
}

.cover-wrap {
  width: 180px; height: 180px; border-radius: 50%;
  overflow: hidden; background: var(--bg-card);
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 40px rgba(245, 215, 110, 0.2);
}
.cover-wrap.spinning { animation: rotate 8s linear infinite; }
@keyframes rotate { to { transform: rotate(360deg); } }

.cover-img { width: 100%; height: 100%; object-fit: cover; }
.cover-placeholder { font-size: 64px; }

.story-meta { text-align: center; }
.series { font-size: 12px; color: var(--accent-soft); }
.title { font-size: 22px; font-weight: 700; color: var(--text-primary); margin: 4px 0; }
.desc { font-size: 13px; color: var(--text-secondary); }

.reactions { display: flex; gap: 10px; flex-wrap: wrap; justify-content: center; }
.reaction-btn {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  background: var(--bg-card); border: 1px solid var(--border-color);
  border-radius: 14px; padding: 8px 14px;
  transition: transform 0.1s, background 0.2s;
}
.reaction-btn:active { transform: scale(1.15); }
.emoji { font-size: 22px; }
.count { font-size: 12px; color: var(--text-secondary); }

.comment-input-wrap { display: flex; gap: 8px; margin-bottom: 12px; }
.comment-input {
  flex: 1; background: var(--bg-card); border: 1px solid var(--border-color);
  border-radius: 24px; color: var(--text-primary); font-size: 14px;
  padding: 10px 16px;
}
.send-btn { flex-shrink: 0; padding: 10px 18px; border-radius: 24px; font-size: 14px; }

.comment-item {
  padding: 12px 0; border-bottom: 1px solid var(--border-color);
}
.comment-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
.nickname { font-size: 13px; font-weight: 600; color: var(--accent-soft); }
.time { font-size: 11px; color: var(--text-muted); }
.comment-content { font-size: 14px; color: var(--text-primary); line-height: 1.6; }
</style>
