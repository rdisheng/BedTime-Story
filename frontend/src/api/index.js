import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('pin_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('pin_token')
    }
    return Promise.reject(err)
  },
)

// Auth
export const verifyPin = (pin) => api.post('/auth/verify', { pin })

// Stories
export const getStories = (params) => api.get('/stories', { params })
export const getStory = (id) => api.get(`/stories/${id}`)
export const createStory = (data) => api.post('/stories', data)
export const updateStory = (id, data) => api.put(`/stories/${id}`, data)
export const deleteStory = (id) => api.delete(`/stories/${id}`)
export const incrementPlay = (id) => api.post(`/stories/${id}/play`)
export const getCalendar = (year, month) => api.get(`/stories/calendar/${year}/${month}`)

// Comments
export const getComments = (storyId) => api.get(`/stories/${storyId}/comments`)
export const createComment = (storyId, data) => api.post(`/stories/${storyId}/comments`, data)
export const getUnreadCount = () => api.get('/comments/unread-count')
export const getAllComments = (storyId) => api.get('/comments', { params: storyId ? { story_id: storyId } : {} })
export const markCommentRead = (id) => api.put(`/comments/${id}/read`)

// Reactions
export const getReactions = (storyId) => api.get(`/stories/${storyId}/reactions`)
export const addReaction = (storyId, emoji) => api.post(`/stories/${storyId}/reactions`, { emoji })

// Upload
export const uploadAudio = (file, onProgress) =>
  api.post('/upload/audio', (() => { const fd = new FormData(); fd.append('file', file); return fd })(), {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  })

export const uploadCover = (file) =>
  api.post('/upload/cover', (() => { const fd = new FormData(); fd.append('file', file); return fd })(), {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

// AI
export const getAiDrafts = () => api.get('/ai/stories')
export const getAiDraft = (id) => api.get(`/ai/stories/${id}`)
export const createAiDraft = (data) => api.post('/ai/stories', data)
export const updateAiDraft = (id, data) => api.put(`/ai/stories/${id}`, data)
export const deleteAiDraft = (id) => api.delete(`/ai/stories/${id}`)
export const markAiRecorded = (id, storyId) => api.post(`/ai/stories/${id}/mark-recorded`, { story_id: storyId })

export default api
