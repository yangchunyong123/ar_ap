<template>
  <div class="contract-settlement-container">
    <div class="page-header"></div>

    <!-- 搜索表单 -->
    <a-card class="search-card" :bordered="false">
      <a-form layout="inline" :model="searchForm">
        <a-form-item label="合同编号">
          <a-input
            v-model:value="searchForm.contract_no"
            placeholder="请输入合同编号"
            allow-clear
          />
        </a-form-item>
        <a-form-item label="客户名称">
          <a-input
            v-model:value="searchForm.contract_name"
            placeholder="请输入客户名称"
            allow-clear
          />
        </a-form-item>
        <a-form-item label="结算状态">
          <a-select
            v-model:value="searchForm.status"
            placeholder="请选择结算状态"
            style="width: 180px"
            allow-clear
          >
            <a-select-option value="pending">待结算</a-select-option>
            <a-select-option value="settled">已结算</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="结算类型">
          <a-select
            v-model:value="searchForm.settlement_type"
            placeholder="请选择结算类型"
            style="width: 180px"
            allow-clear
          >
            <a-select-option value="refund">退款</a-select-option>
            <a-select-option value="collection">收款</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item>
          <a-space>
            <a-button type="primary" @click="handleSearch">
              <template #icon><SearchOutlined /></template>
              查询
            </a-button>
            <a-button @click="resetSearch">
              <template #icon><ReloadOutlined /></template>
              重置
            </a-button>
          </a-space>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- 数据表格 -->
    <a-card class="table-card">
      <template #extra>
        <a-button type="primary" @click="handleBatchSettlement">
          <template #icon><CalculatorOutlined /></template>
          合同终止结算
        </a-button>
      </template>

      <a-table
        :columns="columns"
        :data-source="tableData"
        :loading="loading"
        :pagination="pagination"
        @change="handleTableChange"
        row-key="id"
        :scroll="{ x: 1300 }"
      >
        <!-- 合同编号 -->
        <template #bodyCell="{ column, record }">
          <template v-if="column.dataIndex === 'contract_id'">
            <a @click="viewContractDetail(record.contract_id)">
              {{ record.contract_id }}
            </a>
          </template>

          <!-- 结算状态 -->
          <template v-if="column.dataIndex === 'status'">
            <a-tag :color="record.status === 'settled' ? 'green' : 'orange'">
              {{ record.settlement_status_text || record.status }}
            </a-tag>
          </template>

          <!-- 结算类型 -->
          <template v-if="column.dataIndex === 'settlement_type'">
            <a-tag
              :color="record.settlement_type === 'refund' ? 'blue' : 'purple'"
            >
              {{ record.settlement_type_text || record.settlement_type }}
            </a-tag>
          </template>

          <!-- 金额 -->
          <template
            v-if="
              column.dataIndex === 'settlement_amount' ||
              column.dataIndex === 'total_receivable' ||
              column.dataIndex === 'total_prepaid'
            "
          >
            <span
              :class="{
                'amount-red': record[column.dataIndex] < 0,
                'amount-green': record[column.dataIndex] > 0,
              }"
            >
              {{ formatAmount(record[column.dataIndex]) }}
            </span>
          </template>

          <!-- 操作 -->
          <template v-if="column.dataIndex === 'operation'">
            <a-space>
              <a-button
                type="link"
                size="small"
                @click="viewSettlementDetail(record)"
              >
                <template #icon><EyeOutlined /></template>
                查看
              </a-button>
              <a-button
                v-if="record.status === 'pending'"
                type="link"
                size="small"
                @click="handleSettlement(record)"
              >
                <template #icon><DollarOutlined /></template>
                结算
              </a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 结算详情抽屉 -->
    <a-drawer
      :title="drawerTitle"
      :visible="drawerVisible"
      :width="600"
      @close="closeDrawer"
    >
      <a-descriptions bordered :column="1" size="middle">
        <a-descriptions-item label="合同编号">
          {{ currentRecord.contract_no }}
        </a-descriptions-item>
        <a-descriptions-item label="客户名称">
          {{ currentRecord.customer_name }}
        </a-descriptions-item>
        <a-descriptions-item label="结算状态">
          <a-tag
            :color="currentRecord.status === 'completed' ? 'green' : 'orange'"
          >
            {{ currentRecord.settlement_status_text || currentRecord.status }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="结算类型">
          <a-tag
            :color="
              currentRecord.settlement_type === 'refund' ? 'blue' : 'purple'
            "
          >
            {{
              currentRecord.settlement_type_text ||
              currentRecord.settlement_type
            }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="应收总额">
          <span
            :class="{
              'amount-red': currentRecord.total_receivable < 0,
              'amount-green': currentRecord.total_receivable > 0,
            }"
          >
            {{ formatAmount(currentRecord.total_receivable) }}
          </span>
        </a-descriptions-item>
        <a-descriptions-item label="预收总额">
          <span
            :class="{
              'amount-red': currentRecord.total_prepaid < 0,
              'amount-green': currentRecord.total_prepaid > 0,
            }"
          >
            {{ formatAmount(currentRecord.total_prepaid) }}
          </span>
        </a-descriptions-item>
        <a-descriptions-item label="结算金额">
          <span
            :class="{
              'amount-red': currentRecord.settlement_type === 'supplement',
              'amount-green': currentRecord.settlement_type === 'refund',
            }"
          >
            {{ currentRecord.settlement_amount }}
          </span>
        </a-descriptions-item>
        <a-descriptions-item label="结算日期">
          {{ currentRecord.settlement_date }}
        </a-descriptions-item>
        <a-descriptions-item label="备注">
          {{ currentRecord.description || "无" }}
        </a-descriptions-item>
      </a-descriptions>

      <template v-if="currentRecord.status === 'pending'">
        <div style="margin-top: 24px">
          <a-button type="primary" @click="handleSettlement(currentRecord)">
            确认结算
          </a-button>
        </div>
      </template>
    </a-drawer>

    <!-- 合同终止结算模态框 -->
    <a-modal
      title="合同终止结算"
      :open="batchModalVisible"
      :confirm-loading="batchConfirmLoading"
      @ok="handleBatchModalOk"
      @cancel="closeBatchModal"
      width="900px"
    >
      <div class="batch-settlement-content">
        <a-alert
          message="合同终止结算说明"
          description="请选择需要终止的合同。系统将自动计算选中合同的应收预付款（合同总额的10%）与实际收到的预付款进行比较，实现多退少补的结算。只有被选中的合同才会进行终止结算处理。"
          type="info"
          show-icon
          style="margin-bottom: 16px"
        />

        <a-form layout="vertical">
          <a-form-item label="选择要终止的合同">
            <!-- 合同搜索功能 -->
            <div class="contract-search-section" style="margin-bottom: 16px">
              <a-row :gutter="16">
                <a-col :span="8">
                  <a-input
                    v-model:value="batchSearchForm.contract_no"
                    placeholder="请输入合同编号"
                    allow-clear
                    @pressEnter="handleBatchSearch"
                  >
                    <template #prefix>
                      <SearchOutlined />
                    </template>
                  </a-input>
                </a-col>
                <a-col :span="8">
                  <a-input
                    v-model:value="batchSearchForm.contract_name"
                    placeholder="请输入客户名称"
                    allow-clear
                    @pressEnter="handleBatchSearch"
                  >
                    <template #prefix>
                      <UserOutlined />
                    </template>
                  </a-input>
                </a-col>
                <a-col :span="8">
                  <a-space>
                    <a-button type="primary" @click="handleBatchSearch">
                      <template #icon><SearchOutlined /></template>
                      搜索
                    </a-button>
                    <a-button @click="handleBatchReset">
                      <template #icon><ReloadOutlined /></template>
                      重置
                    </a-button>
                  </a-space>
                </a-col>
              </a-row>
            </div>
            <a-table
              :columns="batchColumns"
              :data-source="batchContracts"
              :loading="batchContractsLoading"
              :row-key="(record) => record.id"
              :row-selection="{
                type: 'checkbox',
                selectedRowKeys: selectedContractKeys,
                onChange: onSelectChange,
                getCheckboxProps: (record) => ({
                  disabled: record.settlement_status === 'completed',
                }),
              }"
              :pagination="batchPagination"
              @change="handleBatchTableChange"
              :scroll="{ y: 300 }"
              size="small"
            >
              <template #bodyCell="{ column, record }">
                <template v-if="column.dataIndex === 'settlement_amount'">
                  <span
                    :class="{
                      'amount-red': record.settlement_type === 'supplement',
                      'amount-green': record.settlement_type === 'refund',
                      'amount-balanced': record.settlement_type === 'balanced',
                    }"
                  >
                    {{ record.settlement_amount }}
                  </span>
                </template>
                <template v-if="column.dataIndex === 'settlement_type'">
                  <a-tag
                    :color="getSettlementTypeColor(record.settlement_type)"
                  >
                    {{ getSettlementTypeText(record.settlement_type) }}
                  </a-tag>
                </template>
                <template v-if="column.dataIndex === 'settlement_status'">
                  <a-tag :color="getBatchContractStatusColor(record)">
                    {{ getBatchContractStatusText(record) }}
                  </a-tag>
                </template>
              </template>
            </a-table>
          </a-form-item>

          <a-form-item v-if="selectedContracts.length > 0">
            <div class="settlement-summary">
              <h4>结算汇总</h4>
              <a-descriptions bordered :column="2" size="small">
                <a-descriptions-item label="选中合同数量">
                  {{ selectedContracts.length }}
                </a-descriptions-item>
                <a-descriptions-item label="总结算金额">
                  <span
                    :class="{
                      'amount-red': totalSettlementAmount < 0,
                      'amount-green': totalSettlementAmount > 0,
                      'amount-balanced': totalSettlementAmount === 0,
                    }"
                  >
                    {{ formatAmount(totalSettlementAmount) }}
                  </span>
                </a-descriptions-item>
                <a-descriptions-item label="需要退款">
                  <span class="amount-green">{{
                    formatAmount(refundAmount)
                  }}</span>
                </a-descriptions-item>
                <a-descriptions-item label="需要补款">
                  <span class="amount-red">{{
                    formatAmount(supplementAmount)
                  }}</span>
                </a-descriptions-item>
              </a-descriptions>
            </div>
          </a-form-item>
        </a-form>
      </div>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, h } from "vue";
import { useRouter } from "vue-router";
import {
  SearchOutlined,
  ReloadOutlined,
  CalculatorOutlined,
  UserOutlined,
  EyeOutlined,
  DollarOutlined,
} from "@ant-design/icons-vue";
import { message } from "ant-design-vue";
import {
  getContractSettlements,
  processSettlement,
  getSettlementContractList,
  getReceivableList,
  createContractSettlement,
} from "@/api/fund";
import { useUserStore } from "@/stores/user";

const router = useRouter();
const userStore = useUserStore();

// 一次性结算表格列定义
const batchColumns = [
  {
    title: "合同编号",
    dataIndex: "contract_no",
    key: "contract_no",
    width: 120,
  },
  {
    title: "客户名称",
    dataIndex: "customer_name",
    key: "customer_name",
    width: 150,
  },
  {
    title: "合同总额",
    dataIndex: "total_amount",
    key: "total_amount",
    width: 120,
    customRender: ({ text }) => formatAmount(text),
  },
  {
    title: "实收预付款",
    dataIndex: "actual_prepayment",
    key: "actual_prepayment",
    width: 120,
    customRender: ({ text }) => formatAmount(text || 0),
  },
  {
    title: "合同状态",
    dataIndex: "settlement_status",
    key: "settlement_status",
    width: 100,
  },
  {
    title: "应收金额",
    dataIndex: "total_receivable",
    key: "total_receivable",
    width: 120,
    customRender: ({ text, record }) => {
      // 使用从应收账款接口获取的真实应收金额
      const receivableAmount = record.total_receivable || 0;
      return formatAmount(receivableAmount);
    },
  },
  {
    title: "结算金额",
    dataIndex: "settlement_amount",
    key: "settlement_amount",
    width: 120,
    customRender: ({ record }) => {
      if (!record.is_terminated) return "-";
      return record.settlement_amount || 0;
    },
  },
  {
    title: "结算类型",
    dataIndex: "settlement_type",
    key: "settlement_type",
    width: 100,
    customRender: ({ record }) => {
      if (!record.is_terminated) return "-";
      return getSettlementTypeText(record.settlement_type);
    },
  },
];

// 表格列定义
const columns = [
  {
    title: "合同编号",
    dataIndex: "contract_no",
    key: "contract_no",
    width: 180,
    fixed: "left",
  },
  {
    title: "客户名称",
    dataIndex: "customer_name",
    key: "customer_name",
    width: 200,
  },
  {
    title: "应收总额",
    dataIndex: "total_receivable",
    key: "total_receivable",
    width: 150,
    customRender: ({ text }) => formatAmount(text),
  },
  {
    title: "预收总额",
    dataIndex: "total_prepaid",
    key: "total_prepaid",
    width: 150,
    customRender: ({ text }) => formatAmount(text),
  },
  {
    title: "结算金额",
    dataIndex: "settlement_amount",
    key: "settlement_amount",
    width: 150,
    customRender: ({ text, record }) => text,
  },
  {
    title: "结算类型",
    dataIndex: "settlement_type",
    key: "settlement_type",
    width: 120,
    customRender: ({ record }) => {
      return record.settlement_type_text || record.settlement_type || "-";
    },
  },
  {
    title: "结算状态",
    dataIndex: "status",
    key: "status",
    width: 120,
    customRender: ({ record }) => {
      // 优先使用后端返回的文本描述
      const statusText = record.settlement_status_text || record.status;
      const statusMap = {
        pending: { color: "orange", text: "待处理" },
        processing: { color: "blue", text: "处理中" },
        completed: { color: "green", text: "已完成" },
        cancelled: { color: "red", text: "已取消" },
      };

      // 如果有后端返回的文本描述，直接使用
      if (record.settlement_status_text) {
        const statusInfo = statusMap[record.status] || {
          color: "default",
          text: record.settlement_status_text,
        };
        return h(
          "a-tag",
          { color: statusInfo.color },
          record.settlement_status_text
        );
      }

      const statusInfo = statusMap[record.status] || {
        color: "default",
        text: statusText,
      };
      return h("a-tag", { color: statusInfo.color }, statusInfo.text);
    },
  },
  {
    title: "操作人",
    dataIndex: "operator",
    key: "operator",
    width: 120,
    customRender: ({ text }) => text || "-",
  },
  {
    title: "创建时间",
    dataIndex: "created_at",
    key: "created_at",
    width: 180,
    customRender: ({ text }) => formatDateTime(text),
  },
  {
    title: "操作",
    dataIndex: "operation",
    key: "operation",
    fixed: "right",
    width: 150,
  },
];

// 搜索表单数据
const searchForm = reactive({
  contract_no: "",
  contract_name: "",
  status: undefined,
  settlement_type: undefined,
});

// 表格数据和加载状态
const tableData = ref([]);
const loading = ref(false);
const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total) => `共 ${total} 条记录`,
});

// 抽屉相关状态
const drawerVisible = ref(false);
const drawerTitle = ref("结算详情");
const currentRecord = ref({});

// 一次性结算相关数据
const batchModalVisible = ref(false);
const batchConfirmLoading = ref(false);
const batchContracts = ref([]);
const batchContractsLoading = ref(false);
const selectedContractKeys = ref([]);
const selectedContracts = ref([]);

// 批量合同表格分页配置
const batchPagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total) => `共 ${total} 条记录`,
});

// 批量结算搜索表单
const batchSearchForm = reactive({
  contract_no: "",
  contract_name: "",
});

/**
 * 格式化金额显示
 * @param {number} amount - 金额
 * @returns {string} 格式化后的金额
 */
const formatAmount = (amount) => {
  if (amount === undefined || amount === null || amount === "") return "0.00";
  const numAmount = Number(amount);
  if (isNaN(numAmount)) return "0.00";
  return `¥ ${numAmount.toFixed(2)}`.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
};

/**
 * 根据结算类型格式化结算金额显示
 * @param {number} amount - 结算金额
 * @param {string} settlementType - 结算类型 (refund/supplement/balanced)
 * @returns {string} 格式化后的金额
 */
/**
 * 直接返回接口原始数据，不做任何格式化处理
 * @param {number} amount - 结算金额（接口原始值）
 * @param {string} settlementType - 结算类型（不使用，保持兼容性）
 * @returns {number} 接口返回的原始金额
 */
const formatSettlementAmount = (amount, settlementType) => {
  // 直接返回接口原始数据，不做任何处理
  return amount;
};

/**
 * 格式化时间显示
 * @param {string} dateTime - ISO时间字符串
 * @returns {string} 格式化后的时间
 */
const formatDateTime = (dateTime) => {
  if (!dateTime) return "-";
  try {
    const date = new Date(dateTime);
    if (isNaN(date.getTime())) return "-";

    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    const hours = String(date.getHours()).padStart(2, "0");
    const minutes = String(date.getMinutes()).padStart(2, "0");
    const seconds = String(date.getSeconds()).padStart(2, "0");

    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
  } catch (error) {
    console.error("时间格式化错误:", error);
    return "-";
  }
};

// 一次性结算计算属性 - 净结算金额（退款为正，补款为负）
const totalSettlementAmount = computed(() => {
  return selectedContracts.value.reduce((sum, contract) => {
    const amount = Math.abs(contract.settlement_amount || 0);
    if (contract.settlement_type === "refund") {
      return sum + amount; // 退款为正数
    } else if (contract.settlement_type === "supplement") {
      return sum - amount; // 补款为负数
    }
    return sum; // balanced类型不影响总额
  }, 0);
});

const refundAmount = computed(() => {
  return selectedContracts.value.reduce((sum, contract) => {
    if (contract.settlement_type === "refund") {
      return sum + Math.abs(contract.settlement_amount || 0); // 退款类型，显示正数
    }
    return sum;
  }, 0);
});

const supplementAmount = computed(() => {
  return selectedContracts.value.reduce((sum, contract) => {
    if (contract.settlement_type === "supplement") {
      return sum + Math.abs(contract.settlement_amount || 0); // 补款类型，显示正数
    }
    return sum;
  }, 0);
});

// 获取结算类型颜色
const getSettlementTypeColor = (type) => {
  const colorMap = {
    refund: "red",
    supplement: "green",
    balanced: "blue",
  };
  return colorMap[type] || "default";
};

// 获取结算类型文本
const getSettlementTypeText = (type) => {
  const textMap = {
    refund: "退款",
    supplement: "补款",
    balanced: "平衡",
    pending: "未结算",
  };
  return textMap[type] || "未结算";
};

/**
 * 获取批量合同状态文本
 */
const getBatchContractStatusText = (record) => {
  if (record.status === "1") return "已终止";
  if (record.is_terminated) return "已选择终止";
  return record.settlement_status === "completed" ? "已结算" : "执行中";
};

/**
 * 获取批量合同状态颜色
 */
const getBatchContractStatusColor = (record) => {
  if (record.status === "1") return "red";
  if (record.is_terminated) return "blue";
  return record.settlement_status === "completed" ? "green" : "orange";
};

/**
 * 加载合同终止结算列表数据
 */
const loadData = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
      ...searchForm,
    };

    // 移除空值
    Object.keys(params).forEach((key) => {
      if (params[key] === "" || params[key] === undefined) {
        delete params[key];
      }
    });

    // 调用API获取数据
    const response = await getContractSettlements(params);
    console.log("合同结算API返回数据:", response);
    console.log("API返回的results:", response.results);
    tableData.value = response.results || [];
    pagination.total = response.count || 0;
  } catch (error) {
    message.error("获取合同终止结算列表失败");
    console.error("获取合同终止结算列表失败:", error);
  } finally {
    loading.value = false;
  }
};

/**
 * 处理表格分页、排序、筛选变化
 */
const handleTableChange = (pag) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  loadData();
};

/**
 * 处理搜索
 */
const handleSearch = () => {
  pagination.current = 1;
  loadData();
};

/**
 * 重置搜索条件
 */
const resetSearch = () => {
  Object.keys(searchForm).forEach((key) => {
    searchForm[key] = "";
  });
  pagination.current = 1;
  loadData();
};

/**
 * 查看合同详情
 */
const viewContractDetail = (contractId) => {
  // 跳转到合同详情页面
  router.push(`/fund-verification/contract-detail/${contractId}`);
};

/**
 * 查看结算详情
 */
const viewSettlementDetail = (record) => {
  currentRecord.value = { ...record };
  drawerTitle.value = "结算详情";
  drawerVisible.value = true;
};

/**
 * 关闭抽屉
 */
const closeDrawer = () => {
  drawerVisible.value = false;
  currentRecord.value = {};
};

/**
 * 处理结算
 */
const handleSettlement = async (record) => {
  try {
    await processSettlement(record.id);
    message.success("结算处理成功");
    loadData();
    closeDrawer();
  } catch (error) {
    message.error("结算处理失败");
    console.error("结算处理失败:", error);
  }
};

/**
 * 打开一次性结算模态框
 */
const handleBatchSettlement = async () => {
  try {
    batchModalVisible.value = true;
    await loadBatchContracts();
  } catch (error) {
    console.error("加载合同数据失败:", error);
    message.error("加载合同数据失败，请重试");
  }
};

/**
 * 加载待结算合同列表
 * @param {Object} searchParams - 搜索参数
 */
const loadBatchContracts = async (searchParams = {}) => {
  try {
    batchContractsLoading.value = true;
    const params = {
      status: "0",
      page: batchPagination.current,
      page_size: batchPagination.pageSize,
      ...searchParams,
    };
    const response = await getSettlementContractList(params);

    // 更新分页信息
    batchPagination.total = response.count || 0;

    // 获取应收账款数据以获取真实的应收金额
    const receivableResponse = await getReceivableList({ page_size: 1000 });
    const receivableMap = new Map();

    // 创建合同编号到应收金额的映射
    if (receivableResponse && receivableResponse.results) {
      receivableResponse.results.forEach((item) => {
        if (item.contract_no) {
          receivableMap.set(item.contract_no, {
            receivable_amount: parseFloat(item.receivable_amount || 0),
            total_verified_amount: parseFloat(item.total_verified_amount || 0),
          });
        }
      });
    }

    batchContracts.value = response.results.map((contract) => {
      // 计算预付款金额：合同总额的10%
      const calculatedPrepayment = (contract.total_amount || 0) * 0.1;

      // 从应收账款数据中获取真实的应收金额和已核销金额
      const receivableData = receivableMap.get(contract.contract_no) || {
        receivable_amount: 0,
        total_verified_amount: 0,
      };

      return {
        ...contract,
        actual_prepayment: calculatedPrepayment, // 设置预付款为合同总额的10%
        verified_amount: receivableData.total_verified_amount, // 使用真实的已核销金额
        total_receivable: receivableData.receivable_amount, // 添加真实的应收金额字段
        settlement_amount: 0,
        settlement_type: "pending",
        settlement_status: contract.settlement_status || "active",
        is_terminated: false,
      };
    });
  } catch (error) {
    message.error("加载合同数据失败");
  } finally {
    batchContractsLoading.value = false;
  }
};

/**
 * 合同选择变化处理
 * 当用户选择合同时，自动计算该合同的终止结算信息
 */
const onSelectChange = (selectedKeys, selectedRows) => {
  selectedContractKeys.value = selectedKeys;

  // 对选中的合同计算终止结算信息
  selectedContracts.value = selectedRows.map((contract) => {
    const verifiedAmount = contract.verified_amount || 0; // 已核销金额
    const actualPrepayment = contract.actual_prepayment || 0; // 实际收到的预收款
    const contractAmount = contract.total_amount || 0; // 合同总金额
    const receivableAmount = contract.total_receivable || 0; // 使用从应收账款接口获取的真实应收金额

    // 计算结算金额：实收预付款 - 应收金额
    // 正数表示需要退款给客户（实收 > 应收）
    // 负数表示客户需要补款（实收 < 应收）
    const settlementAmount = actualPrepayment - receivableAmount;

    let settlementType = "balanced";

    if (settlementAmount > 0) {
      settlementType = "refund"; // 预收款大于应收款，需要退款给客户
    } else if (settlementAmount < 0) {
      settlementType = "supplement"; // 预收款小于应收款，客户需要补款
    }

    return {
      ...contract,
      verified_amount: verifiedAmount,
      settlement_amount: settlementAmount, // 保持原始值（包括负数）
      settlement_type: settlementType,
      is_terminated: true, // 标记为已选择终止
    };
  });

  // 更新表格中对应合同的显示状态
  batchContracts.value = batchContracts.value.map((contract) => {
    const isSelected = selectedKeys.includes(contract.id);
    if (isSelected) {
      const selectedContract = selectedContracts.value.find(
        (sc) => sc.id === contract.id
      );
      return selectedContract || contract;
    } else {
      // 重置未选中合同的状态
      return {
        ...contract,
        verified_amount: 0,
        settlement_amount: 0,
        settlement_type: "pending",
        is_terminated: false,
      };
    }
  });
};

/**
 * 关闭一次性结算模态框
 */
const closeBatchModal = () => {
  batchModalVisible.value = false;
  selectedContractKeys.value = [];
  selectedContracts.value = [];
  batchContracts.value = [];
  // 重置批量分页状态
  batchPagination.current = 1;
  batchPagination.total = 0;
};

/**
 * 确认一次性结算
 * 只对用户选择的合同进行终止结算处理
 */
const handleBatchModalOk = async () => {
  if (selectedContracts.value.length === 0) {
    message.warning("请选择要终止结算的合同");
    return;
  }

  try {
    batchConfirmLoading.value = true;

    // 为选中的合同创建终止结算记录
    const settlementPromises = selectedContracts.value.map((contract) => {
      const payload = {
        contract: contract.id, // 使用合同ID而不是合同编号
        settlement_date: new Date().toISOString().split("T")[0], // 添加结算日期
        operator:
          userStore.userInfo?.username ||
          userStore.userInfo?.name ||
          "系统操作员", // 使用当前登录用户信息
        settlement_type: contract.settlement_type,
        total_receivable: contract.total_receivable, // 修正字段名：应收总额
        total_prepaid: contract.actual_prepayment, // 修正字段名：预收总额
        settlement_amount: contract.settlement_amount, // 使用原始值（包括负数）
        remark: `合同终止结算 - ${getSettlementTypeText(
          contract.settlement_type
        )}：${contract.settlement_amount}`,
      };
      return createContractSettlement(payload);
    });

    await Promise.all(settlementPromises);

    message.success(
      `成功为 ${selectedContracts.value.length} 个合同创建终止结算记录`
    );

    // 关闭弹出框
    closeBatchModal();

    // 加载主列表数据
    loadData();
  } catch (error) {
    console.error("合同终止结算失败:", error);
    console.error("错误详情:", error.response?.data || error.message);
    const errorMsg =
      error.response?.data?.error ||
      error.message ||
      "合同终止结算失败，请重试";
    message.error(errorMsg);
  } finally {
    batchConfirmLoading.value = false;
  }
};

/**
 * 处理批量搜索
 */
const handleBatchSearch = async () => {
  try {
    // 重置选择状态
    selectedContractKeys.value = [];
    selectedContracts.value = [];

    // 重置分页到第一页
    batchPagination.current = 1;

    // 构建搜索参数，Django REST framework使用search参数进行搜索
    const searchParams = {};
    const searchTerms = [];
    if (batchSearchForm.contract_no.trim()) {
      searchTerms.push(batchSearchForm.contract_no.trim());
    }
    if (batchSearchForm.contract_name.trim()) {
      searchTerms.push(batchSearchForm.contract_name.trim());
    }

    if (searchTerms.length > 0) {
      searchParams.search = searchTerms.join(" ");
    }

    await loadBatchContracts(searchParams);
  } catch (error) {
    console.error("搜索合同失败:", error);
    message.error("搜索合同失败，请重试");
  }
};

/**
 * 重置批量搜索
 */
const handleBatchReset = async () => {
  try {
    // 重置搜索表单
    batchSearchForm.contract_no = "";
    batchSearchForm.contract_name = "";

    // 重置选择状态
    selectedContractKeys.value = [];
    selectedContracts.value = [];

    // 重置分页
    batchPagination.current = 1;

    // 重新加载所有合同
    await loadBatchContracts();
  } catch (error) {
    console.error("重置搜索失败:", error);
    message.error("重置搜索失败，请重试");
  }
};

/**
 * 处理批量表格分页、排序、筛选变化
 * @param {Object} pag - 分页参数
 */
const handleBatchTableChange = (pag) => {
  batchPagination.current = pag.current;
  batchPagination.pageSize = pag.pageSize;
  loadBatchContracts();
};

/**
 * 过滤选项
 */
const filterOption = (input, option) => {
  return (
    option.value.toLowerCase().indexOf(input.toLowerCase()) >= 0 ||
    option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
  );
};

// 页面加载时获取数据
onMounted(() => {
  loadData();
});
</script>

<style scoped>
.contract-settlement-container {
  padding: 24px;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  margin-bottom: 8px;
  font-weight: 600;
}

.search-card {
  margin-bottom: 24px;
}

.table-card {
  margin-bottom: 24px;
}

.amount-red {
  color: #f5222d;
}

.amount-green {
  color: #52c41a;
}

.settlement-summary {
  background: #f5f5f5;
  padding: 16px;
  border-radius: 6px;
  margin-top: 16px;
}

.settlement-summary h4 {
  margin-bottom: 12px;
  color: #1890ff;
}

.amount-balanced {
  color: #1890ff;
  font-weight: 600;
}

:deep(.ant-table-tbody > tr.ant-table-row:hover > td) {
  background: #e6f7ff;
}

:deep(.ant-table-tbody > tr.ant-table-row-selected > td) {
  background: #bae7ff;
}
</style>
