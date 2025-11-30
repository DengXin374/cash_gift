<script setup>
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/user'

// 不需要登录的页面白名单
const whiteList = ['/pages/login/index', '/pages/webview/index']

onLaunch(() => {
  console.log('App Launch')
  // Check login status on app launch
  const userStore = useUserStore()
  userStore.checkLoginStatus()
  
  // 全局路由拦截 - 检查登录状态
  const pages = getCurrentPages()
  if (pages.length > 0) {
    const currentPage = pages[pages.length - 1]
    const currentPath = '/' + currentPage.route
    
    if (!whiteList.includes(currentPath) && !userStore.isLoggedIn) {
      uni.reLaunch({ url: '/pages/login/index' })
    }
  }
})

onShow(() => {
  console.log('App Show')
})

onHide(() => {
  console.log('App Hide')
})
</script>

<style lang="scss">
/* Import global styles (includes variables, base styles, and utilities) */
@import '@/styles/index.scss';
</style>
