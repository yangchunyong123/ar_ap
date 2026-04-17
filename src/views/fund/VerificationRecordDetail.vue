<template>
  <div class="verification-record-detail">
    <a-modal
      :open="true"
      :footer="null"
      width="100%"
      :style="{ height: '100vh', padding: '0', maxWidth: '100%', top: '0' }"
      wrapClassName="verification-detail-modal"
      @cancel="handleBackToList"
      :closable="false"
    >
      <template #title>
        <div class="modal-title-wrapper">
          <span class="modal-title-text">核销详情</span>
          <div class="modal-title-actions">
            <a-button @click="handleBackToList">
              <template #icon>
                <ArrowLeftOutlined />
              </template>
              返回列表
            </a-button>
          </div>
        </div>
      </template>
      <div class="detail-modal-content">
        <!-- 移除原有的取消按钮，因为已经移动到标题旁边 -->
        <!-- <a-button @click="handleBackToList">关闭</a-button> -->

        <!-- 加载状态 -->
        <div v-if="loading" class="loading-container">
          <a-spin size="large">
            <template #tip>正在加载核销详情...</template>
          </a-spin>
        </div>

        <!-- 详情内容 -->
        <div v-else>
          <!-- 基本信息区域 -->
          <div class="detail-section">
            <div class="section-title">
              <span class="title-text">基本信息</span>
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">核销单号：</span>
                <span class="detail-value">{{
                  detail.verificationNumber
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">客户名称：</span>
                <span class="detail-value">{{ detail.customerName }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">核销日期：</span>
                <span class="detail-value">{{ detail.verificationDate }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">核销金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(detail.verificationAmount)
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">核销类型：</span>
                <span class="detail-value">
                  <a-tag
                    :color="getVerificationTypeColor(detail.verificationType)"
                    >{{ detail.verificationType }}</a-tag
                  >
                </span>
              </div>
              <div class="detail-item">
                <span class="detail-label">核销状态：</span>
                <span class="detail-value">
                  <a-tag
                    :color="
                      getVerificationStatusColor(detail.verificationStatus)
                    "
                    >{{ detail.verificationStatus }}</a-tag
                  >
                </span>
              </div>
              <div class="detail-item">
                <span class="detail-label">操作人：</span>
                <span class="detail-value">{{ detail.operator }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">操作时间：</span>
                <span class="detail-value">{{ detail.operationTime }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">更新时间：</span>
                <span class="detail-value">{{ detail.updateTime }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">当前操作权限：</span>
                <span class="detail-value">
                  <a-tag color="green">{{ detail.currentPermission }}</a-tag>
                </span>
              </div>
            </div>
          </div>

          <!-- 付款信息区域 -->
          <div class="detail-section">
            <div class="section-title">
              <span class="title-text">付款信息</span>
              <span class="section-icon">💰</span>
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">到款单号：</span>
                <span class="detail-value">{{ detail.arrivalNumber }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">到款日期：</span>
                <span class="detail-value">{{ detail.arrivalDate }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">到款金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(detail.arrivalAmount)
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">到款类型：</span>
                <span class="detail-value">{{ detail.arrivalType }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">客户名称：</span>
                <span class="detail-value customer-name">{{
                  detail.customerName
                }}</span>
              </div>
            </div>
          </div>

          <!-- 合同信息区域 -->
          <div class="detail-section">
            <div class="section-title">
              <span class="title-text">合同信息</span>
              <span class="section-icon">📋</span>
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">合同编号：</span>
                <span class="detail-value contract-info">{{
                  detail.relatedContract
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">合同名称：</span>
                <span class="detail-value">{{ detail.contractName }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">合同金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(detail.contractAmount)
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">签订日期：</span>
                <span class="detail-value">{{ detail.contractDate }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">合同状态：</span>
                <span class="detail-value">
                  <a-tag color="blue">{{ detail.contractStatus }}</a-tag>
                </span>
              </div>
              <div class="detail-item">
                <span class="detail-label">客户名称：</span>
                <span class="detail-value">{{ detail.customerName }}</span>
              </div>
            </div>
          </div>

          <!-- 发货信息区域 -->
          <div class="detail-section">
            <div class="section-title">
              <span class="title-text">发货信息</span>
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">出库单号：</span>
                <span class="detail-value batch-number">{{
                  detail.deliveryBatch
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">发货日期：</span>
                <span class="detail-value">{{ detail.deliveryDate }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">发货数量：</span>
                <span class="detail-value">{{ detail.deliveryQuantity }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">发货金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(detail.deliveryAmount)
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">核销金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(detail.verificationAmount)
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">发货状态：</span>
                <span class="detail-value">
                  <a-tag color="orange">{{ detail.deliveryStatus }}</a-tag>
                </span>
              </div>
            </div>
          </div>

          <div v-if="detail.receivableInfo" class="detail-section">
            <div class="section-title">
              <span class="title-text">补充协议核销逻辑</span>
              <span class="section-icon">🧾</span>
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">是否生成应收：</span>
                <span class="detail-value">
                  <a-tag
                    :color="
                      detail.receivableInfo.has_receivable ? 'green' : 'default'
                    "
                  >
                    {{ detail.receivableInfo.has_receivable ? "是" : "否" }}
                  </a-tag>
                </span>
              </div>
              <div class="detail-item">
                <span class="detail-label">本次批次金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(
                    parseFloat(detail.receivableInfo.total_batch_value || 0)
                  )
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">本次冲抵金额：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(
                    parseFloat(detail.receivableInfo.total_verified_amount || 0)
                  )
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">剩余转应收：</span>
                <span class="detail-value amount-red">{{
                  formatCurrency(
                    parseFloat(detail.receivableInfo.receivable_amount || 0)
                  )
                }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">应收比例：</span>
                <span class="detail-value amount-red">{{
                  (parseFloat(
                    detail.receivableInfo.receivable_percentage || 0
                  ) || 0) + "%"
                }}</span>
              </div>
            </div>
          </div>

          <!-- 接口返回详细信息表格 -->
          <div class="detail-section">
            <div class="section-title">
              <span class="title-text">接口返回详细信息</span>
              <span class="section-icon">📊</span>
            </div>
            <div class="table-container">
              <a-table
                :dataSource="apiDataTable"
                :columns="apiDataColumns"
                :pagination="false"
                size="small"
                bordered
                :scroll="{ x: 800 }"
              >
                <template #bodyCell="{ column, record }">
                  <template v-if="column.key === 'amount'">
                    <span class="amount-red">{{ record.amount }}</span>
                  </template>
                  <template v-else-if="column.key === 'writeoff_type'">
                    <a-tag color="blue">{{ record.writeoff_type }}</a-tag>
                  </template>
                  <template v-else-if="column.key === 'ratio_percentage'">
                    <span class="amount-red">{{
                      record.ratio_percentage
                    }}</span>
                  </template>
                  <template v-else>
                    <span>{{ record[column.dataIndex] }}</span>
                  </template>
                </template>
              </a-table>
            </div>
          </div>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ArrowLeftOutlined } from "@ant-design/icons-vue";
import { message } from "ant-design-vue";
import { getVerificationDetail } from "@/api/fund";
import dayjs from "dayjs";

const route = useRoute();
const router = useRouter();
const loading = ref(false);

// 接口返回数据表格的列定义
const apiDataColumns = ref([
  {
    title: "核销金额",
    dataIndex: "amount",
    key: "amount",
    width: 200,
    fixed: "left",
  },
  {
    title: "核销类型",
    dataIndex: "writeoff_type",
    key: "writeoff_type",
    width: 300,
  },
  {
    title: "核销比例",
    dataIndex: "ratio_percentage",
    key: "ratio_percentage",
    width: 120,
  },
  {
    title: "核销说明",
    dataIndex: "description",
    key: "description",
    width: 250,
  },
]);

// 接口返回数据表格的数据源
const apiDataTable = ref([]);

// 初始化空的详情数据
const detail = ref({
  id: "",
  verificationNumber: "",
  customerName: "",
  verificationType: "",
  relatedContract: "",
  verificationAmount: 0,
  convergedAmount: 0,
  verificationDate: "",
  operationTime: "",
  updateTime: "",
  currentPermission: "",
  arrivalNumber: "",
  arrivalDate: "",
  arrivalAmount: 0,
  arrivalType: "",
  contractName: "",
  contractAmount: 0,
  contractDate: "",
  contractStatus: "",
  deliveryBatch: "",
  deliveryDate: "",
  deliveryQuantity: "",
  deliveryAmount: 0,
  deliveryStatus: "",
  operator: "",
  verificationStatus: "",
  receivableInfo: null,
});

/**
 * @description 从后端获取核销详情数据
 */
const fetchVerificationDetail = async () => {
  try {
    loading.value = true;
    const id = route.params.id;

    if (!id) {
      message.error("核销记录ID不存在");
      router.push({ name: "VerificationRecord" });
      return;
    }

    const response = await getVerificationDetail(id);

    if (response) {
      console.log("API返回的数据:", response); // 调试日志

      /**
       * 将英文核销类型转换为中文显示
       * @param {string} type - 英文类型
       * @returns {string} 中文类型
       */
      const getWriteoffTypeText = (type) => {
        const typeMap = {
          prepayment: "预付款",
          material: "备料款",
          arrival: "到货款",
          acceptance: "验收款",
          warranty: "质保金",
          receivable: "应收账款",
        };
        return typeMap[type] || type || "无";
      };

      // 处理response.items中的数据，转换为表格显示格式
      if (
        response.items &&
        Array.isArray(response.items) &&
        response.items.length > 0
      ) {
        // 如果items中每个元素都是完整的行数据
        if (response.items[0].amount !== undefined) {
          // 直接使用items数据，只需要格式化显示
          apiDataTable.value = response.items.map((item) => ({
            amount: formatCurrency(parseFloat(item.amount || 0)),
            writeoff_type: getWriteoffTypeText(item.writeoff_type),
            ratio_percentage: parseFloat(item.ratio_percentage || 0) + "%",
            description: item.description || "",
          }));
        } else {
          // 如果items中每个元素是单个字段信息，需要重新组织
          const tableData = {};
          response.items.forEach((item) => {
            const fieldKey = item.field || item.dataIndex;
            if (fieldKey === "amount") {
              tableData.amount = formatCurrency(parseFloat(item.value || 0));
            } else if (fieldKey === "writeoff_type") {
              tableData.writeoff_type = getWriteoffTypeText(item.value);
            } else if (fieldKey === "ratio_percentage") {
              tableData.ratio_percentage = parseFloat(item.value || 0) + "%";
            } else if (fieldKey === "description") {
              tableData.description = item.value || "";
            }
          });

          // 确保所有字段都有默认值
          apiDataTable.value = [
            {
              amount: tableData.amount || "¥0.00",
              writeoff_type: tableData.writeoff_type || "未知",
              ratio_percentage: tableData.ratio_percentage || "0%",
              description: tableData.description || "",
            },
          ];
        }
      } else {
        // 如果没有items数据或items为空，从response直接获取
        // 优先使用response.amount（核销总金额），如果没有则使用0
        const displayAmount = response.amount || 0;
        apiDataTable.value = [
          {
            amount: formatCurrency(parseFloat(displayAmount)),
            writeoff_type: getWriteoffTypeText(
              response.writeoff_type || response.type
            ),
            ratio_percentage: parseFloat(response.ratio_percentage || 0) + "%",
            description:
              response.remark || response.description || "核销记录详情",
          },
        ];
      }

      // 映射后端数据到前端显示格式
      detail.value = {
        id: response.id || "",
        verificationNumber:
          response.writeoff_no ||
          `HX${response.id?.toString().padStart(8, "0")}` ||
          "",
        customerName: response.customer_name || "",
        verificationType: response.type === "writeoff" ? "核销" : "反核销",
        relatedContract: response.contract_no || "",
        verificationAmount: parseFloat(response.amount || 0),
        convergedAmount: parseFloat(response.total_verified_amount || 0),
        verificationDate: formatDate(response.writeoff_date) || "",
        operationTime: formatTime(response.created_at) || "",
        updateTime: formatTime(response.updated_at) || "",
        currentPermission: "查看权限", // 根据实际权限设置

        // 从payment_details数组中获取付款信息
        arrivalNumber: response.payment_details?.[0]?.id || "",
        arrivalDate:
          formatDate(response.payment_details?.[0]?.payment_date) || "",
        arrivalAmount: parseFloat(response.payment_details?.[0]?.amount || 0),
        arrivalType:
          getArrivalTypeText(response.payment_details?.[0]?.type) || "",

        // 从contract_details数组中获取合同信息
        contractName: response.contract_details?.[0]?.contract_name || "",
        contractAmount: parseFloat(
          response.contract_details?.[0]?.total_amount || 0
        ),
        contractDate:
          formatDate(response.contract_details?.[0]?.sign_date) || "",
        contractStatus: getContractStatusText(
          response.contract_details?.[0]?.status
        ),

        // 从delivery_details数组中获取发货信息
        deliveryBatch: response.delivery_details?.[0]?.batch_no || "",
        deliveryDate:
          formatDate(response.delivery_details?.[0]?.delivery_date) || "",
        deliveryQuantity: response.delivery_details?.[0]?.quantity || "",
        deliveryAmount: parseFloat(response.delivery_details?.[0]?.amount || 0),
        deliveryStatus: getDeliveryStatusText(
          response.delivery_details?.[0]?.status
        ),

        operator: response.operator
          ? response.operator.first_name || response.operator.username
          : "系统",
        verificationStatus:
          response.status === "confirmed"
            ? "已核销"
            : response.status === "draft"
            ? "待核销"
            : "已取消",
        receivableInfo: response.receivable_info || null,
      };
    } else {
      console.error("接口返回数据为空或格式不正确:", response);
      message.error("未能获取有效的核销详情数据");
      router.push({ name: "VerificationRecord" });
    }
  } catch (error) {
    console.error("获取核销详情失败:", error);
    let errorMessage = "获取核销详情失败，请重试";

    // 更详细的错误信息
    if (error.response) {
      console.error("服务器错误响应:", error.response);
      if (error.response.status === 404) {
        errorMessage = "核销记录不存在";
      } else if (error.response.status === 403) {
        errorMessage = "没有权限查看该核销记录";
      } else if (error.response.data?.message) {
        errorMessage = error.response.data.message;
      }
    } else if (error.request) {
      console.error("网络请求错误:", error.request);
      errorMessage = "网络连接失败，请检查网络连接";
    }

    message.error(errorMessage);
    router.push({ name: "VerificationRecord" });
  } finally {
    loading.value = false;
  }
};

// 组件挂载时获取数据
onMounted(() => {
  fetchVerificationDetail();
});

/**
 * @description 获取合同状态对应的中文文本
 * @param {string|number} status - 合同状态代码
 * @returns {string} 中文状态描述
 */
/**
 * @description 获取到款类型对应的中文文本
 * @param {string} type - 到款类型英文代码
 * @returns {string} 中文到款类型描述
 */
const getArrivalTypeText = (type) => {
  switch (type) {
    case "prepayment":
      return "预付款";
    case "material":
      return "备料款";
    case "arrival":
      return "到货款";
    case "acceptance":
      return "验收款";
    case "warranty":
      return "质保款";
    default:
      return type; // 如果没有匹配到，返回原始值
  }
};

/**
 * @description 获取合同状态对应的中文文本
 * @param {string|number} status - 合同状态代码
 * @returns {string} 中文状态描述
 */
const getContractStatusText = (status) => {
  const statusCode = String(status);
  switch (statusCode) {
    case "0":
      return "有效";
    case "1":
      return "关闭";
    case "2":
      return "完成";
    default:
      return status || "未知";
  }
};

/**
 * @description 获取发货状态对应的中文文本
 * @param {string} status - 发货状态代码
 * @returns {string} 中文状态描述
 */
const getDeliveryStatusText = (status) => {
  if (!status) return "未知";

  const statusCode = String(status).toLowerCase();
  switch (statusCode) {
    case "pending":
      return "待发货";
    case "shipped":
      return "已发货";
    case "received":
      return "已收货";
    case "returned":
      return "已退货";
    default:
      return status || "未知";
  }
};

/**
 * @description 格式化货币金额
 * @param {number} value - 金额
 * @returns {string} 格式化后的金额字符串
 */
const formatCurrency = (value) => {
  return `¥${value.toFixed(2)}`;
};

/**
 * @description 格式化时间显示
 * @param {string} value - ISO时间字符串
 * @returns {string} 格式化后的时间字符串
 */
const formatTime = (value) => {
  if (!value) return "--";
  return dayjs(value).format("YYYY-MM-DD HH:mm:ss");
};

/**
 * @description 格式化日期显示
 * @param {string} value - ISO日期字符串
 * @returns {string} 格式化后的日期字符串
 */
const formatDate = (value) => {
  if (!value) return "--";
  return dayjs(value).format("YYYY-MM-DD");
};

/**
 * @description 获取核销类型对应的颜色
 * @param {string} type - 核销类型
 * @returns {string} 颜色字符串
 */
const getVerificationTypeColor = (type) => {
  switch (type) {
    case "到款":
      return "blue";
    default:
      return "default";
  }
};

/**
 * @description 获取核销状态对应的颜色
 * @param {string} status - 核销状态
 * @returns {string} 颜色字符串
 */
const getVerificationStatusColor = (status) => {
  switch (status) {
    case "已核销":
      return "green";
    default:
      return "default";
  }
};

/**
 * @description 返回列表页
 */
/**
 * @description 返回列表页
 */
const handleBackToList = () => {
  router.push({ name: "VerificationRecord" });
};
</script>

<style scoped lang="less">
.verification-record-detail {
  padding: 0;
  background-color: #f0f2f5;
  height: 100vh; /* 确保背景铺满整个视口高度 */
}

/* 加载状态样式 */
.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400px;
  background-color: #fff;
  margin: 24px;
  border-radius: 8px;
}

html,
body {
  margin: 0;
  padding: 0;
  height: 100%;
  overflow: hidden; /* 防止滚动条 */
}

/* 详情模态框样式 */
.verification-detail-modal {
  .ant-modal {
    width: 100% !important;
    height: 100% !important;
    max-width: 100% !important;
    max-height: 100% !important;
    top: 0 !important;
    left: 0 !important;
    margin: 0 !important;
    padding-bottom: 0 !important;
    height: 100vh !important;
  }

  .ant-modal-wrap {
    overflow: hidden;
    position: absolute;
    padding: 0 !important;
  }

  .ant-modal-content {
    height: 100% !important;
    display: flex;
    flex-direction: column;
    border-radius: 0;
    /* 确保内容区域没有额外的边距或填充 */
    .ant-modal-body {
      flex-grow: 1;
      overflow-y: auto;
      padding: 0 !important; /* 移除默认padding并强制覆盖 */
    }
  }

  .modal-title-wrapper {
    display: flex;
    align-items: center;
    justify-content: space-between;
    width: 100%;
    position: relative;
    height: 48px;
  }

  .modal-title-text {
    font-size: 18px;
    font-weight: 600;
    color: #262626;
    flex-grow: 1;
    text-align: left;
    line-height: 48px;
  }

  .modal-title-actions {
    display: flex;
    align-items: center;
    gap: 10px; /* 按钮之间的间距 */
    position: absolute;
    right: 60px;
    top: 50%;
    transform: translateY(-50%);
  }
}

.verification-record-detail {
  flex-grow: 1;
  overflow-y: auto;
  padding: 24px;
}

.ant-modal-body {
  padding: 0;
  flex: 1;
  overflow-y: auto;
}

.ant-modal-header {
  padding: 16px 24px;
  border-bottom: 1px solid #f0f0f0;
  flex-shrink: 0;
  display: flex; /* 使用flex布局 */
  justify-content: flex-start; /* 标题左对齐 */
  align-items: center; /* 垂直居中 */
  padding-right: 24px; /* 移除为关闭按钮预留的空间 */
}

.ant-modal-close-x {
  width: 48px;
  height: 48px;
  line-height: 48px;
}

.detail-modal-content {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
  box-sizing: border-box; /* 确保padding不会导致内容溢出 */
}

.detail-section {
  margin-bottom: 20px;
  border: 1px solid #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.section-title {
  background-color: #f5f5f5;
  padding: 10px 16px;
  font-weight: bold;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.title-text {
  font-size: 16px;
  color: #333;
}

.section-icon {
  font-size: 18px;
  opacity: 0.7;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1px;
  background-color: #f0f0f0; /* 用于模拟边框 */
}

.detail-grid-full {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1px;
  background-color: #f0f0f0; /* 用于模拟边框 */
}

.detail-item {
  display: flex;
  background-color: #fff;
  padding: 10px 16px;
  align-items: center;
}

.detail-item.large {
  grid-column: span 2;
}

.detail-label {
  font-weight: bold;
  color: #555;
  flex-shrink: 0;
  margin-right: 8px;
  width: 90px; /* 统一标签宽度，适应中文冒号标签 */
}

.detail-value {
  color: #333;
  word-break: break-all;
}

.amount-red {
  color: red;
  font-weight: bold;
}

.customer-name {
  font-weight: 600;
  color: #1890ff;
}

.contract-info {
  font-weight: 500;
  color: #722ed1;
}

.batch-number {
  font-family: "Courier New", monospace;
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.remark-text {
  color: #595959;
  line-height: 1.6;
  background: #fafafa;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #f0f0f0;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }

  .detail-item.large {
    grid-column: span 1;
  }

  .detail-label {
    width: 70px;
  }
}

.page-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 0;
}

.highlight-text {
  color: #1890ff;
  font-weight: bold;
}

.amount-text {
  color: #f5222d;
  font-weight: bold;
}

.mt-4 {
  margin-top: 16px;
}

.table-container {
  padding: 16px;
  background-color: #fff;
}

.table-container .ant-table {
  font-size: 13px;
}

.table-container .ant-table-thead > tr > th {
  background-color: #fafafa;
  font-weight: 600;
  color: #262626;
}

.table-container .ant-table-tbody > tr > td {
  padding: 8px 12px;
}

.table-container .ant-table-tbody > tr:hover > td {
  background-color: #f5f5f5;
}
</style>
