<template>
  <div v-if="draft" class="story-result card">
    <div class="result-header">
      <div class="title-row">
        <h3>📖 {{ draft.title }}</h3>
        <span class="saved-badge">✅ 已保存</span>
      </div>
      <p class="meta">字数：{{ draft.word_count }} | 预计朗读：{{ readTime }}</p>
    </div>

    <div class="story-content" v-if="!editing">
      <div class="text">{{ displayContent }}</div>
    </div>
    <div v-else>
      <textarea v-model="editContent" class="edit-textarea" rows="12" />
    </div>

    <div class="actions">
      <button class="btn btn-ghost" @click="copyContent">📋 复制</button>
      <button class="btn btn-ghost" @click="toggleEdit">{{ editing ? '✅ 完成编辑' : '✏️ 编辑内容' }}</button>
      <button class="btn btn-ghost" @click="$emit('regenerate')">🔄 重新生成</button>
    </div>
    <div class="actions">
      <button v-if="editing" class="btn btn-secondary" @click="updateContent">💾 更新内容</button>
      <button class="btn btn-secondary" @click="$emit('new-story')">📝 生成新故事</button>
      <button class="btn btn-primary" @click="$emit('mark-recorded')">🎙️ 标记已录制</button>
    </div>

    <p v-if="copied" class="tip-msg">已复制到剪贴板 ✓</p>
    <p v-if="updateOk" class="tip-msg">内容已更新 ✓</p>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { wordCountToReadTime } from '@/utils/index.js'
import { updateAiDraft } from '@/api/index.js'

const props = defineProps({
  draft: { type: Object, default: null },
  streamingContent: { type: String, default: '' },
})

const emit = defineEmits(['regenerate', 'mark-recorded', 'new-story', 'saved'])

const editing = ref(false)
const editContent = ref('')
const copied = ref(false)
const updateOk = ref(false)

const displayContent = computed(() =>
  props.streamingContent || props.draft?.content || ''
)

const readTime = computed(() =>
  props.draft ? wordCountToReadTime(props.draft.word_count) : ''
)

function toggleEdit() {
  if (!editing.value) {
    editContent.value = displayContent.value
    editing.value = true
  } else {
    editing.value = false
  }
}

async function updateContent() {
  if (!props.draft) return
  try {
    await updateAiDraft(props.draft.id, { content: editContent.value })
    editing.value = false
    updateOk.value = true
    setTimeout(() => { updateOk.value = false }, 2000)
    emit('saved')
  } catch {}
}

async function copyContent() {
  await navigator.clipboard.writeText(displayContent.value)
  copied.value = true
  setTimeout(() => { copied.value = false }, 2000)
}
</script>

<style scoped>
.story-result { display: flex; flex-direction: column; gap: 16px; }

.title-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.result-header h3 { font-size: 18px; font-weight: 700; color: var(--accent-moon); }
.saved-badge {
  font-size: 11px; color: var(--success);
  background: rgba(129, 199, 132, 0.1);
  border: 1px solid rgba(129, 199, 132, 0.3);
  border-radius: 10px; padding: 2px 8px;
  white-space: nowrap;
}
.meta { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

.story-content {
  max-height: 300px; overflow-y: auto;
  padding: 12px;
  background: var(--bg-secondary);
  border-radius: 12px;
}
.text { font-size: 14px; line-height: 1.8; color: var(--text-primary); white-space: pre-wrap; }

.edit-textarea {
  width: 100%; background: var(--bg-secondary);
  border: 1px solid var(--accent-ai); border-radius: 12px;
  color: var(--text-primary); font-size: 14px; line-height: 1.8;
  padding: 12px; resize: vertical;
}

.actions { display: flex; gap: 8px; flex-wrap: wrap; }

.tip-msg { font-size: 12px; color: var(--success); text-align: center; }
</style>
