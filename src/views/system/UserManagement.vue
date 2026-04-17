<template>
  <div :style="{ background: 'transparent' }">
    <!-- 筛选操作区 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle">
        <a-col flex="auto">
          <a-input-search
            v-model:value="searchText"
            placeholder="搜索用户名、邮箱..."
            style="max-width: 300px"
            @search="handleSearch"
          />
        </a-col>
        <a-col>
          <a-space>
            <a-select
              v-model:value="statusFilter"
              placeholder="状态筛选"
              style="width: 120px"
              allowClear
              @change="handleSearch"
            >
              <a-select-option value="active">启用</a-select-option>
              <a-select-option value="inactive">禁用</a-select-option>
            </a-select>
            <a-button type="primary" @click="showAddModal">
              <template #icon><PlusOutlined /></template>
              新增用户
            </a-button>
          </a-space>
        </a-col>
      </a-row>
    </a-card>

    <!-- 数据列表区 -->
    <a-card :style="moduleCardStyle">
      <a-table
        :dataSource="filteredUsers"
        :columns="columns"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 'max-content' }"
        @change="handleTableChange"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <a-space :size="8">
              <a-button
                type="link"
                size="small"
                @click="handleViewDetail(record)"
              >
                <template #icon><EyeOutlined /></template>
                详情
              </a-button>
              <a-button type="link" size="small" @click="handleEdit(record)">
                <template #icon><EditOutlined /></template>
                编辑
              </a-button>
              <a-button
                type="link"
                size="small"
                @click="handleToggleStatus(record)"
              >
                <template #icon>
                  <StopOutlined v-if="record.status === 'active'" />
                  <PlayCircleOutlined v-else />
                </template>
                {{ record.status === "active" ? "禁用" : "启用" }}
              </a-button>
              <!-- 重置密码按钮，只有超级管理员可见 -->
              <a-button
                v-if="userStore.isSuperAdmin"
                type="link"
                size="small"
                @click="handleResetPassword(record)"
                style="color: #fa8c16"
              >
                <template #icon><KeyOutlined /></template>
                重置密码
              </a-button>
              <a-button
                type="link"
                danger
                size="small"
                @click="handleDelete(record)"
              >
                <template #icon><DeleteOutlined /></template>
                删除
              </a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 新增/编辑用户模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑用户' : '新增用户'"
      :confirm-loading="modalLoading"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
      width="600px"
    >
      <a-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        layout="vertical"
      >
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="userName" label="用户名">
              <a-input
                v-model:value="formData.userName"
                placeholder="请输入用户名"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="email" label="邮箱">
              <a-input
                v-model:value="formData.email"
                placeholder="请输入邮箱"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="role" label="角色">
              <a-select v-model:value="formData.role" placeholder="请选择角色">
                <a-select-option 
                  v-for="role in roles" 
                  :key="role.id" 
                  :value="role.id"
                >
                  {{ role.name }}
                </a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="status" label="状态">
              <a-select
                v-model:value="formData.status"
                placeholder="请选择状态"
              >
                <a-select-option value="active">启用</a-select-option>
                <a-select-option value="inactive">禁用</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-form-item v-if="!isEdit" name="password" label="密码">
          <a-input-password
            v-model:value="formData.password"
            placeholder="请输入密码"
          />
        </a-form-item>
        <a-form-item v-if="isEdit" name="oldPassword" label="旧密码">
          <a-input-password
            v-model:value="formData.oldPassword"
            placeholder="请输入旧密码"
            autocomplete="new-password"
          />
        </a-form-item>
        <a-form-item v-if="isEdit" name="newPassword" label="新密码">
          <a-input-password
            v-model:value="formData.newPassword"
            placeholder="请输入新密码"
            autocomplete="new-password"
          />
        </a-form-item>
        <a-form-item v-if="isEdit" name="confirmPassword" label="确认密码">
          <a-input-password
            v-model:value="formData.confirmPassword"
            placeholder="请再次输入新密码"
            autocomplete="new-password"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 用户详情模态框 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="用户详情"
      :footer="null"
      width="500px"
    >
      <a-descriptions :column="1" bordered v-if="selectedUser">
        <a-descriptions-item label="用户ID">{{
          selectedUser.user_id
        }}</a-descriptions-item>
        <a-descriptions-item label="用户名">{{
          selectedUser.username
        }}</a-descriptions-item>
        <a-descriptions-item label="邮箱">{{
          selectedUser.email
        }}</a-descriptions-item>
        <a-descriptions-item label="角色">{{          getRoleName(selectedUser.role)
        }}</a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusTag(selectedUser.status).color">
            {{ getStatusTag(selectedUser.status).text }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          selectedUser.created_at
        }}</a-descriptions-item>
        <a-descriptions-item label="最后登录">{{
          selectedUser.last_login
        }}</a-descriptions-item>
      </a-descriptions>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, h, onMounted } from "vue";
import { message, Modal } from "ant-design-vue";
import { formatDate } from "@/lib/utils";
import { usersAPI } from "@/api/users";
import { rolesAPI } from "@/api/roles";
import { useUserStore } from "@/stores/user";
import {
  PlusOutlined,
  UserOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  StopOutlined,
  PlayCircleOutlined,
  KeyOutlined,
} from "@ant-design/icons-vue";

// 用户数据结构
// User: { id, userId, userName, email, role, status, createTime, lastLogin }

// 用户存储
const userStore = useUserStore();

// 响应式数据
const loading = ref(false);
const searchText = ref("");
const statusFilter = ref(undefined);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const modalLoading = ref(false);
const isEdit = ref(false);
const selectedUser = ref(null);
const formRef = ref();

// 表单数据
const formData = reactive({
  userName: "",
  email: "",
  role: "",
  status: "active",
  password: "",
  oldPassword: "", // Add oldPassword field
  newPassword: "",
  confirmPassword: "",
});

// 表单验证规则
const formRules = {
  userName: [
    { required: true, message: "请输入用户名", trigger: "blur" },
    { min: 2, max: 20, message: "用户名长度为2-20个字符", trigger: "blur" },
  ],
  email: [
    { required: true, message: "请输入邮箱", trigger: "blur" },
    { type: "email", message: "请输入正确的邮箱格式", trigger: "blur" },
  ],
  role: [{ required: true, message: "请选择角色", trigger: "change" }],
  status: [{ required: true, message: "请选择状态", trigger: "change" }],
  password: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 6, message: "密码长度不能少于6位", trigger: "blur" },
  ],
  oldPassword: [
    {
      validator: async (_rule, value) => {
        if (
          isEdit.value &&
          (formData?.newPassword || formData?.confirmPassword) &&
          !value
        ) {
          return Promise.reject("请输入旧密码");
        }
        return Promise.resolve();
      },
      trigger: "blur",
    },
  ],
  newPassword: [{ min: 6, message: "新密码长度不能少于6位", trigger: "blur" }],
  confirmPassword: [
    {
      validator: async (_rule, value) => {
        if (isEdit.value && formData?.newPassword && !value) {
          return Promise.reject("请再次输入新密码");
        }
        if (value && value !== formData?.newPassword) {
          return Promise.reject("两次输入的密码不一致");
        }
        return Promise.resolve();
      },
      trigger: "blur",
    },
  ],
};

// 用户列表数据
const users = ref([]);
const pagination = ref({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 角色列表数据
const roles = ref([]);

// 获取用户列表
const fetchUsers = async () => {
  try {
    loading.value = true;
    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
      search: searchText.value || undefined,
      status: statusFilter.value || undefined,
    };

    const response = await usersAPI.getUsers(params);
    if (response.code === 200) {
      users.value = response.data.results;
      pagination.value.total = response.data.pagination.count;
    }
  } catch (error) {
    message.error("获取用户列表失败");
  } finally {
    loading.value = false;
  }
};

// 获取角色列表
const fetchRoles = async () => {
  try {
    const response = await rolesAPI.getRoles();
    if (response.code === 200) {
      roles.value = response.data.results.filter(role => role.status === 'active');
    }
  } catch (error) {
    message.error("获取角色列表失败");
  }
};

// 筛选后的用户数据
const filteredUsers = computed(() => {
  return users.value;
});

// 根据角色ID获取角色名称
const getRoleName = (roleId) => {
  // 处理空值情况
  if (!roleId) {
    return '未分配角色';
  }
  
  // 确保类型匹配（转换为数字进行比较）
  const role = roles.value.find(r => r.id === Number(roleId));
  return role ? role.name : '未知角色';
};

// 表格列配置
const columns = [
  {
    title: "用户信息",
    dataIndex: "username",
    key: "username",
    width: 180,
    align: "center",
    customRender: ({ text, record }) => {
      return h(
        "div",
        {
          style: {
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          },
        },
        [
          h("a-space", { size: 4, style: { whiteSpace: "nowrap" } }, [
            h(UserOutlined, { style: { color: "#1890ff", fontSize: "14px" } }),
            h("span", { style: { fontWeight: 500 } }, text),
            h(
              "a-tag",
              {
                size: "small",
                style: { margin: 0, fontSize: "11px", padding: "0 4px" },
              },
              record.user_id
            ),
          ]),
        ]
      );
    },
  },
  {
    title: "邮箱",
    dataIndex: "email",
    key: "email",
    width: 200,
    align: "center",
  },
  {
    title: "角色",
    dataIndex: "role",
    key: "role",
    width: 120,
    align: "center",
    customRender: ({ text }) => {
      return getRoleName(text);
    },
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 100,
    align: "center",
    customRender: ({ text }) => {
      const { color, text: statusText } = getStatusTag(text);
      return h("a-tag", { color }, statusText);
    },
  },
  {
    title: "创建时间",
    dataIndex: "created_at",
    key: "created_at",
    width: 160,
    align: "center",
    sorter: true,
  },
  {
    title: "最后登录",
    dataIndex: "last_login",
    key: "last_login",
    width: 160,
    align: "center",
    sorter: true,
  },
  {
    title: "操作",
    key: "action",
    width: 260,
    align: "center",
  },
];

// 模块卡片样式
const moduleCardStyle = {
  background: "#ffffff",
  borderRadius: "8px",
  boxShadow: "0 1px 4px rgba(0,21,41,.08)",
  border: "1px solid #f0f0f0",
  marginBottom: "16px",
};

// 状态标签配置
const getStatusTag = (status) => {
  const statusMap = {
    active: { color: "success", text: "启用" },
    inactive: { color: "error", text: "禁用" },
  };
  return statusMap[status] || { color: "default", text: "未知" };
};

// 搜索处理
const handleSearch = () => {
  pagination.value.current = 1;
  fetchUsers();
};

// 分页变化处理
const handleTableChange = (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  fetchUsers();
};

// 显示新增模态框
const showAddModal = () => {
  isEdit.value = false;
  resetForm();
  modalVisible.value = true;
};

// 查看详情
const handleViewDetail = (record) => {
  selectedUser.value = record;
  detailModalVisible.value = true;
};

// 编辑用户
const handleEdit = (record) => {
  isEdit.value = true;
  selectedUser.value = record;
  formData.userName = record.username;
  formData.email = record.email;
  formData.role = record.role;
  formData.status = record.status;
  modalVisible.value = true;
  // 清空密码字段，避免旧数据影响新的编辑操作
  formData.oldPassword = "";
  formData.newPassword = "";
  formData.confirmPassword = "";
};

// 删除用户
const handleDelete = (record) => {
  Modal.confirm({
    title: "确认删除",
    content: `确定要删除用户 "${record.username}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await usersAPI.deleteUser(record.id);
        if (response.code === 200) {
          message.success("删除成功！");
          fetchUsers();
        }
      } catch (error) {
        message.error("删除失败！");
      } finally {
        loading.value = false;
      }
    },
  });
};

/**
 * 重置用户密码
 * 只有超级管理员可以执行此操作
 * @param {Object} record - 用户记录
 */
const handleResetPassword = (record) => {
  Modal.confirm({
    title: "确认重置密码",
    content: `确定要重置用户 "${record.username}" 的密码吗？重置后的密码为：123456`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await usersAPI.resetPassword(record.id);
        if (response.code === 200) {
          message.success("密码重置成功！新密码为：123456");
        }
      } catch (error) {
        message.error("密码重置失败！");
      } finally {
        loading.value = false;
      }
    },
  });
};

// 切换用户状态
const handleToggleStatus = (record) => {
  const newStatus = record.status === "active" ? "inactive" : "active";
  const actionText = newStatus === "active" ? "启用" : "禁用";

  Modal.confirm({
    title: "确认操作",
    content: `确定要${actionText}用户 "${record.username}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await usersAPI.toggleUserStatus(record.id);
        if (response.code === 200) {
          message.success(`用户${actionText}成功`);
          fetchUsers();
        }
      } catch (error) {
        message.error(`用户${actionText}失败`);
      } finally {
        loading.value = false;
      }
    },
  });
};

// 模态框确定
const handleModalOk = async () => {
  try {
    await formRef.value.validate();
    modalLoading.value = true;

    const userData = {
      username: formData.userName,
      email: formData.email,
      phone: formData.phone || "",
      status: formData.status,
      role: formData.role, // 添加角色字段
    };

    if (isEdit.value && selectedUser.value) {
      // 编辑用户
      const response = await usersAPI.updateUser(
        selectedUser.value.id,
        userData
      );
      if (response.code === 200) {
        message.success("用户更新成功");
        if (formData.oldPassword || formData.newPassword) {
          try {
            // 确保传递旧密码，这里假设旧密码字段为 formData.oldPassword
            await usersAPI.changePassword(selectedUser.value.id, {
              oldPassword: formData.oldPassword,
              newPassword: formData.newPassword,
              confirmPassword: formData.confirmPassword,
            });
            message.success("密码修改成功");
          } catch (error) {
            let errorMessage = "密码修改失败";
            if (error.response && error.response.data) {
              // 首先检查是否有具体的错误信息
              if (error.response.data.data) {
                // 从序列化器错误中提取具体信息
                const errors = error.response.data.data;
                if (errors.newPassword && errors.newPassword.length > 0) {
                  errorMessage = errors.newPassword[0];
                } else if (errors.oldPassword && errors.oldPassword.length > 0) {
                  errorMessage = errors.oldPassword[0];
                } else if (errors.confirmPassword && errors.confirmPassword.length > 0) {
                  errorMessage = errors.confirmPassword[0];
                } else if (errors.non_field_errors && errors.non_field_errors.length > 0) {
                  errorMessage = errors.non_field_errors[0];
                } else {
                  // 如果有其他字段错误，取第一个
                  const firstErrorKey = Object.keys(errors)[0];
                  if (firstErrorKey && errors[firstErrorKey].length > 0) {
                    errorMessage = errors[firstErrorKey][0];
                  }
                }
              } else if (error.response.data.message) {
                errorMessage = error.response.data.message;
              }
            }
            message.error(errorMessage);
          }
        }
        fetchUsers();
      }
    } else {
      // 新增用户
      userData.password = formData.password;
      userData.confirm_password = formData.password;

      const response = await usersAPI.createUser(userData);
      if (response.code === 200) {
        message.success("用户创建成功");
        fetchUsers();
      }
    }

    modalVisible.value = false;
    resetForm();
  } catch (error) {
    if (error.response?.data?.data) {
      // 显示验证错误
      const errors = error.response.data.data;
      Object.keys(errors).forEach((key) => {
        message.error(`${key}: ${errors[key][0]}`);
      });
    } else {
      message.error(isEdit.value ? "用户更新失败" : "用户创建失败");
    }
  } finally {
    modalLoading.value = false;
  }
};

// 模态框取消
const handleModalCancel = () => {
  modalVisible.value = false;
  resetForm();
};

// 重置表单
const resetForm = () => {
  formData.userName = "";
  formData.email = "";
  formData.role = "";
  formData.status = "active";
  formData.password = "";
  formRef.value?.resetFields();
};

// 页面加载时获取数据
onMounted(() => {
  fetchUsers();
  fetchRoles();
});
</script>
