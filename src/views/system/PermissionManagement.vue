<template>
  <div :style="{ background: 'transparent' }">
    <!-- 筛选操作区 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle">
        <a-col flex="auto">
          <a-input-search
            v-model:value="searchText"
            placeholder="搜索权限名称、代码..."
            style="max-width: 300px"
            @search="handleSearch"
          />
        </a-col>
        <a-col>
          <a-space>
            <a-select
              v-model:value="typeFilter"
              placeholder="权限类型"
              style="width: 120px"
              allowClear
              @change="handleSearch"
            >
              <a-select-option value="menu">菜单</a-select-option>
              <a-select-option value="button">按钮</a-select-option>
              <a-select-option value="api">接口</a-select-option>
            </a-select>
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
              新增权限
            </a-button>
          </a-space>
        </a-col>
      </a-row>
    </a-card>

    <!-- 数据列表 -->
    <a-card :style="moduleCardStyle">
      <a-table
        :dataSource="filteredPermissions"
        :columns="columns"
        :loading="loading"
        :pagination="{
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total, range) =>
            `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
        }"
        :scroll="{ x: 'max-content' }"
        :expandable="{
          childrenColumnName: 'children',
          defaultExpandAllRows: true,
        }"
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

    <!-- 新增/编辑权限模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑权限' : '新增权限'"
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
            <a-form-item name="permissionName" label="权限名称">
              <a-input
                v-model:value="formData.permissionName"
                placeholder="请输入权限名称"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="permissionCode" label="权限代码">
              <a-input
                v-model:value="formData.permissionCode"
                placeholder="请输入权限代码"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="permissionType" label="权限类型">
              <a-select
                v-model:value="formData.permissionType"
                placeholder="请选择权限类型"
              >
                <a-select-option value="menu">菜单</a-select-option>
                <a-select-option value="button">按钮</a-select-option>
                <a-select-option value="api">接口</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="parentId" label="父级权限">
              <a-tree-select
                v-model:value="formData.parentId"
                :tree-data="parentPermissionOptions"
                placeholder="请选择父级权限（可选）"
                allowClear
                tree-default-expand-all
              />
            </a-form-item>
          </a-col>
        </a-row>
        <!-- 菜单类型特有字段 -->
        <template v-if="formData.permissionType === 'menu'">
          <a-row :gutter="16">
            <a-col :span="12">
              <a-form-item name="path" label="路由路径">
                <a-input
                  v-model:value="formData.path"
                  placeholder="请输入路由路径"
                />
              </a-form-item>
            </a-col>
            <a-col :span="12">
              <a-form-item name="icon" label="图标">
                <a-input
                  v-model:value="formData.icon"
                  placeholder="请输入图标名称（可选）"
                />
              </a-form-item>
            </a-col>
          </a-row>
        </template>

        <!-- API类型特有字段 -->
        <template v-if="formData.permissionType === 'api'">
          <a-row :gutter="16">
            <a-col :span="12">
              <a-form-item name="method" label="请求方法">
                <a-select
                  v-model:value="formData.method"
                  placeholder="请选择请求方法"
                >
                  <a-select-option value="GET">GET</a-select-option>
                  <a-select-option value="POST">POST</a-select-option>
                  <a-select-option value="PUT">PUT</a-select-option>
                  <a-select-option value="DELETE">DELETE</a-select-option>
                  <a-select-option value="PATCH">PATCH</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>
            <a-col :span="12">
              <a-form-item name="urlPattern" label="URL模式">
                <a-input
                  v-model:value="formData.urlPattern"
                  placeholder="请输入URL模式"
                />
              </a-form-item>
            </a-col>
          </a-row>
        </template>

        <a-form-item name="description" label="权限描述">
          <a-textarea
            v-model:value="formData.description"
            placeholder="请输入权限描述"
            :rows="3"
          />
        </a-form-item>
        <a-form-item name="status" label="状态">
          <a-select v-model:value="formData.status" placeholder="请选择状态">
            <a-select-option value="active">启用</a-select-option>
            <a-select-option value="inactive">禁用</a-select-option>
          </a-select>
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 权限详情模态框 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="权限详情"
      :footer="null"
      width="500px"
    >
      <a-descriptions :column="1" bordered v-if="selectedPermission">
        <a-descriptions-item label="权限名称">{{
          selectedPermission.permissionName
        }}</a-descriptions-item>
        <a-descriptions-item label="权限代码">{{
          selectedPermission.permissionCode
        }}</a-descriptions-item>
        <a-descriptions-item label="权限类型">
          <a-tag :color="getTypeTag(selectedPermission.permissionType).color">
            {{ getTypeTag(selectedPermission.permissionType).text }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="父级权限">
          {{ getParentPermissionName(selectedPermission.parentId) || "无" }}
        </a-descriptions-item>
        <a-descriptions-item label="权限描述">{{
          selectedPermission.description
        }}</a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusTag(selectedPermission.status).color">
            {{ getStatusTag(selectedPermission.status).text }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          selectedPermission.createTime
        }}</a-descriptions-item>
      </a-descriptions>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, h, onMounted } from "vue";
import { message, Modal } from "ant-design-vue";
import { formatDate } from "@/lib/utils";
import { permissionsAPI } from "@/api/permissions";
import { useUserStore } from "@/stores/user";
import {
  PlusOutlined,
  KeyOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  MenuOutlined,
  ApiOutlined,
  ControlOutlined,
  StopOutlined,
  PlayCircleOutlined,
} from "@ant-design/icons-vue";

// 权限数据结构
// Permission: { id, permissionName, permissionCode, permissionType, parentId, description, status, createTime, children }

// 用户store
const userStore = useUserStore();

// 响应式数据
const loading = ref(false);
const searchText = ref("");
const typeFilter = ref(undefined);
const statusFilter = ref(undefined);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const modalLoading = ref(false);
const isEdit = ref(false);
const selectedPermission = ref(null);
const formRef = ref();

// 表单数据
const formData = reactive({
  permissionName: "",
  permissionCode: "",
  permissionType: "menu",
  parentId: null,
  description: "",
  status: "active",
  path: "",
  icon: "",
  method: "GET",
  urlPattern: "",
});

// 表单验证规则
const formRules = {
  permissionName: [
    { required: true, message: "请输入权限名称", trigger: "blur" },
    { min: 2, max: 20, message: "权限名称长度2-20个字符", trigger: "blur" },
  ],
  permissionCode: [
    { required: true, message: "请输入权限代码", trigger: "blur" },
    {
      pattern: /^[a-z:_]+$/,
      message: "权限代码只能包含小写字母、冒号和下划线",
      trigger: "blur",
    },
  ],
  permissionType: [
    { required: true, message: "请选择权限类型", trigger: "change" },
  ],
  description: [{ required: true, message: "请输入权限描述", trigger: "blur" }],
  status: [{ required: true, message: "请选择状态", trigger: "change" }],
  path: [
    {
      validator: (rule, value) => {
        if (formData.permissionType === "menu" && !value) {
          return Promise.reject("菜单类型权限必须设置路由路径");
        }
        return Promise.resolve();
      },
      trigger: "blur",
    },
  ],
  method: [
    {
      validator: (rule, value) => {
        if (formData.permissionType === "api" && !value) {
          return Promise.reject("API类型权限必须设置请求方法");
        }
        return Promise.resolve();
      },
      trigger: "change",
    },
  ],
  urlPattern: [
    {
      validator: (rule, value) => {
        if (formData.permissionType === "api" && !value) {
          return Promise.reject("API类型权限必须设置URL模式");
        }
        return Promise.resolve();
      },
      trigger: "blur",
    },
  ],
};

// 权限数据（从后端获取）
const permissions = ref([]);

/**
 * 加载权限列表数据
 */
const loadPermissions = async () => {
  try {
    loading.value = true;
    const response = await permissionsAPI.getPermissionTree();

    // 处理响应数据，转换字段名以匹配前端组件期望的格式
    const transformPermissions = (items) => {
      return items.map((item) => ({
        id: item.id,
        permissionName: item.name,
        permissionCode: item.code,
        permissionType: item.type,
        parentId: item.parent,
        description: item.description,
        status: item.status,
        createTime: item.created_at,
        // 菜单相关字段
        path: item.path || "",
        icon: item.icon || "",
        // API相关字段
        method: item.method || "GET",
        urlPattern: item.url_pattern || "",
        children: item.children ? transformPermissions(item.children) : [],
      }));
    };

    // 检查响应数据结构
    if (response.data && Array.isArray(response.data)) {
      permissions.value = transformPermissions(response.data);
    } else if (response.results && Array.isArray(response.results)) {
      // 如果是分页响应
      permissions.value = transformPermissions(response.results);
    } else {
      permissions.value = [];
    }
  } catch (error) {
    message.error(
      "加载权限列表失败: " + (error.response?.data?.message || error.message)
    );
    permissions.value = [];
  } finally {
    loading.value = false;
  }
};

// 组件挂载时加载数据
onMounted(() => {
  loadPermissions();
});

// 扁平化权限数据（用于筛选）
const flattenPermissions = (permissions) => {
  const result = [];

  const flatten = (items) => {
    items.forEach((item) => {
      result.push(item);
      if (item.children && item.children.length > 0) {
        flatten(item.children);
      }
    });
  };

  flatten(permissions);
  return result;
};

// 筛选后的权限数据
const filteredPermissions = computed(() => {
  const flatData = flattenPermissions(permissions.value);
  let result = flatData;

  if (searchText.value) {
    const search = searchText.value.toLowerCase();
    result = result.filter(
      (permission) =>
        permission.permissionName.toLowerCase().includes(search) ||
        permission.permissionCode.toLowerCase().includes(search)
    );
  }

  if (typeFilter.value) {
    result = result.filter(
      (permission) => permission.permissionType === typeFilter.value
    );
  }

  if (statusFilter.value) {
    result = result.filter(
      (permission) => permission.status === statusFilter.value
    );
  }

  // 如果有筛选条件，返回扁平数据；否则返回树形数据
  if (searchText.value || typeFilter.value || statusFilter.value) {
    return result;
  }

  return permissions.value;
});

// 父级权限选项（用于表单选择）
const parentPermissionOptions = computed(() => {
  const buildOptions = (permissionList) => {
    return permissionList.map((permission) => ({
      title: permission.permissionName,
      value: permission.id,
      key: permission.id,
      children: permission.children
        ? buildOptions(permission.children)
        : undefined,
    }));
  };

  return buildOptions(permissions.value);
});

// 表格列配置
const columns = [
  {
    title: "权限信息",
    dataIndex: "permissionName",
    key: "permissionName",
    width: 200,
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
            h(KeyOutlined, { style: { color: "#fa8c16", fontSize: "14px" } }),
            h("span", { style: { fontWeight: 500 } }, text),
            h(
              "a-tag",
              {
                size: "small",
                style: { margin: 0, fontSize: "11px", padding: "0 4px" },
              },
              record.permissionCode
            ),
          ]),
        ]
      );
    },
  },
  {
    title: "权限类型",
    dataIndex: "permissionType",
    key: "permissionType",
    width: 120,
    align: "center",
    customRender: ({ text }) => {
      const { color, text: typeText, icon } = getTypeTag(text);
      return h("a-space", { size: 4 }, [
        h(icon, { style: { fontSize: "14px" } }),
        h("a-tag", { color }, typeText),
      ]);
    },
  },
  {
    title: "权限描述",
    dataIndex: "description",
    key: "description",
    width: 250,
    align: "center",
    ellipsis: true,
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
    dataIndex: "createTime",
    key: "createTime",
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

// 权限类型标签配置
const getTypeTag = (type) => {
  const typeMap = {
    menu: { color: "blue", text: "菜单", icon: MenuOutlined },
    button: { color: "green", text: "按钮", icon: ControlOutlined },
    api: { color: "orange", text: "接口", icon: ApiOutlined },
  };
  return typeMap[type] || { color: "default", text: "未知", icon: KeyOutlined };
};

// 状态标签配置
const getStatusTag = (status) => {
  const statusMap = {
    active: { color: "success", text: "启用" },
    inactive: { color: "error", text: "禁用" },
  };
  return statusMap[status] || { color: "default", text: "未知" };
};

// 获取父级权限名称
const getParentPermissionName = (parentId) => {
  if (!parentId) return "";

  const findPermission = (permissions, id) => {
    for (const permission of permissions) {
      if (permission.id === id) return permission;
      if (permission.children) {
        const found = findPermission(permission.children, id);
        if (found) return found;
      }
    }
    return null;
  };

  const parent = findPermission(permissions.value, parentId);
  return parent ? parent.permissionName : "";
};

// 搜索处理
const handleSearch = () => {
  // 搜索逻辑已在computed中处理
};

// 显示新增模态框
const showAddModal = () => {
  isEdit.value = false;
  resetForm();
  modalVisible.value = true;
};

// 查看详情
const handleViewDetail = (record) => {
  selectedPermission.value = record;
  detailModalVisible.value = true;
};

// 编辑权限
const handleEdit = (record) => {
  isEdit.value = true;
  selectedPermission.value = record;
  formData.permissionName = record.permissionName;
  formData.permissionCode = record.permissionCode;
  formData.permissionType = record.permissionType;
  formData.parentId = record.parentId;
  formData.description = record.description;
  formData.status = record.status;
  // 设置菜单相关字段
  formData.path = record.path || "";
  formData.icon = record.icon || "";
  // 设置API相关字段
  formData.method = record.method || "GET";
  formData.urlPattern = record.urlPattern || "";
  modalVisible.value = true;
};

/**
 * 删除权限
 * @param {Object} record - 权限记录
 */
const handleDelete = (record) => {
  Modal.confirm({
    title: "确认删除",
    content: `确定要删除权限"${record.permissionName}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        await permissionsAPI.deletePermission(record.id);
        message.success("删除成功");
        // 重新加载权限列表
        await loadPermissions();
      } catch (error) {
        message.error("删除失败");
      } finally {
        loading.value = false;
      }
    },
  });
};

/**
 * 切换权限状态
 * @param {Object} record - 权限记录
 */
const handleToggleStatus = (record) => {
  const newStatus = record.status === "active" ? "inactive" : "active";
  const actionText = newStatus === "active" ? "启用" : "禁用";

  Modal.confirm({
    title: "确认操作",
    content: `确定${actionText}权限 "${record.permissionName}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        await permissionsAPI.togglePermissionStatus(record.id);
        message.success(`权限${actionText}成功`);
        // 重新加载权限列表
        await loadPermissions();
      } catch (error) {
        message.error(`权限${actionText}失败`);
      } finally {
        loading.value = false;
      }
    },
  });
};

/**
 * 模态框确定处理
 */
const handleModalOk = async () => {
  try {
    // 检查登录状态
    if (!userStore.isLoggedIn) {
      message.error("请先登录后再进行操作");
      return;
    }

    await formRef.value.validate();
    modalLoading.value = true;

    // 准备提交的数据
    const submitData = {
      name: formData.permissionName,
      code: formData.permissionCode,
      type: formData.permissionType,
      parent: formData.parentId || null,
      description: formData.description,
      status: formData.status,
    };

    // 根据权限类型添加特定字段
    if (formData.permissionType === "menu") {
      submitData.path = formData.path || "";
      submitData.icon = formData.icon || "";
    } else if (formData.permissionType === "api") {
      submitData.method = formData.method || "GET";
      submitData.url_pattern = formData.urlPattern || "";
    }

    if (isEdit.value && selectedPermission.value) {
      // 编辑权限
      const response = await permissionsAPI.updatePermission(
        selectedPermission.value.id,
        submitData
      );
      message.success("编辑成功");
    } else {
      // 新增权限
      const response = await permissionsAPI.createPermission(submitData);
      message.success("新增成功");
    }

    modalVisible.value = false;
    resetForm();
    // 重新加载权限列表
    await loadPermissions();
  } catch (error) {
    // 详细的错误处理
    if (error.response) {
      const errorData = error.response.data;

      if (error.response.status === 401) {
        message.error("身份认证失败，请重新登录");
      } else if (error.response.status === 403) {
        message.error("权限不足，无法执行此操作");
      } else if (errorData && errorData.message) {
        message.error(errorData.message);
      } else if (errorData && typeof errorData === "object") {
        // 处理字段验证错误
        const errorMessages = [];
        Object.keys(errorData).forEach((key) => {
          if (Array.isArray(errorData[key])) {
            errorMessages.push(`${key}: ${errorData[key].join(", ")}`);
          } else {
            errorMessages.push(`${key}: ${errorData[key]}`);
          }
        });
        message.error(errorMessages.join("; "));
      } else {
        message.error(isEdit.value ? "编辑失败" : "新增失败");
      }
    } else if (error.request) {
      message.error("网络请求失败，请检查网络连接");
    } else {
      message.error("操作失败: " + error.message);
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
  formData.permissionName = "";
  formData.permissionCode = "";
  formData.permissionType = "menu";
  formData.parentId = null;
  formData.description = "";
  formData.status = "active";
  formData.path = "";
  formData.icon = "";
  formData.method = "GET";
  formData.urlPattern = "";
  formRef.value?.resetFields();
};
</script>
