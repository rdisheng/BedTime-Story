<template>
  <div>
    <TopBar title="⬆️ 上传管理" />

    <PinModal v-if="showPin" @close="showPin = false" @success="onPinSuccess" />

    <div class="page-container">
      <div v-if="!authStore.isAuthenticated" class="empty-state" style="padding-top:100px">
        <span class="icon">🔒</span>
        <span>此页面需要身份验证</span>
        <button class="btn btn-primary" @click="showPin = true">输入密码</button>
      </div>

      <div v-else class="inner">
        <!-- Upload form -->
        <div class="card section">
          <h2 class="card-title">新建故事</h2>

          <!-- Import from AI draft -->
          <button class="btn btn-ai" style="margin-bottom:12px" @click="showDraftPicker = true">
            ✨ 从 AI 草稿导入
          </button>

          <div class="field">
            <label>故事标题 *</label>
            <input v-model="form.title" class="input" placeholder="请输入标题" />
          </div>
          <div class="field">
            <label>简介</label>
            <textarea v-model="form.description" class="textarea" rows="2" placeholder="一两句话介绍故事..." />
          </div>
          <div class="field">
            <label>系列分类</label>
            <input v-model="form.series" class="input" placeholder="默认" />
          </div>
          <div class="field">
            <label>封面图（可选）</label>
            <input type="file" accept="image/*" @change="onCoverChange" class="file-input" />
            <img v-if="coverPreview" :src="coverPreview" class="cover-preview" />
          </div>
          <div class="field">
            <label>音频文件 *</label>
            <input type="file" accept="audio/*" @change="onAudioChange" class="file-input" />
          </div>
          <div v-if="uploadProgress > 0 && uploadProgress < 100" class="progress-wrap">
            <div class="progress-bar-outer">
              <div class="progress-bar-inner" :style="{ width: uploadProgress + '%' }" />
            </div>
            <span>{{ uploadProgress }}%</span>
          </div>

          <button class="btn btn-primary btn-full" :disabled="uploading || !form.title || !audioFile" @click="submit">
            <span v-if="uploading" class="spinner" style="width:16px;height:16px;border-width:2px" />
            <span v-else>上传并发布</span>
          </button>

          <p v-if="uploadError" class="error-msg">{{ uploadError }}</p>
          <p v-if="uploadSuccess" class="success-msg">发布成功！🎉</p>
        </div>

        <!-- Uploaded stories -->
        <div class="card section">
          <h2 class="card-title">已上传故事</h2>
          <div v-if="stories.length === 0" class="empty-state" style="padding:20px">
            <span>还没有上传任何故事</span>
          </div>
          <div v-for="s in stories" :key="s.id" class="story-row">
            <span class="story-title-text">{{ s.title }}</span>
            <span class="story-date">{{ formatDate(s.created_at) }}</span>
            <button class="del-btn" @click="removeStory(s.id)">🗑</button>
          </div>
        </div>
      </div>
    </div>

    <!-- AI Draft picker modal -->
    <Teleport to="body">
      <div v-if="showDraftPicker" class="overlay" @click.self="showDraftPicker = false">
        <div class="draft-picker card">
          <h3>选择 AI 草稿</h3>
          <div v-for="d in aiDrafts" :key="d.id" class="draft-row" @click="importDraft(d)">
            <span>{{ d.title }}</span>
            <span class="meta-text">{{ d.style }}·{{ d.length_type }}</span>
          </div>
          <div v-if="aiDrafts.length === 0" class="empty-state" style="padding:16px">
            <span>暂无 AI 草稿</span>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import TopBar from '@/components/common/TopBar.vue'
import PinModal from '@/components/common/PinModal.vue'
import { useAuthStore } from '@/stores/auth.js'
import { uploadAudio, uploadCover, createStory, getStories, deleteStory, getAiDrafts } from '@/api/index.js'
import { formatDate } from '@/utils/index.js'

const authStore = useAuthStore()
const showPin = ref(!authStore.isAuthenticated)
const stories = ref([])
const aiDrafts = ref([])
const showDraftPicker = ref(false)

const form = ref({ title: '', description: '', series: '默认' })
const audioFile = ref(null)
const coverFile = ref(null)
const coverPreview = ref('')
const uploading = ref(false)
const uploadProgress = ref(0)
const uploadError = ref('')
const uploadSuccess = ref(false)

function onPinSuccess() {
  showPin.value = false
  loadData()
}

function onAudioChange(e) { audioFile.value = e.target.files[0] }

function onCoverChange(e) {
  coverFile.value = e.target.files[0]
  if (coverFile.value) {
    const reader = new FileReader()
    reader.onload = ev => { coverPreview.value = ev.target.result }
    reader.readAsDataURL(coverFile.value)
  }
}

async function submit() {
  uploadError.value = ''
  uploadSuccess.value = false
  uploading.value = true
  try {
    let audioUrl = ''
    let coverUrl = ''
    let duration = null

    if (coverFile.value) {
      const coverData = await uploadCover(coverFile.value)
      coverUrl = coverData.url
    }

    const audioData = await uploadAudio(audioFile.value, e => {
      uploadProgress.value = Math.round((e.loaded / e.total) * 100)
    })
    audioUrl = audioData.url
    duration = audioData.duration

    await createStory({
      title: form.value.title,
      description: form.value.description || undefined,
      series: form.value.series || '默认',
      audio_url: audioUrl,
      cover_url: coverUrl || undefined,
      duration,
    })

    uploadSuccess.value = true
    form.value = { title: '', description: '', series: '默认' }
    audioFile.value = null
    coverFile.value = null
    coverPreview.value = ''
    uploadProgress.value = 0
    await loadData()
  } catch (e) {
    uploadError.value = e.response?.data?.detail || '上传失败，请重试'
  } finally {
    uploading.value = false
  }
}

async function removeStory(id) {
  if (!confirm('确认删除？')) return
  await deleteStory(id)
  stories.value = stories.value.filter(s => s.id !== id)
}

async function loadData() {
  const data = await getStories({ page_size: 100 })
  stories.value = data.data
  try {
    aiDrafts.value = await getAiDrafts()
  } catch { aiDrafts.value = [] }
}

function importDraft(draft) {
  form.value.title = draft.title
  form.value.description = draft.content?.split('\n\n').slice(1).join('\n\n').slice(0, 100) || ''
  showDraftPicker.value = false
}

onMounted(() => {
  if (authStore.isAuthenticated) loadData()
})
</script>

<style scoped>
.inner { padding: 68px 16px 0; display: flex; flex-direction: column; gap: 16px; }
.card-title { font-size: 16px; font-weight: 600; margin-bottom: 14px; }
.section { }

.field { display: flex; flex-direction: column; gap: 6px; margin-bottom: 12px; }
.field label { font-size: 13px; color: var(--text-secondary); }
.input, .textarea {
  background: var(--bg-secondary); border: 1px solid var(--border-color);
  border-radius: 10px; color: var(--text-primary); font-size: 14px; padding: 10px 12px;
}
.textarea { resize: vertical; }
.file-input { font-size: 13px; color: var(--text-secondary); }
.cover-preview { width: 80px; height: 80px; object-fit: cover; border-radius: 8px; margin-top: 6px; }

.progress-wrap { display: flex; align-items: center; gap: 8px; }
.progress-bar-outer { flex: 1; height: 4px; background: var(--border-color); border-radius: 2px; }
.progress-bar-inner { height: 100%; background: var(--accent-moon); border-radius: 2px; transition: width 0.2s; }

.error-msg { color: var(--danger); font-size: 13px; text-align: center; }
.success-msg { color: var(--success); font-size: 13px; text-align: center; }

.story-row {
  display: flex; align-items: center; gap: 10px; padding: 10px 0;
  border-bottom: 1px solid var(--border-color);
}
.story-title-text { flex: 1; font-size: 14px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.story-date { font-size: 12px; color: var(--text-muted); flex-shrink: 0; }
.del-btn { background: none; color: var(--text-muted); font-size: 16px; flex-shrink: 0; }

.overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.7);
  display: flex; align-items: center; justify-content: center;
  z-index: 200; padding: 20px;
}
.draft-picker {
  width: 100%; max-width: 400px;
  max-height: 70vh; overflow-y: auto;
  display: flex; flex-direction: column; gap: 12px;
}
.draft-picker h3 { font-size: 16px; font-weight: 600; }
.draft-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px; background: var(--bg-secondary); border-radius: 10px;
  cursor: pointer;
}
.draft-row:active { opacity: 0.8; }
.meta-text { font-size: 12px; color: var(--text-muted); }
</style>
