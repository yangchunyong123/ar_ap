<template>
  <div
    class="customer-summary"
    style="height: calc(100vh - 120px); display: flex; flex-direction: column"
  >
    <div
      class="action-buttons mb-4"
      style="
        padding: 10px;
        background: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
        margin-bottom: 10px;
      "
    >
      <div class="button-row">
        <a-button type="primary" @click="createGroupCustomer">
          <template #icon>
            <plus-outlined />
          </template>
          创建集团客户
        </a-button>
        <a-button
          type="primary"
          @click="createBindingRelation"
          style="margin-left: 10px"
        >
          <template #icon>
            <plus-outlined />
          </template>
          创建绑定关系
        </a-button>
      </div>
    </div>
    <a-layout style="background: #f0f2f5; flex: 1; min-height: 0">
      <a-layout-sider
        width="500"
        style="
          background: #fff;
          padding: 10px;
          border-radius: 8px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
          margin-right: 10px;
          height: 100%;
          display: flex;
          flex-direction: column;
        "
      >
        <!-- 搜索区域 -->
        <div class="search-area mb-4">
          <a-input-search
            v-model:value="searchText"
            placeholder="输入关键字进行过滤"
            style="width: 100%; margin-bottom: 8px"
            @search="handleSearch"
          />
        </div>

        <!-- 客户树形结构 -->
        <div class="customer-tree" style="flex: 1; overflow-y: auto">
          <a-tree
            v-model:expandedKeys="expandedKeys"
            v-model:selectedKeys="selectedKeys"
            :tree-data="treeData"
            :field-names="{ children: 'children', title: 'title', key: 'key' }"
            @select="onTreeSelect"
          >
            <template #title="{ title }">
              <span>{{ title }}</span>
            </template>
          </a-tree>
        </div>
      </a-layout-sider>

      <a-layout-content
        class="content-area"
        style="
          background: #fff;
          padding: 20px;
          border-radius: 8px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
          overflow-y: auto;
          display: flex;
          align-items: center;
          justify-content: center;
        "
      >
        <!-- 右侧内容显示区域 -->
        <div
          v-if="selectedContent"
          class="selected-content"
          style="width: 100%; align-self: flex-start"
        >
          <div class="customer-details-display">
            <a-card title="客户详情" style="margin-bottom: 16px">
              <p><strong>客户名称:</strong> {{ selectedContent.title }}</p>
              <p><strong>节点标识:</strong> {{ selectedContent.key }}</p>
              <div v-if="selectedContent.data">
                <p v-if="selectedContent.data.customer_name">
                  <strong>客户编码:</strong>
                  {{ selectedContent.data.customer_code || "暂无" }}
                </p>
                <p v-if="selectedContent.data.contact">
                  <strong>联系人:</strong> {{ selectedContent.data.contact }}
                </p>
                <p v-if="selectedContent.data.phone">
                  <strong>联系电话:</strong> {{ selectedContent.data.phone }}
                </p>
                <p v-if="selectedContent.data.address">
                  <strong>地址:</strong> {{ selectedContent.data.address }}
                </p>
                <p v-if="selectedContent.data.status">
                  <strong>状态:</strong> {{ selectedContent.data.status }}
                </p>
              </div>
            </a-card>

            <!-- 合同信息 -->
            <a-card
              v-if="
                selectedContent.contracts &&
                selectedContent.contracts.length > 0
              "
              title="相关合同"
            >
              <a-table
                :columns="contractColumns"
                :data-source="selectedContent.contracts"
                :pagination="false"
                size="small"
              />
            </a-card>
            <a-card v-else-if="selectedContent.data" title="相关合同">
              <a-empty description="暂无相关合同信息" />
            </a-card>
          </div>
        </div>
        <a-empty v-else description="请从左侧选择一个客户以查看详情" />
      </a-layout-content>
    </a-layout>

    <!-- 创建集团客户弹窗 -->
    <a-modal
      v-model:open="isGroupCustomerModalVisible"
      title="添加集团客户"
      width="600px"
      @ok="handleGroupCustomerOk"
      @cancel="handleGroupCustomerCancel"
    >
      <a-form
        ref="groupCustomerFormRef"
        :model="groupCustomerForm"
        :rules="groupCustomerRules"
        layout="vertical"
      >
        <a-form-item label="客户名称" name="customerName" required>
          <a-input
            v-model:value="groupCustomerForm.customerName"
            placeholder="请输入客户名称"
          />
        </a-form-item>
        <a-form-item label="客户编号" name="customerCode">
          <a-input
            v-model:value="groupCustomerForm.customerCode"
            placeholder="KH20250902143259125"
            disabled
          />
        </a-form-item>
      </a-form>

      <template #footer>
        <a-button @click="handleGroupCustomerCancel">取消</a-button>
        <a-button type="primary" @click="handleGroupCustomerOk">确定</a-button>
      </template>
    </a-modal>
    <a-modal
      v-model:open="isModalVisible"
      title="创建客户汇总关系"
      width="800px"
      @ok="handleOk"
      @cancel="handleCancel"
    >
      <div class="customer-selection-form">
        <!-- 第一个客户选择 -->
        <div class="selection-row">
          <a-input
            v-model:value="formState.firstCustomer"
            placeholder="请选择主要客户"
            readonly
            class="customer-input"
          />
          <a-button
            type="default"
            @click="selectFirstCustomer"
            class="select-btn"
          >
            选择
          </a-button>
        </div>

        <!-- 第二个客户选择 -->
        <div class="selection-row">
          <a-input
            v-model:value="formState.secondCustomer"
            placeholder="请选择关联客户"
            readonly
            class="customer-input"
          />
          <a-button
            type="default"
            @click="selectSecondCustomer"
            class="select-btn"
          >
            选择
          </a-button>
        </div>
      </div>

      <template #footer>
        <a-button @click="handleCancel">取消</a-button>
        <a-button type="primary" @click="handleOk">确定</a-button>
      </template>
    </a-modal>

    <!-- 选择主要客户弹窗 -->
    <a-modal
      v-model:visible="isFirstCustomerSelectVisible"
      title="选择主要客户"
      width="1000px"
      @ok="confirmFirstCustomer"
      @cancel="cancelFirstCustomer"
    >
      <!-- 搜索�?-->
      <div class="search-section">
        <a-input
          v-model:value="customerSearchText"
          placeholder="搜索"
          style="width: 300px"
          @change="handleCustomerSearch"
        >
          <template #suffix>
            <search-outlined />
          </template>
        </a-input>
      </div>

      <!-- 客户列表表格 -->
      <a-table
        :columns="customerColumns"
        :data-source="customerList"
        :pagination="customerPagination"
        :row-selection="{
          type: 'radio',
          selectedRowKeys: selectedCustomerKeys,
          onChange: onCustomerRowSelect,
        }"
        :scroll="{ y: 300 }"
        size="small"
      >
      </a-table>

      <template #footer>
        <a-button @click="cancelFirstCustomer">取消</a-button>
        <a-button type="primary" @click="confirmFirstCustomer">确定</a-button>
      </template>
    </a-modal>

    <!-- 选择关联客户弹窗 -->
    <a-modal
      v-model:visible="isSecondCustomerSelectVisible"
      title="选择关联客户"
      width="1000px"
      @ok="confirmSecondCustomer"
      @cancel="cancelSecondCustomer"
    >
      <!-- 搜索�?-->
      <div class="search-section">
        <a-input
          v-model:value="relatedCustomerSearchText"
          placeholder="搜索"
          style="width: 300px"
          @change="handleRelatedCustomerSearch"
        >
          <template #suffix>
            <search-outlined />
          </template>
        </a-input>
      </div>

      <!-- 关联客户列表表格 -->
      <a-table
        :columns="relatedCustomerColumns"
        :data-source="relatedCustomerList"
        :pagination="relatedCustomerPagination"
        :row-selection="{
          type: 'radio',
          selectedRowKeys: selectedRelatedCustomerKeys,
          onChange: onRelatedCustomerRowSelect,
        }"
        :scroll="{ y: 300 }"
        size="small"
      >
      </a-table>

      <template #footer>
        <a-button @click="cancelSecondCustomer">取消</a-button>
        <a-button type="primary" @click="confirmSecondCustomer">确定</a-button>
      </template>
    </a-modal>

    <!-- 创建绑定关系弹窗 -->
    <a-modal
      v-model:open="isBindingRelationModalVisible"
      title="创建绑定关系"
      width="600px"
      @ok="handleBindingRelationOk"
      @cancel="handleBindingRelationCancel"
    >
      <a-form
        ref="bindingRelationFormRef"
        :model="bindingRelationForm"
        :rules="bindingRelationRules"
        layout="vertical"
      >
        <a-form-item label="集团客户" name="groupCustomer" required>
          <a-select
            v-model:value="bindingRelationForm.groupCustomer"
            placeholder="请选择"
            style="width: 100%"
            :options="groupCustomerOptions"
            show-search
            :filter-option="filterOption"
          />
        </a-form-item>
        <a-form-item label="OA客户" name="oaCustomer" required>
          <div style="display: flex; gap: 8px; align-items: center">
            <a-input
              v-model:value="bindingRelationForm.oaCustomer"
              placeholder="请选择OA客户"
              readonly
              style="flex: 1"
            />
            <a-button @click="selectOACustomer"> 选择 </a-button>
          </div>
        </a-form-item>
      </a-form>

      <template #footer>
        <a-button @click="handleBindingRelationCancel">取消</a-button>
        <a-button type="primary" @click="handleBindingRelationOk"
          >确定</a-button
        >
      </template>
    </a-modal>

    <!-- 选择OA客户弹窗 -->
    <a-modal
      v-model:open="isOACustomerSelectModalVisible"
      title="选择OA客户"
      width="800px"
      @ok="confirmOACustomerSelection"
      @cancel="cancelOACustomerSelection"
    >
      <!-- 搜索�?-->
      <div class="search-section" style="margin-bottom: 16px">
        <a-input
          v-model:value="oaCustomerSearchText"
          placeholder="搜索"
          style="width: 100%"
          @change="handleOACustomerSearchChange"
        >
          <template #suffix>
            <search-outlined style="color: #bfbfbf" />
          </template>
        </a-input>
      </div>

      <!-- OA客户列表 -->
      <a-table
        :columns="oaCustomerSelectColumns"
        :data-source="oaCustomerSelectList"
        :pagination="oaCustomerSelectPagination"
        :row-selection="{
          type: 'radio',
          selectedRowKeys: selectedOACustomerKeys,
          onChange: onOACustomerRowSelect,
        }"
        :scroll="{ y: 300 }"
        size="small"
        @change="handleOACustomerTableChange"
      >
      </a-table>

      <template #footer>
        <a-button @click="cancelOACustomerSelection">取消</a-button>
        <a-button type="primary" @click="confirmOACustomerSelection"
          >确定</a-button
        >
      </template>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import {
  PlusOutlined,
  ExportOutlined,
  FolderOutlined,
  FolderOpenOutlined,
  FileTextOutlined,
  SearchOutlined,
} from "@ant-design/icons-vue";
import { message } from "ant-design-vue";
import {
  getOACustomerData,
  getCustomerContracts,
  getGroupCustomerList,
  addGroupCustomerCheck,
  bindGroupCustomerWithOA,
  getOAReceivableContracts,
  getOAPurchaseContracts,
  getOACustomerDisplay
} from "@/api/project";

// 响应式数据
const searchText = ref("");
const expandedKeys = ref([]); // 默认折叠所有节点
const selectedKeys = ref([]);
const isModalVisible = ref(false);
const formRef = ref();
const selectedContent = ref(null);

// 客户选择相关数据
const isFirstCustomerSelectVisible = ref(false);
const customerSearchText = ref("");
const selectedCustomerKeys = ref([]);
const selectedCustomerData = ref(null);

// 关联客户选择相关数据
const isSecondCustomerSelectVisible = ref(false);
const relatedCustomerSearchText = ref("");
const selectedRelatedCustomerKeys = ref([]);
const selectedRelatedCustomerData = ref(null);

// 集团客户弹窗相关数据
const isGroupCustomerModalVisible = ref(false);
const groupCustomerFormRef = ref();
const groupCustomerForm = reactive({
  customerName: "",
  customerCode: "",
});

// 创建绑定关系弹窗相关数据
const isBindingRelationModalVisible = ref(false);
const bindingRelationFormRef = ref();
const bindingRelationForm = reactive({
  groupCustomer: "",
  oaCustomer: "",
});

// 选择OA客户弹窗相关数据
const isOACustomerSelectModalVisible = ref(false);
const oaCustomerSearchText = ref("");
const selectedOACustomerKeys = ref([]);
const selectedOACustomerData = ref(null);

// 表单数据
const formState = reactive({
  firstCustomer: "",
  secondCustomer: "",
});

// 表单验证规则
const rules = {
  firstCustomer: [
    { required: true, message: "请选择主要客户", trigger: "change" },
  ],
  secondCustomer: [
    { required: true, message: "请选择关联客户", trigger: "change" },
  ],
};

// 集团客户表单验证规则
const groupCustomerRules = {
  customerName: [
    { required: true, message: "请输入客户名称", trigger: "blur" },
  ],
};

// 绑定关系表单验证规则
const bindingRelationRules = {
  groupCustomer: [
    { required: true, message: "请选择集团客户", trigger: "change" },
  ],
  oaCustomer: [{ required: true, message: "请选择OA客户", trigger: "change" }],
};

// 集团客户选项
const groupCustomerOptions = ref([]);

// OA客户选项
const oaCustomerOptions = ref([]);

// OA客户选择列表数据
const oaCustomerSelectList = ref([]);
// 原始OA客户选择列表数据，用于本地搜索过滤
const oaCustomerSelectListOriginal = ref([]);

// OA客户选择表格列配置
const oaCustomerSelectColumns = [
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 150,
  },
  {
    title: "客户编码",
    dataIndex: "customerCode",
    key: "customerCode",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  }
];

// OA客户选择分页配置
const oaCustomerSelectPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// 客户列表数据
const customerList = ref([
  {
    key: "1",
    customerName: "示例客户有限公司",
    customerCode: "CUST001",
    contact: "张三",
    phone: "13800138000",
    address: "北京市朝阳区示例街道123号",
    status: "正常",
    createTime: "2025-04-07 14:44:35",
  },
  {
    key: "2",
    customerName: "测试客户股份公司",
    customerCode: "CUST002",
    contact: "李四",
    phone: "13900139000",
    address: "上海市浦东新区示例路456号",
    status: "正常",
    createTime: "2025-04-08 10:30:00",
  },
]);

// 客户表格列配置
const customerColumns = [
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 200,
  },
  {
    title: "客户编码",
    dataIndex: "customerCode",
    key: "customerCode",
    width: 120,
  },
  {
    title: "联系人",
    dataIndex: "contact",
    key: "contact",
    width: 100,
  },
  {
    title: "联系电话",
    dataIndex: "phone",
    key: "phone",
    width: 130,
  },
  {
    title: "地址",
    dataIndex: "address",
    key: "address",
    width: 250,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
  {
    title: "创建时间",
    dataIndex: "createTime",
    key: "createTime",
    width: 150,
  },
];

// 客户分页配置
const customerPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 100,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// 关联客户列表数据
const relatedCustomerList = ref([
  {
    key: "1",
    customerName: "关联客户A有限公司",
    customerCode: "RELATED001",
    contact: "王五",
    phone: "13700137000",
    address: "广州市天河区关联街道789号",
    status: "正常",
    createTime: "2025-04-01 10:00:00",
  },
  {
    key: "2",
    customerName: "关联客户B股份公司",
    customerCode: "RELATED002",
    contact: "赵六",
    phone: "13600136000",
    address: "深圳市南山区关联大厦1001室",
    status: "正常",
    createTime: "2025-04-02 11:30:00",
  },
]);

// 关联客户表格列配置
const relatedCustomerColumns = [
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 200,
  },
  {
    title: "客户编码",
    dataIndex: "customerCode",
    key: "customerCode",
    width: 120,
  },
  {
    title: "联系人",
    dataIndex: "contact",
    key: "contact",
    width: 100,
  },
  {
    title: "联系电话",
    dataIndex: "phone",
    key: "phone",
    width: 130,
  },
  {
    title: "地址",
    dataIndex: "address",
    key: "address",
    width: 250,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
  {
    title: "创建时间",
    dataIndex: "createTime",
    key: "createTime",
    width: 150,
  },
];

// 关联客户分页配置
const relatedCustomerPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 50,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// 合同表格列配置
const contractColumns = [
  {
    title: "合同编号",
    dataIndex: "contractNumber",
    key: "contractNumber",
    width: 150,
  },
  {
    title: "合同名称",
    dataIndex: "contractName",
    key: "contractName",
    width: 200,
  },
  {
    title: "合同类型",
    dataIndex: "contractType",
    key: "contractType",
    width: 100,
  },
  {
    title: "合同金额",
    dataIndex: "contractAmount",
    key: "contractAmount",
    width: 120,
  },
  {
    title: "签订日期",
    dataIndex: "signDate",
    key: "signDate",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
];

// 树形数据 - 客户汇总结构（动态加载）
const treeData = ref([]);

/**
 * 处理搜索 - 前端树形结构过滤
 */
const handleSearch = () => {
  // 前端树形结构过滤，实时过滤树节点
  // 搜索逻辑在树组件中通过filterTreeNode属性实现
  // 这里可以添加额外的搜索处理逻辑
  if (searchText.value) {
    // 如果有搜索文本，可以展开所有匹配的节点
    // 树组件会自动过滤显示匹配的节点
  }
};

/**
 * 处理树形节点选择
 */
const onTreeSelect = async (selectedKeys, e) => {
  if (selectedKeys.length > 0) {
    const nodeData = e.selectedNodes[0];
    selectedContent.value = {
      title: nodeData.title,
      key: selectedKeys[0],
      data: nodeData.data,
    };

    // 如果选择的是具体的客户节点，查询其合同信�?
    if (nodeData.data && (nodeData.data.id || nodeData.data.customer_name)) {
      try {
        const contracts = await queryCustomerContracts(nodeData.data);
        selectedContent.value.contracts = contracts;
      } catch (error) {
      }
    }
  } else {
    selectedContent.value = null;
  }
};

/**
 * 选择第一个客�?
 */
const selectFirstCustomer = () => {
  isFirstCustomerSelectVisible.value = true;
};

/**
 * 处理客户搜索
 */
const handleCustomerSearch = () => {
  // 这里可以实现客户搜索逻辑
};

/**
 * 客户行选择
 */
const onCustomerRowSelect = (selectedRowKeys, selectedRows) => {
  selectedCustomerKeys.value = selectedRowKeys;
  selectedCustomerData.value = selectedRows[0] || null;
};

/**
 * 确认选择客户
 */
const confirmFirstCustomer = () => {
  if (selectedCustomerData.value) {
    formState.firstCustomer = selectedCustomerData.value.customerName;
    message.success("已选择主要客户");
  } else {
    message.warning("请选择一个客户");
    return;
  }
  isFirstCustomerSelectVisible.value = false;
  selectedCustomerKeys.value = [];
  selectedCustomerData.value = null;
};

/**
 * 取消选择客户
 */
const cancelFirstCustomer = () => {
  isFirstCustomerSelectVisible.value = false;
  selectedCustomerKeys.value = [];
  selectedCustomerData.value = null;
  customerSearchText.value = "";
};

/**
 * 选择第二个客�?
 */
const selectSecondCustomer = () => {
  isSecondCustomerSelectVisible.value = true;
};

/**
 * 处理关联客户搜索
 */
const handleRelatedCustomerSearch = () => {
  // 这里可以实现关联客户搜索逻辑
};

/**
 * 关联客户行选择
 */
const onRelatedCustomerRowSelect = (selectedRowKeys, selectedRows) => {
  selectedRelatedCustomerKeys.value = selectedRowKeys;
  selectedRelatedCustomerData.value = selectedRows[0] || null;
};

/**
 * 确认选择关联客户
 */
const confirmSecondCustomer = () => {
  if (selectedRelatedCustomerData.value) {
    formState.secondCustomer = selectedRelatedCustomerData.value.customerName;
    message.success("已选择关联客户");
  } else {
    message.warning("请选择一个客户");
    return;
  }
  isSecondCustomerSelectVisible.value = false;
  selectedRelatedCustomerKeys.value = [];
  selectedRelatedCustomerData.value = null;
};

/**
 * 取消选择关联客户
 */
const cancelSecondCustomer = () => {
  isSecondCustomerSelectVisible.value = false;
  selectedRelatedCustomerKeys.value = [];
  selectedRelatedCustomerData.value = null;
  relatedCustomerSearchText.value = "";
};

/**
 * 创建客户汇�?
 */
const createCustomerSummary = () => {
  isModalVisible.value = true;
};

/**
 * 导出数据
 */
const exportData = () => {
  message.info("导出功能开发中...");
};

/**
 * 生成客户编号
 */
const generateCustomerCode = () => {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  const hours = String(now.getHours()).padStart(2, "0");
  const minutes = String(now.getMinutes()).padStart(2, "0");
  const seconds = String(now.getSeconds()).padStart(2, "0");
  const milliseconds = String(now.getMilliseconds()).padStart(3, "0");

  return `KH${year}${month}${day}${hours}${minutes}${seconds}${milliseconds}`;
};

/**
 * 创建集团客户
 */
const createGroupCustomer = () => {
  // 生成新的客户编号
  groupCustomerForm.customerCode = generateCustomerCode();
  isGroupCustomerModalVisible.value = true;
};

/**
 * 处理集团客户弹窗确认
 */
const handleGroupCustomerOk = async () => {
  try {
    await groupCustomerFormRef.value.validate();

    // 调用API进行集团客户添加检�?
    const checkData = {
      customer_name: groupCustomerForm.customerName,
      customer_code: groupCustomerForm.customerCode,
    };

    const response = await addGroupCustomerCheck(checkData);

    if (response.code === 200) {
      message.success("集团客户创建成功");
      isGroupCustomerModalVisible.value = false;
      resetGroupCustomerForm();
      // 刷新客户树数�?
      await loadCustomerTreeData();
    } else {
      message.error(response.message || "集团客户创建失败");
    }
  } catch (error) {
    if (error.errorFields) {
    } else {
      message.error("创建集团客户失败，请稍后重试");
    }
  }
};

/**
 * 处理集团客户弹窗取消
 */
const handleGroupCustomerCancel = () => {
  isGroupCustomerModalVisible.value = false;
  resetGroupCustomerForm();
};

/**
 * 重置集团客户表单
 */
const resetGroupCustomerForm = () => {
  groupCustomerForm.customerName = "";
  // 客户编号不重置，保持当前生成的编�?
  if (groupCustomerFormRef.value) {
    groupCustomerFormRef.value.clearValidate();
  }
};

/**
 * 创建绑定关系
 */
const createBindingRelation = async () => {
  // 加载最新的集团客户数据
  await loadGroupCustomerOptions();
  isBindingRelationModalVisible.value = true;
};

/**
 * 处理绑定关系弹窗确认
 */
const handleBindingRelationOk = async () => {
  try {
    await bindingRelationFormRef.value.validate();

    // 调用API进行集团客户与OA客户绑定
    const bindingData = {
      group_customer: bindingRelationForm.groupCustomer,
      // 优先使用原始对象中的唯一标识（如 id 或 khbm），否则回退到名称
      oa_customer: bindingRelationForm._oaCustomerRaw?.id ?? bindingRelationForm._oaCustomerRaw?.khbm ?? bindingRelationForm.oaCustomer,
    };

    const response = await bindGroupCustomerWithOA(bindingData);

    if (response.code === 200) {
      message.success("绑定关系创建成功");
      isBindingRelationModalVisible.value = false;
      resetBindingRelationForm();
      // 刷新客户树数�?
      await loadCustomerTreeData();
    } else {
      message.error(response.message || "绑定关系创建失败");
    }
  } catch (error) {
    if (error.errorFields) {
    } else {
      message.error("创建绑定关系失败，请稍后重试");
    }
  }
};

/**
 * 处理绑定关系弹窗取消
 */
const handleBindingRelationCancel = () => {
  isBindingRelationModalVisible.value = false;
  resetBindingRelationForm();
};

/**
 * 重置绑定关系表单
 */
const resetBindingRelationForm = () => {
  bindingRelationForm.groupCustomer = "";
  bindingRelationForm.oaCustomer = "";
  // 添加：清除原始OA客户对象，避免残留
  delete bindingRelationForm._oaCustomerRaw;
  if (bindingRelationFormRef.value) {
    bindingRelationFormRef.value.clearValidate();
  }
  // 同时重置OA客户选择相关数据
  selectedOACustomerKeys.value = [];
  selectedOACustomerData.value = null;
  oaCustomerSearchText.value = "";
};

/**
 * 加载集团客户数据
 */
const loadGroupCustomerOptions = async () => {
  try {
    const response = await getGroupCustomerList();
    if (response && response.results) {
      // 将API返回的数据转换为选项格式
      groupCustomerOptions.value = response.results.map(item => ({
        value: item.khname,
        label: item.khname,
        code: item.khcode,
        id: item.id
      }));
    }
  } catch (error) {
    message.error('加载集团客户数据失败');
  }
};

/**
 * 下拉框过滤函数
 */
const filterOption = (input, option) => {
  return option.label.toLowerCase().indexOf(input.toLowerCase()) >= 0;
};

/**
 * 选择OA客户
 */
const selectOACustomer = async () => {
  isOACustomerSelectModalVisible.value = true;
  await loadOACustomerSelectList();
};

/**
 * 处理OA客户搜索变化（本地过滤，不触发后端请求）
 * 保留原始列表到 oaCustomerSelectListOriginal，用于在输入框变化时根据名称/编码进行过滤
 */
const handleOACustomerSearchChange = () => {
  const keyword = (oaCustomerSearchText.value || '').trim().toLowerCase();
  if (!keyword) {
    oaCustomerSelectList.value = [...oaCustomerSelectListOriginal.value];
    oaCustomerSelectPagination.total = oaCustomerSelectList.value.length;
    return;
  }
  oaCustomerSelectList.value = oaCustomerSelectListOriginal.value.filter((item) => {
    const name = String(item.customerName || '').toLowerCase();
    const code = String(item.customerCode || '').toLowerCase();
    return name.includes(keyword) || code.includes(keyword);
  });
  oaCustomerSelectPagination.total = oaCustomerSelectList.value.length;
};

/**
 * 加载OA客户选择列表（分页）
 * 调用后端接口 oa_gnxs_kh，按当前分页页码拉取数据，并做字段映射
 * 兼容返回结构：后端当前返回 { data: [...], total_count, total_pages, current_page, page_size }
 */
const loadOACustomerSelectList = async () => {
  try {
    const page = oaCustomerSelectPagination.current || 1;
    const response = await getOACustomerDisplay(page);

    // 兼容不同返回结构
    let results = [];
    let total = 0;

    // 情况D：后端返回 { data: [...], total_count, current_page, page_size }
    if (Array.isArray(response?.data)) {
      results = response.data;
      total = response.total_count ?? response.total ?? results.length;
      // 同步分页信息
      oaCustomerSelectPagination.current = response.current_page ?? page;
      oaCustomerSelectPagination.pageSize = response.page_size ?? oaCustomerSelectPagination.pageSize;
    } else if (response?.success && response?.data) {
      // 情况A：{ success: true, data: { results: [...], total: number } }
      results = response.data.results || [];
      total = response.data.total ?? 0;
    } else if (response?.code === 200 && response?.data) {
      // 情况B：{ code: 200, data: { results: [...], total: number } }
      results = response.data.results ?? response.data ?? [];
      total = response.data.total ?? response.total ?? results.length;
    } else if (Array.isArray(response?.results)) {
      // 情况C：{ results: [...], total: number }
      results = response.results;
      total = response.total ?? results.length;
    } else if (Array.isArray(response)) {
      // 直接返回数组的情况
      results = response;
      total = results.length;
    }

    // 字段映射到表格展示字段
    const mapped = results.map((item, index) => ({
      key: item.khbm ?? item.id ?? `oa-cust-${page}-${index}`,
      customerName: item.khqc ?? item.customer_name ?? item.khname ?? item.name ?? `客户${index + 1}`,
      customerCode: item.khbm ?? item.customer_code ?? item.code ?? '',
      contact: item.lxr ?? item.contact ?? '',
      phone: item.dh ?? item.phone ?? '',
      department: item.bm ?? item.department ?? '',
      status: item.status ?? '正常',
      createTime: item.cjsj ?? item.create_time ?? item.createTime ?? '',
      // 保留原始项，后续绑定时可取唯一标识
      _raw: item,
    }));

    oaCustomerSelectList.value = mapped;
    oaCustomerSelectListOriginal.value = mapped;
    oaCustomerSelectPagination.total = total;
  } catch (error) {
    message.error('加载OA客户列表失败，请稍后重试');
    oaCustomerSelectList.value = [];
    oaCustomerSelectListOriginal.value = [];
    oaCustomerSelectPagination.total = 0;
  }
};

/**
 * OA客户表格分页/排序/筛选变化处理
 * 只处理分页变更，重新调用后端接口加载对应页数据
 */
const handleOACustomerTableChange = (pagination) => {
  oaCustomerSelectPagination.current = pagination.current || oaCustomerSelectPagination.current;
  oaCustomerSelectPagination.pageSize = pagination.pageSize || oaCustomerSelectPagination.pageSize;
  loadOACustomerSelectList();
};

/**
 * OA客户行选择
 */
const onOACustomerRowSelect = (selectedRowKeys, selectedRows) => {
  selectedOACustomerKeys.value = selectedRowKeys;
  selectedOACustomerData.value = selectedRows[0] || null;
};

/**
 * 确认选择OA客户
 */
const confirmOACustomerSelection = () => {
  if (selectedOACustomerData.value) {
    // 写入名称到输入框显示
    bindingRelationForm.oaCustomer = selectedOACustomerData.value.customerName;
    // 也保留原始数据，便于后续提交绑定时使用其唯一标识
    bindingRelationForm._oaCustomerRaw = selectedOACustomerData.value._raw;
    message.success("已选择OA客户");
  } else {
    message.warning("请选择一个OA客户");
    return;
  }
  isOACustomerSelectModalVisible.value = false;
  selectedOACustomerKeys.value = [];
  selectedOACustomerData.value = null;
  oaCustomerSearchText.value = "";
};

/**
 * 取消选择OA客户
 */
const cancelOACustomerSelection = () => {
  isOACustomerSelectModalVisible.value = false;
  selectedOACustomerKeys.value = [];
  selectedOACustomerData.value = null;
  oaCustomerSearchText.value = "";
};

/**
 * 处理弹窗确认
 */
const handleOk = async () => {
  if (!formState.firstCustomer || !formState.secondCustomer) {
    message.warning("请选择客户后再确定");
    return;
  }

  message.success("客户汇总关系创建成功！");
  isModalVisible.value = false;
  resetForm();
};

/**
 * 处理弹窗取消
 */
const handleCancel = () => {
  isModalVisible.value = false;
  resetForm();
};

/**
 * 重置表单
 */
const resetForm = () => {
  formState.firstCustomer = "";
  formState.secondCustomer = "";
};

/**
 * 加载客户树数�?
 */
const loadCustomerTreeData = async () => {
  try {
    const data = await getOACustomerData();
    
    // 由于响应拦截器已经返回了response.data，这里直接使用返回的数据
    
    // 检查数据是否为数组格式
    if (Array.isArray(data) && data.length > 0) {
      // 将API返回的数据转换为树形结构
      treeData.value = transformToTreeData(data);
      message.success(`成功加载 ${data.length} 条客户数据`);
    } else if (Array.isArray(data) && data.length === 0) {
      treeData.value = getEmptyTreeData();
      message.info("暂无客户数据");
    } else {
      treeData.value = getEmptyTreeData();
      message.warning("获取客户数据失败");
    }
  } catch (error) {
    treeData.value = getEmptyTreeData();
    message.error("无法连接到服务器，请检查网络连接");
  }
};

/**
 * 递归处理客户节点及其子节�?
 * @param {Object} item 客户数据�?
 * @param {number} index 索引
 */
const processCustomerNode = (item, index) => {
  const node = {
    title: item.khqc || item.customer_name || item.customerName || `客户${index + 1}`,
    key: `customer-${item.khbm || item.id || item.customer_id || index}`,
    data: item,
  };

  // 处理children数据
  if (item.children && Array.isArray(item.children) && item.children.length > 0) {
    node.children = item.children.map((child, childIndex) => 
      processCustomerNode(child, childIndex)
    );
  }

  return node;
};

/**
 * 将API数据转换为树形结�?
 * @param {Array} data API返回的客户数�?
 */
const transformToTreeData = (data) => {
  // 确保data是数�?
  if (!Array.isArray(data)) {
    return getEmptyTreeData();
  }

  // 直接使用API返回的客户数据结构，正确处理children
  // API返回的数据本身就是按分类组织的，不需要额外分�?
  const customerNodes = data.map((item, index) => processCustomerNode(item, index));

  // 直接返回处理后的客户节点，保持API原有的层级结�?
  return customerNodes;
};

/**
 * 获取空的树形数据结构（当没有数据时使用）
 */
const getEmptyTreeData = () => {
  return [
    {
      title: "国内销售客�?(0)",
      key: "domestic-customers",
      children: [],
    },
    {
      title: "国际销售客�?(0)",
      key: "international-customers",
      children: [],
    },
  ];
};

/**
 * 查询客户合同信息
 * @param {Object} customerData 客户数据
 */
const queryCustomerContracts = async (customerData) => {
  try {
    const params = {
      customer_id: customerData.id || customerData.key,
      customer_name: customerData.customer_name || customerData.title,
    };

    const response = await getCustomerContracts(params);

    if (response.code === 200) {
      message.success("获取客户合同信息成功");
      return response.data;
    } else {
      message.error(response.message || "获取客户合同信息失败");
    }
  } catch (error) {
    message.error("查询客户合同失败，请稍后重试");
  }
  return [];
};

/**
 * 组件挂载时的初始化操�?
 */
onMounted(async () => {
  await loadCustomerTreeData();
  await loadGroupCustomerOptions();
});
</script>

<style scoped>
.customer-summary {
  padding: 8px;
  background-color: #f0f2f5;
  height: calc(100vh - 120px); /* 调整为固定高度，避免滚动�?*/
  overflow: hidden;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-area {
  margin-bottom: 20px;
}

.customer-tree {
  background: none;
  padding: 20px;
  border-radius: 0;
  box-shadow: none;
}

/* 调整Ant Design Vue组件的默认样�?*/
.ant-btn {
  border-radius: 4px;
}

.ant-input-search .ant-input {
  border-radius: 4px;
}

.ant-tree {
  background: none;
}

.ant-modal-header {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
}

.ant-modal-title {
  font-size: 18px;
  font-weight: bold;
}

/* 客户选择表单样式 */
.customer-selection-form {
  padding: 20px 0;
}

.selection-row {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  gap: 10px;
}

.customer-input {
  flex: 1;
}

.select-btn {
  width: 80px;
}

.ant-modal-body {
  padding: 24px;
}

.ant-modal-footer {
  border-top: 1px solid #f0f0f0;
  padding: 10px 16px;
  text-align: right;
}

.ant-form-item-label > label {
  font-weight: bold;
}

/* 客户选择弹窗样式 */
.search-section {
  margin-bottom: 16px;
}

.select-btn {
  width: 80px;
}

.ant-table-tbody > tr.ant-table-row-selected > td {
  background-color: #e6f7ff;
}

/* 内容区域样式 */
.content-area {
  min-height: 400px;
}

/* 空状态居中样�?*/
.content-area .ant-empty {
  margin: 0;
}

/* 有内容时的样式调�?*/
.selected-content {
  width: 100%;
  height: 100%;
}
</style>
