import { ref, watch } from 'vue'
import { defineStore } from 'pinia'

export const usePlayerStore = defineStore('player', () => {
  const currentStory = ref(null)
  const isPlaying = ref(false)
  const progress = ref(0)
  const duration = ref(0)
  const speed = ref(1)
  const sleepTimer = ref(null)

  const savedProgress = JSON.parse(localStorage.getItem('player_progress') || '{}')

  function loadStory(story) {
    currentStory.value = story
    isPlaying.value = false
    progress.value = savedProgress[story.id] || 0
  }

  function saveProgress(storyId, secs) {
    savedProgress[storyId] = secs
    localStorage.setItem('player_progress', JSON.stringify(savedProgress))
  }

  function clearSleepTimer() {
    if (sleepTimer.value) {
      clearTimeout(sleepTimer.value)
      sleepTimer.value = null
    }
  }

  function setSleepTimer(minutes, onStop) {
    clearSleepTimer()
    sleepTimer.value = setTimeout(() => {
      isPlaying.value = false
      onStop?.()
    }, minutes * 60 * 1000)
  }

  return {
    currentStory, isPlaying, progress, duration, speed, sleepTimer,
    loadStory, saveProgress, clearSleepTimer, setSleepTimer,
  }
})
