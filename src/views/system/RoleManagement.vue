<template>
  <div :style="{ background: 'transparent' }">
    <!-- 筛选操作区 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle">
        <a-col flex="auto">
          <a-input-search
            v-model:value="searchText"
            placeholder="搜索角色名称、代码..."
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
              新增角色
            </a-button>
          </a-space>
        </a-col>
      </a-row>
    </a-card>

    <!-- 数据列表区 -->
    <a-card :style="moduleCardStyle">
      <a-table
        :dataSource="filteredRoles"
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

    <!-- 新增/编辑角色模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑角色' : '新增角色'"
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
            <a-form-item name="name" label="角色名称">
              <a-input
                v-model:value="formData.name"
                placeholder="请输入角色名称"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="code" label="角色代码">
              <a-input
                v-model:value="formData.code"
                placeholder="请输入角色代码"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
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
          <a-col :span="24">
            <a-form-item name="permission_ids" label="权限分配">
              <div style="border: 1px solid #d9d9d9; border-radius: 6px; padding: 12px; max-height: 300px; overflow-y: auto;">
                <a-tree
                  v-model:checkedKeys="formData.permission_ids"
                  checkable
                  :tree-data="permissionTreeData"
                  :field-names="{ children: 'children', title: 'name', key: 'id' }"
                  :check-strictly="false"
                  default-expand-all
                  style="width: 100%;"
                />
              </div>
            </a-form-item>
          </a-col>
        </a-row>
        <a-form-item name="description" label="角色描述">
          <a-textarea
            v-model:value="formData.description"
            placeholder="请输入角色描述"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 角色详情模态框 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="角色详情"
      :footer="null"
      width="1200px"
    >
      <a-descriptions :column="1" bordered v-if="selectedRole">
        <a-descriptions-item label="角色ID">{{
          selectedRole.id
        }}</a-descriptions-item>
        <a-descriptions-item label="角色名称">{{
          selectedRole.name
        }}</a-descriptions-item>
        <a-descriptions-item label="角色代码">{{
          selectedRole.code
        }}</a-descriptions-item>
        <a-descriptions-item label="角色描述">{{
          selectedRole.description || "暂无描述"
        }}</a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusTag(selectedRole.status).color">
            {{ getStatusTag(selectedRole.status).text }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="用户数量">{{
          selectedRole.user_count || 0
        }}</a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          formatDate(selectedRole.created_at)
        }}</a-descriptions-item>
        <a-descriptions-item label="更新时间">{{
          formatDate(selectedRole.updated_at)
        }}</a-descriptions-item>
        <a-descriptions-item label="权限列表" :span="2">
          <a-space wrap>
            <a-tag
              v-for="perm in selectedRole.permissions"
              :key="perm.id"
              color="blue"
            >
              {{ perm.name }}
            </a-tag>
          </a-space>
        </a-descriptions-item>
      </a-descriptions>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, h, onMounted } from "vue";
import { message, Modal } from "ant-design-vue";
import { rolesAPI } from "@/api/roles";
import { permissionsAPI } from "@/api/permissions";
import { formatDate } from "@/lib/utils";
import {
  PlusOutlined,
  SafetyOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  StopOutlined,
  PlayCircleOutlined,
  UserOutlined,
} from "@ant-design/icons-vue";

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

// 响应式数据
const loading = ref(false);
const searchText = ref("");
const statusFilter = ref(undefined);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const modalLoading = ref(false);
const isEdit = ref(false);
const selectedRole = ref(null);
const formRef = ref();

// 角色列表数据
const roles = ref([]);
const pagination = ref({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 权限列表
const availablePermissions = ref([])
const permissionTreeData = ref([]);

// 表单数据
const formData = reactive({
  name: "",
  code: "",
  description: "",
  status: "active",
  permission_ids: [],
});

// 表单验证规则
const formRules = {
  name: [
    { required: true, message: "请输入角色名称", trigger: "blur" },
    { min: 2, max: 20, message: "角色名称长度为2-20个字符", trigger: "blur" },
  ],
  code: [
    { required: true, message: "请输入角色代码", trigger: "blur" },
    {
      pattern: /^[A-Z_]+$/,
      message: "角色代码只能包含大写字母和下划线",
      trigger: "blur",
    },
  ],
  description: [{ required: true, message: "请输入角色描述", trigger: "blur" }],
  status: [{ required: true, message: "请选择状态", trigger: "change" }],
};

// 获取角色列表
const fetchRoles = async () => {
  try {
    loading.value = true;
    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
      search: searchText.value || undefined,
      status: statusFilter.value || undefined,
    };

    const response = await rolesAPI.getRoles(params);
    if (response.code === 200) {
      roles.value = response.data.results;
      pagination.value.total = response.data.pagination.count;
    }
  } catch (error) {
    message.error("获取角色列表失败");
  } finally {
    loading.value = false;
  }
};

// 获取权限列表
const fetchPermissions = async () => {
  try {
    // 获取树形权限数据
    const treeResponse = await permissionsAPI.getPermissionTree()
    permissionTreeData.value = treeResponse.data || []
    
    // 获取平铺权限数据（用于兼容现有逻辑）
    const response = await permissionsAPI.getPermissions();
    if (response.code === 200) {
      availablePermissions.value = response.data.results.map((perm) => ({
        value: perm.id,
        label: perm.name,
        code: perm.code,
      }));
    }
  } catch (error) {
    console.error('获取权限列表失败:', error)
    message.error('获取权限列表失败')
  }
};

// 筛选后的角色数据
const filteredRoles = computed(() => {
  return roles.value;
});

// 表格列配置
const columns = [
  {
    title: "角色信息",
    dataIndex: "role_info",
    key: "role_info",
    width: 200,
    fixed: "left",
    customRender: ({ record }) => {
      return h("div", { style: "display: flex; align-items: center;" }, [
        h(UserOutlined, {
          style: "margin-right: 8px; font-size: 18px; color: #1890ff;",
        }),
        h("div", [
          h("div", { style: "font-weight: 500; color: #262626;" }, record.name),
          h("div", { style: "font-size: 12px; color: #8c8c8c;" }, record.code),
        ]),
      ]);
    },
  },
  {
    title: "描述",
    dataIndex: "description",
    key: "description",
    ellipsis: true,
  },
  {
    title: "用户数量",
    dataIndex: "user_count",
    key: "user_count",
    width: 100,
    align: "center",
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 100,
    align: "center",
    customRender: ({ text }) => {
      const isActive = text === "active";
      return h(
        "a-tag",
        { color: isActive ? "green" : "red" },
        isActive ? "启用" : "禁用"
      );
    },
  },
  {
    title: "创建时间",
    dataIndex: "created_at",
    key: "created_at",
    width: 180,
  },
  {
    title: "操作",
    key: "action",
    width: 200,
    align: "center",
    customRender: ({ record }) => {
      return h("a-space", { size: "small" }, [
        h(
          "a-button",
          {
            type: "link",
            size: "small",
            onClick: () => handleView(record),
          },
          [h(EyeOutlined), " 查看"]
        ),
        h(
          "a-button",
          {
            type: "link",
            size: "small",
            onClick: () => handleEdit(record),
          },
          [h(EditOutlined), " 编辑"]
        ),
        h(
          "a-button",
          {
            type: "link",
            size: "small",
            onClick: () => handleToggleStatus(record),
          },
          record.status === "active"
            ? [h(StopOutlined), " 禁用"]
            : [h(PlayCircleOutlined), " 启用"]
        ),
        h(
          "a-button",
          {
            type: "link",
            size: "small",
            danger: true,
            onClick: () => handleDelete(record),
          },
          [h(DeleteOutlined), " 删除"]
        ),
      ]);
    },
  },
];

// 搜索处理
const handleSearch = () => {
  pagination.value.current = 1;
  fetchRoles();
};

// 分页变化处理
const handleTableChange = (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  fetchRoles();
};

// 显示新增模态框
const showAddModal = () => {
  isEdit.value = false;
  resetForm();
  modalVisible.value = true;
};

// 查看详情
const handleViewDetail = async (record) => {
  try {
    const response = await rolesAPI.getRole(record.id);
    if (response.code === 200) {
      selectedRole.value = response.data;
      detailModalVisible.value = true;
    }
  } catch (error) {
    message.error("获取角色详情失败");
  }
};

// 编辑角色
const handleEdit = async (record) => {
  try {
    const response = await rolesAPI.getRole(record.id);
    if (response.code === 200) {
      isEdit.value = true;
      selectedRole.value = response.data;
      formData.name = response.data.name;
      formData.code = response.data.code;
      formData.description = response.data.description;
      formData.status = response.data.status;
      formData.permission_ids =
        response.data.permissions?.map((p) => p.id) || [];
      modalVisible.value = true;
    }
  } catch (error) {
    message.error("获取角色信息失败");
  }
};

// 删除角色
const handleDelete = (record) => {
  Modal.confirm({
    title: "确认删除",
    content: `确定要删除角色 "${record.name}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await rolesAPI.deleteRole(record.id);
        if (response.code === 200) {
          message.success("删除成功！");
          fetchRoles();
        }
      } catch (error) {
        message.error("删除失败！");
      } finally {
        loading.value = false;
      }
    },
  });
};

// 切换角色状态
const handleToggleStatus = (record) => {
  const newStatus = record.status === "active" ? "inactive" : "active";
  const actionText = newStatus === "active" ? "启用" : "禁用";

  Modal.confirm({
    title: `确认${actionText}`,
    content: `确定要${actionText}角色 "${record.name}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await rolesAPI.toggleRoleStatus(record.id);
        if (response.code === 200) {
          message.success(`角色${actionText}成功`);
          fetchRoles();
        }
      } catch (error) {
        message.error(`角色${actionText}失败`);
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

    const roleData = {
      name: formData.name,
      code: formData.code,
      description: formData.description,
      status: formData.status,
      permission_ids: formData.permission_ids,
    };

    if (isEdit.value && selectedRole.value) {
      // 编辑角色
      const response = await rolesAPI.updateRole(
        selectedRole.value.id,
        roleData
      );
      if (response.code === 200) {
        message.success("角色更新成功");
        fetchRoles();
      }
    } else {
      // 新增角色
      const response = await rolesAPI.createRole(roleData);
      if (response.code === 200) {
        message.success("角色创建成功");
        fetchRoles();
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
      message.error(isEdit.value ? "角色更新失败" : "角色创建失败");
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
  formData.name = "";
  formData.code = "";
  formData.description = "";
  formData.status = "active";
  formData.permission_ids = [];
  formRef.value?.resetFields();
};

// 页面加载时获取数据
onMounted(() => {
  fetchRoles();
  fetchPermissions();
});
</script>
