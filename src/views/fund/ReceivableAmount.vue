<template>
  <div class="receivable-amount-page" :style="{ background: 'transparent' }">
    <!-- 搜索筛选区域 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle" class="filter-form">
        <a-col flex="auto">
          <a-space wrap>
            <a-input
              v-model:value="searchForm.customerName"
              placeholder="请输入客户名称"
              style="width: 180px"
            />
            <a-input
              v-model:value="searchForm.contractNumber"
              placeholder="请输入合同编号"
              style="width: 180px"
            />
            <a-range-picker
              v-model:value="searchForm.dueDateRange"
              :placeholder="['开始日期', '结束日期']"
              class="full-width-picker"
              format="YYYY-MM-DD"
            />
            <a-select
              v-model:value="searchForm.receivableType"
              placeholder="应收类型"
              style="width: 120px"
              allowClear
            >
              <a-select-option value="">全部</a-select-option>
              <a-select-option value="货款">货款</a-select-option>
              <a-select-option value="服务费">服务费</a-select-option>
              <a-select-option value="其他">其他</a-select-option>
            </a-select>
            <a-select
              v-model:value="searchForm.paymentStatus"
              placeholder="付款状态"
              style="width: 120px"
              allowClear
            >
              <a-select-option value="">全部</a-select-option>
              <a-select-option value="未付款">未付款</a-select-option>
              <a-select-option value="部分付款">部分付款</a-select-option>
              <a-select-option value="已付款">已付款</a-select-option>
            </a-select>
          </a-space>
        </a-col>
        <a-col>
          <a-space align="center">
            <a-button type="primary" @click="handleSearchWithAPI">
              <template #icon><SearchOutlined /></template>
              查询
            </a-button>
            <a-button @click="handleReset" :loading="tableLoading">
              <template #icon><ReloadOutlined /></template>
              重置
            </a-button>
            <a-button
              @click="handleForceRefresh"
              :loading="tableLoading"
              type="dashed"
            >
              <template #icon><SyncOutlined /></template>
              强制刷新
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

    <!-- 顶部逾期提醒与筛选 -->
    <div style="margin: 12px 0">
      <a-alert
        v-if="overdueCount > 0"
        :message="`当前共有 ${overdueCount} 条记录逾期，请及时跟进。`"
        type="warning"
        show-icon
      />
      <div
        style="margin-top: 8px; display: flex; align-items: center; gap: 12px"
      >
        <a-switch
          v-model:checked="showOverdueOnly"
          @change="toggleOverdueFilter"
        />
        <span>仅显示逾期记录</span>
      </div>
    </div>

    <!-- 统计信息区域 -->
    <a-row
      :gutter="16"
      class="statistics-row"
      justify="space-around"
      align="middle"
    >
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">应收账款总额</span>
          <span class="statistic-value"
            >¥{{ statisticsData.totalReceivable.toFixed(2) }}</span
          >
        </a-card>
      </a-col>
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">已付款金额</span>
          <span class="statistic-value"
            >¥{{ statisticsData.paidAmount.toFixed(2) }}</span
          >
        </a-card>
      </a-col>
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">逾期金额</span>
          <span class="statistic-value"
            >¥{{ statisticsData.overdueAmount.toFixed(2) }}</span
          >
        </a-card>
      </a-col>
    </a-row>

    <!-- 数据列表区 -->
    <a-card :style="moduleCardStyle">
      <!-- 账期设置模态框 -->
      <a-modal
        v-model:open="dueDateModalVisible"
        title="设置账期"
        :confirmLoading="dueDateLoading"
        @ok="handleDueDateOk"
        @cancel="handleDueDateCancel"
      >
        <a-form layout="vertical">
          <a-form-item label="到期日期" required>
            <a-date-picker
              v-model:value="dueDateForm.dueDate"
              style="width: 100%"
            />
          </a-form-item>
        </a-form>
      </a-modal>

      <div
        v-if="
          filteredReceivableAmounts.length === 0 && !loading && !tableLoading
        "
        style="margin-bottom: 16px"
      >
        <a-alert message="暂无应收账款数据" type="info" show-icon />
      </div>
      <a-table
        :dataSource="filteredReceivableAmounts"
        :columns="columns"
        :loading="loading || tableLoading"
        :pagination="pagination"
        :scroll="{ x: 'max-content' }"
        rowKey="id"
        :expandable="{
          expandedRowKeys: expandedRowKeys,
          onExpand: handleExpand,
          expandRowByClick: false,
          columnWidth: 60,
        }"
        @expand="handleExpand"
        @change="handleTableChangeWithAPI"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'id'">
            {{ record.id }}
          </template>
          <template v-if="column.key === 'customerName'">
            {{ record.customerName }}
          </template>
          <template v-if="column.key === 'contractNumber'">
            {{ record.contractNumber }}
          </template>
          <template v-if="column.key === 'receivableType'">
            <a-tag color="blue">{{ record.receivableType }}</a-tag>
          </template>
          <template v-if="column.key === 'contractAmount'">
            <span class="amount-text"
              >¥{{ record.contractAmount.toFixed(2) }}</span
            >
          </template>
          <template v-if="column.key === 'receivableAmount'">
            <span class="amount-text"
              >¥{{ record.receivableAmount.toFixed(2) }}</span
            >
          </template>
          <template v-if="column.key === 'paidAmount'">
            <span class="amount-text">¥{{ record.paidAmount.toFixed(2) }}</span>
          </template>
          <template v-if="column.key === 'dueDate'">
            <span
              :style="record.isOverdue ? 'color:#ff4d4f;font-weight:600;' : ''"
            >
              {{ record.dueDate }}
              <a-tag
                v-if="record.isOverdue"
                color="red"
                style="margin-left: 8px"
                >逾期</a-tag
              >
            </span>
          </template>
          <template v-if="column.key === 'paymentStatus'">
            <a-tag
              :color="
                record.paymentStatus === '已付款'
                  ? 'green'
                  : record.paymentStatus === '部分付款'
                    ? 'orange'
                    : 'red'
              "
            >
              {{ record.paymentStatus }}
            </a-tag>
          </template>
          <template v-if="column.key === 'actions'">
            <a-space>
              <a-button
                size="small"
                type="link"
                @click="openDueDateModal(record)"
                >设置账期</a-button
              >
            </a-space>
          </template>
        </template>

        <!-- 展开行模板 -->
        <template #expandedRowRender="{ record }">
          <div style="padding: 16px; background: #fafafa">
            <div
              v-if="expandLoading[record.id]"
              style="text-align: center; padding: 40px"
            >
              <a-spin size="large" />
              <div style="margin-top: 16px; color: #666">
                正在加载款项核销详情...
              </div>
            </div>

            <div
              v-else-if="
                expandedRowData[record.id] &&
                expandedRowData[record.id].length > 0
              "
            >
              <div style="margin-bottom: 20px; text-align: center">
                <h3
                  style="
                    margin: 0;
                    color: #1890ff;
                    font-size: 18px;
                    font-weight: 600;
                  "
                >
                  合同款项核销详情
                </h3>
                <div style="margin-top: 8px; color: #666; font-size: 14px">
                  合同编号: {{ record.contractNumber }} | 合同金额: ¥{{
                    parseFloat(record.contractAmount || 0).toLocaleString()
                  }}
                </div>
              </div>

              <a-row :gutter="[20, 20]">
                <a-col
                  :span="8"
                  v-for="item in expandedRowData[record.id]"
                  :key="item.type"
                >
                  <a-card
                    size="small"
                    :title="item.typeName"
                    style="
                      height: 100%;
                      border-radius: 8px;
                      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
                    "
                    :headStyle="{
                      backgroundColor:
                        item.type === 'prepayment'
                          ? '#e6f7ff'
                          : item.type === 'material'
                            ? '#f6ffed'
                            : item.type === 'arrival'
                              ? '#fff2e8'
                              : item.type === 'acceptance'
                                ? '#f9f0ff'
                                : item.type === 'warranty'
                                  ? '#fff1f0'
                                  : '#fafafa',
                      borderBottom: '1px solid #f0f0f0',
                      fontWeight: '600',
                    }"
                  >
                    <div style="space-y: 12px">
                      <div
                        style="
                          display: flex;
                          justify-content: space-between;
                          align-items: center;
                          margin-bottom: 8px;
                        "
                      >
                        <span style="color: #666">预期金额:</span>
                        <span style="font-weight: 600; color: #1890ff"
                          >¥{{
                            (item.expectedAmount || 0).toLocaleString("zh-CN", {
                              minimumFractionDigits: 2,
                              maximumFractionDigits: 2,
                            })
                          }}</span
                        >
                      </div>

                      <div
                        style="
                          display: flex;
                          justify-content: space-between;
                          align-items: center;
                          margin-bottom: 8px;
                        "
                      >
                        <span style="color: #666">已核销:</span>
                        <span style="font-weight: 600; color: #52c41a"
                          >¥{{
                            (item.verifiedAmount || 0).toLocaleString("zh-CN", {
                              minimumFractionDigits: 2,
                              maximumFractionDigits: 2,
                            })
                          }}</span
                        >
                      </div>

                      <div
                        style="
                          display: flex;
                          justify-content: space-between;
                          align-items: center;
                          margin-bottom: 12px;
                        "
                      >
                        <span style="color: #666">未核销:</span>
                        <span style="font-weight: 600; color: #ff4d4f"
                          >¥{{
                            (item.remainingAmount || 0).toLocaleString(
                              "zh-CN",
                              {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2,
                              },
                            )
                          }}</span
                        >
                      </div>

                      <div style="margin-bottom: 8px">
                        <div
                          style="
                            display: flex;
                            justify-content: space-between;
                            align-items: center;
                            margin-bottom: 4px;
                          "
                        >
                          <span style="color: #666; font-size: 12px"
                            >核销进度:</span
                          >
                          <span style="font-weight: 600; font-size: 12px"
                            >{{ item.progressPercent || 0 }}%</span
                          >
                        </div>
                        <a-progress
                          :percent="item.progressPercent || 0"
                          size="small"
                          :stroke-color="
                            (item.progressPercent || 0) >= 100
                              ? '#52c41a'
                              : (item.progressPercent || 0) >= 50
                                ? '#1890ff'
                                : '#faad14'
                          "
                          :show-info="false"
                        />
                      </div>

                      <div style="text-align: center; margin-top: 8px">
                        <a-tag
                          :color="
                            (item.progressPercent || 0) >= 100
                              ? 'green'
                              : (item.progressPercent || 0) >= 50
                                ? 'blue'
                                : (item.progressPercent || 0) > 0
                                  ? 'orange'
                                  : 'red'
                          "
                          style="font-size: 11px"
                        >
                          {{
                            (item.progressPercent || 0) >= 100
                              ? "已完成"
                              : (item.progressPercent || 0) >= 50
                                ? "进行中"
                                : (item.progressPercent || 0) > 0
                                  ? "部分核销"
                                  : "未开始"
                          }}
                        </a-tag>
                      </div>
                    </div>
                  </a-card>
                </a-col>
              </a-row>

              <!-- 汇总信息 -->
              <div
                style="
                  margin-top: 20px;
                  padding: 16px;
                  background-color: rgba(255, 255, 255, 0.8);
                  border-radius: 6px;
                  border: 1px solid #e8e8e8;
                "
              >
                <a-row :gutter="24">
                  <a-col :span="6">
                    <a-statistic
                      title="合同总额"
                      :value="parseFloat(record.contractAmount || 0)"
                      :precision="2"
                      prefix="¥"
                      :value-style="{ color: '#1890ff' }"
                    />
                  </a-col>
                  <a-col :span="6">
                    <a-statistic
                      title="已付金额"
                      :value="parseFloat(record.paidAmount || 0)"
                      :precision="2"
                      prefix="¥"
                      :value-style="{ color: '#52c41a' }"
                    />
                  </a-col>
                  <a-col :span="6">
                    <a-statistic
                      title="应收金额"
                      :value="parseFloat(record.receivableAmount || 0)"
                      :precision="2"
                      prefix="¥"
                      :value-style="{ color: '#ff4d4f' }"
                    />
                  </a-col>
                  <a-col :span="6">
                    <a-statistic
                      title="付款进度"
                      :value="
                        record.contractAmount > 0
                          ? Math.round(
                              (parseFloat(record.paidAmount || 0) /
                                parseFloat(record.contractAmount || 1)) *
                                100,
                            )
                          : 0
                      "
                      suffix="%"
                      :value-style="{ color: '#722ed1' }"
                    />
                  </a-col>
                </a-row>
              </div>
            </div>

            <div v-else style="text-align: center; padding: 40px; color: #999">
              <a-empty description="暂无款项核销数据" />
            </div>
          </div>
        </template>
      </a-table>
    </a-card>

    <!-- 新增/编辑应收账款模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑应收账款' : '新增应收账款'"
      :confirm-loading="modalLoading"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
      width="800px"
    >
      <a-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        layout="vertical"
      >
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="customerName" label="客户名称">
              <a-input
                v-model:value="formData.customerName"
                placeholder="请输入客户名称"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="contractNumber" label="合同编号">
              <a-input
                v-model:value="formData.contractNumber"
                placeholder="请输入合同编号"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="contractAmount" label="合同金额">
              <a-input-number
                v-model:value="formData.contractAmount"
                placeholder="请输入合同金额"
                style="width: 100%"
                :precision="2"
                :min="0"
                :formatter="
                  (value) => `¥ ${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')
                "
                :parser="(value) => value.replace(/¥\s?|(,*)/g, '')"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="receivableAmount" label="应收金额">
              <a-input-number
                v-model:value="formData.receivableAmount"
                placeholder="请输入应收金额"
                style="width: 100%"
                :precision="2"
                :min="0"
                :formatter="
                  (value) => `¥ ${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')
                "
                :parser="(value) => value.replace(/¥\s?|(,*)/g, '')"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="receivableType" label="应收类型">
              <a-select
                v-model:value="formData.receivableType"
                placeholder="请选择应收类型"
              >
                <a-select-option value="货款">货款</a-select-option>
                <a-select-option value="服务费">服务费</a-select-option>
                <a-select-option value="其他">其他</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <!-- 空列，保持布局平衡 -->
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="dueDate" label="到期日期">
              <a-date-picker
                v-model:value="formData.dueDate"
                placeholder="请选择到期日期"
                style="width: 100%"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="paymentStatus" label="付款状态">
              <a-select
                v-model:value="formData.paymentStatus"
                placeholder="请选择付款状态"
              >
                <a-select-option value="未付款">未付款</a-select-option>
                <a-select-option value="部分付款">部分付款</a-select-option>
                <a-select-option value="已付款">已付款</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="24">
            <a-form-item name="description" label="备注说明">
              <a-textarea
                v-model:value="formData.description"
                placeholder="请输入备注说明"
                :rows="3"
              />
            </a-form-item>
          </a-col>
        </a-row>
      </a-form>
    </a-modal>

    <!-- 导出配置模态框 -->
    <a-modal
      v-model:open="exportModalVisible"
      title="导出应收账款数据"
      :confirm-loading="exportLoading"
      @ok="performExport"
      @cancel="cancelExport"
      width="600px"
      ok-text="开始导出"
      cancel-text="取消"
    >
      <a-form layout="vertical" style="margin-top: 16px">
        <!-- 导出范围 -->
        <a-form-item label="导出范围">
          <a-radio-group v-model:value="exportForm.exportType">
            <a-radio value="all"
              >全部数据 ({{ filteredReceivableAmounts.length }} 条)</a-radio
            >
            <a-radio
              value="filtered"
              v-if="
                searchForm.customerName ||
                searchForm.contractNumber ||
                searchForm.receivableType ||
                searchForm.paymentStatus ||
                (searchForm.dueDateRange && searchForm.dueDateRange.length > 0)
              "
            >
              筛选结果 ({{ filteredReceivableAmounts.length }} 条)
            </a-radio>
            <a-radio value="selected" v-if="selectedRowKeys.length > 0">
              选中记录 ({{ selectedRowKeys.length }} 条)
            </a-radio>
          </a-radio-group>
        </a-form-item>

        <!-- 导出格式 -->
        <a-form-item label="导出格式">
          <a-radio-group v-model:value="exportForm.exportFormat">
            <a-radio value="xlsx">Excel格式 (.xlsx)</a-radio>
            <a-radio value="csv">CSV格式 (.csv)</a-radio>
          </a-radio-group>
        </a-form-item>

        <!-- 导出字段 -->
        <a-form-item label="导出字段">
          <a-checkbox-group
            v-model:value="exportForm.customFields"
            style="width: 100%"
          >
            <a-row :gutter="[16, 8]">
              <a-col :span="12">
                <a-checkbox value="customerName">客户名称</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="contractNumber">合同编号</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="contractAmount">合同金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="receivableAmount">应收金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="paidAmount">已付金额</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="dueDate">到期日期</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="paymentStatus">付款状态</a-checkbox>
              </a-col>
              <a-col :span="12">
                <a-checkbox value="receivableType">应收类型</a-checkbox>
              </a-col>
            </a-row>
          </a-checkbox-group>
        </a-form-item>

        <!-- 高级选项 -->
        <a-form-item label="高级选项">
          <a-checkbox v-model:checked="exportForm.includeDetails">
            包含款项核销详情（预付款、备料款、到货款、验收款、质保款的详细信息）
          </a-checkbox>
          <div style="margin-top: 8px; color: #666; font-size: 12px">
            注意：包含详情会增加导出时间，建议在数据量较小时使用
          </div>
        </a-form-item>

        <!-- 日期范围筛选 -->
        <a-form-item label="日期范围筛选（可选）">
          <a-range-picker
            v-model:value="exportForm.dateRange"
            :placeholder="['开始日期', '结束日期']"
            style="width: 100%"
            format="YYYY-MM-DD"
          />
          <div style="margin-top: 4px; color: #666; font-size: 12px">
            仅导出指定日期范围内的到期记录
          </div>
        </a-form-item>
      </a-form>

      <!-- 导出预览信息 -->
      <a-alert
        v-if="
          exportForm.exportType === 'selected' && selectedRowKeys.length > 0
        "
        :message="`将导出 ${selectedRowKeys.length} 条选中记录`"
        type="info"
        show-icon
        style="margin-top: 16px"
      />
      <a-alert
        v-else-if="exportForm.exportType === 'all'"
        :message="`将导出全部 ${filteredReceivableAmounts.length} 条记录`"
        type="info"
        show-icon
        style="margin-top: 16px"
      />
      <a-alert
        v-else-if="exportForm.exportType === 'filtered'"
        :message="`将导出筛选后的 ${filteredReceivableAmounts.length} 条记录`"
        type="info"
        show-icon
        style="margin-top: 16px"
      />
    </a-modal>
  </div>
</template>

<script setup>
import {
  ref,
  reactive,
  computed,
  onMounted,
  onUnmounted,
  nextTick,
  watch,
  h,
} from "vue";
import { message, Modal } from "ant-design-vue";
import dayjs from "dayjs";
import {
  PlusOutlined,
  DownloadOutlined,
  DownOutlined,
  CloseOutlined,
  SearchOutlined,
  ReloadOutlined,
  SyncOutlined,
} from "@ant-design/icons-vue";
import {
  getVerificationList,
  createVerification,
  getReceivableList,
  getReceivableStatistics,
  getContractVerificationDetails,
  getCustomerRatios,
  updateReceivable,
  createReceivable,
  getReceivableDetail,
} from "@/api/fund";
import { useReceivableStore } from "@/stores/receivable";
import * as XLSX from "xlsx";

/**
 * 应收账款管理页面组件
 * 基于核销记录构建应收账款数据，实现应收账款的查询、统计和核销功能
 * 按照内存中的应收账款功能实现方案，使用核销记录作为数据源
 */

// 初始化应收账款store
const receivableStore = useReceivableStore();

// 响应式数据
const loading = ref(false);
const tableLoading = ref(false);
const modalVisible = ref(false);
const modalLoading = ref(false);
const isEdit = ref(false);
const formRef = ref();

// 导出相关数据
const exportModalVisible = ref(false);
const exportLoading = ref(false);
const selectedRowKeys = ref([]);
const selectedRows = ref([]);
const exportForm = reactive({
  exportType: "all",
  exportFormat: "xlsx",
  includeDetails: false,
  dateRange: null,
  customFields: [
    "customerName",
    "contractNumber",
    "contractAmount",
    "receivableAmount",
    "paidAmount",
    "dueDate",
    "paymentStatus",
  ],
});

// 展开功能相关数据
const expandedRowKeys = ref([]); // 展开的行keys
const expandedRowData = ref({}); // 展开行的详细数据缓存
const expandLoading = ref({}); // 展开行的加载状态

// 搜索表单数据
const searchForm = reactive({
  customerName: "",
  contractNumber: "",
  dueDateRange: [],
  receivableType: undefined,
  paymentStatus: undefined,
});

// 表单数据
const formData = reactive({
  customerName: "",
  contractNumber: "",
  contractAmount: null,
  receivableAmount: null,
  receivableType: "",
  dueDate: null,
  paymentStatus: "未付款",
  description: "",
});

// 表单验证规则
const formRules = {
  customerName: [
    { required: true, message: "请输入客户名称", trigger: "blur" },
  ],
  contractNumber: [
    { required: true, message: "请输入合同编号", trigger: "blur" },
  ],
  contractAmount: [
    { required: true, message: "请输入合同金额", trigger: "blur" },
    {
      type: "number",
      min: 0.01,
      message: "合同金额必须大于0",
      trigger: "blur",
    },
  ],
  receivableAmount: [
    { required: true, message: "请输入应收金额", trigger: "blur" },
    {
      type: "number",
      min: 0.01,
      message: "应收金额必须大于0",
      trigger: "blur",
    },
  ],
  receivableType: [
    { required: true, message: "请选择应收类型", trigger: "change" },
  ],
  dueDate: [{ required: true, message: "请选择到期日期", trigger: "change" }],
  paymentStatus: [
    { required: true, message: "请选择付款状态", trigger: "change" },
  ],
};

// 逾期筛选与账期设置相关状态
const showOverdueOnly = ref(false);
const dueDateModalVisible = ref(false);
const dueDateLoading = ref(false);
const currentDueDateRecord = ref(null);
const dueDateForm = reactive({ dueDate: null });

// 逾期数量统计
const overdueCount = computed(() => {
  return receivableStore.receivableList.filter(
    (item) => item.isOverdue || item.paymentStatus === "逾期",
  ).length;
});

// 表格列定义
const columns = [
  {
    title: "序号",
    dataIndex: "id",
    key: "id",
    width: 80,
    align: "center",
  },
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 200,
  },
  {
    title: "合同编号",
    dataIndex: "contractNumber",
    key: "contractNumber",
    width: 150,
  },
  {
    title: "应收类型",
    dataIndex: "receivableType",
    key: "receivableType",
    width: 100,
    align: "center",
  },
  {
    title: "合同金额",
    dataIndex: "contractAmount",
    key: "contractAmount",
    width: 120,
    align: "right",
  },
  {
    title: "应收金额",
    dataIndex: "receivableAmount",
    key: "receivableAmount",
    width: 120,
    align: "right",
  },
  {
    title: "已付金额",
    dataIndex: "paidAmount",
    key: "paidAmount",
    width: 120,
    align: "right",
  },
  // 删除未付金额列
  {
    title: "到期日期",
    dataIndex: "dueDate",
    key: "dueDate",
    width: 120,
    align: "center",
  },
  {
    title: "付款状态",
    dataIndex: "paymentStatus",
    key: "paymentStatus",
    width: 100,
    align: "center",
  },
  {
    title: "操作",
    key: "actions",
    width: 140,
    align: "center",
    fixed: "right",
  },
];

// 应收账款列表数据（使用store中的数据）
const receivableAmounts = computed(() => receivableStore.receivableList);
const originalReceivableAmounts = computed(
  () => receivableStore.receivableList,
);

// 分页配置
const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 模块卡片样式
const moduleCardStyle = {
  background: "#ffffff",
  borderRadius: "8px",
  boxShadow: "0 1px 4px rgba(0, 21, 41, 0.08)",
  border: "1px solid #f0f0f0",
  marginBottom: "16px",
};

// 统计数据（使用store中的数据）
const statisticsData = computed(() => receivableStore.formattedStatistics);

// 筛选后的数据
const filteredReceivableAmounts = computed(() => {
  let filtered = receivableAmounts.value;

  // 客户名称过滤
  if (searchForm.customerName) {
    filtered = filtered.filter((item) =>
      item.customerName
        .toLowerCase()
        .includes(searchForm.customerName.toLowerCase()),
    );
  }

  // 合同编号过滤
  if (searchForm.contractNumber) {
    filtered = filtered.filter((item) =>
      item.contractNumber
        .toLowerCase()
        .includes(searchForm.contractNumber.toLowerCase()),
    );
  }

  // 应收类型过滤
  if (searchForm.receivableType) {
    filtered = filtered.filter(
      (item) => item.receivableType === searchForm.receivableType,
    );
  }

  // 付款状态过滤
  if (searchForm.paymentStatus) {
    filtered = filtered.filter(
      (item) => item.paymentStatus === searchForm.paymentStatus,
    );
  }

  // 到期日期范围过滤
  if (searchForm.dueDateRange && searchForm.dueDateRange.length === 2) {
    const [startDate, endDate] = searchForm.dueDateRange;
    filtered = filtered.filter((item) => {
      const itemDate = dayjs(item.dueDate);
      return (
        itemDate.isAfter(dayjs(startDate).subtract(1, "day")) &&
        itemDate.isBefore(dayjs(endDate).add(1, "day"))
      );
    });
  }

  // 逾期筛选
  if (showOverdueOnly.value) {
    filtered = filtered.filter(
      (item) => item.isOverdue || item.paymentStatus === "逾期",
    );
  }

  return filtered;
});

/**
 * 处理搜索操作
 */
const handleSearch = () => {
  tableLoading.value = true;
  // 模拟搜索延迟
  setTimeout(() => {
    pagination.value.current = 1;
    pagination.value.total = filteredReceivableAmounts.value.length;
    tableLoading.value = false;
    message.success("查询完成");
  }, 500);
};

// 切换逾期筛选
const toggleOverdueFilter = async () => {
  // 重置到第一页，并刷新列表（通过store从后端重新拉取，确保逾期计算最新）
  pagination.value.current = 1;
  await loadReceivableList();
};

/**
 * 处理重置操作
 */
const handleReset = async () => {
  Object.assign(searchForm, {
    customerName: "",
    contractNumber: "",
    dueDateRange: [],
    receivableType: undefined,
    paymentStatus: undefined,
  });

  // 重置分页
  pagination.value.current = 1;

  // 重新加载数据
  await loadReceivableList();
};

/**
 * 处理强制刷新操作
 * 强制从服务器重新获取最新的应收账款数据
 */
const handleForceRefresh = async () => {
  try {
    tableLoading.value = true;

    // 使用store的refreshAllData方法强制刷新所有数据
    await receivableStore.refreshAllData({
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
    });

    // 更新分页信息
    pagination.value.total = receivableStore.receivableList.length;

    message.success("数据刷新成功");
  } catch (error) {
    message.error("数据刷新失败，请重试");
  } finally {
    tableLoading.value = false;
  }
};

/**
 * 处理新增操作
 */
const handleAdd = () => {
  isEdit.value = false;
  Object.assign(formData, {
    customerName: "",
    contractNumber: "",
    contractAmount: null,
    receivableAmount: null,
    receivableType: "",
    dueDate: null,
    paymentStatus: "未付款",
    description: "",
  });
  modalVisible.value = true;
};

/**
 * 处理模态框确定操作
 */
const handleModalOk = async () => {
  try {
    await formRef.value.validate();
    modalLoading.value = true;

    const receivableData = {
      customer_name: formData.customerName,
      contract_number: formData.contractNumber,
      contract_amount: formData.contractAmount,
      amount: formData.receivableAmount,
      receivable_type: formData.receivableType,
      due_date: formData.dueDate
        ? dayjs(formData.dueDate).format("YYYY-MM-DD")
        : "",
      payment_status:
        formData.paymentStatus === "未付款"
          ? "unpaid"
          : formData.paymentStatus === "部分付款"
            ? "partial"
            : "paid",
      description: formData.description || "",
    };

    if (isEdit.value) {
      // 编辑模式
      await updateReceivable(formData.id, receivableData);
      message.success("编辑成功");
    } else {
      // 新增模式
      await createReceivable(receivableData);
      message.success("新增成功");
    }

    modalVisible.value = false;

    // 重新加载数据
    await loadReceivableList();
  } catch (error) {
    message.error(
      error.response?.data?.message ||
        (isEdit.value ? "编辑失败，请重试" : "新增失败，请重试"),
    );
  } finally {
    modalLoading.value = false;
  }
};

/**
 * 处理模态框取消操作
 */
const handleModalCancel = () => {
  modalVisible.value = false;
};

/**
 * 处理表格变化（分页、排序、筛选）
 */
const handleTableChange = (paginationConfig) => {
  pagination.value.current = paginationConfig.current;
  pagination.value.pageSize = paginationConfig.pageSize;
};

/**
 * 获取合同的核销详情数据
 * @param {string} contractNo - 合同编号
 * @param {string} customerName - 客户名称
 * @returns {Promise<Object>} 核销详情数据
 */
const getContractVerificationData = async (contractNo, customerName) => {
  try {
    // 获取核销明细数据
    const verificationResponse = await getContractVerificationDetails({
      contract_no: contractNo,
      customer_name: customerName,
    });

    // 获取客户付款比例配置
    const ratioResponse = await getCustomerRatios({
      customer_name: customerName,
      contract_no: contractNo,
    });

    return {
      verificationItems: verificationResponse?.results || [],
      ratioConfig: ratioResponse || {},
    };
  } catch (error) {
    throw error;
  }
};

/**
 * 计算各款项的核销金额和剩余金额
 * @param {Object} record - 应收账款记录
 * @param {Array} verificationItems - 核销明细数据
 * @param {Object} ratioConfig - 比例配置
 * @returns {Object} 计算结果
 */
const calculatePaymentDetails = (record, verificationItems, ratioConfig) => {
  const contractAmount = parseFloat(record.contractAmount || 0);
  const contractNo = record.contractNumber || record.contractNo;

  // 获取比例配置，如果没有配置则使用默认值
  const ratios = {
    prepayment: parseFloat(ratioConfig.prepayment_ratio || 10), // 预付款
    material: parseFloat(ratioConfig.material_ratio || 20), // 备料款
    arrival: parseFloat(ratioConfig.arrival_ratio || 30), // 到货款
    acceptance: parseFloat(ratioConfig.acceptance_ratio || 30), // 验收款
    warranty: parseFloat(ratioConfig.warranty_ratio || 10), // 质保款
  };

  // 计算各款项应收金额
  const expectedAmounts = {
    prepayment: (contractAmount * ratios.prepayment) / 100,
    material: (contractAmount * ratios.material) / 100,
    arrival: (contractAmount * ratios.arrival) / 100,
    acceptance: (contractAmount * ratios.acceptance) / 100,
    warranty: (contractAmount * ratios.warranty) / 100,
  };

  // 统计各款项已核销金额
  const verifiedAmounts = {
    prepayment: 0,
    material: 0,
    arrival: 0,
    acceptance: 0,
    warranty: 0,
  };

  // 遍历核销明细，按类型累计已核销金额
  verificationItems.forEach((item) => {
    const amount = parseFloat(item.amount || 0);
    const writeoffType = item.writeoff_type;
    const writeoffStatus =
      item.writeoff_details?.status || item.writeoff?.status;
    const writeoffKind = item.writeoff_details?.type || item.writeoff?.type;

    if (writeoffStatus === "cancelled") {
      return;
    }

    const normalizedType =
      writeoffType === "receivable" ? "arrival" : writeoffType;
    const adjustedAmount = writeoffKind === "reverse" ? -amount : amount;

    switch (normalizedType) {
      case "prepayment":
        verifiedAmounts.prepayment += adjustedAmount;
        break;
      case "material":
        verifiedAmounts.material += adjustedAmount;
        break;
      case "arrival":
        verifiedAmounts.arrival += adjustedAmount;
        break;
      case "acceptance":
        verifiedAmounts.acceptance += adjustedAmount;
        break;
      case "warranty":
        verifiedAmounts.warranty += adjustedAmount;
        break;
      default:
        verifiedAmounts.arrival += adjustedAmount;
        break;
    }
  });

  // 计算剩余未核销金额和进度百分比，返回格式化的数据数组
  const paymentTypes = [
    { type: "prepayment", typeName: "预付款" },
    { type: "material", typeName: "备料款" },
    { type: "arrival", typeName: "到货款" },
    { type: "acceptance", typeName: "验收款" },
    { type: "warranty", typeName: "质保款" },
  ];

  const result = paymentTypes.map(({ type, typeName }) => {
    const expectedAmount = expectedAmounts[type];
    const verifiedAmount = verifiedAmounts[type];
    const remainingAmount = Math.max(0, expectedAmount - verifiedAmount);
    const progressPercent =
      expectedAmount > 0
        ? Math.round((verifiedAmount / expectedAmount) * 100)
        : 0;

    return {
      type,
      typeName,
      expectedAmount,
      verifiedAmount,
      remainingAmount,
      progressPercent,
    };
  });

  return result;
};

/**
 * 获取客户付款比例配置
 * @param {string} customerName - 客户名称
 * @param {string} contractNo - 合同编号（可选）
 * @returns {Object} 比例配置对象
 */
const getCustomerPaymentRatios = async (customerName, contractNo = null) => {
  try {
    const params = { customer_name: customerName };
    if (contractNo) {
      params.contract_no = contractNo;
    }

    const response = await getCustomerRatios(params);

    // 检查响应状态
    if (response && response.status === "inactive") {
      // 配置存在但未启用，使用默认比例
      return {
        prepayment_ratio: 10,
        material_ratio: 20,
        arrival_ratio: 40,
        acceptance_ratio: 20,
        warranty_ratio: 10,
      };
    }

    if (response && response.id) {
      // 成功获取配置
      return {
        prepayment_ratio: parseFloat(response.prepayment_ratio || 10),
        material_ratio: parseFloat(response.material_ratio || 20),
        arrival_ratio: parseFloat(response.arrival_ratio || 40),
        acceptance_ratio: parseFloat(response.acceptance_ratio || 20),
        warranty_ratio: parseFloat(response.warranty_ratio || 10),
      };
    }

    // 没有配置，使用默认比例
    return {
      prepayment_ratio: 10,
      material_ratio: 20,
      arrival_ratio: 40,
      acceptance_ratio: 20,
      warranty_ratio: 10,
    };
  } catch (error) {
    // 出错时使用默认比例
    return {
      prepayment_ratio: 10,
      material_ratio: 20,
      arrival_ratio: 40,
      acceptance_ratio: 20,
      warranty_ratio: 10,
    };
  }
};

/**
 * 计算用于展示的款项详情（基于真实核销记录数据）
 * @param {Object} record - 应收账款记录
 * @returns {Promise<Array>} 格式化的款项详情数组
 */
const calculatePaymentDetailsForDisplay = async (record) => {
  try {
    const contractNo = record.contractNumber || record.contractNo;

    // 优先使用后端返回的payment_details数据
    if (
      record.payment_details &&
      Array.isArray(record.payment_details) &&
      record.payment_details.length > 0
    ) {
      return record.payment_details.map((detail) => ({
        type: detail.type,
        typeName: detail.type_name,
        expectedAmount: parseFloat(detail.expected_amount || 0),
        verifiedAmount: parseFloat(detail.verified_amount || 0),
        remainingAmount: parseFloat(detail.remaining_amount || 0),
        progressPercent: parseFloat(detail.progress_percent || 0),
        ratioPercent: parseFloat(detail.ratio_percent || 0),
      }));
    }

    // 获取合同基本信息
    const contractAmount = parseFloat(
      record.contractAmount || record.contract_amount || 0,
    );
    const customerName = record.customerName;

    // 如果合同金额为0，返回空数组
    if (contractAmount <= 0) {
      return [];
    }

    // 获取真实的核销记录数据
    const verificationData = await getContractVerificationData(
      contractNo,
      customerName,
    );
    const verificationItems = verificationData.verificationItems || [];
    const ratioConfig = verificationData.ratioConfig || {};

    // 使用真实核销数据计算款项详情
    const paymentDetails = calculatePaymentDetails(
      record,
      verificationItems,
      ratioConfig,
    );

    return paymentDetails;
  } catch (error) {
    // 出错时使用兜底逻辑：基于客户付款比例配置的简化计算
    const contractAmount = parseFloat(
      record.contractAmount || record.contract_amount || 0,
    );
    const paidAmount = parseFloat(record.paidAmount || record.paid_amount || 0);
    const customerName = record.customerName;

    if (contractAmount <= 0) {
      return [];
    }

    try {
      // 获取客户付款比例配置
      const ratiosConfig = await getCustomerPaymentRatios(
        customerName,
        contractNo,
      );

      // 构建比例对象
      const ratios = {
        prepayment: ratiosConfig.prepayment_ratio, // 预付款
        material: ratiosConfig.material_ratio, // 备料款
        arrival: ratiosConfig.arrival_ratio, // 到货款
        acceptance: ratiosConfig.acceptance_ratio, // 验收款
        warranty: ratiosConfig.warranty_ratio, // 质保款
      };

      // 计算各款项预期金额
      const expectedAmounts = {};
      Object.keys(ratios).forEach((type) => {
        expectedAmounts[type] =
          Math.round(((contractAmount * ratios[type]) / 100) * 100) / 100;
      });

      // 根据付款状态和已付金额计算已核销金额
      // 这里使用一个简化的分配逻辑：按优先级分配
      let remainingPaid = paidAmount;
      const verifiedAmounts = {
        prepayment: 0,
        material: 0,
        arrival: 0,
        acceptance: 0,
        warranty: 0,
      };

      // 按优先级分配已付金额
      const allocationOrder = [
        "prepayment",
        "material",
        "arrival",
        "acceptance",
        "warranty",
      ];

      for (const type of allocationOrder) {
        if (remainingPaid > 0) {
          verifiedAmounts[type] = Math.min(
            remainingPaid,
            expectedAmounts[type],
          );
          remainingPaid -= verifiedAmounts[type];
        }
      }

      // 定义款项类型
      const paymentTypes = [
        { type: "prepayment", typeName: "预付款", priority: 1 },
        { type: "material", typeName: "备料款", priority: 2 },
        { type: "arrival", typeName: "到货款", priority: 3 },
        { type: "acceptance", typeName: "验收款", priority: 4 },
        { type: "warranty", typeName: "质保款", priority: 5 },
      ];

      const result = paymentTypes.map(({ type, typeName, priority }) => {
        const expectedAmount = expectedAmounts[type];
        const verifiedAmount = verifiedAmounts[type];
        const remainingAmount = Math.max(
          0,
          Math.round((expectedAmount - verifiedAmount) * 100) / 100,
        );
        const progressPercent =
          expectedAmount > 0
            ? Math.min(100, Math.round((verifiedAmount / expectedAmount) * 100))
            : 0;

        return {
          type,
          typeName,
          priority,
          expectedAmount,
          verifiedAmount,
          remainingAmount,
          progressPercent,
          ratioPercent: ratios[type],
        };
      });

      return result;
    } catch (innerError) {
      return [];
    }
  }
};

/**
 * 处理表格行展开事件
 * @param {boolean} expanded - 是否展开
 * @param {Object} record - 当前行数据
 */
const handleExpand = async (expanded, record) => {
  if (expanded) {
    // 设置加载状态
    expandLoading.value[record.id] = true;

    try {
      // 计算款项核销详情（异步）
      const paymentDetails = await calculatePaymentDetailsForDisplay(record);

      // 检查计算结果的有效性
      let dataToStore;
      if (
        !paymentDetails ||
        !Array.isArray(paymentDetails) ||
        paymentDetails.length === 0
      ) {
        // 使用默认数据填充
        dataToStore = [
          {
            contractNo: record.contractNo || "无合同编号",
            contractAmount: record.contractAmount || 0,
            expectedAmount: record.receivableAmount || 0,
            verifiedAmount: record.paidAmount || 0,
            unverifiedAmount:
              (record.receivableAmount || 0) - (record.paidAmount || 0),
            verificationProgress:
              record.paidAmount && record.receivableAmount
                ? ((record.paidAmount / record.receivableAmount) * 100).toFixed(
                    2,
                  )
                : "0.00",
          },
        ];
      } else {
        // 缓存计算结果
        dataToStore = paymentDetails;
      }

      // 使用响应式方式更新数据 - 创建新对象确保响应式更新
      expandedRowData.value = {
        ...expandedRowData.value,
        [record.id]: dataToStore,
      };

      // 更新展开行keys
      if (!expandedRowKeys.value.includes(record.id)) {
        expandedRowKeys.value.push(record.id);
      }

      // 清除加载状态（异步操作完成）
      expandLoading.value[record.id] = false;
    } catch (error) {
      message.error("加载款项核销详情失败");

      // 错误时也要设置默认数据
      const errorData = [
        {
          contractNo: record.contractNo || "无合同编号",
          contractAmount: record.contractAmount || 0,
          expectedAmount: 0,
          verifiedAmount: 0,
          unverifiedAmount: 0,
          verificationProgress: "0.00",
        },
      ];

      // 使用响应式方式更新数据
      expandedRowData.value = {
        ...expandedRowData.value,
        [record.id]: errorData,
      };

      // 清除加载状态
      expandLoading.value[record.id] = false;
    }
  } else {
    // 收起时清除缓存
    const newExpandedRowData = { ...expandedRowData.value };
    delete newExpandedRowData[record.id];
    expandedRowData.value = newExpandedRowData;

    expandedRowKeys.value = expandedRowKeys.value.filter(
      (key) => key !== record.id,
    );
  }
};

/**
 * 加载应收账款列表数据
 * 使用store的方法来加载数据
 */
const loadReceivableList = async () => {
  try {
    loading.value = true;

    // 构建查询参数
    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
    };

    // 如果有搜索条件，再添加
    if (searchForm.customerName) {
      params.search = searchForm.customerName;
    }

    // 使用store的方法加载数据
    const response = await receivableStore.loadReceivableList(params);

    // 更新分页信息
    if (response) {
      pagination.value.total =
        response.count || receivableStore.receivableList.length;
    }
  } catch (error) {
    message.error(
      error.response?.data?.message || "获取应收账款列表失败，请重试",
    );
    pagination.value.total = 0;
  } finally {
    loading.value = false;
  }
};

/**
 * 加载统计数据
 * 使用store的方法来加载统计数据
 */
const loadStatistics = async () => {
  try {
    // 使用store的方法加载统计数据
    await receivableStore.loadStatistics();
  } catch (error) {
    // 只有在非401错误时才显示错误消息
    if (error.response?.status !== 401) {
      message.error(
        error.response?.data?.message || "获取统计数据失败，请重试",
      );
    }
  }
};

/**
 * 处理搜索（API版本）
 */
const handleSearchWithAPI = async () => {
  pagination.value.current = 1;
  await loadReceivableList();
};

/**
 * 处理表格变化（API版本）
 */
const handleTableChangeWithAPI = async (paginationConfig) => {
  pagination.value.current = paginationConfig.current;
  pagination.value.pageSize = paginationConfig.pageSize;
  await loadReceivableList();
};

/**
 * 打开账期设置模态框
 * @param {Object} record 当前行记录
 */
const openDueDateModal = (record) => {
  currentDueDateRecord.value = record;
  // 预填已有到期日期
  dueDateForm.dueDate = record.dueDate ? dayjs(record.dueDate) : null;
  dueDateModalVisible.value = true;
};

/**
 * 确认账期设置
 * 将选择的到期日期写入后端，并刷新列表
 */
const handleDueDateOk = async () => {
  if (!currentDueDateRecord.value) {
    return;
  }
  if (!dueDateForm.dueDate) {
    message.warning("请选择到期日期");
    return;
  }
  try {
    dueDateLoading.value = true;
    const id = currentDueDateRecord.value.id;
    const formattedDate = dayjs(dueDateForm.dueDate).format("YYYY-MM-DD");
    // 修复参数：updateReceivable需要(id, data)
    await updateReceivable(id, { due_date: formattedDate });
    message.success("账期设置已保存");
    dueDateModalVisible.value = false;
    currentDueDateRecord.value = null;
    // 保存成功后刷新列表
    await loadReceivableList();
  } catch (error) {
    message.error(error.response?.data?.message || "保存账期失败，请重试");
  } finally {
    dueDateLoading.value = false;
  }
};

/**
 * 取消账期设置
 */
const handleDueDateCancel = () => {
  dueDateModalVisible.value = false;
  currentDueDateRecord.value = null;
};

// 监控数据变化
watch(
  () => receivableStore.receivableList,
  (newList) => {
    // 数据变化时的处理逻辑
  },
  { immediate: true },
);

watch(
  () => filteredReceivableAmounts.value,
  (newFiltered) => {
    // 过滤数据变化时的处理逻辑
  },
  { immediate: true },
);

// 页面加载时初始化数据
onMounted(async () => {
  // 使用store的refreshAllData方法一次性加载所有数据
  await receivableStore.refreshAllData({
    page: pagination.value.current,
    page_size: pagination.value.pageSize,
  });

  // 更新分页信息
  pagination.value.total = receivableStore.receivableList.length;
});

/**
 * 处理导出操作
 * 打开导出配置模态框
 */
const handleExport = () => {
  exportModalVisible.value = true;
};

/**
 * 导出选中的记录
 * 直接导出当前选中的应收账款记录
 */
const exportSelectedRecords = () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请先选择要导出的记录");
    return;
  }

  // 设置导出类型为选中记录
  exportForm.exportType = "selected";
  exportModalVisible.value = true;
};

/**
 * 清空选择
 * 清空当前选中的记录
 */
const clearSelection = () => {
  selectedRowKeys.value = [];
  selectedRows.value = [];
  message.success("已清空选择");
};

/**
 * 执行导出操作
 * 根据配置导出应收账款数据
 */
const performExport = async () => {
  try {
    exportLoading.value = true;

    // 获取要导出的数据
    let dataToExport = [];

    if (exportForm.exportType === "all") {
      // 导出全部数据
      dataToExport = filteredReceivableAmounts.value;
    } else if (exportForm.exportType === "selected") {
      // 导出选中数据
      dataToExport = selectedRows.value;
    } else if (exportForm.exportType === "filtered") {
      // 导出筛选后的数据
      dataToExport = filteredReceivableAmounts.value;
    }

    if (dataToExport.length === 0) {
      message.warning("没有可导出的数据");
      return;
    }

    // 根据选择的字段过滤数据
    const exportData = dataToExport.map((record) => {
      const row = {};

      if (exportForm.customFields.includes("customerName")) {
        row["客户名称"] = record.customerName || "";
      }
      if (exportForm.customFields.includes("contractNumber")) {
        row["合同编号"] = record.contractNumber || "";
      }
      if (exportForm.customFields.includes("contractAmount")) {
        row["合同金额"] = record.contractAmount || 0;
      }
      if (exportForm.customFields.includes("receivableAmount")) {
        row["应收金额"] = record.receivableAmount || 0;
      }
      if (exportForm.customFields.includes("paidAmount")) {
        row["已付金额"] = record.paidAmount || 0;
      }
      if (exportForm.customFields.includes("dueDate")) {
        row["到期日期"] = record.dueDate || "";
      }
      if (exportForm.customFields.includes("paymentStatus")) {
        row["付款状态"] = record.paymentStatus || "";
      }
      if (exportForm.customFields.includes("receivableType")) {
        row["应收类型"] = record.receivableType || "";
      }

      return row;
    });

    // 如果包含详情，添加款项核销详情
    if (exportForm.includeDetails) {
      for (let i = 0; i < exportData.length; i++) {
        const record = dataToExport[i];
        try {
          const paymentDetails =
            await calculatePaymentDetailsForDisplay(record);
          if (paymentDetails && paymentDetails.length > 0) {
            paymentDetails.forEach((detail, index) => {
              exportData[i][`${detail.typeName}_预期金额`] =
                detail.expectedAmount || 0;
              exportData[i][`${detail.typeName}_已核销金额`] =
                detail.verifiedAmount || 0;
              exportData[i][`${detail.typeName}_未核销金额`] =
                detail.remainingAmount || 0;
              exportData[i][`${detail.typeName}_核销进度`] =
                `${detail.progressPercent || 0}%`;
            });
          }
        } catch (error) {}
      }
    }

    // 根据格式导出
    if (exportForm.exportFormat === "xlsx") {
      exportToExcel(exportData);
    } else if (exportForm.exportFormat === "csv") {
      exportToCSV(exportData);
    }

    message.success(`成功导出 ${exportData.length} 条记录`);
    exportModalVisible.value = false;
  } catch (error) {
    message.error("导出失败，请重试");
  } finally {
    exportLoading.value = false;
  }
};

/**
 * 导出为Excel文件
 * @param {Array} data - 要导出的数据
 */
const exportToExcel = (data) => {
  try {
    // 创建工作簿
    const wb = XLSX.utils.book_new();

    // 创建工作表
    const ws = XLSX.utils.json_to_sheet(data);

    // 设置列宽
    const colWidths = [];
    if (data.length > 0) {
      Object.keys(data[0]).forEach((key) => {
        const maxLength = Math.max(
          key.length,
          ...data.map((row) => String(row[key] || "").length),
        );
        colWidths.push({ wch: Math.min(maxLength + 2, 30) });
      });
    }
    ws["!cols"] = colWidths;

    // 添加工作表到工作簿
    XLSX.utils.book_append_sheet(wb, ws, "应收账款");

    // 生成文件名
    const fileName = `应收账款_${dayjs().format("YYYY-MM-DD_HH-mm-ss")}.xlsx`;

    // 导出文件
    XLSX.writeFile(wb, fileName);
  } catch (error) {
    throw new Error("Excel导出失败");
  }
};

/**
 * 导出为CSV文件
 * @param {Array} data - 要导出的数据
 */
const exportToCSV = (data) => {
  try {
    if (data.length === 0) {
      throw new Error("没有数据可导出");
    }

    // 获取表头
    const headers = Object.keys(data[0]);

    // 构建CSV内容
    let csvContent = "\uFEFF"; // 添加BOM以支持中文
    csvContent += headers.join(",") + "\n";

    // 添加数据行
    data.forEach((row) => {
      const values = headers.map((header) => {
        const value = row[header] || "";
        // 如果值包含逗号、引号或换行符，需要用引号包围并转义
        if (
          String(value).includes(",") ||
          String(value).includes('"') ||
          String(value).includes("\n")
        ) {
          return `"${String(value).replace(/"/g, '""')}"`;
        }
        return String(value);
      });
      csvContent += values.join(",") + "\n";
    });

    // 创建Blob对象
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });

    // 创建下载链接
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.setAttribute("href", url);
    link.setAttribute(
      "download",
      `应收账款_${dayjs().format("YYYY-MM-DD_HH-mm-ss")}.csv`,
    );
    link.style.visibility = "hidden";

    // 触发下载
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    // 清理URL对象
    URL.revokeObjectURL(url);
  } catch (error) {
    throw new Error("CSV导出失败");
  }
};

/**
 * 取消导出操作
 */
const cancelExport = () => {
  exportModalVisible.value = false;
  // 重置导出表单
  Object.assign(exportForm, {
    exportType: "all",
    exportFormat: "xlsx",
    includeDetails: false,
    dateRange: null,
    customFields: [
      "customerName",
      "contractNumber",
      "contractAmount",
      "receivableAmount",
      "paidAmount",
      "dueDate",
      "paymentStatus",
    ],
  });
};

/**
 * 处理表格行选择变化
 * @param {Array} selectedRowKeys - 选中的行键
 * @param {Array} selectedRows - 选中的行数据
 */
const handleRowSelectionChange = (selectedRowKeys, selectedRows) => {
  selectedRowKeys.value = selectedRowKeys;
  selectedRows.value = selectedRows;
};
</script>

<style scoped lang="scss">
.amount-text {
  font-weight: 600;
  color: #1890ff;
}

.amount-red {
  color: #ff4d4f;
  font-weight: 600;
}

.amount-green {
  color: #52c41a;
  font-weight: 600;
}

.mb-4 {
  margin-bottom: 16px;
}

/* 页面整体布局优化 */
.receivable-amount-page {
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
}

/* 筛选区域优化 */
.filter-form {
  background: #ffffff;
  padding: 16px;
  border-radius: 8px;
}

.filter-form .ant-form-item {
  margin-bottom: 16px;
}

.filter-form .ant-btn {
  border-radius: 6px;
  font-weight: 500;
}

.full-width-picker {
  width: 240px;
}

/* 统计卡片样式 */
.statistics-row {
  margin-bottom: 16px;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}

.statistic-card {
  text-align: center;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
  margin-bottom: 16px;
}

.statistic-label {
  font-size: 16px;
  color: #666;
  margin-bottom: 8px;
  display: block;
}

.statistic-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

/* 详情模态框样式 */
.detail-modal-content {
  padding: 16px;
}

.detail-section {
  margin-bottom: 24px;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
}

.section-title {
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #1890ff;
}

/* 展开行样式 */
.expanded-content {
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
  margin: 8px 0;
}

.payment-details {
  background: #ffffff;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.payment-detail-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.payment-detail-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.payment-type {
  font-size: 16px;
  font-weight: 600;
  color: #1890ff;
  margin-bottom: 12px;
  text-align: center;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}

.payment-amounts {
  .amount-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;

    .label {
      font-size: 14px;
      color: #666;
      font-weight: 500;
    }

    .amount {
      font-size: 14px;
      font-weight: 600;

      &.expected {
        color: #1890ff;
      }

      &.verified {
        color: #52c41a;
      }

      &.remaining {
        color: #faad14;

        &.overdue {
          color: #ff4d4f;
        }
      }
    }
  }

  .progress-row {
    margin-top: 12px;
    padding-top: 8px;
    border-top: 1px solid #f0f0f0;
  }
}

.loading-placeholder {
  text-align: center;
  padding: 40px 0;
}

.title-text {
  font-size: 16px;
  font-weight: 600;
  color: #1890ff;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.detail-grid-full {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

.detail-item {
  display: flex;
  align-items: center;
}

.detail-label {
  font-weight: 600;
  color: #666;
  min-width: 100px;
  margin-right: 8px;
}

.detail-value {
  color: #333;
  flex: 1;
}

.remark-text {
  line-height: 1.6;
  color: #666;
  background: #fff;
  padding: 12px;
  border-radius: 4px;
  border: 1px solid #e8e8e8;
}
</style>
