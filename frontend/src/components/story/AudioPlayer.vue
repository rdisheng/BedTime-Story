<template>
  <div class="audio-player">
    <audio ref="audioRef" :src="audioSrc" @timeupdate="onTimeUpdate" @loadedmetadata="onMetadata" @ended="onEnded" @error="onError" />

    <!-- Progress bar -->
    <div class="progress-bar" @click="seek" ref="progressBar">
      <div class="progress-fill" :style="{ width: progressPct + '%' }" />
      <div class="progress-thumb" :style="{ left: progressPct + '%' }" />
    </div>

    <div class="time-row">
      <span>{{ formatDuration(currentTime) }}</span>
      <span>{{ formatDuration(totalDuration) }}</span>
    </div>

    <!-- Controls -->
    <div class="controls">
      <button class="ctrl-btn" @click="skip(-15)">⏪ 15s</button>
      <button class="play-btn" @click="togglePlay">
        <span v-if="!isPlaying">▶</span>
        <span v-else>⏸</span>
      </button>
      <button class="ctrl-btn" @click="skip(15)">15s ⏩</button>
    </div>

    <!-- Extra controls -->
    <div class="extra-controls">
      <!-- Speed -->
      <div class="speed-selector">
        <button
          v-for="s in speeds"
          :key="s"
          class="chip"
          :class="{ active: speed === s }"
          @click="setSpeed(s)"
        >{{ s }}x</button>
      </div>

      <!-- Sleep timer -->
      <div class="sleep-selector">
        <button class="chip" :class="{ active: sleepTimerActive }" @click="showSleepMenu = !showSleepMenu">
          😴 {{ sleepTimerActive ? sleepLabel : '定时' }}
        </button>
        <div v-if="showSleepMenu" class="sleep-menu">
          <button v-for="m in [15, 30, 45, 60]" :key="m" class="sleep-opt" @click="setSleep(m)">{{ m }} 分钟</button>
          <button class="sleep-opt danger" @click="clearSleep">取消定时</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { usePlayerStore } from '@/stores/player.js'
import { formatDuration } from '@/utils/index.js'
import '@/assets/styles/player.css'

const props = defineProps({
  audioSrc: { type: String, required: true },
  storyId: { type: Number, required: true },
})

const playerStore = usePlayerStore()
const audioRef = ref(null)
const progressBar = ref(null)
const isPlaying = ref(false)
const currentTime = ref(0)
const totalDuration = ref(0)
const speed = ref(1)
const speeds = [0.75, 1, 1.25, 1.5, 2]
const showSleepMenu = ref(false)
const sleepTimerActive = ref(false)
const sleepLabel = ref('')
const sleepTimeout = ref(null)

const progressPct = computed(() =>
  totalDuration.value ? (currentTime.value / totalDuration.value) * 100 : 0
)

watch(() => props.audioSrc, () => {
  currentTime.value = 0
  isPlaying.value = false
})

function togglePlay() {
  const a = audioRef.value
  if (!a) return
  if (isPlaying.value) {
    a.pause()
    isPlaying.value = false
    playerStore.isPlaying = false
  } else {
    a.play()
    isPlaying.value = true
    playerStore.isPlaying = true
  }
}

function onTimeUpdate() {
  const a = audioRef.value
  if (!a) return
  currentTime.value = a.currentTime
  playerStore.progress = a.currentTime
  playerStore.saveProgress(props.storyId, a.currentTime)
}

function onMetadata() {
  const a = audioRef.value
  if (!a) return
  totalDuration.value = a.duration
  playerStore.duration = a.duration
  const saved = JSON.parse(localStorage.getItem('player_progress') || '{}')
  if (saved[props.storyId]) a.currentTime = saved[props.storyId]
}

function onEnded() {
  isPlaying.value = false
  playerStore.isPlaying = false
}

function onError() {
  isPlaying.value = false
}

function seek(e) {
  const rect = progressBar.value.getBoundingClientRect()
  const ratio = (e.clientX - rect.left) / rect.width
  const a = audioRef.value
  if (a && totalDuration.value) {
    a.currentTime = ratio * totalDuration.value
  }
}

function skip(secs) {
  const a = audioRef.value
  if (a) a.currentTime = Math.max(0, Math.min(a.currentTime + secs, totalDuration.value))
}

function setSpeed(s) {
  speed.value = s
  if (audioRef.value) audioRef.value.playbackRate = s
}

function setSleep(minutes) {
  clearSleep()
  sleepTimerActive.value = true
  sleepLabel.value = `${minutes}min`
  showSleepMenu.value = false
  sleepTimeout.value = setTimeout(() => {
    if (audioRef.value) audioRef.value.pause()
    isPlaying.value = false
    playerStore.isPlaying = false
    sleepTimerActive.value = false
  }, minutes * 60 * 1000)
}

function clearSleep() {
  if (sleepTimeout.value) clearTimeout(sleepTimeout.value)
  sleepTimerActive.value = false
  sleepLabel.value = ''
  showSleepMenu.value = false
}

onUnmounted(clearSleep)
</script>

<style scoped>
.audio-player {
  display: flex; flex-direction: column; gap: 12px;
  padding: 16px;
  background: var(--bg-card);
  border-radius: 20px;
}

.progress-bar {
  position: relative; height: 4px;
  background: var(--border-color);
  border-radius: 2px; cursor: pointer;
}
.progress-fill { height: 100%; background: var(--accent-moon); border-radius: 2px; }
.progress-thumb {
  position: absolute; top: 50%; width: 14px; height: 14px;
  background: var(--accent-moon); border-radius: 50%;
  transform: translate(-50%, -50%);
}

.time-row {
  display: flex; justify-content: space-between;
  font-size: 11px; color: var(--text-muted);
}

.controls {
  display: flex; align-items: center; justify-content: center; gap: 24px;
}
.ctrl-btn {
  background: none; color: var(--text-secondary); font-size: 13px;
}
.play-btn {
  width: 56px; height: 56px; border-radius: 50%;
  background: var(--accent-moon); color: #0f1b2d;
  font-size: 22px; display: flex; align-items: center; justify-content: center;
}

.extra-controls {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
}

.speed-selector, .sleep-selector { display: flex; gap: 6px; position: relative; }

.sleep-menu {
  position: absolute; bottom: 100%; left: 0;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 12px; padding: 8px;
  display: flex; flex-direction: column; gap: 4px;
  z-index: 10; white-space: nowrap;
}
.sleep-opt {
  background: none; color: var(--text-primary); font-size: 13px; padding: 6px 12px;
  text-align: left; border-radius: 8px;
}
.sleep-opt:hover { background: var(--bg-card); }
.sleep-opt.danger { color: var(--danger); }
</style>
