<template>
  <div class="error-page">
    <div class="error-content">
      <div class="error-icon">
        <a-icon type="file-search" style="font-size: 72px; color: #faad14" />
      </div>
      <div class="error-info">
        <h1 class="error-title">404</h1>
        <h2 class="error-subtitle">页面不存在</h2>
        <p class="error-description">
          抱歉，您访问的页面不存在或已被删除。请检查网址是否正确。
        </p>
        <div class="error-actions">
          <a-space>
            <a-button type="primary" @click="goHome"> 返回首页 </a-button>
            <a-button @click="goBack"> 返回上页 </a-button>
          </a-space>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";

const router = useRouter();

/**
 * 返回首页
 */
const goHome = () => {
  router.push("/");
};

/**
 * 返回上一页
 */
const goBack = () => {
  router.go(-1);
};
</script>

<style scoped>
.error-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%);
  padding: 20px;
}

.error-content {
  text-align: center;
  background: white;
  border-radius: 12px;
  padding: 60px 40px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  max-width: 500px;
  width: 100%;
}

.error-icon {
  margin-bottom: 30px;
}

.error-title {
  font-size: 72px;
  font-weight: bold;
  color: #faad14;
  margin: 0 0 10px 0;
  line-height: 1;
}

.error-subtitle {
  font-size: 24px;
  color: #262626;
  margin: 0 0 20px 0;
  font-weight: 500;
}

.error-description {
  font-size: 16px;
  color: #8c8c8c;
  margin: 0 0 40px 0;
  line-height: 1.6;
}

.error-actions {
  margin-top: 30px;
}

@media (max-width: 768px) {
  .error-content {
    padding: 40px 20px;
  }

  .error-title {
    font-size: 48px;
  }

  .error-subtitle {
    font-size: 20px;
  }
}
</style>
