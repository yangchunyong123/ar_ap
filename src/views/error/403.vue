<template>
  <div class="error-page">
    <div class="error-content">
      <div class="error-icon">
        <a-icon type="stop" style="font-size: 72px; color: #f5222d" />
      </div>
      <div class="error-info">
        <h1 class="error-title">403</h1>
        <h2 class="error-subtitle">访问被拒绝</h2>
        <p class="error-description">
          抱歉，您没有权限访问此页面。请联系管理员获取相应权限。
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
  background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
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
  color: #f5222d;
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
