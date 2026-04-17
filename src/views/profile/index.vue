<template>
  <div class="profile-container">
    <a-card title="个人中心" :bordered="false">
      <a-row :gutter="24">
        <!-- 左侧个人信息 -->
        <a-col :span="8">
          <a-card title="个人信息" size="small">
            <div class="profile-info">
              <div class="avatar-section">
                <a-avatar :size="80" :src="userInfo.avatar">
                  {{ userInfo.username?.charAt(0)?.toUpperCase() }}
                </a-avatar>
                <a-button
                  type="link"
                  size="small"
                  @click="showAvatarModal = true"
                >
                  更换头像
                </a-button>
              </div>

              <a-descriptions :column="1" size="small">
                <a-descriptions-item label="用户名">
                  {{ userInfo.username }}
                </a-descriptions-item>
                <a-descriptions-item label="邮箱">
                  {{ userInfo.email }}
                </a-descriptions-item>
                <a-descriptions-item label="手机号">
                  {{ userInfo.phone || "未设置" }}
                </a-descriptions-item>
                <a-descriptions-item label="注册时间">
                  {{ formatDate(userInfo.date_joined) }}
                </a-descriptions-item>
                <a-descriptions-item label="最后登录">
                  {{ formatDate(userInfo.last_login) }}
                </a-descriptions-item>
              </a-descriptions>
            </div>
          </a-card>
        </a-col>

        <!-- 右侧操作区域 -->
        <a-col :span="16">
          <a-tabs v-model:activeKey="activeTab">
            <!-- 基本信息编辑 -->
            <a-tab-pane key="basic" tab="基本信息">
              <a-form
                :model="basicForm"
                :rules="basicRules"
                layout="vertical"
                @finish="updateBasicInfo"
              >
                <a-row :gutter="16">
                  <a-col :span="12">
                    <a-form-item label="用户名" name="username">
                      <a-input v-model:value="basicForm.username" disabled />
                    </a-form-item>
                  </a-col>
                  <a-col :span="12">
                    <a-form-item label="邮箱" name="email">
                      <a-input v-model:value="basicForm.email" />
                    </a-form-item>
                  </a-col>
                </a-row>

                <a-row :gutter="16">
                  <a-col :span="12">
                    <a-form-item label="手机号" name="phone">
                      <a-input v-model:value="basicForm.phone" />
                    </a-form-item>
                  </a-col>
                  <a-col :span="12">
                    <a-form-item label="真实姓名" name="real_name">
                      <a-input v-model:value="basicForm.real_name" />
                    </a-form-item>
                  </a-col>
                </a-row>

                <a-form-item>
                  <a-button
                    type="primary"
                    html-type="submit"
                    :loading="loading"
                  >
                    保存修改
                  </a-button>
                </a-form-item>
              </a-form>
            </a-tab-pane>

            <!-- 密码修改 -->
            <a-tab-pane key="password" tab="修改密码">
              <a-form
                :model="passwordForm"
                :rules="passwordRules"
                layout="vertical"
                @finish="changePassword"
              >
                <a-form-item label="当前密码" name="old_password">
                  <a-input-password v-model:value="passwordForm.old_password" />
                </a-form-item>

                <a-form-item label="新密码" name="new_password">
                  <a-input-password v-model:value="passwordForm.new_password" />
                </a-form-item>

                <a-form-item label="确认新密码" name="confirm_password">
                  <a-input-password
                    v-model:value="passwordForm.confirm_password"
                  />
                </a-form-item>

                <a-form-item>
                  <a-button
                    type="primary"
                    html-type="submit"
                    :loading="loading"
                  >
                    修改密码
                  </a-button>
                </a-form-item>
              </a-form>
            </a-tab-pane>

            <!-- 安全设置 -->
            <a-tab-pane key="security" tab="安全设置">
              <a-list>
                <a-list-item>
                  <a-list-item-meta
                    title="登录密码"
                    description="定期更换密码可以提高账户安全性"
                  />
                  <a-button @click="activeTab = 'password'">修改</a-button>
                </a-list-item>

                <a-list-item>
                  <a-list-item-meta
                    title="邮箱验证"
                    :description="userInfo.email_verified ? '已验证' : '未验证'"
                  />
                  <a-button v-if="!userInfo.email_verified" type="primary">
                    验证邮箱
                  </a-button>
                  <a-tag v-else color="green">已验证</a-tag>
                </a-list-item>

                <a-list-item>
                  <a-list-item-meta
                    title="手机验证"
                    :description="userInfo.phone_verified ? '已验证' : '未验证'"
                  />
                  <a-button v-if="!userInfo.phone_verified" type="primary">
                    验证手机
                  </a-button>
                  <a-tag v-else color="green">已验证</a-tag>
                </a-list-item>
              </a-list>
            </a-tab-pane>
          </a-tabs>
        </a-col>
      </a-row>
    </a-card>

    <!-- 头像上传模态框 -->
    <a-modal
      v-model:open="showAvatarModal"
      title="更换头像"
      @ok="uploadAvatar"
      @cancel="showAvatarModal = false"
    >
      <a-upload
        v-model:file-list="avatarFileList"
        :before-upload="beforeAvatarUpload"
        list-type="picture-card"
        :show-upload-list="false"
      >
        <div v-if="avatarUrl">
          <img
            :src="avatarUrl"
            alt="avatar"
            style="width: 100%; height: 100%; object-fit: cover"
          />
        </div>
        <div v-else>
          <a-icon type="plus" />
          <div style="margin-top: 8px">上传</div>
        </div>
      </a-upload>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { message } from "ant-design-vue";
import { useUserStore } from "@/stores/user";
import dayjs from "dayjs";

const userStore = useUserStore();
const loading = ref(false);
const activeTab = ref("basic");
const showAvatarModal = ref(false);
const avatarFileList = ref([]);
const avatarUrl = ref("");

// 用户信息
const userInfo = computed(() => userStore.userInfo);

// 基本信息表单
const basicForm = reactive({
  username: "",
  email: "",
  phone: "",
  real_name: "",
});

// 密码修改表单
const passwordForm = reactive({
  old_password: "",
  new_password: "",
  confirm_password: "",
});

// 表单验证规则
const basicRules = {
  email: [
    { required: true, message: "请输入邮箱地址" },
    { type: "email", message: "请输入有效的邮箱地址" },
  ],
  phone: [{ pattern: /^1[3-9]\d{9}$/, message: "请输入有效的手机号码" }],
};

const passwordRules = {
  old_password: [{ required: true, message: "请输入当前密码" }],
  new_password: [
    { required: true, message: "请输入新密码" },
    { min: 8, message: "密码长度至少8位" },
    {
      pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      message: "密码必须包含大小写字母和数字",
    },
  ],
  confirm_password: [
    { required: true, message: "请确认新密码" },
    {
      validator: (rule, value) => {
        if (value !== passwordForm.new_password) {
          return Promise.reject("两次输入的密码不一致");
        }
        return Promise.resolve();
      },
    },
  ],
};

/**
 * 格式化日期
 * @param {string} date - 日期字符串
 * @returns {string} 格式化后的日期
 */
const formatDate = (date) => {
  if (!date) return "未知";
  return dayjs(date).format("YYYY-MM-DD HH:mm:ss");
};

/**
 * 初始化表单数据
 */
const initFormData = () => {
  const user = userInfo.value;
  basicForm.username = user.username || "";
  basicForm.email = user.email || "";
  basicForm.phone = user.phone || "";
  basicForm.real_name = user.real_name || "";
  avatarUrl.value = user.avatar || "";
};

/**
 * 更新基本信息
 * @param {Object} values - 表单数据
 */
const updateBasicInfo = async (values) => {
  try {
    loading.value = true;
    // 这里调用API更新用户信息
    // await userAPI.updateProfile(values)
    message.success("基本信息更新成功");
    await userStore.refreshUserInfo();
  } catch (error) {

    message.error("更新失败，请重试");
  } finally {
    loading.value = false;
  }
};

/**
 * 修改密码
 * @param {Object} values - 表单数据
 */
const changePassword = async (values) => {
  try {
    loading.value = true;
    const success = await userStore.changePassword(
      values.old_password,
      values.new_password
    );
    if (success) {
      message.success("密码修改成功");
      // 重置表单
      passwordForm.old_password = "";
      passwordForm.new_password = "";
      passwordForm.confirm_password = "";
    }
  } catch (error) {

  } finally {
    loading.value = false;
  }
};

/**
 * 头像上传前验证
 * @param {File} file - 上传的文件
 * @returns {boolean} 是否允许上传
 */
const beforeAvatarUpload = (file) => {
  const isJpgOrPng = file.type === "image/jpeg" || file.type === "image/png";
  if (!isJpgOrPng) {
    message.error("只能上传 JPG/PNG 格式的图片!");
    return false;
  }
  const isLt2M = file.size / 1024 / 1024 < 2;
  if (!isLt2M) {
    message.error("图片大小不能超过 2MB!");
    return false;
  }

  // 预览图片
  const reader = new FileReader();
  reader.onload = (e) => {
    avatarUrl.value = e.target.result;
  };
  reader.readAsDataURL(file);

  return false; // 阻止自动上传
};

/**
 * 上传头像
 */
const uploadAvatar = async () => {
  try {
    loading.value = true;
    // 这里调用API上传头像
    // await userAPI.uploadAvatar(avatarFile)
    message.success("头像更新成功");
    showAvatarModal.value = false;
    await userStore.refreshUserInfo();
  } catch (error) {

    message.error("上传失败，请重试");
  } finally {
    loading.value = false;
  }
};

// 组件挂载时初始化数据
onMounted(() => {
  initFormData();
});
</script>

<style scoped>
.profile-container {
  padding: 24px;
}

.profile-info {
  text-align: center;
}

.avatar-section {
  margin-bottom: 24px;
}

.avatar-section .ant-avatar {
  margin-bottom: 8px;
}

:deep(.ant-descriptions-item-label) {
  font-weight: 500;
}

:deep(.ant-upload-select-picture-card) {
  width: 100px;
  height: 100px;
}
</style>
