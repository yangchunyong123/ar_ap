<template>
  <div :style="{ background: 'transparent' }">
    <!-- 筛选操作区 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle">
        <a-col flex="auto">
          <a-space wrap>
            <a-input-search
              v-model:value="searchText"
              placeholder="搜索核销单号/客户名称/合同编号..."
              style="max-width: 250px"
              @search="handleSearchWithAPI"
              allowClear
            />
            <a-select
              v-model:value="verificationTypeFilter"
              placeholder="核销类型"
              style="width: 120px"
              allowClear
              @change="handleSearchWithAPI"
            >
              <a-select-option value="合销">合销</a-select-option>
              <a-select-option value="其他">其他</a-select-option>
            </a-select>
            <a-range-picker
              v-model:value="dateRange"
              :placeholder="['开始日期', '结束日期']"
              class="full-width-picker"
              format="YYYY年MM月DD日"
              @change="handleSearchWithAPI"
            />
            <a-select
              v-model:value="verificationStatusFilter"
              placeholder="核销状态"
              style="width: 120px"
              allowClear
              @change="handleSearchWithAPI"
            >
              <a-select-option value="已核销">已核销</a-select-option>
              <a-select-option value="待核销">待核销</a-select-option>
            </a-select>
          </a-space>
        </a-col>
        <a-col>
          <a-space wrap>
            <a-button @click="handleReset" class="custom-button">
              <template #icon><ReloadOutlined /></template>
              重置
            </a-button>
            <a-button @click="handleExport" class="custom-button">
              <template #icon><DownloadOutlined /></template>
              导出
            </a-button>
            <a-dropdown v-if="selectedRowKeys.length > 0">
              <template #overlay>
                <a-menu>
                  <a-menu-item
                    key="export-selected"
                    @click="exportSelectedRecords"
                  >
                    <DownloadOutlined /> 导出选中 ({{ selectedRowKeys.length }})
                  </a-menu-item>
                  <a-menu-item key="clear-selection" @click="clearSelection">
                    <CloseOutlined /> 清空选择
                  </a-menu-item>
                </a-menu>
              </template>
              <a-button class="custom-button">
                批量操作 <DownOutlined />
              </a-button>
            </a-dropdown>
          </a-space>
        </a-col>
      </a-row>
    </a-card>

    <!-- 数据列表区 -->
    <a-card :style="moduleCardStyle">
      <!-- 批量操作栏 -->
      <div v-if="selectedRowKeys.length > 0" class="batch-operation-bar">
        <a-alert
          :message="`已选择 ${selectedRowKeys.length} 条记录`"
          type="info"
          show-icon
          closable
          @close="clearSelection"
        >
          <template #action>
            <a-space>
              <a-button size="small" @click="exportSelectedRecords">
                <DownloadOutlined /> 导出选中
              </a-button>
              <a-button size="small" @click="clearSelection">
                清空选择
              </a-button>
            </a-space>
          </template>
        </a-alert>
      </div>

      <a-table
        :dataSource="filteredVerificationRecords"
        :columns="columns"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 'max-content' }"
        :row-selection="rowSelection"
        @change="handleTableChangeWithAPI"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'verificationAmount'">
            <span class="amount-text">{{
              formatCurrency(record.verificationAmount)
            }}</span>
          </template>
          <template v-if="column.key === 'contractAmount'">
            <span class="amount-text">
              {{ formatCurrency(record.contractAmount) }}
              <a-tooltip
                v-if="
                  record.contractAmount === 0 &&
                  record.contractNo &&
                  record.contractNo !== '无' &&
                  record.contractNo !== '0'
                "
              >
                <template #title
                  >未找到合同
                  {{ record.contractNo }}
                  的信息，请检查合同编号是否正确或已录入</template
                >
                <ExclamationCircleOutlined
                  style="color: #faad14; margin-left: 4px; cursor: help"
                />
              </a-tooltip>
            </span>
          </template>
          <template v-if="column.key === 'receivableAmount'">
            <span class="amount-text text-red">
              {{ formatCurrency(record.receivableAmount) }}
              <a-tooltip
                v-if="
                  record.receivableAmount === 0 &&
                  record.contractAmount === 0 &&
                  record.contractNo &&
                  record.contractNo !== '无' &&
                  record.contractNo !== '0'
                "
              >
                <template #title>因未找到合同信息，无法计算应收账款</template>
                <ExclamationCircleOutlined
                  style="color: #faad14; margin-left: 4px; cursor: help"
                />
              </a-tooltip>
            </span>
          </template>
          <template v-if="column.key === 'verificationType'">
            <a-tag :color="getVerificationTypeColor(record.verificationType)">
              {{ record.verificationType }}
            </a-tag>
          </template>
          <template v-if="column.key === 'verificationStatus'">
            <a-tag
              :color="getVerificationStatusColor(record.verificationStatus)"
            >
              {{ record.verificationStatus }}
            </a-tag>
          </template>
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
              <!-- 反核销按钮显示条件：
                   1. 状态为已确认 (confirmed)
                   2. 类型为正常核销 (writeoff)
                   3. 未被反核销 (is_reversed = false)
              -->
              <a-button
                v-if="
                  record.status === 'confirmed' &&
                  record.type === 'writeoff' &&
                  !record.is_reversed
                "
                type="link"
                size="small"
                @click="handleReverseVerification(record)"
              >
                <template #icon><RollbackOutlined /></template>
                反核销
              </a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 导出确认模态框 -->
    <a-modal
      v-model:open="exportModalVisible"
      title="导出核销记录"
      :confirm-loading="exportLoading"
      @ok="handleExportConfirm"
      @cancel="handleExportCancel"
      width="600px"
    >
      <a-form layout="vertical">
        <a-form-item label="导出格式">
          <a-radio-group v-model:value="exportFormat">
            <a-radio value="excel">
              <ExcelOutlined style="color: #1d6f42; margin-right: 4px" />
              Excel (.xlsx)
            </a-radio>
            <a-radio value="pdf">
              <FilePdfOutlined style="color: #ff4d4f; margin-right: 4px" />
              PDF (.pdf)
            </a-radio>
            <a-radio value="csv">
              <FileTextOutlined style="color: #1890ff; margin-right: 4px" />
              CSV (.csv)
            </a-radio>
          </a-radio-group>
        </a-form-item>

        <a-form-item label="导出范围">
          <a-radio-group
            v-model:value="exportRange"
            @change="updateExportPreview"
          >
            <a-radio value="current">
              当前页数据 ({{ getCurrentPageDataCount() }} 条)
            </a-radio>
            <a-radio value="filtered">
              筛选后数据 ({{ filteredVerificationRecords.length }} 条)
            </a-radio>
            <a-radio value="all">
              全部数据 ({{ verificationRecords.length }} 条)
            </a-radio>
            <a-radio value="selected" v-if="selectedRows.length > 0">
              选中数据 ({{ selectedRows.length }} 条)
            </a-radio>
          </a-radio-group>
        </a-form-item>

        <a-form-item>
          <template #label>
            <div
              style="
                display: flex;
                justify-content: space-between;
                align-items: center;
                width: 100%;
              "
            >
              <span
                >包含字段 ({{ exportFields.length }}/{{
                  totalFieldsCount
                }}
                个)</span
              >
              <a-space size="small">
                <a-button size="small" type="link" @click="selectAllFields">
                  <CheckOutlined /> 全选
                </a-button>
                <a-button size="small" type="link" @click="clearAllFields">
                  <CloseOutlined /> 全不选
                </a-button>
                <a-button size="small" type="link" @click="selectDefaultFields">
                  <RedoOutlined /> 恢复默认
                </a-button>
              </a-space>
            </div>
          </template>
          <a-checkbox-group
            v-model:value="exportFields"
            @change="updateExportPreview"
          >
            <a-row>
              <a-col :span="12">
                <a-checkbox value="id">序号</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="verificationNumber">核销单号</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="customerName">客户名称</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="verificationDate">核销日期</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="verificationAmount">核销金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="verificationType">核销类型</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="contractNo">合同编号</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="contractName">合同名称</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="contractAmount">合同金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="receivableAmount">应收金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="verificationStatus">核销状态</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="operator">操作人</a-checkbox>
              </a-col>
            </a-row>
          </a-checkbox-group>
        </a-form-item>

        <!-- 导出预览 -->
        <a-form-item label="导出预览" v-if="exportFields.length > 0">
          <a-alert
            :message="`将导出 ${getExportDataCount()} 条记录，包含 ${
              exportFields.length
            } 个字段`"
            type="info"
            show-icon
            style="margin-bottom: 12px"
          />
          <div
            style="
              max-height: 200px;
              overflow-y: auto;
              border: 1px solid #d9d9d9;
              border-radius: 6px;
            "
          >
            <a-table
              :dataSource="getExportPreviewData()"
              :columns="getExportPreviewColumns()"
              :pagination="false"
              size="small"
              :scroll="{ x: 'max-content' }"
            />
          </div>
        </a-form-item>
      </a-form>

      <template #footer>
        <div
          style="
            display: flex;
            justify-content: space-between;
            align-items: center;
          "
        >
          <a-space>
            <a-tooltip title="重置为默认配置">
              <a-button @click="resetExportConfig">
                <RedoOutlined /> 重置
              </a-button>
            </a-tooltip>
          </a-space>
          <a-space>
            <a-button @click="handleExportCancel">取消</a-button>
            <a-button
              type="primary"
              :loading="exportLoading"
              @click="handleExportConfirm"
              :disabled="exportFields.length === 0"
            >
              <DownloadOutlined /> 确认导出
            </a-button>
          </a-space>
        </div>
      </template>
    </a-modal>

    <!-- 反核销确认模态框 -->
    <a-modal
      v-model:open="isReverseVerificationModalVisible"
      title="反核销确认"
      @ok="handleReverseVerificationConfirm"
      @cancel="handleReverseVerificationCancel"
    >
      <a-form :label-col="{ span: 6 }" :wrapper-col="{ span: 18 }">
        <a-form-item label="核销单号">
          <span>{{ currentRecord.verificationNumber }}</span>
        </a-form-item>
        <a-form-item label="客户名称">
          <span>{{ currentRecord.customerName }}</span>
        </a-form-item>
        <a-form-item label="核销金额">
          <span>{{ formatCurrency(currentRecord.verificationAmount) }}</span>
        </a-form-item>
        <a-form-item label="核销日期">
          <span>{{ currentRecord.verificationDate }}</span>
        </a-form-item>
        <a-form-item label="反核销原因" required>
          <a-textarea
            v-model:value="reverseVerificationReason"
            placeholder="请输入反核销原因"
            :rows="4"
          />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { message, Modal } from "ant-design-vue";
import dayjs from "dayjs";
import {
  EyeOutlined,
  RollbackOutlined,
  DownloadOutlined,
  ReloadOutlined,
  TableOutlined,
  FilePdfOutlined,
  FileTextOutlined,
  CheckOutlined,
  CloseOutlined,
  RedoOutlined,
  DownOutlined,
} from "@ant-design/icons-vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/user";
import { getVerificationList, reverseVerification } from "@/api/fund";

/**
 * 核销记录管理页面组件
 * 实现核销记录的查询、导出、打印等功能
 */

const router = useRouter();
const userStore = useUserStore();

// 响应式数据
const loading = ref(false);
const searchText = ref("");
const isReverseVerificationModalVisible = ref(false);
const currentRecord = ref({});
const reverseVerificationReason = ref("");
const verificationTypeFilter = ref(undefined);
const dateRange = ref([]);
const verificationStatusFilter = ref(undefined);
const exportModalVisible = ref(false);
const exportLoading = ref(false);

// 批量选择相关
const selectedRowKeys = ref([]);
const selectedRows = ref([]);

// 导出相关数据
const exportFormat = ref("excel");
const exportRange = ref("filtered");
const exportFields = ref([
  "id",
  "verificationNumber",
  "customerName",
  "verificationDate",
  "verificationAmount",
  "verificationType",
  "paymentType",
  "contractNo",
  "contractName",
  "contractAmount",
  "receivableAmount",
  "verificationStatus",
  "operator",
]);

// 导出功能相关的计算属性和方法
const totalFieldsCount = 13; // 总字段数
const defaultExportFields = [
  "verificationNumber",
  "customerName",
  "verificationDate",
  "verificationAmount",
  "verificationType",
  "paymentType",
  "contractNo",
  "contractName",
  "verificationStatus",
];

// 核销记录列表数据
const verificationRecords = ref([]);
const originalVerificationRecords = ref([]);

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 筛选后的数据
const filteredVerificationRecords = computed(() => {
  let filtered = verificationRecords.value;

  // 搜索过滤
  if (searchText.value) {
    filtered = filtered.filter(
      (item) =>
        item.customerName
          .toLowerCase()
          .includes(searchText.value.toLowerCase()) ||
        item.verificationNumber
          .toLowerCase()
          .includes(searchText.value.toLowerCase())
    );
  }

  // 核销类型过滤
  if (verificationTypeFilter.value) {
    filtered = filtered.filter(
      (item) => item.verificationType === verificationTypeFilter.value
    );
  }

  // 日期范围过滤
  if (dateRange.value && dateRange.value.length === 2) {
    const [startDate, endDate] = dateRange.value;
    filtered = filtered.filter((item) => {
      const itemDate = dayjs(item.verificationDate);
      return (
        itemDate.isAfter(startDate.subtract(1, "day")) &&
        itemDate.isBefore(endDate.add(1, "day"))
      );
    });
  }

  // 核销状态过滤
  if (verificationStatusFilter.value) {
    filtered = filtered.filter(
      (item) => item.verificationStatus === verificationStatusFilter.value
    );
  }

  pagination.value.total = filtered.length;
  return filtered;
});

// 批量选择配置
const rowSelection = {
  selectedRowKeys,
  onChange: (selectedKeys, selectedRowsData) => {
    selectedRowKeys.value = selectedKeys;
    selectedRows.value = selectedRowsData;
  },
  onSelect: (record, selected, selectedRowsData) => {
    console.log("选择行:", record, selected, selectedRowsData);
  },
  onSelectAll: (selected, selectedRowsData, changeRows) => {
    console.log("全选/取消全选:", selected, selectedRowsData, changeRows);
  },
};

/**
 * 清空选择
 */
const clearSelection = () => {
  selectedRowKeys.value = [];
  selectedRows.value = [];
};

/**
 * 导出选中的记录
 */
const exportSelectedRecords = () => {
  if (selectedRows.value.length === 0) {
    message.warning("请先选择要导出的记录");
    return;
  }

  // 设置导出范围为选中数据
  exportRange.value = "selected";
  if (exportFields.value.length === 0) {
    selectDefaultFields();
  }
  exportModalVisible.value = true;
};

/**
 * 获取要导出的数据
 */
const getExportData = () => {
  switch (exportRange.value) {
    case "current":
      const start = (pagination.value.current - 1) * pagination.value.pageSize;
      const end = start + pagination.value.pageSize;
      return filteredVerificationRecords.value.slice(start, end);
    case "filtered":
      return filteredVerificationRecords.value;
    case "all":
      return verificationRecords.value;
    case "selected":
      return selectedRows.value;
    default:
      return [];
  }
};

// 表格列配置
const columns = [
  {
    title: "序号",
    dataIndex: "id",
    key: "id",
    width: 80,
    align: "center",
  },
  {
    title: "核销单号",
    dataIndex: "verificationNumber",
    key: "verificationNumber",
    width: 150,
    align: "center",
  },
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 250,
    align: "center",
  },
  {
    title: "核销日期",
    dataIndex: "verificationDate",
    key: "verificationDate",
    width: 120,
    align: "center",
  },
  {
    title: "核销金额",
    dataIndex: "verificationAmount",
    key: "verificationAmount",
    width: 120,
    align: "center",
  },
  {
    title: "核销类型",
    dataIndex: "verificationType",
    key: "verificationType",
    width: 100,
    align: "center",
  },
  {
    title: "款型类型",
    dataIndex: "paymentType",
    key: "paymentType",
    width: 100,
    align: "center",
  },
  {
    title: "合同编号",
    dataIndex: "contractNo",
    key: "contractNo",
    width: 150,
    align: "center",
  },
  {
    title: "合同名称",
    dataIndex: "contractName",
    key: "contractName",
    width: 200,
    align: "center",
  },
  {
    title: "合同金额",
    dataIndex: "contractAmount",
    key: "contractAmount",
    width: 120,
    align: "center",
  },
  {
    title: "应收账款",
    dataIndex: "receivableAmount",
    key: "receivableAmount",
    width: 120,
    align: "center",
  },
  {
    title: "核销状态",
    dataIndex: "verificationStatus",
    key: "verificationStatus",
    width: 100,
    align: "center",
  },
  {
    title: "操作人",
    dataIndex: "operator",
    key: "operator",
    width: 100,
    align: "center",
  },
  {
    title: "操作",
    key: "action",
    width: 150,
    align: "center",
    fixed: "right",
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

/**
 * 格式化货币显示
 * @param {number} amount - 金额
 * @returns {string} 格式化后的金额字符串
 */
const formatCurrency = (amount) => {
  if (amount == null) return "--";
  return `¥${amount.toLocaleString("zh-CN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
};

/**
 * 获取核销类型颜色
 * @param {string} type - 核销类型
 * @returns {string} 颜色值
 */
const getVerificationTypeColor = (type) => {
  const colorMap = {
    合销: "blue",
    其他: "orange",
  };
  return colorMap[type] || "default";
};

/**
 * 获取核销状态颜色
 * @param {string} status - 核销状态
 * @returns {string} 颜色值
 */
const getVerificationStatusColor = (status) => {
  const colorMap = {
    已核销: "green",
    待核销: "orange",
  };
  return colorMap[status] || "default";
};

/**
 * 获取款型类型中文显示
 * @param {string} type - 英文款型类型
 * @returns {string} 中文款型类型
 */
const getPaymentTypeText = (type) => {
  const typeMap = {
    prepayment: "预付款",
    material: "备料款",
    arrival: "到货款",
    acceptance: "验收款",
    warranty: "质保款",
    receivable: "应收账款",
  };
  return typeMap[type] || type || "无";
};

/**
 * 搜索处理
 */
const handleSearch = () => {
  pagination.value.current = 1;
};

/**
 * 重置筛选条件
 */
const handleReset = () => {
  searchText.value = "";
  verificationTypeFilter.value = undefined;
  dateRange.value = [];
  verificationStatusFilter.value = undefined;
  pagination.value.current = 1;
};

/**
 * 表格变化处理
 * @param {Object} pag - 分页信息
 */
const handleTableChange = (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
};

/**
 * 查看详情
 * @param {Object} record - 记录数据
 */
const handleViewDetail = (record) => {
  router.push({
    name: "VerificationRecordDetail",
    params: { id: record.id },
  });
};

/**
 * @description 处理反核销操作
 * @param {object} record - 当前行数据
 */
const handleReverseVerification = (record) => {
  currentRecord.value = record;
  reverseVerificationReason.value = ""; // 清空原因
  isReverseVerificationModalVisible.value = true;
};

/**
 * @description 确认反核销
 */
const handleReverseVerificationConfirm = async () => {
  if (!reverseVerificationReason.value) {
    message.error("请输入反核销原因");
    return;
  }

  // 确保有有效的操作人ID
  if (!userStore.user?.id) {
    message.error("当前用户信息不存在，无法进行反核销操作");
    return;
  }

  try {
    loading.value = true;
    await reverseVerification(currentRecord.value.id, {
      operator_id: userStore.user.id,
      description: reverseVerificationReason.value,
    });
    message.success("反核销成功");
    isReverseVerificationModalVisible.value = false;
    // 重新加载数据
    await loadVerificationRecords();
  } catch (error) {
    message.error(error.response?.data?.message || "反核销失败，请重试");
  } finally {
    loading.value = false;
  }
};

/**
 * @description 取消反核销
 */
const handleReverseVerificationCancel = () => {
  isReverseVerificationModalVisible.value = false;
};

/**
 * 获取当前页数据条数
 */
const getCurrentPageDataCount = () => {
  const start = (pagination.value.current - 1) * pagination.value.pageSize;
  const end = start + pagination.value.pageSize;
  return Math.min(
    filteredVerificationRecords.value.length - start,
    pagination.value.pageSize
  );
};

/**
 * 获取将要导出的数据条数
 */
const getExportDataCount = () => {
  switch (exportRange.value) {
    case "current":
      return getCurrentPageDataCount();
    case "filtered":
      return filteredVerificationRecords.value.length;
    case "all":
      return verificationRecords.value.length;
    case "selected":
      return selectedRows.value.length;
    default:
      return 0;
  }
};

/**
 * 获取导出预览数据（最多显示5条）
 */
const getExportPreviewData = () => {
  const data = getExportData();
  return data.slice(0, 5); // 只显示前5条用于预览
};

/**
 * 获取导出预览表格列配置
 */
const getExportPreviewColumns = () => {
  const fieldLabelMap = {
    id: "序号",
    verificationNumber: "核销单号",
    customerName: "客户名称",
    verificationDate: "核销日期",
    verificationAmount: "核销金额",
    verificationType: "核销类型",
    paymentType: "款型类型",
    contractNo: "合同编号",
    contractName: "合同名称",
    contractAmount: "合同金额",
    receivableAmount: "应收金额",
    verificationStatus: "核销状态",
    operator: "操作人",
  };

  return exportFields.value.map((field) => ({
    title: fieldLabelMap[field],
    dataIndex:
      field === "contractNo"
        ? "contractNo"
        : field === "contractName"
        ? "contractName"
        : field,
    key: field,
    width: 120,
    ellipsis: true,
    customRender: ({ text, record }) => {
      if (field.includes("Amount")) {
        return formatCurrency(text);
      }
      return text || "--";
    },
  }));
};

/**
 * 全选字段
 */
const selectAllFields = () => {
  exportFields.value = [
    "id",
    "verificationNumber",
    "customerName",
    "verificationDate",
    "verificationAmount",
    "verificationType",
    "contractNo",
    "contractName",
    "contractAmount",
    "receivableAmount",
    "verificationStatus",
    "operator",
  ];
};

/**
 * 清空所有字段
 */
const clearAllFields = () => {
  exportFields.value = [];
};

/**
 * 选择默认字段
 */
const selectDefaultFields = () => {
  exportFields.value = [...defaultExportFields];
};

/**
 * 重置导出配置
 */
const resetExportConfig = () => {
  exportFormat.value = "excel";
  exportRange.value = "filtered";
  selectDefaultFields();
};

/**
 * 更新导出预览
 */
const updateExportPreview = () => {
  // 这个函数主要是为了触发响应式更新
  // 实际的预览数据会通过计算属性自动更新
};

/**
 * 导出处理
 */
const handleExport = () => {
  // 重置为默认的较为重要的字段，避免用户忘记选择
  if (exportFields.value.length === 0) {
    selectDefaultFields();
  }
  exportModalVisible.value = true;
};

/**
 * 导出确认
 */
const handleExportConfirm = async () => {
  try {
    exportLoading.value = true;

    // 检查是否选择了导出字段
    if (exportFields.value.length === 0) {
      message.warning("请至少选择一个导出字段");
      return;
    }

    // 获取要导出的数据
    const dataToExport = getExportData();

    // 检查是否有数据可导出
    if (dataToExport.length === 0) {
      message.warning("没有数据可导出");
      return;
    }

    // 根据选择的字段创建导出字段配置
    const exportFieldsConfig = [];

    // 添加序号字段（如果选择了）
    if (exportFields.value.includes("id")) {
      exportFieldsConfig.push({
        key: "id",
        label: "序号",
        value: (item) => item.id || "--",
      });
    }

    if (exportFields.value.includes("verificationNumber")) {
      exportFieldsConfig.push({
        key: "verificationNumber",
        label: "核销单号",
        value: (item) => item.verificationNumber || "--",
      });
    }

    if (exportFields.value.includes("customerName")) {
      exportFieldsConfig.push({
        key: "customerName",
        label: "客户名称",
        value: (item) => item.customerName || "--",
      });
    }

    if (exportFields.value.includes("verificationDate")) {
      exportFieldsConfig.push({
        key: "verificationDate",
        label: "核销日期",
        value: (item) => item.verificationDate || "--",
      });
    }

    if (exportFields.value.includes("verificationAmount")) {
      exportFieldsConfig.push({
        key: "verificationAmount",
        label: "核销金额",
        value: (item) => {
          if (exportFormat.value === "csv" || exportFormat.value === "excel") {
            // CSV和Excel格式使用数字格式，便于计算
            return item.verificationAmount || 0;
          } else {
            // PDF格式使用格式化字符串
            return formatCurrency(item.verificationAmount);
          }
        },
      });
    }

    if (exportFields.value.includes("verificationType")) {
      exportFieldsConfig.push({
        key: "verificationType",
        label: "核销类型",
        value: (item) => item.verificationType || "--",
      });
    }

    if (exportFields.value.includes("contractNo")) {
      exportFieldsConfig.push({
        key: "contractNo",
        label: "合同编号",
        value: (item) => item.contractNo || "--",
      });
    }

    if (exportFields.value.includes("contractName")) {
      exportFieldsConfig.push({
        key: "contractName",
        label: "合同名称",
        value: (item) => item.contractName || "--",
      });
    }

    if (exportFields.value.includes("contractAmount")) {
      exportFieldsConfig.push({
        key: "contractAmount",
        label: "合同金额",
        value: (item) => {
          if (exportFormat.value === "csv" || exportFormat.value === "excel") {
            return item.contractAmount || 0;
          } else {
            return formatCurrency(item.contractAmount);
          }
        },
      });
    }

    if (exportFields.value.includes("receivableAmount")) {
      exportFieldsConfig.push({
        key: "receivableAmount",
        label: "应收金额",
        value: (item) => {
          if (exportFormat.value === "csv" || exportFormat.value === "excel") {
            return item.receivableAmount || 0;
          } else {
            return formatCurrency(item.receivableAmount);
          }
        },
      });
    }

    if (exportFields.value.includes("verificationStatus")) {
      exportFieldsConfig.push({
        key: "verificationStatus",
        label: "核销状态",
        value: (item) => item.verificationStatus || "--",
      });
    }

    if (exportFields.value.includes("operator")) {
      exportFieldsConfig.push({
        key: "operator",
        label: "操作人",
        value: (item) => item.operator || "--",
      });
    }

    // 动态导入导出工具并执行导出
    const { exportData } = await import("@/utils/exportUtils");

    // 生成文件名
    const timestamp = dayjs().format("YYYYMMDD_HHmmss");
    const rangeText =
      exportRange.value === "current"
        ? "当前页"
        : exportRange.value === "filtered"
        ? "筛选结果"
        : "全部数据";
    const filename = `核销记录_${rangeText}_${timestamp}`;

    await exportData(
      exportFormat.value,
      dataToExport,
      exportFieldsConfig,
      filename
    );

    message.success(
      `成功导出 ${
        dataToExport.length
      } 条记录为 ${exportFormat.value.toUpperCase()} 格式`
    );
    exportModalVisible.value = false;
  } catch (error) {
    console.error("导出错误:", error);
    message.error(error.message || "导出失败，请重试");
  } finally {
    exportLoading.value = false;
  }
};

/**
 * 导出取消
 */
const handleExportCancel = () => {
  exportModalVisible.value = false;
  // 不重置配置，保持用户的选择
};

/**
 * 获取核销状态文本
 * @param {string} status - 状态值
 * @returns {string} 状态文本
 */
const getVerificationStatusText = (status) => {
  const statusMap = {
    draft: "草稿",
    confirmed: "已确认",
    cancelled: "已取消",
  };
  return statusMap[status] || status || "未知";
};

/**
 * 加载核销记录列表
 */
const loadVerificationRecords = async () => {
  try {
    loading.value = true;
    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
    };

    // 添加搜索条件
    if (searchText.value) {
      params.search = searchText.value;
    }

    // 添加类型过滤
    if (verificationTypeFilter.value) {
      params.writeoff_type =
        verificationTypeFilter.value === "合销"
          ? "excess_writeoff"
          : "normal_writeoff";
    }

    // 添加日期范围过滤
    if (dateRange.value && dateRange.value.length === 2) {
      params.writeoff_date_after = dateRange.value[0].format("YYYY-MM-DD");
      params.writeoff_date_before = dateRange.value[1].format("YYYY-MM-DD");
    }

    // 调用prepayment_writeoff接口
    const response = await getVerificationList(params);

    if (response && response.results) {
      // 转换后端数据格式为前端显示格式
      const transformedData = response.results.map((item) => {
        // 从WriteOff表中获取合同信息
        let contractNo = item.contract_no || "无";
        let contractName = item.customer_name || "无";
        // 使用后端返回的实际合同金额，不再硬编码为0
        let contractAmount = parseFloat(item.contract_amount || 0);

        // 获取核销金额
        const verificationAmount = parseFloat(item.amount || 0);

        // 获取应收金额
        const receivableAmount = parseFloat(item.receivable_amount || 0);

        // 处理核销类型
        let verificationType = "正常核销";
        if (item.type === "reverse") {
          verificationType = "反核销";
        }

        return {
          id: item.id,
          verificationNumber: item.writeoff_no || "无",
          customerName: contractName,
          verificationDate: item.writeoff_date || "无",
          verificationAmount: verificationAmount,
          contractNo: contractNo,
          contractName: contractName,
          contractAmount: contractAmount, // 使用上面计算的实际合同金额
          verificationType: verificationType,
          paymentType: "核销", // WriteOff表没有payment_type字段
          receivableAmount: receivableAmount,
          verificationStatus:
            item.status_text || getVerificationStatusText(item.status),
          operator: item.operator
            ? item.operator.first_name || item.operator.username
            : "无",
          created_at: item.created_at,
          updated_at: item.updated_at,
          // 添加后端返回的字段
          status: item.status, // 原始状态
          type: item.type, // 核销类型
          is_reversed: item.is_reversed || false, // 是否已被反核销
        };
      });

      verificationRecords.value = transformedData;
      pagination.value.total = response.count || 0;
    } else {
      verificationRecords.value = [];
      pagination.value.total = 0;
    }
  } catch (error) {
    console.error("加载核销记录失败:", error);
    // 更友好的错误提示
    let errorMessage = "加载数据失败，请重试";
    if (error.response?.status === 401) {
      errorMessage = "请先登录";
    } else if (error.response?.status === 403) {
      errorMessage = "没有权限访问该数据";
    } else if (error.response?.data?.message) {
      errorMessage = error.response.data.message;
    }

    message.error(errorMessage);

    // 设置空数据
    verificationRecords.value = [];
    pagination.value.total = 0;
  } finally {
    loading.value = false;
  }
};

/**
 * 搜索处理 - 重新加载数据
 */
const handleSearchWithAPI = async () => {
  pagination.value.current = 1;
  await loadVerificationRecords();
};

/**
 * 表格变化处理 - 重新加载数据
 */
const handleTableChangeWithAPI = async (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  await loadVerificationRecords();
};

// 页面加载时初始化数据
onMounted(async () => {
  try {
    await loadVerificationRecords();
  } catch (error) {
    message.error("页面加载失败，请刷新重试");
  }
});
</script>

<style scoped>
.amount-text {
  font-weight: 600;
  color: #1890ff;
}

.text-red {
  color: #ff4d4f !important;
}

.mb-4 {
  margin-bottom: 16px;
}

/* 模块卡片样式 - 与系统保持一致 */
.moduleCardStyle {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  border: 1px solid #f0f0f0;
  margin-bottom: 16px;
}

.custom-button {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}

.custom-button .anticon {
  display: flex;
  align-items: center;
}

.custom-button span {
  display: flex;
  align-items: center;
}

/* 批量操作栏样式 */
.batch-operation-bar {
  margin-bottom: 16px;
}

.batch-operation-bar .ant-alert {
  border-radius: 6px;
}
</style>
