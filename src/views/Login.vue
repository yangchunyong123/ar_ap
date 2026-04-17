<template>
  <div :style="containerStyle">
    <a-card :style="cardStyle" :body-style="{ padding: '24px' }">
      <div style="text-align: center; margin-bottom: 32px">
        <h1
          style="font-size: 28px; font-weight: 600; color: #262626; margin: 0"
        >
          核销系统
        </h1>
      </div>

      <a-form
        :model="formData"
        :rules="rules"
        @finish="handleLogin"
        layout="vertical"
        size="large"
      >
        <a-form-item name="email" style="margin-bottom: 16px">
          <a-input
            v-model:value="formData.email"
            placeholder="请输入邮箱"
            :prefix="h(UserOutlined)"
          />
        </a-form-item>

        <a-form-item name="password" style="margin-bottom: 16px">
          <a-input-password
            v-model:value="formData.password"
            placeholder="请输入密码"
            :prefix="h(LockOutlined)"
          />
        </a-form-item>

        <a-form-item style="margin-bottom: 16px">
          <div
            style="
              display: flex;
              justify-content: space-between;
              align-items: center;
            "
          >
            <a-checkbox v-model:checked="formData.remember">
              记住密码
            </a-checkbox>
            <a href="#" style="color: #1890ff">忘记密码？</a>
          </div>
        </a-form-item>

        <a-form-item>
          <a-button
            type="primary"
            html-type="submit"
            :loading="loading"
            style="width: 100%; height: 48px; font-size: 16px"
          >
            登录
          </a-button>
        </a-form-item>
      </a-form>
    </a-card>
  </div>
</template>

<script setup>
import { ref, reactive, h, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/user";
import { message } from "ant-design-vue";
import { UserOutlined, LockOutlined } from "@ant-design/icons-vue";

const router = useRouter();
const userStore = useUserStore();

const loading = ref(false);

const formData = reactive({
  email: "",
  password: "",
  remember: false,
});

onMounted(() => {
  const savedEmail = localStorage.getItem("rememberedEmail");
  const savedPassword = localStorage.getItem("rememberedPassword");
  if (savedEmail && savedPassword) {
    formData.email = savedEmail;
    formData.password = savedPassword;
    formData.remember = true;
  }
});

const rules = {
  email: [
    { required: true, message: "请输入邮箱", trigger: "blur" },
    { type: "email", message: "请输入正确的邮箱格式", trigger: "blur" },
  ],
  password: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 6, max: 20, message: "密码长度为6-20个字符", trigger: "blur" },
  ],
};

// 登录处理
const handleLogin = async () => {
  loading.value = true;

  try {
    const success = await userStore.login(
      formData.email,
      formData.password,
      formData.remember
    );

    if (success) {
      message.success("登录成功！");
      if (formData.remember) {
        localStorage.setItem("rememberedEmail", formData.email);
        localStorage.setItem("rememberedPassword", formData.password);
      } else {
        localStorage.removeItem("rememberedEmail");
        localStorage.removeItem("rememberedPassword");
      }
      router.push("/");
    } else {
      message.error("邮箱或密码错误！");
    }
  } catch (error) {
    message.error("登录失败，请稍后重试！");
  } finally {
    loading.value = false;
  }
};

// 样式配置
const containerStyle = {
  minHeight: "100vh",
  background: "white",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  padding: "20px",
};

const cardStyle = {
  width: "400px",
  boxShadow: "0 4px 12px rgba(0, 0, 0, 0.15)",
  borderRadius: "8px",
};
</script>
