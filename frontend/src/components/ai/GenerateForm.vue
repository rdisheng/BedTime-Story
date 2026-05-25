<template>
  <div class="generate-form card">
    <div class="field">
      <label>🎭 故事风格</label>
      <div class="chips">
        <button v-for="s in styles" :key="s" class="chip" :class="{ active: form.style === s }" @click="form.style = s">{{ s }}</button>
      </div>
    </div>

    <div class="field">
      <label>📏 故事篇幅</label>
      <div class="chips">
        <button v-for="l in lengths" :key="l.value" class="chip" :class="{ active: form.length_type === l.value }" @click="form.length_type = l.value">{{ l.label }}</button>
      </div>
    </div>

    <div class="field-row">
      <div class="field">
        <label>男主角名（可选）</label>
        <input v-model="form.character_a" type="text" class="input" placeholder="小狐狸" />
      </div>
      <div class="field">
        <label>女主角名（可选）</label>
        <input v-model="form.character_b" type="text" class="input" placeholder="小兔子" />
      </div>
    </div>

    <div class="field">
      <label>📍 故事地点（可选）</label>
      <input v-model="form.location" type="text" class="input" placeholder="森林小屋、海边小镇..." />
    </div>

    <div class="field">
      <label>💡 主题关键词（可选，逗号分隔）</label>
      <input v-model="form.keywords" type="text" class="input" placeholder="星空、初见、雨天..." />
    </div>

    <div class="field">
      <label>✨ 你的想法（可选）</label>
      <textarea v-model="form.extra" class="textarea" rows="3" placeholder="比如：写一个两人在图书馆偶然相遇的故事..." />
    </div>

    <button class="btn btn-ai btn-full" :disabled="generating" @click="submit">
      <span v-if="generating" class="spinner" style="width:16px;height:16px;border-width:2px;border-top-color:#fff" />
      <span v-else>✨ 一键生成故事</span>
    </button>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

defineProps({ generating: Boolean })
const emit = defineEmits(['generate'])

const styles = ['浪漫', '童话', '奇幻', '温馨', '治愈']
const lengths = [
  { value: '短篇', label: '短篇·3分钟' },
  { value: '中篇', label: '中篇·5分钟' },
  { value: '长篇', label: '长篇·10分钟' },
]

const form = reactive({
  style: '浪漫',
  length_type: '中篇',
  character_a: '',
  character_b: '',
  location: '',
  keywords: '',
  extra: '',
})

function submit() {
  const params = {
    style: form.style,
    length_type: form.length_type,
    extra_message: form.extra || undefined,
    custom_params: {
      character_a: form.character_a || undefined,
      character_b: form.character_b || undefined,
      location: form.location || undefined,
      theme_keywords: form.keywords ? form.keywords.split(/[,，\s]+/).filter(Boolean) : undefined,
    },
  }
  emit('generate', params)
}
</script>

<style scoped>
.generate-form { display: flex; flex-direction: column; gap: 16px; }
.field { display: flex; flex-direction: column; gap: 6px; }
.field label { font-size: 13px; color: var(--text-secondary); }
.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.input, .textarea {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-primary);
  font-size: 14px;
  padding: 10px 12px;
  width: 100%;
  transition: border-color 0.2s;
}
.input:focus, .textarea:focus { border-color: var(--accent-ai); }
.textarea { resize: vertical; min-height: 80px; }
</style>
