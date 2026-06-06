<template>
  <div>
    <TopBar title="✨ AI 故事创作助手" :show-back="true">
      <template #right>
        <button class="drafts-btn" @click="openDrafts">
          草稿列表
          <span v-if="aiStore.drafts.length > 0" class="draft-count">{{ aiStore.drafts.length }}</span>
        </button>
      </template>
    </TopBar>

    <PinModal v-if="showPin" @close="handlePinClose" @success="onPinSuccess" />

    <div class="page-container">
      <div v-if="!authStore.isAuthenticated" class="empty-state" style="padding-top:100px">
        <span class="icon">🔒</span>
        <span>此功能仅限男友使用</span>
        <button class="btn btn-ai" @click="showPin = true">输入密码</button>
      </div>

      <div v-else class="inner">

        <!-- 保存提示 toast -->
        <Transition name="fade">
          <div v-if="savedToast" class="saved-toast">
            💾 《{{ savedToast }}》已保存到草稿
          </div>
        </Transition>

        <!-- 当前有草稿时显示「生成新故事」入口 -->
        <div v-if="aiStore.currentDraft && !aiStore.isGenerating" class="new-story-bar">
          <span class="new-story-tip">当前故事已在草稿列表中</span>
          <button class="btn btn-ai" style="padding:8px 16px;font-size:13px" @click="startNew">
            📝 生成新故事
          </button>
        </div>

        <!-- Generate form (collapsible) -->
        <details class="section" :open="showForm">
          <summary class="section-summary" @click.prevent="showForm = !showForm">
            🎭 故事生成参数 {{ showForm ? '▲' : '▼' }}
          </summary>
          <div v-show="showForm" style="margin-top:12px">
            <GenerateForm :generating="aiStore.isGenerating" @generate="onGenerate" />
          </div>
        </details>

        <!-- Chat area -->
        <div class="section" v-if="messages.length > 0 || aiStore.isGenerating">
          <h2 class="section-title">对话记录</h2>
          <div class="chat-area" ref="chatArea">
            <ChatBubble v-for="(m, i) in messages" :key="i" :message="m" />
            <ChatBubble
              v-if="aiStore.isGenerating && aiStore.streamingContent"
              :message="{ role: 'assistant', content: aiStore.streamingContent }"
            />
            <div v-if="aiStore.isGenerating && !aiStore.streamingContent" class="typing-indicator">
              <span /><span /><span />
            </div>
          </div>

          <!-- Continue chat input -->
          <div class="chat-input-wrap">
            <input
              v-model="chatInput"
              class="chat-input"
              placeholder="继续和 AI 对话，比如「把结尾改得更有余韵」..."
              @keydown.enter="sendChat"
            />
            <button class="send-btn btn btn-ai" :disabled="aiStore.isGenerating || !chatInput.trim()" @click="sendChat">发送</button>
          </div>
        </div>

        <!-- Story result -->
        <div class="section" v-if="aiStore.currentDraft || (aiStore.isGenerating && aiStore.streamingContent)">
          <StoryResult
            :draft="aiStore.currentDraft"
            :streaming-content="aiStore.isGenerating ? aiStore.streamingContent : ''"
            @regenerate="regenerate"
            @mark-recorded="showMarkRecorded = true"
            @new-story="startNew"
            @saved="onSaved"
          />
        </div>

        <!-- Mark recorded dialog -->
        <Teleport to="body">
          <div v-if="showMarkRecorded" class="overlay" @click.self="showMarkRecorded = false">
            <div class="card mark-dialog">
              <h3>标记为已录制</h3>
              <p>选择对应的已上传故事：</p>
              <select v-model="linkStoryId" class="input select">
                <option :value="null">-- 选择故事 --</option>
                <option v-for="s in uploadedStories" :key="s.id" :value="s.id">{{ s.title }}</option>
              </select>
              <div style="display:flex;gap:8px;margin-top:12px">
                <button class="btn btn-secondary" @click="showMarkRecorded = false">取消</button>
                <button class="btn btn-primary" :disabled="!linkStoryId" @click="doMarkRecorded">确认</button>
              </div>
            </div>
          </div>
        </Teleport>
      </div>
    </div>

    <DraftDrawer
      :show="showDrawer"
      :drafts="aiStore.drafts"
      @close="showDrawer = false"
      @select="onSelectDraft"
      @delete="onDeleteDraft"
    />
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import TopBar from '@/components/common/TopBar.vue'
import PinModal from '@/components/common/PinModal.vue'
import GenerateForm from '@/components/ai/GenerateForm.vue'
import ChatBubble from '@/components/ai/ChatBubble.vue'
import StoryResult from '@/components/ai/StoryResult.vue'
import DraftDrawer from '@/components/ai/DraftDrawer.vue'
import { useAuthStore } from '@/stores/auth.js'
import { useAiStore } from '@/stores/ai.js'
import { getStories, getAiDraft, markAiRecorded } from '@/api/index.js'

const authStore = useAuthStore()
const aiStore = useAiStore()
const router = useRouter()

const showPin = ref(!authStore.isAuthenticated)
const showDrawer = ref(false)
const showForm = ref(true)
const messages = ref([])
const chatInput = ref('')
const chatArea = ref(null)
const showMarkRecorded = ref(false)
const linkStoryId = ref(null)
const uploadedStories = ref([])
const currentAiStoryId = ref(null)
const savedToast = ref('')

function handlePinClose() {
  showPin.value = false
  if (!authStore.isAuthenticated) router.push('/')
}

function onPinSuccess() {
  showPin.value = false
  loadData()
}

async function loadData() {
  await aiStore.fetchDrafts()
  const data = await getStories({ page_size: 100 })
  uploadedStories.value = data.data
}

// 开始生成新故事——当前草稿已在 DB，直接重置视图
function startNew() {
  if (aiStore.currentDraft) {
    showSavedToast(aiStore.currentDraft.title)
  }
  aiStore.reset()
  messages.value = []
  currentAiStoryId.value = null
  showForm.value = true
  aiStore.fetchDrafts()
}

function showSavedToast(title) {
  savedToast.value = title
  setTimeout(() => { savedToast.value = '' }, 3000)
}

async function onGenerate(params) {
  // 不再 reset：把当前草稿保留在 DB，直接切换视图
  aiStore.currentDraft = null
  aiStore.streamingContent = ''
  aiStore.isGenerating = false
  messages.value = []
  showForm.value = false
  messages.value.push({ role: 'user', content: buildUserMessage(params) })
  try {
    await aiStore.streamGenerate('chat/story', params)
    if (aiStore.currentDraft) {
      currentAiStoryId.value = aiStore.currentDraft.id
      const fullDraft = await getAiDraft(aiStore.currentDraft.id)
      aiStore.currentDraft = fullDraft
      messages.value.push({ role: 'assistant', content: fullDraft.content })
    }
  } catch (e) {
    messages.value.push({ role: 'assistant', content: `生成失败：${e.message}` })
    showForm.value = true
  }
  await scrollToBottom()
}

function buildUserMessage(params) {
  let msg = `生成一个${params.style}风格、${params.length_type}的故事`
  if (params.extra_message) msg += `：${params.extra_message}`
  return msg
}

async function sendChat() {
  if (!chatInput.value.trim() || aiStore.isGenerating) return
  const msg = chatInput.value.trim()
  chatInput.value = ''
  messages.value.push({ role: 'user', content: msg })
  await scrollToBottom()

  try {
    await aiStore.streamGenerate('chat', {
      message: msg,
      ai_story_id: currentAiStoryId.value,
      style: '浪漫',
      length_type: '中篇',
    })
    if (aiStore.currentDraft?.id) {
      const fullDraft = await getAiDraft(aiStore.currentDraft.id)
      aiStore.currentDraft = fullDraft
      messages.value.push({ role: 'assistant', content: fullDraft.content })
    } else if (aiStore.streamingContent) {
      messages.value.push({ role: 'assistant', content: aiStore.streamingContent })
    }
    aiStore.streamingContent = ''
  } catch (e) {
    messages.value.push({ role: 'assistant', content: `出错了：${e.message}` })
  }
  await scrollToBottom()
}

async function regenerate() {
  if (!aiStore.currentDraft) return
  messages.value = []
  try {
    await aiStore.streamGenerate(`stories/${aiStore.currentDraft.id}/regenerate`, {})
    if (aiStore.currentDraft?.id) {
      const fullDraft = await getAiDraft(aiStore.currentDraft.id)
      aiStore.currentDraft = fullDraft
    }
  } catch {}
}

async function scrollToBottom() {
  await nextTick()
  if (chatArea.value) chatArea.value.scrollTop = chatArea.value.scrollHeight
}

async function openDrafts() {
  await aiStore.fetchDrafts()
  showDrawer.value = true
}

async function onSelectDraft(draft) {
  showDrawer.value = false
  const fullDraft = await getAiDraft(draft.id)
  aiStore.currentDraft = fullDraft
  currentAiStoryId.value = draft.id
  showForm.value = false
  messages.value = [{ role: 'assistant', content: fullDraft.content }]
}

async function onDeleteDraft(id) {
  await aiStore.removeDraft(id)
  if (currentAiStoryId.value === id) {
    currentAiStoryId.value = null
    aiStore.currentDraft = null
    messages.value = []
    showForm.value = true
  }
}

async function doMarkRecorded() {
  if (!aiStore.currentDraft || !linkStoryId.value) return
  await markAiRecorded(aiStore.currentDraft.id, linkStoryId.value)
  showMarkRecorded.value = false
  await aiStore.fetchDrafts()
}

function onSaved() {}

onMounted(() => {
  if (authStore.isAuthenticated) loadData()
})
</script>

<style scoped>
.inner { padding: 68px 16px 0; display: flex; flex-direction: column; gap: 16px; }
.section { }
.section-title { font-size: 15px; font-weight: 600; color: var(--text-secondary); margin-bottom: 8px; }

details.section { }
.section-summary {
  font-size: 15px; font-weight: 600; color: var(--text-secondary);
  cursor: pointer; list-style: none; padding: 4px 0;
  user-select: none;
}
.section-summary::-webkit-details-marker { display: none; }

/* 草稿按钮 + 数量角标 */
.drafts-btn {
  background: none; color: var(--accent-ai); font-size: 13px;
  display: flex; align-items: center; gap: 4px;
}
.draft-count {
  background: var(--accent-ai); color: #fff;
  font-size: 10px; font-weight: 700;
  min-width: 16px; height: 16px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center; padding: 0 4px;
}

/* 保存提示 */
.saved-toast {
  position: fixed; top: 68px; left: 50%; transform: translateX(-50%);
  background: var(--bg-card); border: 1px solid var(--success);
  color: var(--success); font-size: 13px;
  padding: 8px 18px; border-radius: 20px;
  z-index: 150; white-space: nowrap;
  box-shadow: 0 4px 16px rgba(0,0,0,0.3);
}

/* 当前草稿提示栏 */
.new-story-bar {
  display: flex; align-items: center; justify-content: space-between;
  background: var(--bg-card); border: 1px solid var(--border-color);
  border-radius: 12px; padding: 10px 14px; gap: 12px;
}
.new-story-tip { font-size: 13px; color: var(--text-muted); }

.chat-area {
  max-height: 400px; overflow-y: auto;
  padding: 8px 0;
}

.chat-input-wrap { display: flex; gap: 8px; margin-top: 12px; }
.chat-input {
  flex: 1; background: var(--bg-card); border: 1px solid var(--border-color);
  border-radius: 24px; color: var(--text-primary); font-size: 14px;
  padding: 10px 16px;
}

.typing-indicator {
  display: flex; gap: 4px; padding: 12px;
}
.typing-indicator span {
  width: 8px; height: 8px; background: var(--text-muted); border-radius: 50%;
  animation: bounce 1.2s infinite;
}
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.7);
  display: flex; align-items: center; justify-content: center;
  z-index: 200; padding: 20px;
}
.mark-dialog { max-width: 360px; width: 100%; display: flex; flex-direction: column; gap: 12px; }
.mark-dialog h3 { font-size: 16px; font-weight: 600; }
.select {
  background: var(--bg-secondary); border: 1px solid var(--border-color);
  border-radius: 10px; color: var(--text-primary); font-size: 14px; padding: 10px 12px;
  width: 100%;
}
.input { width: 100%; }
</style>
