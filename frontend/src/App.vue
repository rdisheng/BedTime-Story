<template>
  <div id="app-root">
    <RouterView />
    <NavBar v-if="showNav" />
    <PinModal v-if="showPinModal" @close="showPinModal = false" @success="onPinSuccess" />
  </div>
</template>

<script setup>
import { ref, computed, provide, watch } from 'vue'
import { useRoute } from 'vue-router'
import NavBar from '@/components/common/NavBar.vue'
import PinModal from '@/components/common/PinModal.vue'

const route = useRoute()
const showNav = computed(() => route.meta.showNav !== false)
const showPinModal = ref(false)

provide('showPinModal', showPinModal)

function onPinSuccess() {
  showPinModal.value = false
}
</script>
