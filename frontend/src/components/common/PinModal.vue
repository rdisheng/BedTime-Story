<template>
  <Teleport to="body">
    <div class="overlay" @click.self="$emit('close')">
      <div class="modal slide-up-enter-active">
        <div class="modal-header">
          <span class="moon">🌙</span>
          <h2>输入专属密码</h2>
          <p>此区域仅限男友使用</p>
        </div>

        <div class="pin-inputs">
          <input
            v-for="(_, i) in 6"
            :key="i"
            :ref="el => inputs[i] = el"
            v-model="digits[i]"
            type="password"
            inputmode="numeric"
            maxlength="1"
            class="pin-digit"
            :class="{ filled: digits[i] }"
            @input="onInput(i)"
            @keydown.backspace="onBackspace(i)"
            @paste.prevent="onPaste($event)"
          />
        </div>

        <p v-if="error" class="error-msg">{{ error }}</p>

        <button class="btn btn-primary btn-full" :disabled="loading" @click="submit">
          <span v-if="loading" class="spinner" style="width:16px;height:16px;border-width:2px" />
          <span v-else>确认进入</span>
        </button>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth.js'

const emit = defineEmits(['close', 'success'])
const authStore = useAuthStore()

const digits = ref(Array(6).fill(''))
const inputs = ref([])
const error = ref('')
const loading = ref(false)

onMounted(() => inputs.value[0]?.focus())

function onInput(i) {
  const val = digits.value[i]
  if (val && i < 5) inputs.value[i + 1]?.focus()
  error.value = ''
}

function onBackspace(i) {
  if (!digits.value[i] && i > 0) {
    digits.value[i - 1] = ''
    inputs.value[i - 1]?.focus()
  }
}

function onPaste(e) {
  const text = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6)
  text.split('').forEach((ch, i) => { digits.value[i] = ch })
  inputs.value[Math.min(text.length, 5)]?.focus()
}

async function submit() {
  const pin = digits.value.join('')
  if (pin.length < 6) { error.value = '请输入完整的6位密码'; return }
  loading.value = true
  try {
    await authStore.verify(pin)
    emit('success')
    const redirect = sessionStorage.getItem('redirectAfterAuth')
    if (redirect) sessionStorage.removeItem('redirectAfterAuth')
  } catch {
    error.value = '密码错误，请重试'
    digits.value = Array(6).fill('')
    inputs.value[0]?.focus()
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.7);
  display: flex; align-items: flex-end; justify-content: center;
  z-index: 200;
}

.modal {
  width: 100%; max-width: 480px;
  background: var(--bg-secondary);
  border-radius: 24px 24px 0 0;
  padding: 32px 24px 40px;
  display: flex; flex-direction: column; gap: 24px;
}

.modal-header {
  text-align: center;
  display: flex; flex-direction: column; align-items: center; gap: 8px;
}
.moon { font-size: 40px; }
h2 { font-size: 20px; font-weight: 700; color: var(--text-primary); }
p { font-size: 13px; color: var(--text-muted); }

.pin-inputs {
  display: flex; justify-content: center; gap: 10px;
}
.pin-digit {
  width: 44px; height: 52px;
  border: 2px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-card);
  color: var(--text-primary);
  font-size: 20px;
  text-align: center;
  transition: border-color 0.2s;
}
.pin-digit:focus { border-color: var(--accent-moon); }
.pin-digit.filled { border-color: var(--accent-soft); }

.error-msg {
  text-align: center;
  color: var(--danger);
  font-size: 13px;
}
</style>
