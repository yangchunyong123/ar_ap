<template>
  <div v-if="visible" class="global-loading-overlay">
    <div class="global-loading-content">
      <a-spin size="large" :spinning="true">
        <div class="loading-text">{{ message }}</div>
      </a-spin>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useGlobalError } from "@/composables/useRequest";

const props = defineProps({
  visible: {
    type: Boolean,
    default: false,
  },
  message: {
    type: String,
    default: "加载中...",
  },
});

// 使用全局错误状态
const { globalLoading } = useGlobalError();

// 计算是否显示加载状态
const visible = computed(() => {
  return props.visible || globalLoading.value;
});
</script>

<style scoped>
.global-loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(2px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  transition: all 0.3s ease;
}

.global-loading-content {
  text-align: center;
  padding: 40px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  min-width: 200px;
}

.loading-text {
  margin-top: 16px;
  font-size: 16px;
  color: #666;
  font-weight: 500;
}

:deep(.ant-spin-dot) {
  font-size: 24px;
}

:deep(.ant-spin-dot-item) {
  background-color: #1890ff;
}

/* 暗色主题适配 */
@media (prefers-color-scheme: dark) {
  .global-loading-overlay {
    background-color: rgba(0, 0, 0, 0.8);
  }

  .global-loading-content {
    background: #1f1f1f;
    color: #fff;
  }

  .loading-text {
    color: #ccc;
  }
}
</style>
