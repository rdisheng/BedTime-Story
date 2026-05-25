import { ref } from 'vue'
import { defineStore } from 'pinia'
import { getAiDrafts, deleteAiDraft } from '@/api/index.js'
import { useAuthStore } from '@/stores/auth.js'

export const useAiStore = defineStore('ai', () => {
  const isGenerating = ref(false)
  const streamingContent = ref('')
  const currentDraft = ref(null)
  const drafts = ref([])
  const messages = ref([])

  async function fetchDrafts() {
    try {
      drafts.value = await getAiDrafts()
    } catch {
      drafts.value = []
    }
  }

  async function streamGenerate(endpoint, params) {
    const authStore = useAuthStore()
    isGenerating.value = true
    streamingContent.value = ''

    const response = await fetch(`/api/ai/${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${authStore.token}`,
      },
      body: JSON.stringify(params),
    })

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop()
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const data = JSON.parse(line.slice(6))
          if (data.type === 'content') {
            streamingContent.value += data.delta
          } else if (data.type === 'done') {
            isGenerating.value = false
            if (data.ai_story_id) {
              await fetchDrafts()
              currentDraft.value = drafts.value.find(d => d.id === data.ai_story_id) || null
            }
          } else if (data.type === 'error') {
            isGenerating.value = false
            throw new Error(data.message)
          }
        } catch (e) {
          if (e.message && !e.message.includes('JSON')) throw e
        }
      }
    }
    isGenerating.value = false
  }

  async function removeDraft(id) {
    await deleteAiDraft(id)
    drafts.value = drafts.value.filter(d => d.id !== id)
    if (currentDraft.value?.id === id) currentDraft.value = null
  }

  function reset() {
    streamingContent.value = ''
    messages.value = []
    currentDraft.value = null
    isGenerating.value = false
  }

  return {
    isGenerating, streamingContent, currentDraft, drafts, messages,
    fetchDrafts, streamGenerate, removeDraft, reset,
  }
})
