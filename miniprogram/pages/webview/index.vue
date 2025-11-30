<template>
  <view class="webview-page">
    <web-view :src="url" @message="handleMessage"></web-view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const url = ref('')

onLoad((options) => {
  const type = options.type || 'privacy'
  
  // Set page title based on type
  const titles = {
    privacy: '隐私政策',
    terms: '用户协议'
  }
  
  uni.setNavigationBarTitle({
    title: titles[type] || '详情'
  })
  
  // Set URL based on type (replace with actual URLs)
  const urls = {
    privacy: 'https://example.com/privacy',
    terms: 'https://example.com/terms'
  }
  
  url.value = urls[type] || urls.privacy
})

const handleMessage = (e) => {
  console.log('WebView message:', e.detail)
}
</script>

<style lang="scss" scoped>
.webview-page {
  width: 100%;
  height: 100vh;
}
</style>
