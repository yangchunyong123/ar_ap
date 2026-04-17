<template>
  <!-- 全局错误提示 -->
  <a-modal
    v-model:open="showErrorModal"
    title="系统错误"
    :footer="null"
    :closable="true"
    :mask-closable="false"
    @cancel="handleClose"
  >
    <div class="error-content">
      <div class="error-icon">
        <a-icon
          type="exclamation-circle"
          style="color: #ff4d4f; font-size: 48px"
        />
      </div>

      <div class="error-info">
        <h3 class="error-title">{{ errorTitle }}</h3>
        <p class="error-message">{{ errorMessage }}</p>

        <!-- 错误详情（开发环境显示） -->
        <a-collapse v-if="showDetails && errorDetails" ghost>
          <a-collapse-panel key="details" header="错误详情">
            <pre class="error-details">{{ errorDetails }}</pre>
          </a-collapse-panel>
        </a-collapse>
      </div>

      <div class="error-actions">
        <a-space>
          <a-button @click="handleClose">关闭</a-button>
          <a-button type="primary" @click="handleRetry" v-if="canRetry">
            重试
          </a-button>
          <a-button @click="handleReload">刷新页面</a-button>
        </a-space>
      </div>
    </div>
  </a-modal>

  <!-- 网络错误提示�?-->
  <div v-if="showNetworkError" class="network-error-bar">
    <a-alert
      :message="networkErrorMessage"
      type="error"
      show-icon
      closable
      @close="hideNetworkError"
    >
      <template #action>
        <a-button size="small" type="text" @click="checkConnection">
          检查连�?
        </a-button>
      </template>
    </a-alert>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { useGlobalError } from "@/composables/useRequest";
import { message } from "ant-design-vue";

const { globalError, clearGlobalError } = useGlobalError();

// 错误模态框状�?const showErrorModal = ref(false);
const retryCallback = ref(null);

// 网络错误状�?const showNetworkError = ref(false);
const networkErrorMessage = ref("");

// 是否显示开发环境的错误详情
const showDetails = computed(() => {
  return import.meta.env.DEV;
});

// 错误信息
const errorTitle = computed(() => {
  if (!globalError.value) return "";

  const error = globalError.value;
  if (error.response) {
    const status = error.response.status;
    switch (status) {
      case 400:
        return "请求错误";
      case 401:
        return "未授权访问";
      case 403:
        return "权限不足";
      case 404:
        return "资源不存在";
      case 422:
        return "数据验证失败";
      case 429:
        return "请求过于频繁";
      case 500:
        return "服务器错误";
      default:
        return `请求失败 (${status})`;
    }
  } else if (error.request) {
    return "网络连接失败";
  } else {
    return "系统错误";
  }
});

const errorMessage = computed(() => {
  if (!globalError.value) return "";

  const error = globalError.value;
  if (error.response && error.response.data) {
    return (
      error.response.data.message || error.response.data.detail || error.message
    );
  }
  return error.message || "未知错误";
});

const errorDetails = computed(() => {
  if (!globalError.value || !showDetails.value) return "";

  const error = globalError.value;
  return JSON.stringify(
    {
      message: error.message,
      stack: error.stack,
      response: error.response
        ? {
            status: error.response.status,
            data: error.response.data,
          }
        : null,
      config: error.config
        ? {
            url: error.config.url,
            method: error.config.method,
            data: error.config.data,
          }
        : null,
    },
    null,
    2
  );
});

const canRetry = computed(() => {
  return !!retryCallback.value;
});

// 监听全局错误变化
watch(
  globalError,
  (error) => {
    if (error) {
      handleGlobalError(error);
    }
  },
  { immediate: true }
);

/**
 * 处理全局错误
 * @param {Error} error - 错误对象
 */
const handleGlobalError = (error) => {


  // 网络错误特殊处理
  if (error.request && !error.response) {
    showNetworkErrorBar("网络连接失败，请检查网络设置");
    return;
  }

  // 显示错误模态框
  showErrorModal.value = true;
};

/**
 * 显示网络错误提示�? * @param {string} message - 错误消息
 */
const showNetworkErrorBar = (message) => {
  networkErrorMessage.value = message;
  showNetworkError.value = true;

  // 5秒后自动隐藏
  setTimeout(() => {
    showNetworkError.value = false;
  }, 5000);
};

/**
 * 隐藏网络错误提示�? */
const hideNetworkError = () => {
  showNetworkError.value = false;
};

/**
 * 检查网络连�? */
const checkConnection = async () => {
  try {
    // 尝试发送一个简单的请求来检查连�?    await fetch("/api/health", { method: "HEAD" });
    message.success("网络连接正常");
    hideNetworkError();
  } catch (error) {
    message.error("网络连接仍然存在问题");
  }
};

/**
 * 关闭错误模态框
 */
const handleClose = () => {
  showErrorModal.value = false;
  clearGlobalError();
  retryCallback.value = null;
};

/**
 * 重试操作
 */
const handleRetry = async () => {
  if (retryCallback.value) {
    try {
      await retryCallback.value();
      handleClose();
      message.success("重试成功");
    } catch (error) {
      message.error("重试失败");
    }
  }
};

/**
 * 刷新页面
 */
const handleReload = () => {
  window.location.reload();
};

/**
 * 设置重试回调
 * @param {Function} callback - 重试回调函数
 */
const setRetryCallback = (callback) => {
  retryCallback.value = callback;
};

// 暴露方法给父组件
defineExpose({
  setRetryCallback,
  showNetworkErrorBar,
});
</script>

<style scoped>
.error-content {
  text-align: center;
  padding: 20px 0;
}

.error-icon {
  margin-bottom: 20px;
}

.error-title {
  font-size: 20px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 12px 0;
}

.error-message {
  font-size: 14px;
  color: #8c8c8c;
  margin: 0 0 20px 0;
  line-height: 1.6;
}

.error-details {
  background: #f5f5f5;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  padding: 12px;
  font-size: 12px;
  color: #666;
  text-align: left;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
  word-break: break-all;
}

.error-actions {
  margin-top: 24px;
}

.network-error-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 9998;
  padding: 8px 16px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

:deep(.ant-alert) {
  border-radius: 0;
}

/* 暗色主题适配 */
@media (prefers-color-scheme: dark) {
  .error-details {
    background: #1f1f1f;
    border-color: #434343;
    color: #ccc;
  }

  .network-error-bar {
    background: #1f1f1f;
  }
}
</style>
