import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Antd from 'ant-design-vue'
import zhCN from 'ant-design-vue/es/locale/zh_CN';
import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'
import advancedFormat from 'dayjs/plugin/advancedFormat'
dayjs.extend(advancedFormat)
import router from './router'
import App from './App.vue'
import { useUserStore } from './stores/user'
import './style.css'
import 'ant-design-vue/dist/reset.css'
import DefaultAvatar from './components/DefaultAvatar.vue'; // 导入 DefaultAvatar 组件

// 调试环境变量加载情况

// 设置 dayjs 全局中文语言�?dayjs.locale('zh-cn')

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(Antd)
app.component('DefaultAvatar', DefaultAvatar); // 全局注册 DefaultAvatar 组件

app.config.warnHandler = (msg, vm, trace) => {
  // 忽略特定�?ResizeObserver 警告
  if (msg.includes('ResizeObserver loop completed with undelivered notifications')) {
    return;
  }
  // 处理其他警告

};

// 全局错误处理 - 忽略浏览器扩展相关的错误
window.addEventListener('error', (event) => {
  // 忽略浏览器扩展相关的错误
  if (
    event.message?.includes('Extension context invalidated') ||
    event.message?.includes('browser-polyfill') ||
    event.message?.includes('cdp-session') ||
    event.filename?.includes('browser-polyfill') ||
    event.filename?.includes('chrome-extension://') ||
    event.filename?.includes('moz-extension://')
  ) {
    event.preventDefault(); // 阻止错误显示在控制台
    return true; // 表示错误已处理
  }
  return false; // 其他错误正常处理
});

// 处理未捕获的 Promise 错误
window.addEventListener('unhandledrejection', (event) => {
  // 忽略浏览器扩展相关的 Promise 错误
  const errorMessage = event.reason?.message || event.reason?.toString() || '';
  if (
    errorMessage.includes('Extension context invalidated') ||
    errorMessage.includes('browser-polyfill') ||
    errorMessage.includes('cdp-session')
  ) {
    event.preventDefault(); // 阻止错误显示在控制台
    return;
  }
  // 其他错误正常处理
});

app.mount('#app')

// 初始化用户状态
const userStore = useUserStore()
userStore.initUser()
