<template>
  <div class="p-6">
    <!-- 页面标题 -->
    <div class="mb-6">
      <h1 class="text-2xl font-bold text-gray-800 mb-2">权限管理</h1>
      <p class="text-gray-600">核销系统权限和访问控制</p>
    </div>

    <!-- 搜索和操作栏 -->
    <div class="mb-6 flex justify-between items-center">
      <div class="flex gap-4">
        <a-input
          v-model:value="searchText"
          placeholder="搜索权限名称或代码"
          style="width: 300px"
          @pressEnter="handleSearch"
        />
        <a-select
          v-model:value="typeFilter"
          placeholder="类型筛选"
          style="width: 120px"
          allowClear
          @change="handleSearch"
        >
          <a-select-option value="menu">菜单</a-select-option>
          <a-select-option value="button">按钮</a-select-option>
          <a-select-option value="api">API</a-select-option>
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
        <a-button type="primary" @click="handleSearch">搜索</a-button>
      </div>
      <a-space>
        <a-button @click="fetchPermissionTree">
          <template #icon><ApartmentOutlined /></template>
          树形视图
        </a-button>
        <a-button type="primary" @click="showAddModal">
          <template #icon><PlusOutlined /></template>
          新增权限
        </a-button>
      </a-space>
    </div>

    <!-- 权限表格 -->
    <a-table
      :dataSource="filteredPermissions"
      :columns="columns"
      :loading="loading"
      :pagination="pagination"
      :scroll="{ x: 'max-content' }"
      @change="handleTableChange"
    />

    <!-- 新增/编辑权限模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑权限' : '新增权限'"
      :confirmLoading="modalLoading"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
    >
      <a-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        layout="vertical"
      >
        <a-form-item name="name" label="权限名称">
          <a-input v-model:value="formData.name" placeholder="请输入权限名称" />
        </a-form-item>
        <a-form-item name="code" label="权限代码">
          <a-input v-model:value="formData.code" placeholder="请输入权限代码" />
        </a-form-item>
        <a-form-item name="type" label="权限类型">
          <a-select v-model:value="formData.type" @change="handleTypeChange">
            <a-select-option value="menu">菜单</a-select-option>
            <a-select-option value="button">按钮</a-select-option>
            <a-select-option value="api">API接口</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item name="parent" label="父级权限">
          <a-tree-select
            v-model:value="formData.parent"
            :tree-data="parentOptions"
            placeholder="请选择父级权限"
            allowClear
            tree-default-expand-all
          />
        </a-form-item>
        <a-form-item name="description" label="权限描述">
          <a-textarea
            v-model:value="formData.description"
            placeholder="请输入权限描述"
          />
        </a-form-item>

        <!-- 菜单权限特有字段 -->
        <template v-if="formData.type === 'menu'">
          <a-form-item name="path" label="路由路径">
            <a-input
              v-model:value="formData.path"
              placeholder="请输入路由路径"
            />
          </a-form-item>
          <a-form-item name="icon" label="菜单图标">
            <a-input
              v-model:value="formData.icon"
              placeholder="请输入图标名称"
            />
          </a-form-item>
        </template>

        <!-- API权限特有字段 -->
        <template v-if="formData.type === 'api'">
          <a-form-item name="method" label="请求方法">
            <a-select v-model:value="formData.method">
              <a-select-option value="GET">GET</a-select-option>
              <a-select-option value="POST">POST</a-select-option>
              <a-select-option value="PUT">PUT</a-select-option>
              <a-select-option value="DELETE">DELETE</a-select-option>
              <a-select-option value="PATCH">PATCH</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item name="url_pattern" label="URL模式">
            <a-input
              v-model:value="formData.url_pattern"
              placeholder="请输入URL模式"
            />
          </a-form-item>
        </template>

        <a-form-item name="sort_order" label="排序">
          <a-input-number v-model:value="formData.sort_order" :min="0" />
        </a-form-item>
        <a-form-item name="status" label="状态">
          <a-select v-model:value="formData.status">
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
      width="600px"
    >
      <a-descriptions v-if="selectedPermission" :column="2" bordered>
        <a-descriptions-item label="权限名称">{{
          selectedPermission.name
        }}</a-descriptions-item>
        <a-descriptions-item label="权限代码">{{
          selectedPermission.code
        }}</a-descriptions-item>
        <a-descriptions-item label="权限类型">
          <a-tag :color="getTypeColor(selectedPermission.type)">
            {{ getTypeLabel(selectedPermission.type) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag
            :color="selectedPermission.status === 'active' ? 'green' : 'red'"
          >
            {{ selectedPermission.status === "active" ? "启用" : "禁用" }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="父级权限">{{
          selectedPermission.parent_name || "无"
        }}</a-descriptions-item>
        <a-descriptions-item label="层级">{{
          selectedPermission.level
        }}</a-descriptions-item>
        <a-descriptions-item label="权限描述" :span="2">{{
          selectedPermission.description
        }}</a-descriptions-item>
        <a-descriptions-item label="完整路径" :span="2">{{
          selectedPermission.full_path
        }}</a-descriptions-item>

        <!-- 菜单权限特有信息 -->
        <template v-if="selectedPermission.type === 'menu'">
          <a-descriptions-item label="路由路径">{{
            selectedPermission.path
          }}</a-descriptions-item>
          <a-descriptions-item label="菜单图标">{{
            selectedPermission.icon
          }}</a-descriptions-item>
        </template>

        <!-- API权限特有信息 -->
        <template v-if="selectedPermission.type === 'api'">
          <a-descriptions-item label="请求方法">
            <a-tag color="blue">{{ selectedPermission.method }}</a-tag>
          </a-descriptions-item>
          <a-descriptions-item label="URL模式">{{
            selectedPermission.url_pattern
          }}</a-descriptions-item>
        </template>

        <a-descriptions-item label="排序">{{
          selectedPermission.sort_order
        }}</a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          selectedPermission.created_at
        }}</a-descriptions-item>
      </a-descriptions>
    </a-modal>

    <!-- 权限树形视图模态框 -->
    <a-modal
      v-model:open="treeModalVisible"
      title="权限树形结构"
      :footer="null"
      width="800px"
    >
      <a-tree
        :tree-data="permissionTree"
        :field-names="{ title: 'name', key: 'id', children: 'children' }"
        show-line
        default-expand-all
      >
        <template #title="{ name, type, status }">
          <span>
            {{ name }}
            <a-tag :color="getTypeColor(type)" size="small" class="ml-2">
              {{ getTypeLabel(type) }}
            </a-tag>
            <a-tag :color="status === 'active' ? 'green' : 'red'" size="small">
              {{ status === "active" ? "启用" : "禁用" }}
            </a-tag>
          </span>
        </template>
      </a-tree>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, h, onMounted } from "vue";
import { message, Modal } from "ant-design-vue";
import { permissionsAPI } from "@/api/permissions";
import {
  PlusOutlined,
  KeyOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  StopOutlined,
  PlayCircleOutlined,
  ApartmentOutlined,
  MenuOutlined,
  ApiOutlined,
  ControlOutlined,
} from "@ant-design/icons-vue";

// 响应式数据
const loading = ref(false);
const searchText = ref("");
const typeFilter = ref(undefined);
const statusFilter = ref(undefined);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const treeModalVisible = ref(false);
const modalLoading = ref(false);
const isEdit = ref(false);
const selectedPermission = ref(null);
const formRef = ref();

// 权限列表数据
const permissions = ref([]);
const permissionTree = ref([]);
const parentOptions = ref([]);
const pagination = ref({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 表单数据
const formData = reactive({
  name: "",
  code: "",
  type: "menu",
  parent: undefined,
  description: "",
  path: "",
  icon: "",
  method: "",
  url_pattern: "",
  sort_order: 0,
  status: "active",
});

// 表单验证规则
const formRules = {
  name: [
    { required: true, message: "请输入权限名称", trigger: "blur" },
    { min: 2, max: 50, message: "权限名称长度为2-50个字符", trigger: "blur" },
  ],
  code: [
    { required: true, message: "请输入权限代码", trigger: "blur" },
    {
      pattern: /^[a-zA-Z0-9:_-]+$/,
      message: "权限代码只能包含字母、数字、冒号、下划线和横线",
      trigger: "blur",
    },
  ],
  type: [{ required: true, message: "请选择权限类型", trigger: "change" }],
  description: [{ required: true, message: "请输入权限描述", trigger: "blur" }],
  status: [{ required: true, message: "请选择状态", trigger: "change" }],
  path: [
    {
      required: true,
      message: "菜单权限必须设置路由路径",
      trigger: "blur",
      validator: (rule, value) => {
        if (formData.type === "menu" && !value) {
          return Promise.reject("菜单权限必须设置路由路径");
        }
        return Promise.resolve();
      },
    },
  ],
  method: [
    {
      required: true,
      message: "API权限必须设置请求方法",
      trigger: "change",
      validator: (rule, value) => {
        if (formData.type === "api" && !value) {
          return Promise.reject("API权限必须设置请求方法");
        }
        return Promise.resolve();
      },
    },
  ],
  url_pattern: [
    {
      required: true,
      message: "API权限必须设置URL模式",
      trigger: "blur",
      validator: (rule, value) => {
        if (formData.type === "api" && !value) {
          return Promise.reject("API权限必须设置URL模式");
        }
        return Promise.resolve();
      },
    },
  ],
};

// 获取权限列表
const fetchPermissions = async () => {
  try {
    loading.value = true;
    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
      search: searchText.value || undefined,
      type: typeFilter.value || undefined,
      status: statusFilter.value || undefined,
    };

    const response = await permissionsAPI.getPermissions(params);
    if (response.code === 200) {
      permissions.value = response.data.results;
      pagination.value.total = response.data.pagination.count;
    }
  } catch (error) {
    message.error("获取权限列表失败");
  } finally {
    loading.value = false;
  }
};

// 获取权限树形结构
const fetchPermissionTree = async () => {
  try {
    const response = await permissionsAPI.getPermissionTree();
    if (response.code === 200) {
      permissionTree.value = response.data;
      treeModalVisible.value = true;
    }
  } catch (error) {
    message.error("获取权限树失败");
  }
};

// 获取父级权限选项
const fetchParentOptions = async () => {
  try {
    const response = await permissionsAPI.getPermissions({ page_size: 1000 });
    if (response.code === 200) {
      parentOptions.value = buildTreeOptions(response.data.results);
    }
  } catch (error) {}
};

// 构建树形选项
const buildTreeOptions = (permissions) => {
  const map = {};
  const roots = [];

  // 创建映射
  permissions.forEach((perm) => {
    map[perm.id] = {
      value: perm.id,
      title: `${perm.name} (${perm.code})`,
      children: [],
    };
  });

  // 构建树形结构
  permissions.forEach((perm) => {
    if (perm.parent) {
      if (map[perm.parent]) {
        map[perm.parent].children.push(map[perm.id]);
      }
    } else {
      roots.push(map[perm.id]);
    }
  });

  return roots;
};

// 筛选后的权限数据
const filteredPermissions = computed(() => {
  return permissions.value;
});

// 获取类型颜色
const getTypeColor = (type) => {
  const colors = {
    menu: "blue",
    button: "green",
    api: "orange",
  };
  return colors[type] || "default";
};

// 获取类型标签
const getTypeLabel = (type) => {
  const labels = {
    menu: "菜单",
    button: "按钮",
    api: "API",
  };
  return labels[type] || type;
};

// 表格列配置
const columns = [
  {
    title: "权限信息",
    dataIndex: "name",
    key: "name",
    width: 250,
    customRender: ({ text, record }) => {
      const icons = {
        menu: MenuOutlined,
        button: ControlOutlined,
        api: ApiOutlined,
      };
      const IconComponent = icons[record.type] || KeyOutlined;

      return h("div", { class: "flex items-center" }, [
        h(IconComponent, {
          class: `text-${getTypeColor(record.type)}-500 mr-2`,
        }),
        h("div", [
          h("div", { class: "font-medium" }, text),
          h("div", { class: "text-xs text-gray-500" }, record.code),
        ]),
      ]);
    },
  },
  {
    title: "类型",
    dataIndex: "type",
    key: "type",
    width: 80,
    align: "center",
    customRender: ({ text }) => {
      return h("a-tag", { color: getTypeColor(text) }, getTypeLabel(text));
    },
  },
  {
    title: "父级权限",
    dataIndex: "parent_name",
    key: "parent_name",
    width: 150,
    customRender: ({ text }) => text || "无",
  },
  {
    title: "层级",
    dataIndex: "level",
    key: "level",
    width: 60,
    align: "center",
  },
  {
    title: "描述",
    dataIndex: "description",
    key: "description",
    ellipsis: true,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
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
    title: "排序",
    dataIndex: "sort_order",
    key: "sort_order",
    width: 80,
    align: "center",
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
  fetchPermissions();
};

// 分页变化处理
const handleTableChange = (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  fetchPermissions();
};

// 显示新增模态框
const showAddModal = () => {
  isEdit.value = false;
  resetForm();
  modalVisible.value = true;
};

// 权限类型变化处理
const handleTypeChange = (type) => {
  // 清空类型相关的字段
  if (type !== "menu") {
    formData.path = "";
    formData.icon = "";
  }
  if (type !== "api") {
    formData.method = "";
    formData.url_pattern = "";
  }
};

// 查看权限详情
const handleView = async (record) => {
  try {
    const response = await permissionsAPI.getPermission(record.id);
    if (response.code === 200) {
      selectedPermission.value = response.data;
      detailModalVisible.value = true;
    }
  } catch (error) {
    message.error("获取权限详情失败");
  }
};

// 编辑权限
const handleEdit = async (record) => {
  try {
    const response = await permissionsAPI.getPermission(record.id);
    if (response.code === 200) {
      isEdit.value = true;
      selectedPermission.value = response.data;
      const data = response.data;
      formData.name = data.name;
      formData.code = data.code;
      formData.type = data.type;
      formData.parent = data.parent;
      formData.description = data.description;
      formData.path = data.path || "";
      formData.icon = data.icon || "";
      formData.method = data.method || "";
      formData.url_pattern = data.url_pattern || "";
      formData.sort_order = data.sort_order;
      formData.status = data.status;
      modalVisible.value = true;
    }
  } catch (error) {
    message.error("获取权限信息失败");
  }
};

// 删除权限
const handleDelete = (record) => {
  Modal.confirm({
    title: "确认删除",
    content: `确定要删除权限 "${record.name}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await permissionsAPI.deletePermission(record.id);
        if (response.code === 200) {
          message.success("删除成功！");
          fetchPermissions();
        }
      } catch (error) {
        if (error.response?.data?.message) {
          message.error(error.response.data.message);
        } else {
          message.error("删除失败！");
        }
      } finally {
        loading.value = false;
      }
    },
  });
};

// 切换权限状态
const handleToggleStatus = (record) => {
  const newStatus = record.status === "active" ? "inactive" : "active";
  const actionText = newStatus === "active" ? "启用" : "禁用";

  Modal.confirm({
    title: `确认${actionText}`,
    content: `确定要${actionText}权限 "${record.name}" 吗？`,
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        loading.value = true;
        const response = await permissionsAPI.togglePermissionStatus(record.id);
        if (response.code === 200) {
          message.success(`权限${actionText}成功`);
          fetchPermissions();
        }
      } catch (error) {
        message.error(`权限${actionText}失败`);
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

    const permissionData = {
      name: formData.name,
      code: formData.code,
      type: formData.type,
      parent: formData.parent || null,
      description: formData.description,
      sort_order: formData.sort_order,
      status: formData.status,
    };

    // 根据类型添加特定字段
    if (formData.type === "menu") {
      permissionData.path = formData.path;
      permissionData.icon = formData.icon;
    } else if (formData.type === "api") {
      permissionData.method = formData.method;
      permissionData.url_pattern = formData.url_pattern;
    }

    if (isEdit.value && selectedPermission.value) {
      // 编辑权限
      const response = await permissionsAPI.updatePermission(
        selectedPermission.value.id,
        permissionData
      );
      if (response.code === 200) {
        message.success("权限更新成功");
        fetchPermissions();
      }
    } else {
      // 新增权限
      const response = await permissionsAPI.createPermission(permissionData);
      if (response.code === 200) {
        message.success("权限创建成功");
        fetchPermissions();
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
      message.error(isEdit.value ? "权限更新失败" : "权限创建失败");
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
  formData.type = "menu";
  formData.parent = undefined;
  formData.description = "";
  formData.path = "";
  formData.icon = "";
  formData.method = "";
  formData.url_pattern = "";
  formData.sort_order = 0;
  formData.status = "active";
  formRef.value?.resetFields();
};

// 页面加载时获取数据
onMounted(() => {
  fetchPermissions();
  fetchParentOptions();
});
</script>
