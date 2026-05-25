<template>
  <div class="bubble-wrap" :class="message.role">
    <div class="bubble">
      <span v-if="message.role === 'assistant'" class="ai-icon">✨</span>
      <div class="content" v-html="formattedContent" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  message: { type: Object, required: true },
})

const formattedContent = computed(() =>
  props.message.content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
)
</script>

<style scoped>
.bubble-wrap {
  display: flex;
  margin-bottom: 12px;
}
.bubble-wrap.user { justify-content: flex-end; }
.bubble-wrap.assistant { justify-content: flex-start; }

.bubble {
  max-width: 85%;
  padding: 10px 14px;
  border-radius: 16px;
  font-size: 14px;
  line-height: 1.7;
  position: relative;
}

.user .bubble {
  background: var(--accent-moon);
  color: #0f1b2d;
  border-bottom-right-radius: 4px;
}

.assistant .bubble {
  background: var(--bg-card);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
  border: 1px solid var(--border-color);
}

.ai-icon {
  position: absolute;
  top: -6px; left: -6px;
  font-size: 14px;
}

.content { white-space: pre-wrap; word-break: break-word; }
</style>
