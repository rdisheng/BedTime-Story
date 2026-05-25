<template>
  <Teleport to="body">
    <div v-if="show" class="overlay" @click.self="$emit('close')">
      <div class="drawer">
        <div class="drawer-header">
          <h3>历史草稿</h3>
          <button class="close-btn" @click="$emit('close')">✕</button>
        </div>

        <div v-if="drafts.length === 0" class="empty-state">
          <span class="icon">📝</span>
          <span>暂无草稿</span>
        </div>

        <div class="draft-list">
          <div
            v-for="draft in drafts"
            :key="draft.id"
            class="draft-item"
            @click="$emit('select', draft)"
          >
            <div class="draft-icon">{{ draft.status === 'recorded' ? '✅' : '📝' }}</div>
            <div class="draft-info">
              <span class="draft-title">{{ draft.title }}</span>
              <span class="draft-meta">{{ draft.style }}·{{ draft.length_type }}  {{ draft.status === 'recorded' ? '已录制' : '草稿' }}  {{ formatDate(draft.created_at) }}</span>
            </div>
            <button class="del-btn" @click.stop="$emit('delete', draft.id)">🗑</button>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { formatDate } from '@/utils/index.js'

defineProps({
  show: Boolean,
  drafts: { type: Array, default: () => [] },
})
defineEmits(['close', 'select', 'delete'])
</script>

<style scoped>
.overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.6);
  z-index: 200;
  display: flex; justify-content: flex-end;
}

.drawer {
  width: min(360px, 100vw);
  height: 100%;
  background: var(--bg-secondary);
  display: flex; flex-direction: column;
  animation: slideIn 0.25s ease;
}

@keyframes slideIn {
  from { transform: translateX(100%); }
  to { transform: translateX(0); }
}

.drawer-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 16px;
  border-bottom: 1px solid var(--border-color);
}
.drawer-header h3 { font-size: 16px; font-weight: 600; }
.close-btn { background: none; color: var(--text-muted); font-size: 18px; }

.draft-list { flex: 1; overflow-y: auto; }

.draft-item {
  display: flex; align-items: center; gap: 12px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  transition: background 0.15s;
}
.draft-item:active { background: var(--bg-card); }

.draft-icon { font-size: 20px; flex-shrink: 0; }
.draft-info { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.draft-title { font-size: 14px; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.draft-meta { font-size: 11px; color: var(--text-muted); }

.del-btn { background: none; color: var(--text-muted); font-size: 16px; flex-shrink: 0; padding: 4px; }
</style>
