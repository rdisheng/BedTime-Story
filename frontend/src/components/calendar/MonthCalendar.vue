<template>
  <div class="calendar">
    <div class="cal-header">
      <button class="nav-btn" @click="changeMonth(-1)">‹</button>
      <span class="month-label">{{ year }}年{{ month + 1 }}月</span>
      <button class="nav-btn" @click="changeMonth(1)">›</button>
    </div>

    <div class="weekdays">
      <span v-for="d in weekdays" :key="d">{{ d }}</span>
    </div>

    <div class="days">
      <span v-for="i in firstDayOfWeek" :key="'b' + i" class="blank" />
      <button
        v-for="d in daysInMonth"
        :key="d"
        class="day"
        :class="{
          today: isToday(d),
          'has-story': hasStory(d),
          selected: selectedDay === d,
        }"
        @click="selectDay(d)"
      >{{ d }}</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { getCalendar } from '@/api/index.js'

const emit = defineEmits(['select'])

const now = new Date()
const year = ref(now.getFullYear())
const month = ref(now.getMonth())
const selectedDay = ref(now.getDate())
const storyDates = ref([])

const weekdays = ['日', '一', '二', '三', '四', '五', '六']

const daysInMonth = computed(() => new Date(year.value, month.value + 1, 0).getDate())
const firstDayOfWeek = computed(() => new Date(year.value, month.value, 1).getDay())

function isToday(d) {
  return year.value === now.getFullYear() && month.value === now.getMonth() && d === now.getDate()
}

function hasStory(d) {
  const dateStr = `${year.value}-${String(month.value + 1).padStart(2,'0')}-${String(d).padStart(2,'0')}`
  return storyDates.value.includes(dateStr)
}

function selectDay(d) {
  selectedDay.value = d
  const dateStr = `${year.value}-${String(month.value + 1).padStart(2,'0')}-${String(d).padStart(2,'0')}`
  emit('select', dateStr)
}

async function loadCalendar() {
  try {
    const data = await getCalendar(year.value, month.value + 1)
    storyDates.value = data.dates
  } catch {
    storyDates.value = []
  }
}

function changeMonth(delta) {
  let m = month.value + delta
  let y = year.value
  if (m < 0) { m = 11; y-- }
  if (m > 11) { m = 0; y++ }
  month.value = m
  year.value = y
  selectedDay.value = null
  loadCalendar()
}

onMounted(loadCalendar)
</script>

<style scoped>
.calendar {
  background: var(--bg-card);
  border-radius: 16px;
  padding: 16px;
}

.cal-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 12px;
}
.month-label { font-size: 15px; font-weight: 600; color: var(--text-primary); }
.nav-btn { background: none; color: var(--text-secondary); font-size: 22px; padding: 0 8px; }

.weekdays {
  display: grid; grid-template-columns: repeat(7, 1fr);
  text-align: center; margin-bottom: 4px;
  font-size: 11px; color: var(--text-muted);
}

.days {
  display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px;
}

.blank { }

.day {
  aspect-ratio: 1;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; color: var(--text-secondary);
  border-radius: 50%; background: none;
  position: relative;
  transition: background 0.15s;
}
.day.today { color: var(--accent-moon); font-weight: 700; }
.day.has-story::after {
  content: '';
  position: absolute; bottom: 3px; left: 50%; transform: translateX(-50%);
  width: 4px; height: 4px; border-radius: 50%;
  background: var(--accent-soft);
}
.day.selected { background: var(--accent-moon); color: #0f1b2d; font-weight: 700; }
.day:active { transform: scale(0.9); }
</style>
