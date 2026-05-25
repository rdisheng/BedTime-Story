import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { verifyPin } from '@/api/index.js'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('pin_token') || '')
  const isAuthenticated = computed(() => !!token.value)

  async function verify(pin) {
    const data = await verifyPin(pin)
    token.value = data.access_token
    localStorage.setItem('pin_token', data.access_token)
  }

  function logout() {
    token.value = ''
    localStorage.removeItem('pin_token')
  }

  return { token, isAuthenticated, verify, logout }
})
