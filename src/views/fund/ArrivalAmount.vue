<template>
  <div class="arrival-amount-page" :style="{ background: 'transparent' }">
    <a-card :style="moduleCardStyle" class="mb-4">
      <a-row :gutter="16" align="middle" class="filter-form">
        <a-col flex="auto">
          <a-space wrap class="centered-search-form">
            <a-input
              v-model:value="searchForm.customerName"
              placeholder="请输入客户名称"
              style="width: 180px"
            />
            <a-range-picker
              v-model:value="searchForm.arrivalDateRange"
              :placeholder="['开始日期', '结束日期']"
              class="full-width-picker"
              format="YYYY-MM-DD"
            />
            <div class="form-item-wrapper">
              <a-form-item
                name="arrivalType"
                label="到款类型"
                class="centered-form-item"
              >
                <a-select
                  v-model:value="searchForm.arrivalType"
                  placeholder="到款类型"
                  style="width: 120px"
                  allowClear
                >
                  <a-select-option value="">全部</a-select-option>
                  <a-select-option value="arrival">到货款</a-select-option>
                  <a-select-option value="prepayment">预付款</a-select-option>
                  <a-select-option value="acceptance">验收款</a-select-option>
                  <a-select-option value="warranty">质保款</a-select-option>
                  <a-select-option value="deposit">定金</a-select-option>
                  <a-select-option value="balance">尾款</a-select-option>
                  <a-select-option value="other">其他</a-select-option>
                </a-select>
              </a-form-item>
            </div>
            <div class="form-item-wrapper">
              <a-form-item label="核销状态" class="centered-form-item">
                <a-select
                  v-model:value="searchForm.verificationStatus"
                  placeholder="核销状态"
                  style="width: 120px"
                  allowClear
                >
                  <a-select-option value="">全部</a-select-option>
                  <a-select-option value="待核销">待核销</a-select-option>
                  <a-select-option value="部分核销">部分核销</a-select-option>
                  <a-select-option value="已核销">已核销</a-select-option>
                </a-select>
              </a-form-item>
            </div>
          </a-space>
        </a-col>
        <a-col>
          <a-space align="center">
            <a-button type="primary" @click="handleSearchWithAPI">
              查询
            </a-button>
            <a-button @click="handleReset" :loading="tableLoading">
              重置
            </a-button>
          </a-space>
        </a-col>
      </a-row>
    </a-card>

    <a-row
      :gutter="16"
      class="statistics-row"
      justify="space-around"
      align="middle"
    >
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">到款总金额</span>
          <span class="statistic-value">{{
            statisticsData.totalAmount.toFixed(2)
          }}</span>
        </a-card>
      </a-col>
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">未核销金额</span>
          <span class="statistic-value">{{
            statisticsData.pendingAmount.toFixed(2)
          }}</span>
        </a-card>
      </a-col>
      <a-col :span="8">
        <a-card class="statistic-card">
          <span class="statistic-label">应收账款总金额</span>
          <span class="statistic-value">{{
            statisticsData.receivableAmount.toFixed(2)
          }}</span>
        </a-card>
      </a-col>
    </a-row>

    <!-- 数据列表区 -->
    <a-card :style="moduleCardStyle">
      <a-table
        :dataSource="filteredArrivalAmounts"
        :columns="columns"
        :loading="loading || tableLoading"
        :pagination="pagination"
        :scroll="{ x: 'max-content' }"
        @change="handleTableChangeWithAPI"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'id'">
            {{ record.id }}
          </template>
          <template v-if="column.key === 'customerName'">
            {{ record.customerName }}
          </template>
          <template v-if="column.key === 'arrivalType'">
            <a-tag color="blue">{{
              convertArrivalTypeToChina(record.arrivalType)
            }}</a-tag>
          </template>
          <template v-if="column.key === 'arrivalAmount'">
            {{ record.arrivalAmount }}
          </template>
          <template v-if="column.key === 'arrivalDate'">
            {{ record.arrivalDate }}
          </template>
          <template v-if="column.key === 'verificationStatus'">
            <a-tag
              :color="
                record.verificationStatus === '已核销'
                  ? 'green'
                  : record.verificationStatus === '部分核销'
                    ? 'orange'
                    : 'red'
              "
            >
              {{ record.verificationStatus }}
            </a-tag>
          </template>
          <template v-if="column.key === 'action'">
            <a-space :size="8">
              <a-button
                type="primary"
                size="small"
                @click="handleVerification(record)"
              >
                <template #icon><CheckCircleOutlined /></template>
                核销
              </a-button>
              <a-button
                type="primary"
                size="small"
                class="ratio-config-btn"
                @click="handleRatioAdjustment(record)"
              >
                <template #icon><SettingOutlined /></template>
                比例配置
              </a-button>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>
    <!-- 新增/编辑到款金额模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑到款金额' : '新增到款金额'"
      :confirm-loading="modalLoading"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
      width="100vw"
      :style="{ maxWidth: '1000px', padding: '20px' }"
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
            <a-form-item name="arrivalDate" label="到款日期">
              <a-date-picker
                v-model:value="formData.arrivalDate"
                placeholder="请选择到款日期"
                style="width: 100%"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="arrivalAmount" label="到款金额">
              <a-input-number
                v-model:value="formData.arrivalAmount"
                placeholder="请输入到款金额"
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
            <a-form-item name="arrivalType" label="到款类型">
              <a-select
                v-model:value="formData.arrivalType"
                placeholder="请选择到款类型"
              >
                <a-select-option value="arrival">到货款</a-select-option>
                <a-select-option value="prepayment">预付款</a-select-option>
                <a-select-option value="acceptance">验收款</a-select-option>
                <a-select-option value="warranty">质保款</a-select-option>
                <a-select-option value="deposit">定金</a-select-option>
                <a-select-option value="balance">尾款</a-select-option>
                <a-select-option value="other">其他</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="arrivalType2" label="到款类型2">
              <a-input
                v-model:value="formData.arrivalType2"
                placeholder="请输入到款类型2"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="verificationStatus" label="核销状态">
              <a-select
                v-model:value="formData.verificationStatus"
                placeholder="请选择核销状态"
              >
                <a-select-option value="待核销">待核销</a-select-option>
                <a-select-option value="已核销">已核销</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
      </a-form>
    </a-modal>

    <!-- 比例调整模态框 -->
    <a-modal
      v-model:open="ratioAdjustmentModalVisible"
      title="编辑客户付款比例配置"
      width="800px"
      :footer="null"
      @cancel="handleRatioAdjustmentCancel"
    >
      <div class="ratio-adjustment-modal-content">
        <!-- 客户信息区域 -->
        <div class="customer-info-section">
          <div class="customer-name-display">
            <span class="label-text">客户名称：</span>
            <span class="value-text">{{ selectedRecord?.customerName }}</span>
            <a-tag :color="configStatusInfo.color" class="status-tag">
              {{ configStatusInfo.text }}
            </a-tag>
            <span class="last-update" v-if="currentConfigInfo.lastUpdate">
              最后更新：{{ currentConfigInfo.lastUpdate }}
            </span>
          </div>
        </div>

        <!-- 合同编号区域 -->
        <div class="contract-number-section">
          <a-form-item label="合同编号">
            <a-input
              v-model:value="ratioFormData.contractNumber"
              placeholder="不填则作为客户通用配置"
              style="width: 100%"
            />
          </a-form-item>
        </div>

        <!-- 付款比例配置表格 -->
        <div class="ratio-config-section">
          <h4>付款比例配置</h4>
          <a-table
            :columns="ratioColumns"
            :data-source="ratioConfigData"
            :pagination="false"
            size="small"
            bordered
            class="ratio-config-table"
          >
            <template #bodyCell="{ column, record, index }">
              <template v-if="column.key === 'paymentType'">
                <a-input
                  v-model:value="record.paymentType"
                  placeholder="付款类型"
                />
              </template>
              <template v-if="column.key === 'ratio'">
                <div class="ratio-input-group">
                  <a-button size="small" @click="decreaseRatio(index)"
                    >-</a-button
                  >
                  <a-input-number
                    v-model:value="record.ratio"
                    :min="0"
                    :max="100"
                    :precision="1"
                    style="width: 80px; margin: 0 4px"
                  />
                  <a-button size="small" @click="increaseRatio(index)"
                    >+</a-button
                  >
                </div>
              </template>
              <template v-if="column.key === 'description'">
                <a-input
                  v-model:value="record.description"
                  placeholder="说明"
                />
              </template>
            </template>
          </a-table>
        </div>

        <!-- 总比例显示 -->
        <div class="total-ratio-section">
          <div class="total-display">
            <span class="total-label">总比例：</span>
            <span
              class="total-value"
              :class="{
                'ratio-correct': totalRatio === 100,
                'ratio-error': totalRatio !== 100,
              }"
            >
              {{ totalRatio }}%
            </span>
            <span class="ratio-status" v-if="totalRatio === 100"
              >✓ 比例正确</span
            >
            <span class="ratio-status error" v-else>失效</span>
          </div>
        </div>

        <!-- 配置状态选择 -->
        <div class="config-status-section">
          <a-form-item label="配置状态">
            <a-radio-group v-model:value="ratioFormData.configStatus">
              <a-radio value="active">生效</a-radio>
              <a-radio value="inactive">失效</a-radio>
            </a-radio-group>
          </a-form-item>
        </div>

        <!-- 备注区域 -->
        <div class="notes-section">
          <a-form-item label="备注">
            <a-textarea
              v-model:value="ratioFormData.notes"
              :rows="3"
              placeholder="请输入备注信息"
            />
          </a-form-item>
        </div>

        <!-- 操作按钮 -->
        <div class="ratio-adjustment-actions">
          <a-space>
            <a-button @click="handleRatioAdjustmentCancel">取消</a-button>
            <a-button
              type="primary"
              :loading="ratioAdjustmentLoading"
              @click="handleRatioAdjustmentConfirm"
              >更新配置</a-button
            >
            <a-button
              :loading="ratioAdjustmentLoading"
              @click="handleRatioAdjustmentSave"
              >保存</a-button
            >
          </a-space>
        </div>
      </div>
    </a-modal>

    <!-- 新增/编辑到款金额模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑到款金额' : '新增到款金额'"
      :confirm-loading="modalLoading"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
      width="100vw"
      :style="{ maxWidth: '1000px', padding: '20px' }"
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
            <a-form-item name="arrivalDate" label="到款日期">
              <a-date-picker
                v-model:value="formData.arrivalDate"
                placeholder="请选择到款日期"
                style="width: 100%"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="arrivalAmount" label="到款金额">
              <a-input-number
                v-model:value="formData.arrivalAmount"
                placeholder="请输入到款金额"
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
            <a-form-item name="arrivalType" label="到款类型">
              <a-select
                v-model:value="formData.arrivalType"
                placeholder="请选择到款类型"
              >
                <a-select-option value="arrival">到货款</a-select-option>
                <a-select-option value="prepayment">预付款</a-select-option>
                <a-select-option value="acceptance">验收款</a-select-option>
                <a-select-option value="warranty">质保款</a-select-option>
                <a-select-option value="deposit">定金</a-select-option>
                <a-select-option value="balance">尾款</a-select-option>
                <a-select-option value="other">其他</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item name="arrivalType2" label="到款类型2">
              <a-input
                v-model:value="formData.arrivalType2"
                placeholder="请输入到款类型2"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item name="verificationStatus" label="核销状态">
              <a-select
                v-model:value="formData.verificationStatus"
                placeholder="请选择核销状态"
              >
                <a-select-option value="待核销">待核销</a-select-option>
                <a-select-option value="已核销">已核销</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
      </a-form>
    </a-modal>

    <!-- 比例调整模态框 -->
    <a-modal
      v-model:open="ratioAdjustmentModalVisible"
      title="编辑客户付款比例配置"
      width="800px"
      :footer="null"
      @cancel="handleRatioAdjustmentCancel"
    >
      <div class="ratio-adjustment-modal-content">
        <!-- 客户信息区域 -->
        <div class="customer-info-section">
          <div class="customer-name-display">
            <span class="label-text">客户名称：</span>
            <span class="value-text">{{ selectedRecord?.customerName }}</span>
            <a-tag :color="configStatusInfo.color" class="status-tag">
              {{ configStatusInfo.text }}
            </a-tag>
            <span class="last-update" v-if="currentConfigInfo.lastUpdate">
              最后更新：{{ currentConfigInfo.lastUpdate }}
            </span>
          </div>
        </div>

        <!-- 合同编号区域 -->
        <div class="contract-number-section">
          <a-form-item label="合同编号">
            <a-input
              v-model:value="ratioFormData.contractNumber"
              placeholder="不填则作为客户通用配置"
              style="width: 100%"
            />
          </a-form-item>
        </div>

        <!-- 付款比例配置表格 -->
        <div class="ratio-config-section">
          <h4>付款比例配置</h4>
          <a-table
            :columns="ratioColumns"
            :data-source="ratioConfigData"
            :pagination="false"
            size="small"
            bordered
            class="ratio-config-table"
          >
            <template #bodyCell="{ column, record, index }">
              <template v-if="column.key === 'paymentType'">
                <a-input
                  v-model:value="record.paymentType"
                  placeholder="付款类型"
                />
              </template>
              <template v-if="column.key === 'ratio'">
                <div class="ratio-input-group">
                  <a-button size="small" @click="decreaseRatio(index)"
                    >-</a-button
                  >
                  <a-input-number
                    v-model:value="record.ratio"
                    :min="0"
                    :max="100"
                    :precision="1"
                    style="width: 80px; margin: 0 4px"
                  />
                  <a-button size="small" @click="increaseRatio(index)"
                    >+</a-button
                  >
                </div>
              </template>
              <template v-if="column.key === 'description'">
                <a-input
                  v-model:value="record.description"
                  placeholder="说明"
                />
              </template>
            </template>
          </a-table>
        </div>

        <!-- 总比例显示 -->
        <div class="total-ratio-section">
          <div class="total-display">
            <span class="total-label">总比例：</span>
            <span
              class="total-value"
              :class="{
                'ratio-correct': totalRatio === 100,
                'ratio-error': totalRatio !== 100,
              }"
            >
              {{ totalRatio }}%
            </span>
            <span class="ratio-status" v-if="totalRatio === 100"
              >✓ 比例正确</span
            >
            <span class="ratio-status error" v-else>失效</span>
          </div>
        </div>

        <!-- 配置状态选择 -->
        <div class="config-status-section">
          <a-form-item label="配置状态">
            <a-radio-group v-model:value="ratioFormData.configStatus">
              <a-radio value="active">生效</a-radio>
              <a-radio value="inactive">失效</a-radio>
            </a-radio-group>
          </a-form-item>
        </div>

        <!-- 备注区域 -->
        <div class="notes-section">
          <a-form-item label="备注">
            <a-textarea
              v-model:value="ratioFormData.notes"
              :rows="3"
              placeholder="请输入备注信息"
            />
          </a-form-item>
        </div>

        <!-- 操作按钮 -->
        <div class="ratio-adjustment-actions">
          <a-space>
            <a-button @click="handleRatioAdjustmentCancel">取消</a-button>
            <a-button
              type="primary"
              :loading="ratioAdjustmentLoading"
              @click="handleRatioAdjustmentConfirm"
              >更新并激活</a-button
            >
            <a-button
              :loading="ratioAdjustmentLoading"
              @click="handleRatioAdjustmentSave"
              >保存</a-button
            >
          </a-space>
        </div>
      </div>
    </a-modal>

    <!-- 核销模态框 -->
    <a-modal
      v-model:open="verificationModalVisible"
      title="到款金额核销"
      width="900px"
      :footer="null"
      @cancel="handleVerificationCancel"
    >
      <div class="verification-modal-content">
        <!-- 客户信息区域 -->
        <div class="customer-section">
          <div class="customer-name">
            <span class="label">客户名称：</span>
            <span class="value">{{ selectedRecord?.customerName }}</span>
          </div>
        </div>

        <!-- 合同信息区域 -->
        <div class="contract-section">
          <!-- 合同信息选择器独占一行 -->
          <a-row :gutter="16">
            <a-col :span="24">
              <div class="info-item">
                <span class="label">合同信息：</span>
                <a-select
                  v-model:value="verificationFormData.contractId"
                  placeholder="请选择关联合同"
                  style="width: 100%"
                  :loading="contractLoading"
                  @change="handleContractChange"
                  allowClear
                >
                  <a-select-option
                    v-for="contract in contractList"
                    :key="contract.value"
                    :value="contract.value"
                  >
                    {{ contract.label }}
                  </a-select-option>
                </a-select>
              </div>
            </a-col>
          </a-row>

          <!-- 第二行：合同总金额、合同名称、核销类型 -->
          <a-row :gutter="16" style="margin-top: 12px">
            <a-col :span="8">
              <div class="info-item">
                <span class="label">合同总金额：</span>
                <span class="value">{{
                  selectedContractInfo.htjehs
                    ? parseFloat(selectedContractInfo.htjehs).toLocaleString(
                        "zh-CN",
                        {
                          minimumFractionDigits: 2,
                          maximumFractionDigits: 2,
                        },
                      )
                    : "--"
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">合同名称：</span>
                <span class="value">{{
                  selectedContractInfo.htmc || "--"
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">核销类型：</span>
                <a-select
                  v-model:value="verificationFormData.verificationType"
                  style="width: 100%"
                >
                  <a-select-option value="到货款">到货款</a-select-option>
                  <a-select-option value="预付款">预付款</a-select-option>
                  <a-select-option value="验收款">验收款</a-select-option>
                  <a-select-option value="质保款">质保款</a-select-option>
                </a-select>
              </div>
            </a-col>
          </a-row>
          <!-- 第三行：合同编号、到款总金额、签订日期 -->
          <a-row :gutter="16" style="margin-top: 12px">
            <a-col :span="8">
              <div class="info-item">
                <span class="label">合同编号：</span>
                <span class="value">{{
                  selectedContractInfo.value || "--"
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">到款总金额：</span>
                <span class="value">{{
                  formatNumber(verificationStatusData.totalAmount)
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">签订日期：</span>
                <span class="value">{{
                  formatContractDate(selectedContractInfo.qyrq)
                }}</span>
              </div>
            </a-col>
          </a-row>
          <!-- 第四行：合同状态、已核销金额、剩余可核销金额 -->
          <a-row :gutter="16" style="margin-top: 12px">
            <a-col :span="8">
              <div class="info-item">
                <span class="label">合同状态：</span>
                <span class="value">
                  <a-tag
                    :color="getContractStatusColor(selectedContractInfo.htzt)"
                  >
                    {{ getContractStatusText(selectedContractInfo.htzt) }}
                  </a-tag>
                </span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">已核销金额：</span>
                <span class="value">{{
                  formatNumber(verificationStatusData.verifiedAmount)
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">剩余可核销金额：</span>
                <span class="value highlight">{{
                  formatNumber(verificationStatusData.remainingAmount)
                }}</span>
              </div>
            </a-col>
          </a-row>
        </div>

        <!-- 发货批次信息表格 -->
        <div class="batch-section">
          <h4>发货批次信息</h4>
          <a-table
            :columns="batchColumns"
            :data-source="batchData"
            :pagination="false"
            size="small"
            bordered
            :defaultExpandAllRows="true"
          >
            <template #bodyCell="{ column, record }">
              <template v-if="column.key === 'operation'">
                <template v-if="record.isSummary">
                  <a-button
                    type="primary"
                    size="small"
                    :disabled="
                      batchSummaryRemainingValue <= 0 ||
                      (selectedBatch && selectedBatch.isSummary)
                    "
                    @click="handleBatchSummaryVerification"
                  >
                    汇总核销
                  </a-button>
                </template>
                <template v-else>
                  <a-button
                    type="primary"
                    size="small"
                    :loading="
                      batchVerificationLoading[record.batchNumber] || false
                    "
                    :disabled="
                      isRecordFullyVerified(record) ||
                      (selectedBatch && selectedBatch.isSummary)
                    "
                    @click="handleBatchVerification(record)"
                  >
                    {{
                      isRecordFullyVerified(record) ||
                      (selectedBatch && selectedBatch.isSummary)
                        ? "已核销"
                        : "核销"
                    }}
                  </a-button>
                </template>
              </template>
            </template>
          </a-table>
        </div>

        <!-- 核销信息表单 -->
        <div class="verification-form-section">
          <h4>核销信息</h4>
          <a-form
            ref="verificationFormRef"
            :model="verificationFormData"
            :rules="verificationFormRules"
            layout="vertical"
          >
            <a-row :gutter="16">
              <a-col :span="24">
                <a-form-item label="核销方式" name="verificationMethod">
                  <a-radio-group
                    v-model:value="verificationFormData.verificationMethod"
                  >
                    <a-radio value="手动核销">手动核销</a-radio>
                    <a-radio
                      value="按比例核销"
                      :disabled="!currentConfigInfo.isActive"
                    >
                      按比例核销
                      <span
                        v-if="!currentConfigInfo.isActive"
                        style="color: #999; font-size: 12px"
                      >
                        （比例配置未启用）
                      </span>
                    </a-radio>
                  </a-radio-group>
                  <div
                    v-if="!currentConfigInfo.isActive"
                    style="margin-top: 8px; color: #faad14; font-size: 12px"
                  >
                    <ExclamationCircleOutlined style="margin-right: 4px" />
                    当前客户没有启用的付款比例配置，无法使用按比例核销功能。
                    <a @click="openRatioConfigModal" style="color: #1890ff"
                      >去设置</a
                    >
                  </div>
                </a-form-item>
              </a-col>
            </a-row>

            <!-- 手动核销模式 -->
            <div
              v-if="verificationFormData.verificationMethod === '手动核销'"
              class="manual-verification-section"
            >
              <!-- 核销日期和总金额显示 -->
              <a-row :gutter="16" style="margin-bottom: 16px">
                <a-col :span="12">
                  <a-form-item label="核销日期" name="verificationDate">
                    <a-date-picker
                      v-model:value="verificationFormData.verificationDate"
                      style="width: 100%"
                      placeholder="请选择核销日期"
                      :disabled-date="disabledDate"
                    />
                  </a-form-item>
                </a-col>
                <a-col :span="12">
                  <div class="total-amount-display">
                    <span class="label">本次核销总金额：</span>
                    <span class="amount">{{
                      formatNumber(getTotalVerificationAmount())
                    }}</span>
                    <div class="amount-hint">
                      剩余可核销：{{
                        formatNumber(verificationStatusData.remainingAmount)
                      }}
                    </div>
                  </div>
                </a-col>
              </a-row>

              <!-- 核销明细项表格 -->
              <div class="verification-items-section">
                <div class="section-header">
                  <h4>核销明细</h4>
                  <a-button
                    type="primary"
                    size="small"
                    @click="addVerificationItem"
                    :disabled="
                      verificationFormData.verificationItems.length >= 5
                    "
                  >
                    <PlusOutlined /> 添加明细
                  </a-button>
                </div>

                <a-table
                  :dataSource="verificationFormData.verificationItems"
                  :columns="verificationItemColumns"
                  :pagination="false"
                  size="small"
                  bordered
                >
                  <template #bodyCell="{ column, record, index }">
                    <template v-if="column.key === 'writeoffType'">
                      <a-select
                        v-model:value="record.writeoffType"
                        style="width: 100%"
                        @change="validateVerificationItems"
                      >
                        <a-select-option value="预付款">预付款</a-select-option>
                        <a-select-option value="到货款">到货款</a-select-option>
                        <a-select-option value="备料款">备料款</a-select-option>
                        <a-select-option value="验收款">验收款</a-select-option>
                        <a-select-option value="质保款">质保款</a-select-option>
                      </a-select>
                    </template>
                    <template v-else-if="column.key === 'amount'">
                      <a-input-number
                        v-model:value="record.amount"
                        :min="0"
                        :precision="2"
                        style="width: 100%"
                        placeholder="请输入金额"
                        @change="validateVerificationItems"
                      />
                    </template>
                    <template v-else-if="column.key === 'description'">
                      <a-input
                        v-model:value="record.description"
                        placeholder="请输入说明"
                      />
                    </template>
                    <template v-else-if="column.key === 'operation'">
                      <a-button
                        type="link"
                        danger
                        size="small"
                        @click="removeVerificationItem(index)"
                        :disabled="
                          verificationFormData.verificationItems.length <= 1
                        "
                      >
                        删除
                      </a-button>
                    </template>
                  </template>
                </a-table>
              </div>

              <!-- 核销说明 -->
              <a-row style="margin-top: 16px">
                <a-col :span="24">
                  <a-form-item label="核销说明" name="verificationDescription">
                    <a-textarea
                      v-model:value="
                        verificationFormData.verificationDescription
                      "
                      :rows="3"
                      placeholder="请输入核销说明"
                    />
                  </a-form-item>
                </a-col>
              </a-row>
            </div>

            <!-- 按比例核销模式 -->
            <div
              v-if="verificationFormData.verificationMethod === '按比例核销'"
              class="ratio-verification-section"
            >
              <!-- 比例配置状态 -->
              <a-row :gutter="16" style="margin-bottom: 16px">
                <a-col :span="12">
                  <a-form-item label="比例配置状态" name="ratioConfigStatus">
                    <a-space>
                      <a-tag :color="configStatusInfo.color">
                        {{ configStatusInfo.text }}
                      </a-tag>
                      <a-button
                        type="link"
                        size="small"
                        @click="openRatioConfigModal"
                      >
                        编辑配置
                      </a-button>
                    </a-space>
                  </a-form-item>
                </a-col>
                <a-col :span="12">
                  <a-form-item label="核销日期" name="verificationDate">
                    <a-date-picker
                      v-model:value="verificationFormData.verificationDate"
                      style="width: 100%"
                      placeholder="请选择核销日期"
                      :disabled-date="disabledDate"
                    />
                  </a-form-item>
                </a-col>
              </a-row>

              <!-- 客户付款比例配置 -->
              <div
                v-if="currentConfigInfo.isActive"
                class="ratio-config-display"
              >
                <h4>客户付款比例配置</h4>
                <a-table
                  :columns="ratioColumns"
                  :data-source="ratioConfigData"
                  :pagination="false"
                  size="small"
                  bordered
                  class="ratio-config-table"
                >
                  <template #bodyCell="{ column, record }">
                    <template v-if="column.key === 'ratio'">
                      <div class="ratio-input-group">
                        <a-button
                          size="small"
                          @click="decreaseRatio(record)"
                          :disabled="record.ratio <= 0"
                        >
                          -
                        </a-button>
                        <a-input-number
                          v-model:value="record.ratio"
                          :min="0"
                          :max="100"
                          :precision="1"
                          :step="0.1"
                          style="width: 80px; margin: 0 4px"
                          size="small"
                        />
                        <a-button
                          size="small"
                          @click="increaseRatio(record)"
                          :disabled="record.ratio >= 100"
                        >
                          +
                        </a-button>
                      </div>
                    </template>
                  </template>
                </a-table>
              </div>

              <!-- 操作说明 -->
              <div class="operation-info-section">
                <a-alert
                  message="操作说明"
                  description="'保存'按钮将保存配置但不激活；'更新并激活'按钮将保存配置并立即激活。"
                  type="info"
                  show-icon
                  style="margin-bottom: 16px"
                />
              </div>

              <!-- 备注区域 -->
              <div class="remark-section">
                <a-textarea
                  v-model="currentConfigInfo.remark"
                  placeholder="请输入备注"
                  :auto-size="{ minRows: 3, maxRows: 6 }"
                />
              </div>

              <!-- 比例配置未启用提示 -->
              <div
                v-if="!currentConfigInfo.isActive"
                class="ratio-config-disabled-notice"
              >
                <a-alert
                  message="比例配置未启用"
                  description="当前客户的付款比例配置未启用，无法使用按比例核销功能。请先启用比例配置或选择手动核销。"
                  type="warning"
                  show-icon
                  :action="{
                    text: '去启用',
                    onClick: openRatioConfigModal,
                  }"
                />
              </div>

              <!-- 总比例显示 -->
              <div
                v-if="currentConfigInfo.isActive"
                class="total-ratio-section"
              >
                <div class="total-display">
                  <span class="total-label">总比例：</span>
                  <span
                    class="total-value"
                    :class="
                      totalRatio === 100 ? 'ratio-correct' : 'ratio-error'
                    "
                  >
                    {{ totalRatio.toFixed(1) }}%
                  </span>
                  <span v-if="totalRatio !== 100" class="ratio-status error">
                    (总比例必须为100%)
                  </span>
                </div>
              </div>

              <!-- 本次核销金额输入 -->
              <a-row :gutter="16">
                <a-col :span="12">
                  <a-form-item
                    label="本次核销金额"
                    name="currentVerificationAmount"
                  >
                    <a-input-number
                      v-model:value="
                        verificationFormData.currentVerificationAmount
                      "
                      :min="0"
                      :precision="2"
                      style="width: 100%"
                      placeholder="请输入本次核销金额"
                      @change="calculateRatioDetails"
                    />
                    <div class="amount-hint">
                      可核销金额参考:
                      {{ formatNumber(verificationStatusData.remainingAmount) }}
                    </div>
                  </a-form-item>
                </a-col>
                <a-col :span="12">
                  <a-button
                    type="primary"
                    @click="generateRatioDetails"
                    :disabled="
                      !verificationFormData.currentVerificationAmount ||
                      totalRatio !== 100
                    "
                    style="margin-top: 30px"
                  >
                    生成预览
                  </a-button>
                </a-col>
              </a-row>

              <!-- 按比例核销预览表格 -->
              <div
                v-if="ratioVerificationDetails.length > 0"
                class="ratio-preview-section"
                style="margin-top: 20px"
              >
                <div class="preview-header">
                  <span class="preview-title">按比例核销预览</span>
                  <a-tag color="green" style="margin-left: 8px">
                    合计金额:
                    {{
                      formatNumber(
                        verificationFormData.currentVerificationAmount,
                      )
                    }}
                  </a-tag>
                  <a-tag
                    v-if="selectedRatioItems.length > 0"
                    color="blue"
                    style="margin-left: 8px"
                  >
                    已选中: {{ selectedRatioItems.length }} /
                    {{ ratioVerificationDetails.length }} 项
                  </a-tag>
                </div>

                <a-table
                  :columns="ratioPreviewColumns"
                  :data-source="ratioVerificationDetails"
                  :pagination="false"
                  size="small"
                  bordered
                  class="ratio-preview-table"
                >
                  <template #bodyCell="{ column, record }">
                    <template v-if="column.key === 'selection'">
                      <a-checkbox
                        :checked="selectedRatioItems.includes(record.key)"
                        @change="
                          (e) => handleRatioItemSelect(record, e.target.checked)
                        "
                      />
                    </template>
                    <template v-if="column.key === 'paymentType'">
                      <span class="payment-type-text">{{
                        record.paymentType
                      }}</span>
                    </template>
                    <template v-if="column.key === 'ratio'">
                      <span class="ratio-text"
                        >{{ record.ratio.toFixed(1) }}%</span
                      >
                    </template>
                    <template v-if="column.key === 'plannedAmount'">
                      <span class="planned-amount">{{
                        formatNumber(record.amount)
                      }}</span>
                    </template>
                    <template v-if="column.key === 'actualAmount'">
                      <span class="actual-amount green-text">{{
                        formatNumber(record.amount)
                      }}</span>
                    </template>
                    <template v-if="column.key === 'description'">
                      <span class="description-text">{{
                        record.description
                      }}</span>
                    </template>
                  </template>
                </a-table>
              </div>

              <!-- 核销说明 -->
              <a-row>
                <a-col :span="24">
                  <a-form-item label="核销说明" name="verificationDescription">
                    <a-textarea
                      v-model:value="
                        verificationFormData.verificationDescription
                      "
                      :rows="3"
                      placeholder="请输入核销说明"
                    />
                  </a-form-item>
                </a-col>
              </a-row>
            </div>
          </a-form>
        </div>

        <!-- 核销明细列表 -->
        <div class="verification-details-section">
          <h4>核销明细</h4>

          <!-- 手动核销明细 -->
          <div
            v-if="verificationFormData.verificationMethod === '手动核销'"
            class="manual-details"
          >
            <div class="details-summary">
              <div class="summary-item">
                <span class="label">原始到款金额：</span>
                <span class="value">{{
                  formatNumber(verificationStatusData.totalAmount)
                }}</span>
              </div>
              <div class="summary-item">
                <span class="label">本次核销金额：</span>
                <span class="value highlight">{{
                  formatNumber(
                    verificationFormData.currentVerificationAmount || 0,
                  )
                }}</span>
              </div>
              <div class="summary-item">
                <span class="label">剩余未核销金额：</span>
                <span class="value">{{
                  formatNumber(
                    Math.max(
                      0,
                      verificationStatusData.remainingAmount -
                        (verificationFormData.currentVerificationAmount || 0),
                    ),
                  )
                }}</span>
              </div>
            </div>
          </div>

          <!-- 按比例核销明细 -->
          <div
            v-if="verificationFormData.verificationMethod === '按比例核销'"
            class="ratio-details"
          >
            <div class="details-summary">
              <div class="summary-item">
                <span class="label">原始到款金额：</span>
                <span class="value">{{
                  formatNumber(verificationStatusData.totalAmount)
                }}</span>
              </div>
              <div class="summary-item">
                <span class="label">本次核销金额：</span>
                <span class="value highlight">{{
                  formatNumber(
                    verificationFormData.currentVerificationAmount || 0,
                  )
                }}</span>
              </div>
              <div class="summary-item">
                <span class="label">剩余未核销金额：</span>
                <span class="value">{{
                  formatNumber(
                    Math.max(
                      0,
                      verificationStatusData.remainingAmount -
                        (verificationFormData.currentVerificationAmount || 0),
                    ),
                  )
                }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="verification-actions">
          <a-space>
            <a-button @click="handleVerificationCancel">取消</a-button>
            <a-button
              type="primary"
              :loading="verificationLoading"
              :disabled="verificationLoading"
              @click="handleVerificationConfirm"
              >确认</a-button
            >
          </a-space>
        </div>
      </div>
    </a-modal>

    <a-modal
      v-model:open="pendingBatchModalVisible"
      title="存在未核销批次，请先处理"
      width="900px"
      :footer="null"
      @cancel="pendingBatchModalVisible = false"
    >
      <a-table
        :columns="pendingBatchColumns"
        :data-source="pendingBatchList"
        :pagination="false"
        :scroll="{ x: 'max-content' }"
      />
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick, watch, h } from "vue";
import { message, Modal } from "ant-design-vue";
import dayjs from "dayjs";
import * as echarts from "echarts";
import { useUserStore } from "@/stores/user";
import { useReceivableStore } from "@/stores/receivable";
import {
  PlusOutlined,
  EditOutlined,
  CheckOutlined,
  PrinterOutlined,
  ReloadOutlined,
  CheckCircleOutlined,
  SettingOutlined,
} from "@ant-design/icons-vue";
import {
  getPaymentList,
  createPayment,
  updatePayment,
  deletePayment,
  createVerification,
  getVerificationList,
  reverseVerification,
  getFundStatistics,
  getCustomerContracts,
  getContractDetail,
  getContractDeliveries,
  getPaymentVerificationDetail,
  getCustomerPaymentRatios,
  getCustomerRatios,
  createCustomerPaymentRatio,
  updateCustomerPaymentRatio,
  activateCustomerPaymentRatio,
  deactivateCustomerPaymentRatio,
  getContractSettlements,
} from "@/api/fund";

/**
 * 到款金额管理页面组件
 * 实现到款金额的记录、查询、统计和报表功能
 */

// 初始化stores
const userStore = useUserStore();
const receivableStore = useReceivableStore();

/**
 * 转换到款类型为中文显示
 * @param {string} type - 英文类型值
 * @returns {string} 中文类型名称
 */
/**
 * 转换到款类型为中文显示
 * @param {string} type - 英文类型值
 * @returns {string} 中文类型名称
 */
const convertArrivalTypeToChina = (type) => {
  const typeMap = {
    prepayment: "预付款", // 预付款类型
    material: "备料款", // 备料款类型
    arrival: "到货款", // 到货款类型
    acceptance: "验收款", // 验收款类型
    warranty: "质保款", // 质保款类型
    advance: "预付款", // 兼容旧版本
    deposit: "定金", // 兼容旧版本
    balance: "尾款", // 兼容旧版本
    other: "其他", // 其他类型
  };
  return typeMap[type] || type || "其他";
};

/**
 * 转换到款状态为中文显示
 * @param {string} status - 英文状态值
 * @returns {string} 中文状态名称
 */
const convertVerificationStatusToChina = (status) => {
  const statusMap = {
    pending: "待核销",
    partial: "部分核销",
    completed: "已核销",
    cancelled: "已取消",
  };

  return statusMap[status] || status || "待核销";
};

// 响应式数据
const loading = ref(false);
const chartLoading = ref(false);
const arrivalTypeFilter = ref(undefined);
const dateRange = ref([]);
const verificationDateRange = ref([]);
const verificationTypeFilter = ref("");
const verificationStatusFilter = ref(undefined);
const customerName = ref("");
const contractNumber = ref("");
const modalVisible = ref(false);
const verificationModalVisible = ref(false);
const ratioAdjustmentModalVisible = ref(false);
const modalLoading = ref(false);
const verificationLoading = ref(false);
const lastVerificationTime = ref(0); // 防抖：记录上次核销确认的时间戳
const ratioAdjustmentLoading = ref(false);
const isEdit = ref(false);
const selectedRecord = ref(null);
const formRef = ref();
const verificationFormRef = ref();
const tableLoading = ref(false);
const operationLoading = {};

// 筛选表单数据
const searchForm = reactive({
  customerName: "",
  contractNumber: "",
  arrivalDateRange: [],
  arrivalType: undefined,
  verificationStatus: undefined,
});

// 表单数据
const formData = reactive({
  customerName: "",
  arrivalDate: null,
  arrivalAmount: null,
  arrivalType: "",
  arrivalType2: "",
  verificationStatus: "待核销",
});

// 核销表单数据
const verificationFormData = reactive({
  contractInfo: "请选择关联合同", // 合同信息
  contractId: null, // 合同 ID
  verificationType: "到货款", // 核销类型：到货款、预付款（保留兼容性）
  verificationMethod: "手动核销", // 核销方式
  currentVerificationAmount: null, // 本次核销金额（保留兼容性）
  verificationDate: null, // 核销日期
  verificationDescription: "", // 核销说明
  // 新增：核销明细项数组
  verificationItems: [
    {
      id: 1,
      writeoffType: "到货款", // 核销类型
      amount: null, // 核销金额
      description: "", // 明细说明
    },
  ],
});

// 合同相关数据
const contractList = ref([]); // 客户合同列表
const contractLoading = ref(false); // 合同加载状态
const selectedContractInfo = ref({}); // 当前选中的合同信息
const batchData = ref([]); // 发货批次数据
const selectedBatch = ref(null); // 当前选中的批次（用于核销）
const batchVerificationLoading = ref({}); // 批次核销loading状态
const batchSummaryActiveKey = ref([]);
const pendingBatchModalVisible = ref(false);
const pendingBatchList = ref([]);
const batchSummaryRaw = computed(() =>
  batchData.value.reduce(
    (accumulator, batch) => {
      const toNumber = (value) => {
        const parsed = parseFloat(value);
        return Number.isFinite(parsed) ? parsed : 0;
      };
      return {
        batchAmount: accumulator.batchAmount + toNumber(batch.batchAmount),
        shouldVerify: accumulator.shouldVerify + toNumber(batch.shouldVerify),
        verified: accumulator.verified + toNumber(batch.verified),
        receivableAmount:
          accumulator.receivableAmount + toNumber(batch.receivableAmount),
        totalVerified:
          accumulator.totalVerified + toNumber(batch.totalVerified),
        totalUnverified:
          accumulator.totalUnverified + toNumber(batch.totalUnverified),
      };
    },
    {
      batchAmount: 0,
      shouldVerify: 0,
      verified: 0,
      receivableAmount: 0,
      totalVerified: 0,
      totalUnverified: 0,
    },
  ),
);
const batchSummary = computed(() => ({
  batchAmount: formatNumber(batchSummaryRaw.value.batchAmount),
  shouldVerify: formatNumber(batchSummaryRaw.value.shouldVerify),
  verified: formatNumber(batchSummaryRaw.value.verified),
  receivableAmount: formatNumber(batchSummaryRaw.value.receivableAmount),
  totalVerified: formatNumber(batchSummaryRaw.value.totalVerified),
  totalUnverified: formatNumber(batchSummaryRaw.value.totalUnverified),
}));
const batchSummaryRemainingValue = computed(() => {
  const remaining =
    batchSummaryRaw.value.batchAmount - batchSummaryRaw.value.verified;
  return Number.isFinite(remaining) ? remaining : 0;
});
const batchSummaryRemainingAmount = computed(() =>
  formatNumber(batchSummaryRemainingValue.value),
);

// 核销状态数据
const verificationStatusData = ref({
  verifiedAmount: 0, // 已核销金额
  remainingAmount: 0, // 剩余可核销金额
  totalAmount: 0, // 总金额
  verificationRate: 0, // 核销比例
});

// 核销明细表格列定义
const verificationItemColumns = [
  {
    title: "核销类型",
    dataIndex: "writeoffType",
    key: "writeoffType",
    width: 120,
  },
  {
    title: "核销金额",
    dataIndex: "amount",
    key: "amount",
    width: 150,
  },
  {
    title: "说明",
    dataIndex: "description",
    key: "description",
  },
  {
    title: "操作",
    key: "operation",
    width: 80,
  },
];

// 比例配置表单数据
const ratioFormData = reactive({
  contractNumber: "", // 合同编号
  configStatus: "inactive", // 配置状态：初始状态为未启用，等待API数据加载
  notes: "", // 备注
});

// 比例配置数据 - 使用后端API格式
const ratioConfigData = ref([
  {
    paymentType: "预付款",
    ratio: 10.0,
    description: "合同签订后预付款",
    field: "prepayment_ratio",
  },
  {
    paymentType: "备料款",
    ratio: 20.0,
    description: "备料款约定",
    field: "material_ratio",
  },
  {
    paymentType: "到货款",
    ratio: 30.0,
    description: "货物到达后付款",
    field: "arrival_ratio",
  },
  {
    paymentType: "验收款",
    ratio: 30.0,
    description: "验收合格后付款",
    field: "acceptance_ratio",
  },
  {
    paymentType: "质保款",
    ratio: 10.0,
    description: "质保期结束后付款",
    field: "warranty_ratio",
  },
]);

// 当前客户的比例配置ID
const currentRatioConfigId = ref(null);
const ratioConfigLoading = ref(false);

// 当前配置信息（用于显示状态和更新时间）
const currentConfigInfo = ref({
  isActive: false,
  lastUpdate: null,
  createTime: null,
});

// 标识是否从核销页面打开的比例配置
const isFromVerificationModal = ref(false);

// 比例配置表格列定义
const ratioColumns = [
  {
    title: "付款类型",
    dataIndex: "paymentType",
    key: "paymentType",
    width: 150,
  },
  {
    title: "比例(%)",
    dataIndex: "ratio",
    key: "ratio",
    width: 150,
    align: "center",
  },
  {
    title: "说明",
    dataIndex: "description",
    key: "description",
  },
];

// 核销明细表格列定义
const verificationDetailColumns = [
  {
    title: "付款类型",
    dataIndex: "paymentType",
    key: "paymentType",
    width: 120,
  },
  {
    title: "核销金额",
    dataIndex: "amount",
    key: "amount",
    width: 120,
    align: "right",
  },
  {
    title: "比例",
    dataIndex: "ratio",
    key: "ratio",
    width: 80,
    align: "center",
  },
  {
    title: "核销日期",
    dataIndex: "verificationDate",
    key: "verificationDate",
    width: 120,
  },
  {
    title: "说明",
    dataIndex: "description",
    key: "description",
  },
];

// 核销明细数据（示例数据）
const verificationDetails = ref([
  {
    paymentType: "预付款",
    amount: 286.0,
    ratio: 10.0,
    verificationDate: "2025-08-12",
    description: "合同签订后预付款",
  },
  {
    paymentType: "到货款",
    amount: 1144.0,
    ratio: 40.0,
    verificationDate: "2025-08-12",
    description: "货物到达后付款",
  },
  {
    paymentType: "验收款",
    amount: 858.0,
    ratio: 30.0,
    verificationDate: "2025-08-12",
    description: "验收合格后付款",
  },
  {
    paymentType: "质保款",
    amount: 572.0,
    ratio: 20.0,
    verificationDate: "2025-08-12",
    description: "质保期结束后付款",
  },
]);

// 表单验证规则
const formRules = {
  customerName: [
    { required: true, message: "请输入客户名称", trigger: "blur" },
  ],
  arrivalDate: [
    { required: true, message: "请选择到款日期", trigger: "change" },
  ],
  arrivalAmount: [
    { required: true, message: "请输入到款金额", trigger: "blur" },
    {
      type: "number",
      min: 0.01,
      message: "到款金额必须大于0",
      trigger: "blur",
    },
  ],
  arrivalType: [
    { required: true, message: "请选择到款类型", trigger: "change" },
  ],
  verificationStatus: [
    { required: true, message: "请选择核销状态", trigger: "change" },
  ],
};

// 核销表单验证规则
const verificationFormRules = {
  verificationMethod: [
    { required: true, message: "请选择核销方式", trigger: "change" },
  ],
  currentVerificationAmount: [
    { required: true, message: "请输入本次核销金额", trigger: "blur" },
    {
      type: "number",
      min: 0.01,
      message: "核销金额必须大于0",
      trigger: "blur",
    },
  ],
  verificationType: [
    { required: true, message: "请选择核销类型", trigger: "change" },
  ],
  verificationDate: [
    { required: true, message: "请选择核销日期", trigger: "change" },
  ],
};

// 按比例核销明细数据
const ratioVerificationDetails = ref([]);
const summaryRemainingState = ref({ prepayment: 0, material: 0 });

// 选中的比例核销项目
const selectedRatioItems = ref([]);

// 全选状态
const isAllRatioItemsSelected = computed(() => {
  return (
    ratioVerificationDetails.value.length > 0 &&
    selectedRatioItems.value.length === ratioVerificationDetails.value.length
  );
});

// 部分选中状态
const isIndeterminateRatioItems = computed(() => {
  return (
    selectedRatioItems.value.length > 0 &&
    selectedRatioItems.value.length < ratioVerificationDetails.value.length
  );
});

// 按比例核销明细表格列定义
const ratioDetailsColumns = [
  {
    title: "付款类型",
    dataIndex: "paymentType",
    key: "paymentType",
    width: 120,
  },
  {
    title: "比例(%)",
    dataIndex: "ratio",
    key: "ratio",
    width: 100,
    align: "center",
  },
  {
    title: "核销金额",
    dataIndex: "amount",
    key: "amount",
    width: 120,
    align: "right",
  },
  {
    title: "说明",
    dataIndex: "description",
    key: "description",
  },
];

// 按比例核销预览表格列定义
const ratioPreviewColumns = [
  {
    title: () =>
      h("a-checkbox", {
        checked: isAllRatioItemsSelected.value,
        indeterminate: isIndeterminateRatioItems.value,
        onChange: (e) => handleRatioSelectAll(e.target.checked),
      }),
    key: "selection",
    width: 50,
    align: "center",
  },
  {
    title: "付款类型",
    dataIndex: "paymentType",
    key: "paymentType",
    width: 100,
    align: "center",
  },
  {
    title: "配置比例",
    dataIndex: "ratio",
    key: "ratio",
    width: 90,
    align: "center",
  },
  {
    title: "期望金额",
    dataIndex: "plannedAmount",
    key: "plannedAmount",
    width: 100,
    align: "center",
  },
  {
    title: "实际核销",
    dataIndex: "actualAmount",
    key: "actualAmount",
    width: 100,
    align: "center",
  },
  {
    title: "说明",
    dataIndex: "description",
    key: "description",
    width: 120,
    align: "center",
  },
];

// 计算总比例
const totalRatio = computed(() => {
  return ratioConfigData.value.reduce(
    (sum, item) => sum + (item.ratio || 0),
    0,
  );
});

// 配置状态信息计算属性 - 完全基于API原始数据
const configStatusInfo = computed(() => {
  // 强制使用API返回的原始数据，忽略表单状态
  const apiIsActive = currentConfigInfo.value.isActive;

  // 布尔值验证和转换
  const isActiveBoolean = Boolean(apiIsActive);

  const result = {
    text: isActiveBoolean ? "当前配置已启用" : "当前配置未启用",
    color: isActiveBoolean ? "green" : "red",
  };

  return result;
});

// 监听currentConfigInfo的变化，确保状态正确更新
watch(
  () => currentConfigInfo.value.isActive,
  (newValue, oldValue) => {
    // 同步更新ratioFormData.configStatus以保持一致性（仅用于表单显示）
    const newStatus = Boolean(newValue) ? "active" : "inactive";

    ratioFormData.configStatus = newStatus;
  },
  { immediate: true },
);

// 监听核销方式变化，清空预览数据
watch(
  () => verificationFormData.verificationMethod,
  (newMethod) => {
    // 当核销方式改变时，清空之前的预览数据
    if (newMethod !== "按比例核销") {
      ratioVerificationDetails.value = [];
    }
  },
);

// 监听核销金额变化，自动更新预览（仅在按比例核销模式下）
watch(
  () => verificationFormData.currentVerificationAmount,
  (newAmount) => {
    if (verificationFormData.verificationMethod === "按比例核销") {
      // 延迟执行，避免频繁计算
      setTimeout(() => {
        calculateRatioDetails();
      }, 300);
    }
  },
);

// 发货批次信息表格列定义
const batchColumns = [
  {
    title: "批次号",
    dataIndex: "batchNumber",
    key: "batchNumber",
    align: "center",
  },
  {
    title: "发货日期",
    dataIndex: "shipmentDate",
    key: "shipmentDate",
    align: "center",
  },
  {
    title: "数量",
    dataIndex: "quantity",
    key: "quantity",
    align: "center",
  },
  {
    title: "批次金额",
    dataIndex: "batchAmount",
    key: "batchAmount",
    align: "center",
  },
  {
    title: "预收款",
    children: [
      {
        title: "应核销",
        dataIndex: "shouldVerify",
        key: "shouldVerify",
        align: "center",
      },
      {
        title: "已核销",
        dataIndex: "verified",
        key: "verified",
        align: "center",
      },
    ],
  },
  {
    title: "应收金额",
    dataIndex: "receivableAmount",
    key: "receivableAmount",
    align: "center",
  },
  {
    title: "金额合计",
    children: [
      {
        title: "已核销",
        dataIndex: "totalVerified",
        key: "totalVerified",
        align: "center",
      },
      {
        title: "未核销",
        dataIndex: "totalUnverified",
        key: "totalUnverified",
        align: "center",
      },
    ],
  },
  {
    title: "核销状态",
    dataIndex: "verificationStatus",
    key: "verificationStatus",
    align: "center",
  },
  {
    title: "操作",
    key: "operation",
    align: "center",
  },
];

const pendingBatchColumns = [
  {
    title: "批次号",
    dataIndex: "batchNumber",
    key: "batchNumber",
    align: "center",
  },
  {
    title: "发货日期",
    dataIndex: "shipmentDate",
    key: "shipmentDate",
    align: "center",
  },
  {
    title: "批次金额",
    dataIndex: "batchAmount",
    key: "batchAmount",
    align: "center",
  },
  {
    title: "已核销",
    dataIndex: "verified",
    key: "verified",
    align: "center",
  },
  {
    title: "未核销",
    dataIndex: "totalUnverified",
    key: "totalUnverified",
    align: "center",
  },
  {
    title: "来源",
    dataIndex: "batchSourceText",
    key: "batchSourceText",
    align: "center",
  },
];

/**
 * 加载合同发货批次信息
 * @param {string} contractId - 合同编号
 */
const loadContractDeliveries = async (contractId) => {
  if (!contractId) {
    batchData.value = [];
    pendingBatchList.value = [];
    pendingBatchModalVisible.value = false;
    return;
  }

  try {
    const response = await getContractDeliveries(contractId);

    if (response && response.data && Array.isArray(response.data)) {
      // 根据后端返回的数据结构转换为前端所需的格式
      const mappedBatches = response.data.map((batch, index) => {
        const quantity = Number(batch.quantity) || 0;
        const batchAmount = Number(batch.batchAmount || batch.amount) || 0;
        const unitPrice = quantity !== 0 ? batchAmount / quantity : 0;

        return {
          key: (index + 1).toString(),
          batchNumber: batch.batchNo || batch.batch_no || "--",
          shipmentDate: batch.deliveryDate || batch.delivery_date || "--",
          batchAmount: formatNumber(batchAmount),
          quantity: quantity, // 添加发货数量字段
          unitPrice: formatNumber(unitPrice), // 添加单价字段
          shouldVerify: formatNumber(batch.shouldVerify || 0),
          verified: formatNumber(
            batch.verifiedAmount || batch.verified_amount || 0,
          ),
          receivableAmount: formatNumber(
            batch.receivableAmount || batch.receivable_amount || 0,
          ),
          totalVerified: formatNumber(
            batch.verifiedPrepayment || batch.verified_prepayment || 0,
          ),
          totalUnverified: formatNumber(
            batchAmount - (batch.verifiedAmount || 0) || 0,
          ),
          verificationStatus: getVerificationStatus(
            batch.verifiedAmount || 0,
            batchAmount,
          ),
          batchSource: batch.batchSource || "",
          batchSourceText: batch.batchSourceText || "",
          deliveryId: batch.deliveryId || null,
          // 保存原始数据供核销使用
          originalData: batch,
        };
      });

      // 计算汇总数据
      const totalQuantity = response.data.reduce(
        (sum, batch) => sum + (Number(batch.quantity) || 0),
        0,
      );
      const totalBatchAmount = response.data.reduce(
        (sum, batch) => sum + (Number(batch.batchAmount || batch.amount) || 0),
        0,
      );
      // 计算平均单价
      const averageUnitPrice =
        totalQuantity !== 0 ? totalBatchAmount / totalQuantity : 0;

      const totalShouldVerify = response.data.reduce(
        (sum, batch) => sum + (Number(batch.shouldVerify) || 0),
        0,
      );
      const totalVerified = response.data.reduce(
        (sum, batch) =>
          sum + (Number(batch.verifiedAmount || batch.verified_amount) || 0),
        0,
      );
      const totalReceivable = response.data.reduce(
        (sum, batch) =>
          sum +
          (Number(batch.receivableAmount || batch.receivable_amount) || 0),
        0,
      );
      const totalTotalVerified = response.data.reduce(
        (sum, batch) =>
          sum +
          (Number(batch.verifiedPrepayment || batch.verified_prepayment) || 0),
        0,
      );
      const totalTotalUnverified = totalBatchAmount - totalVerified;

      const summaryRow = {
        key: "summary",
        batchNumber: "汇总",
        shipmentDate: "",
        batchAmount: formatNumber(totalBatchAmount),
        quantity: totalQuantity,
        unitPrice: formatNumber(averageUnitPrice), // 汇总行显示平均单价
        shouldVerify: formatNumber(totalShouldVerify),
        verified: formatNumber(totalVerified),
        receivableAmount: formatNumber(totalReceivable),
        totalVerified: formatNumber(totalTotalVerified),
        totalUnverified: formatNumber(totalTotalUnverified),
        verificationStatus: totalTotalUnverified <= 0.01 ? "已核销" : "待核销",
        isSummary: true,
        children: mappedBatches,
        originalData: null,
      };

      batchData.value = [summaryRow];
      // 修改为：只要有部分核销的批次（已核销 > 0 且 未核销 > 0）才弹窗提示
      const pendingRows = mappedBatches.filter(
        (row) => Number(row.totalUnverified) > 0 && Number(row.verified) > 0,
      );
      pendingBatchList.value = pendingRows;
      pendingBatchModalVisible.value = pendingRows.length > 0;
    } else {
      batchData.value = [];
      pendingBatchList.value = [];
      pendingBatchModalVisible.value = false;
    }
  } catch (error) {
    message.error("加载发货批次失败，请重试");
    batchData.value = [];
    pendingBatchList.value = [];
    pendingBatchModalVisible.value = false;
  }
};

/**
 * 格式化数字
 * @param {number} value - 数字值
 * @returns {string} 格式化后的数字字符串
 */
const formatNumber = (value) => {
  if (value == null || isNaN(value)) return "0.00";
  return parseFloat(value).toFixed(2);
};

/**
 * 加载收款记录的核销状态数据
 * @param {number} paymentId - 收款记录ID
 */
const loadPaymentVerificationStatus = async (paymentId) => {
  if (!paymentId) {
    verificationStatusData.value = {
      verifiedAmount: 0,
      remainingAmount: 0,
      totalAmount: 0,
      verificationRate: 0,
    };
    return;
  }

  try {
    const response = await getPaymentVerificationDetail(paymentId);

    // 后端直接返回数据对象，不需要response.data
    if (response && typeof response === "object") {
      const paymentAmount = parseFloat(response.payment_amount || 0);
      const totalWriteoff = parseFloat(response.total_writeoff || 0);
      const remainingAmount = parseFloat(response.remaining_amount || 0);

      // 简单的数据一致性检查
      const calculatedRemaining = paymentAmount - totalWriteoff;
      // 移除了console调试语句

      // 使用计算出的剩余金额确保数据一致性
      const finalRemainingAmount = Math.max(0, calculatedRemaining);

      verificationStatusData.value = {
        verifiedAmount: totalWriteoff,
        remainingAmount: finalRemainingAmount,
        totalAmount: paymentAmount,
        verificationRate:
          paymentAmount > 0 ? (totalWriteoff / paymentAmount) * 100 : 0,
      };
    } else {
      // 使用当前记录的金额作为退回方案
      const fallbackAmount = selectedRecord.value?.arrivalAmount || 0;
      verificationStatusData.value = {
        verifiedAmount: 0,
        remainingAmount: fallbackAmount,
        totalAmount: fallbackAmount,
        verificationRate: 0,
      };
    }
  } catch (error) {
    // 区分不同的错误情况
    let errorMessage = "加载核销状态失败";
    if (error.response?.status === 404) {
      errorMessage = "收款记录不存在";
    } else if (error.response?.status === 500) {
      errorMessage = "服务器内部错误，请联系管理员";
    } else if (error.response?.data?.message) {
      errorMessage = error.response.data.message;
    }

    message.error(errorMessage);

    // 设置默认值，使用当前记录的金额作为退回方案
    const fallbackAmount = selectedRecord.value?.arrivalAmount || 0;
    verificationStatusData.value = {
      verifiedAmount: 0,
      remainingAmount: fallbackAmount,
      totalAmount: fallbackAmount,
      verificationRate: 0,
    };
  }
};

/**
 * 获取核销状态
 * @param {number} verifiedAmount - 已核销金额
 * @param {number} totalAmount - 总金额
 * @returns {string} 核销状态
 */
const getVerificationStatus = (verifiedAmount, totalAmount) => {
  if (verifiedAmount <= 0) return "未核销";
  if (verifiedAmount >= totalAmount) return "已核销";
  return "部分核销";
};

// 到款金额列表数据
const arrivalAmounts = ref([]);
const originalArrivalAmounts = ref([]);
// 图表引用
const trendChartRef = ref(null);
const typeChartRef = ref(null);
let trendChart = null;
let typeChart = null;

// 分页配置
const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条/共 ${total} 条`,
});

// 统计数据计算 - 改为从后端API获取
const statisticsData = ref({
  totalAmount: 0,
  pendingAmount: 0,
  receivableAmount: 0,
});

/**
 * 加载统计数据
 */
const loadStatistics = async () => {
  try {
    // 调用后端统计API获取真实的统计数据
    const response = await getPaymentList({
      page_size: 1000, // 获取足够的数据用于统计
    });

    if (response && response.results) {
      const data = response.results;
      // 计算到款总金额
      const totalAmount = data.reduce((sum, item) => {
        return sum + parseFloat(item.amount || item.arrival_amount || 0);
      }, 0);

      // 计算未核销金额（待核销和部分核销的到款）
      const pendingAmount = totalAmount - response.all_verified_amount;

      // 计算应收账款总金额（从关联合同中获取）
      const receivableAmount = data.reduce((sum, item) => {
        return sum + parseFloat(item.receivable_amount || 0);
      }, 0);

      statisticsData.value = {
        totalAmount,
        pendingAmount,
        receivableAmount,
      };
    }
  } catch (error) {
    // 设置默认值
    statisticsData.value = {
      totalAmount: 0,
      pendingAmount: 0,
      receivableAmount: 0,
    };
  }
};

// 筛选后的数据
const filteredArrivalAmounts = computed(() => {
  let filtered = arrivalAmounts.value;

  // 客户名称过滤 - 使用searchForm中的数据
  if (searchForm.customerName) {
    filtered = filtered.filter((item) =>
      item.customerName
        .toLowerCase()
        .includes(searchForm.customerName.toLowerCase()),
    );
  }

  // 到款类型过滤 - 使用searchForm中的数据
  if (searchForm.arrivalType) {
    filtered = filtered.filter(
      (item) => item.arrivalType === searchForm.arrivalType,
    );
  }

  // 核销状态过滤 - 使用searchForm中的数据
  if (searchForm.verificationStatus) {
    filtered = filtered.filter(
      (item) => item.verificationStatus === searchForm.verificationStatus,
    );
  }

  // 到款日期范围过滤 - 使用searchForm中的数据
  if (searchForm.arrivalDateRange && searchForm.arrivalDateRange.length === 2) {
    const [startDate, endDate] = searchForm.arrivalDateRange;
    filtered = filtered.filter((item) => {
      const itemDate = dayjs(item.arrivalDate);
      return (
        itemDate.isAfter(startDate.subtract(1, "day")) &&
        itemDate.isBefore(endDate.add(1, "day"))
      );
    });
  }

  return filtered;
});

// 表格列配置
const columns = [
  {
    title: "序号",
    dataIndex: "id",
    key: "id",
    width: 80,
    fixed: "left",
  },
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
    width: 180,
    sorter: (a, b) => a.customerName.localeCompare(b.customerName),
  },
  {
    title: "到款日期",
    dataIndex: "arrivalDate",
    key: "arrivalDate",
    width: 120,
  },
  {
    title: "到款总金额",
    dataIndex: "arrivalAmount",
    key: "arrivalAmount",
    width: 120,
  },
  {
    title: "到款类型",
    dataIndex: "arrivalType",
    key: "arrivalType",
    width: 120,
  },
  {
    title: "到款类型2",
    dataIndex: "arrivalType2",
    key: "arrivalType2",
    width: 120,
  },
  {
    title: "核销状态",
    dataIndex: "verificationStatus",
    key: "verificationStatus",
    width: 120,
  },
  {
    title: "操作",
    key: "action",
    fixed: "right",
    width: 240,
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
 * 格式化合同日期
 * @param {string} date - 日期字符串
 * @returns {string} 格式化后的日期字符串
 */
const formatContractDate = (date) => {
  if (!date) return "--";
  try {
    const formattedDate = dayjs(date);
    if (formattedDate.isValid()) {
      return formattedDate.format("YYYY-MM-DD");
    }
    return "--";
  } catch (error) {
    return "--";
  }
};

/**
 * 获取合同状态颜色
 * @param {string} status - 合同状态
 * @returns {string} 状态对应的颜色
 */
const getContractStatusColor = (status) => {
  const colorMap = {
    0: "blue", // 执行中
    1: "red", // 终止
    2: "green", // 完成
    active: "blue",
    terminated: "red",
    completed: "green",
    pending: "orange",
  };
  return colorMap[status] || "default";
};

/**
 * 获取合同状态文本
 * @param {string} status - 合同状态
 * @returns {string} 状态对应的中文文本
 */
const getContractStatusText = (status) => {
  const textMap = {
    0: "执行中",
    1: "终止",
    2: "完成",
    active: "执行中",
    terminated: "终止",
    completed: "完成",
    pending: "待签订",
  };
  return textMap[status] || "--";
};

/**
 * 获取核销状态对应的颜色
 * @param {string} status - 核销状态
 * @returns {string} 颜色字符串
 */
const getStatusColor = (status) => {
  const colorMap = {
    已核销: "green",
    待核销: "orange",
    部分核销: "blue",
  };
  return colorMap[status] || "default";
};

/**
 * 搜索处理
 */
const handleSearch = async () => {
  tableLoading.value = true;
  try {
    pagination.value.current = 1;
    await loadPaymentList(); // 搜索后重新加载数据
  } finally {
    tableLoading.value = false;
  }
};

/**
 * 重置筛选条件
 */
/**
 * 重置筛选条件
 */
const handleReset = async () => {
  tableLoading.value = true;
  try {
    customerName.value = "";
    arrivalTypeFilter.value = "全部";
    dateRange.value = [];
    verificationStatusFilter.value = "全部";
    pagination.value.current = 1;
    // 模拟重置延迟
    await loadPaymentList(); // 重置后重新加载数据
    message.success("筛选条件已重置");
  } finally {
    tableLoading.value = false;
  }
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
 * 显示新增模态框
 */
const showAddModal = () => {
  isEdit.value = false;
  modalVisible.value = true;
  resetForm();
};

/**
 * 编辑记录
 * @param {Object} record - 记录数据
 */
const handleEdit = (record) => {
  isEdit.value = true;
  selectedRecord.value = record;
  formData.customerName = record.客户名称;
  formData.arrivalDate = dayjs(record.到款日期);
  formData.arrivalAmount = record.到款总金额;
  formData.arrivalType = record.到款类型;
  modalVisible.value = true;
};

/**
 * 反核销处理
 * @param {Object} record - 记录数据
 */
const handleReverseVerification = (record) => {
  Modal.confirm({
    title: "确认反核销",
    content: `确定要对客户 ${
      record.customerName || record.客户名称
    } 的到款记录进行反核销操作吗？`,
    okText: "确认",
    cancelText: "取消",
    onOk: async () => {
      try {
        // 调用反核销API - 使用正确的反核销接口
        // 确保有有效的操作人ID
        if (!userStore.user?.id) {
          message.error("当前用户信息不存在，无法进行反核销操作");
          return;
        }

        const reverseData = {
          operator_id: userStore.user.id,
          description: "反核销操作",
        };

        // 获取该到款记录的核销记录ID，然后调用反核销API
        // 需要先查找对应的核销记录
        const verificationRecords = await getVerificationList({
          payment_id: record.id,
          type: "writeoff",
          status: "confirmed",
        });

        if (
          !verificationRecords.results ||
          verificationRecords.results.length === 0
        ) {
          message.error("未找到可反核销的记录");
          return;
        }

        // 取最新的核销记录进行反核销
        const latestVerification = verificationRecords.results[0];
        await reverseVerification(latestVerification.id, reverseData);

        message.success("反核销成功");

        // 重新加载数据
        await loadPaymentList();

        // 反核销成功后刷新应收账款数据
        try {
          await receivableStore.refreshAllData();
        } catch (error) {}
      } catch (error) {
        message.error(error.response?.data?.message || "反核销失败，请重试");
      }
    },
  });
};

/**
 * 取消比例配置
 */
/**
 * 处理比例配置
 * @param {object} record - 当前到款记录
 */
const handleRatioAdjustment = async (record) => {
  selectedRecord.value = record;
  ratioAdjustmentModalVisible.value = true;

  // 如果不是从核销页面打开，则清除标识
  if (!isFromVerificationModal.value) {
    isFromVerificationModal.value = false;
  }

  // 不再自动重置状态，让API数据决定状态显示
  currentRatioConfigId.value = null;

  // 加载客户的比例配置
  if (record.customerName) {
    await loadCustomerRatioConfig(record.customerName);
  }
};

/**
 * 取消比例配置
 */
const handleRatioAdjustmentCancel = () => {
  ratioAdjustmentModalVisible.value = false;

  // 如果是从核销页面打开的，则重新打开核销模态框
  if (isFromVerificationModal.value && selectedRecord.value) {
    verificationModalVisible.value = true;
    // 清除标识
    isFromVerificationModal.value = false;
  } else {
    // 否则清理选中记录
    selectedRecord.value = null;
  }

  currentRatioConfigId.value = null;
};

/**
 * 确认比例配置 - 更新并根据用户选择设置状态
 */
const handleRatioAdjustmentConfirm = async () => {
  try {
    ratioAdjustmentLoading.value = true;

    // 验证总比例是否为100%
    if (totalRatio.value !== 100) {
      message.error("总比例必须等于100%，请调整后再提交");
      return;
    }

    // 构造更新数据
    const updateData = {
      customer_name: selectedRecord.value.customerName,
      contract_no: ratioFormData.contractNumber || null, // 如果有合同编号，则配置只对该合同有效
      prepayment_ratio: ratioConfigData.value[0].ratio,
      material_ratio: ratioConfigData.value[1].ratio,
      arrival_ratio: ratioConfigData.value[2].ratio,
      acceptance_ratio: ratioConfigData.value[3].ratio,
      warranty_ratio: ratioConfigData.value[4].ratio,
      is_active: ratioFormData.configStatus === "active", // 根据用户选择设置状态
      is_default: false,
      notes: ratioFormData.notes || "",
    };

    let response;
    // 检查是否有现有配置ID或者后端返回的existing_config_id
    if (currentRatioConfigId.value) {
      // 更新现有配置
      response = await updateCustomerPaymentRatio(
        currentRatioConfigId.value,
        updateData,
      );
    } else {
      // 尝试创建新配置，如果失败且有existing_config_id则改为更新
      try {
        // 如果有合同编号，则创建特定于该合同的配置
        // 如果没有合同编号，则创建适用于该客户所有合同的通用配置
        response = await createCustomerPaymentRatio(updateData);
        if (response && response.data && response.data.id) {
          currentRatioConfigId.value = response.data.id;
        }
      } catch (createError) {
        // 处理配置已存在的情况
        if (createError.response?.data?.existing_config_id) {
          const existingId = createError.response.data.existing_config_id;
          currentRatioConfigId.value = existingId;

          // 使用force_update参数强制更新（如果后端支持）
          try {
            const forceUpdateData = {
              ...updateData,
              force_update: true,
            };

            response = await updateCustomerPaymentRatio(
              existingId,
              forceUpdateData,
            );
          } catch (forceUpdateError) {
            response = await updateCustomerPaymentRatio(existingId, updateData);
          }
        }
        // 处理并发冲突的情况
        else if (
          createError.response?.status === 409 &&
          createError.response?.data?.retry_after
        ) {
          // 获取建议的重试时间
          const retryAfter = createError.response.data.retry_after || 1;
          // 显示提示消息
          message.loading(
            `系统正在处理相同的配置，${retryAfter}秒后自动重试...`,
            retryAfter,
          );

          // 等待指定时间后重试
          await new Promise((resolve) =>
            setTimeout(resolve, retryAfter * 1000),
          );

          // 重新尝试创建
          response = await createCustomerPaymentRatio(updateData);
          if (response && response.data && response.data.id) {
            currentRatioConfigId.value = response.data.id;
          }
        }
        // 处理并发冲突的情况
        else if (
          createError.response?.status === 409 &&
          createError.response?.data?.retry_after
        ) {
          // 获取建议的重试时间
          const retryAfter = createError.response.data.retry_after || 1;
          // 显示提示消息
          message.loading(
            `系统正在处理相同的配置，${retryAfter}秒后自动重试...`,
            retryAfter,
          );

          // 等待指定时间后重试
          await new Promise((resolve) =>
            setTimeout(resolve, retryAfter * 1000),
          );

          // 重新尝试创建
          response = await createCustomerPaymentRatio(updateData);
          if (response && response.data && response.data.id) {
            currentRatioConfigId.value = response.data.id;
          }
        } else {
          throw createError; // 重新抛出其他类型的错误
        }
      }
    }

    // 根据用户选择的状态显示不同的成功消息
    if (ratioFormData.configStatus === "active") {
      message.success("比例配置已更新并激活");
    } else {
      message.success("比例配置已更新为未激活状态");
    }

    // 重新加载配置数据以获取最新状态
    await loadCustomerRatioConfig(
      selectedRecord.value.customerName,
      ratioFormData.contractNumber,
    );

    ratioAdjustmentModalVisible.value = false;

    // 如果是从核销页面打开的，则重新打开核销模态框
    if (isFromVerificationModal.value && selectedRecord.value) {
      verificationModalVisible.value = true;
      isFromVerificationModal.value = false;
    }
  } catch (error) {
    message.error(error.response?.data?.message || "比例配置失败，请重试");
  } finally {
    ratioAdjustmentLoading.value = false;
  }
};

/**
 * 保存比例配置 - 按照用户选择的状态保存
 */
const handleRatioAdjustmentSave = async () => {
  try {
    ratioAdjustmentLoading.value = true;

    // 验证总比例是否为100%
    if (totalRatio.value !== 100) {
      message.error("总比例必须等于100%，请调整后再提交");
      return;
    }

    // 🔍 调试信息：确认当前状态
    // 构造更新数据
    const updateData = {
      customer_name: selectedRecord.value.customerName,
      contract_no: ratioFormData.contractNumber || null, // 如果有合同编号，则配置只对该合同有效
      prepayment_ratio: ratioConfigData.value[0].ratio,
      material_ratio: ratioConfigData.value[1].ratio,
      arrival_ratio: ratioConfigData.value[2].ratio,
      acceptance_ratio: ratioConfigData.value[3].ratio,
      warranty_ratio: ratioConfigData.value[4].ratio,
      is_active: ratioFormData.configStatus === "active", // 根据用户选择设置状态
      is_default: false,
      notes: ratioFormData.notes || "",
    };

    let response;
    // 检查是否有现有配置ID或者后端返回的existing_config_id
    if (currentRatioConfigId.value) {
      // 更新现有配置
      response = await updateCustomerPaymentRatio(
        currentRatioConfigId.value,
        updateData,
      );
    } else {
      // 尝试创建新配置，如果失败且有existing_config_id则改为更新
      try {
        // 如果有合同编号，则创建特定于该合同的配置
        // 如果没有合同编号，则创建适用于该客户所有合同的通用配置
        response = await createCustomerPaymentRatio(updateData);
        if (response && response.data && response.data.id) {
          currentRatioConfigId.value = response.data.id;
        }
      } catch (createError) {
        // 如果创建失败且错误信息包含existing_config_id，则改为更新
        if (createError.response?.data?.existing_config_id) {
          const existingId = createError.response.data.existing_config_id;
          currentRatioConfigId.value = existingId;

          // 使用force_update参数强制更新（如果后端支持）
          try {
            const forceUpdateData = {
              ...updateData,
              force_update: true,
            };

            response = await updateCustomerPaymentRatio(
              existingId,
              forceUpdateData,
            );
          } catch (forceUpdateError) {
            // 如果force_update也失败，尝试普通更新
            response = await updateCustomerPaymentRatio(existingId, updateData);
          }
        } else {
          throw createError; // 重新抛出其他类型的错误
        }
      }
    }

    // 根据用户选择的状态显示不同的成功消息
    if (ratioFormData.configStatus === "active") {
      message.success("比例配置已保存并激活");
    } else {
      message.success("比例配置已保存为未激活状态");
    }

    // 重新加载配置数据以获取最新状态
    await loadCustomerRatioConfig(
      selectedRecord.value.customerName,
      ratioFormData.contractNumber,
    );

    ratioAdjustmentModalVisible.value = false;

    // 如果是从核销页面打开的，则重新打开核销模态框
    if (isFromVerificationModal.value && selectedRecord.value) {
      verificationModalVisible.value = true;
      isFromVerificationModal.value = false;
    }
  } catch (error) {
    message.error(error.response?.data?.message || "保存失败，请重试");
  } finally {
    ratioAdjustmentLoading.value = false;
  }
};

/**
 * 加载客户付款比例配置
 * @param {string} customerName - 客户名称
 * @param {string} contractNo - 合同编号（可选）
 */
const loadCustomerRatioConfig = async (customerName, contractNo = null) => {
  if (!customerName) return;

  try {
    ratioConfigLoading.value = true;

    const params = {
      customer_name: customerName,
    };

    // 如果提供了合同编号，则添加到查询参数中
    // 这样后端会优先查找匹配客户名和合同号的配置
    if (contractNo) {
      params.contract_no = contractNo;
    }

    const response = await getCustomerRatios(params);

    // 修复：正确处理API响应结构，后端直接返回数据对象
    const responseData = response; // 后端直接返回数据，不是response.data

    if (responseData && responseData.id) {
      // 成功获取到配置数据

      // 更新比例配置数据
      currentRatioConfigId.value = responseData.id;

      ratioConfigData.value = [
        {
          paymentType: "预付款",
          ratio: parseFloat(responseData.prepayment_ratio || 10),
          description: "合同签订后预付款",
          field: "prepayment_ratio",
        },
        {
          paymentType: "备料款",
          ratio: parseFloat(responseData.material_ratio || 20),
          description: "备料款约定",
          field: "material_ratio",
        },
        {
          paymentType: "到货款",
          ratio: parseFloat(responseData.arrival_ratio || 30),
          description: "货物到达后付款",
          field: "arrival_ratio",
        },
        {
          paymentType: "验收款",
          ratio: parseFloat(responseData.acceptance_ratio || 30),
          description: "验收合格后付款",
          field: "acceptance_ratio",
        },
        {
          paymentType: "质保款",
          ratio: parseFloat(responseData.warranty_ratio || 10),
          description: "质保期结束后付款",
          field: "warranty_ratio",
        },
      ];

      // 🎯 关键：正确提取API返回的is_active字段
      const apiIsActiveValue = responseData.is_active;

      // 表单状态同步
      const newConfigStatus = Boolean(apiIsActiveValue) ? "active" : "inactive";
      ratioFormData.configStatus = newConfigStatus;
      ratioFormData.contractNumber = responseData.contract_no || "";
      ratioFormData.notes = responseData.notes || "";

      // 🎯 核心：更新currentConfigInfo - 计算属性的数据源
      currentConfigInfo.value = {
        isActive: apiIsActiveValue,
        lastUpdate: responseData.updated_at
          ? new Date(responseData.updated_at).toLocaleString("zh-CN")
          : null,
        createTime: responseData.created_at
          ? new Date(responseData.created_at).toLocaleString("zh-CN")
          : null,
      };

      // 强制触发计算属性重新计算
      nextTick(() => {});
    } else {
      // 没有配置数据的情况（使用系统默认配置或客户无配置）

      // 检查是否返回了系统默认配置
      if (responseData && responseData.customer_name === "系统默认") {
        // 使用系统默认配置但不保存ID（因为不是客户特定配置）
        currentRatioConfigId.value = null;

        ratioConfigData.value = [
          {
            paymentType: "预付款",
            ratio: parseFloat(responseData.prepayment_ratio || 10),
            description: "合同签订后预付款",
            field: "prepayment_ratio",
          },
          {
            paymentType: "备料款",
            ratio: parseFloat(responseData.material_ratio || 20),
            description: "备料款约定",
            field: "material_ratio",
          },
          {
            paymentType: "到货款",
            ratio: parseFloat(responseData.arrival_ratio || 30),
            description: "货物到达后付款",
            field: "arrival_ratio",
          },
          {
            paymentType: "验收款",
            ratio: parseFloat(responseData.acceptance_ratio || 30),
            description: "验收合格后付款",
            field: "acceptance_ratio",
          },
          {
            paymentType: "质保款",
            ratio: parseFloat(responseData.warranty_ratio || 10),
            description: "质保期结束后付款",
            field: "warranty_ratio",
          },
        ];

        // 系统默认配置显示为未启用（因为是默认值，不是客户特定配置）
        currentConfigInfo.value = {
          isActive: false,
          lastUpdate: null,
          createTime: null,
        };

        ratioFormData.configStatus = "inactive";
      } else {
        // 完全没有数据，使用前端默认配置

        currentRatioConfigId.value = null;

        ratioConfigData.value = [
          {
            paymentType: "预付款",
            ratio: 10.0,
            description: "合同签订后预付款",
            field: "prepayment_ratio",
          },
          {
            paymentType: "备料款",
            ratio: 20.0,
            description: "备料款约定",
            field: "material_ratio",
          },
          {
            paymentType: "到货款",
            ratio: 30.0,
            description: "货物到达后付款",
            field: "arrival_ratio",
          },
          {
            paymentType: "验收款",
            ratio: 30.0,
            description: "验收合格后付款",
            field: "acceptance_ratio",
          },
          {
            paymentType: "质保款",
            ratio: 10.0,
            description: "质保期结束后付款",
            field: "warranty_ratio",
          },
        ];

        currentConfigInfo.value = {
          isActive: false,
          lastUpdate: null,
          createTime: null,
        };

        ratioFormData.configStatus = "inactive";
      }
    }
  } catch (error) {
    // 加载失败时使用前端默认配置
    ratioConfigData.value = [
      {
        paymentType: "预付款",
        ratio: 10.0,
        description: "合同签订后预付款",
        field: "prepayment_ratio",
      },
      {
        paymentType: "备料款",
        ratio: 20.0,
        description: "备料款约定",
        field: "material_ratio",
      },
      {
        paymentType: "到货款",
        ratio: 30.0,
        description: "货物到达后付款",
        field: "arrival_ratio",
      },
      {
        paymentType: "验收款",
        ratio: 30.0,
        description: "验收合格后付款",
        field: "acceptance_ratio",
      },
      {
        paymentType: "质保款",
        ratio: 10.0,
        description: "质保期结束后付款",
        field: "warranty_ratio",
      },
    ];

    currentRatioConfigId.value = null;
    ratioFormData.configStatus = "inactive";

    currentConfigInfo.value = {
      isActive: false,
      lastUpdate: null,
      createTime: null,
    };
  } finally {
    ratioConfigLoading.value = false;
  }
};

/**
 * 减少比例配置
 * @param {object|number} recordOrIndex - 记录对象或索引
 */
const decreaseRatio = (recordOrIndex) => {
  try {
    let targetRecord;

    // 处理不同的参数类型
    if (typeof recordOrIndex === "number") {
      // 如果传入的是索引
      targetRecord = ratioConfigData.value[recordOrIndex];
    } else {
      // 如果传入的是记录对象
      targetRecord = recordOrIndex;
    }

    if (targetRecord && targetRecord.ratio > 0) {
      // 每次减少0.1，最小为0
      targetRecord.ratio = Math.max(0, targetRecord.ratio - 0.1);
      // 保留一位小数
      targetRecord.ratio = Math.round(targetRecord.ratio * 10) / 10;
    }
  } catch (error) {
    message.error("减少比例失败");
  }
};

/**
 * 增加比例配置
 * @param {object|number} recordOrIndex - 记录对象或索引
 */
const increaseRatio = (recordOrIndex) => {
  try {
    let targetRecord;

    // 处理不同的参数类型
    if (typeof recordOrIndex === "number") {
      // 如果传入的是索引
      targetRecord = ratioConfigData.value[recordOrIndex];
    } else {
      // 如果传入的是记录对象
      targetRecord = recordOrIndex;
    }

    if (targetRecord && targetRecord.ratio < 100) {
      // 每次增加0.1，最大为100
      targetRecord.ratio = Math.min(100, targetRecord.ratio + 0.1);
      // 保留一位小数
      targetRecord.ratio = Math.round(targetRecord.ratio * 10) / 10;
    }
  } catch (error) {
    message.error("增加比例失败");
  }
};

/**
 * 处理核销操作
 * @param {object} record - 当前到款记录
 */
const handleVerification = async (record) => {
  selectedRecord.value = record;
  verificationModalVisible.value = true;
  resetVerificationForm();

  // 加载核销状态数据
  if (record.id) {
    await loadPaymentVerificationStatus(record.id);
  }

  // 自动加载当前客户的合同列表
  if (record.customerName) {
    await loadCustomerContracts(record.customerName);
    // 同时加载客户的比例配置，保证数据统一
    await loadCustomerRatioConfig(record.customerName);
  }
};

/**
 * 从核销页面打开比例配置模态框
 */
const openRatioConfigModal = () => {
  if (!selectedRecord.value || !selectedRecord.value.customerName) {
    message.warning("请先选择客户记录");
    return;
  }

  // 设置标识，表示从核销页面打开
  isFromVerificationModal.value = true;

  // 关闭核销模态框，打开比例配置模态框
  verificationModalVisible.value = false;

  // 调用原有的比例配置处理函数
  handleRatioAdjustment(selectedRecord.value);
};

/**
 * 模态框确认
 */
const handleModalOk = async () => {
  try {
    await formRef.value.validateFields();
    modalLoading.value = true;

    const paymentData = {
      customer_name: formData.customerName,
      payment_date: formData.arrivalDate.format("YYYY-MM-DD"),
      amount: formData.arrivalAmount,
      payment_type: formData.arrivalType,
      description: formData.arrivalType2 || "",
      verification_status:
        formData.verificationStatus === "待核销"
          ? "pending"
          : formData.verificationStatus === "部分核销"
            ? "partial"
            : "completed",
    };

    if (isEdit.value) {
      // 更新记录
      await updatePayment(selectedRecord.value.id, paymentData);
      message.success("更新成功");
    } else {
      // 新增记录
      await createPayment(paymentData);
      message.success("新增成功");
    }

    modalVisible.value = false;
    resetForm();

    // 重新加载数据
    await loadPaymentList();
  } catch (error) {
    message.error(
      error.response?.data?.message ||
        (isEdit.value ? "更新失败，请重试" : "新增失败，请重试"),
    );
  } finally {
    modalLoading.value = false;
  }
};

/**
 * 模态框取消
 */
const handleModalCancel = () => {
  modalVisible.value = false;
  resetForm();
};

const getRatioValueByType = (paymentType) => {
  const target = ratioConfigData.value.find(
    (item) => item.paymentType === paymentType,
  );
  const ratio = parseFloat(target?.ratio || 0);
  return Number.isFinite(ratio) ? ratio : 0;
};

const roundAmount = (value) => {
  const numberValue = Number(value);
  if (!Number.isFinite(numberValue)) return 0;
  return Math.round(numberValue * 100) / 100;
};

const fetchBatchVerifiedAmounts = async (contractNo, batchTotalAmount) => {
  if (!contractNo) {
    return { prepayment: 0, material: 0 };
  }
  try {
    const response = await getContractVerificationDetails({
      contract_no: contractNo,
      customer_name: selectedRecord.value?.customerName || "",
    });
    const items =
      response?.results ||
      response?.data?.results ||
      response?.data ||
      response?.results ||
      [];
    const normalizedItems = Array.isArray(items) ? items : [];
    const isSameBatchValue = (item) => {
      const rawValue =
        item.batch_value ?? item.batchValue ?? item.batch_value ?? 0;
      const batchValue = parseFloat(rawValue);
      if (!Number.isFinite(batchValue) || batchValue <= 0) {
        return true;
      }
      if (!Number.isFinite(batchTotalAmount) || batchTotalAmount <= 0) {
        return true;
      }
      return Math.abs(batchValue - batchTotalAmount) <= 0.01;
    };
    const result = normalizedItems.reduce(
      (accumulator, item) => {
        if (item.is_receivable || item.writeoff_type === "receivable") {
          return accumulator;
        }
        if (item.is_batch_related === false) {
          return accumulator;
        }
        if (!isSameBatchValue(item)) {
          return accumulator;
        }
        const writeoffInfo = item.writeoff_details || item.writeoff || {};
        if (writeoffInfo.status === "cancelled") {
          return accumulator;
        }
        const amount = parseFloat(item.amount || 0);
        if (!Number.isFinite(amount) || amount === 0) {
          return accumulator;
        }
        const multiplier = writeoffInfo.type === "reverse" ? -1 : 1;
        if (item.writeoff_type === "prepayment") {
          accumulator.prepayment += amount * multiplier;
        }
        if (item.writeoff_type === "material") {
          accumulator.material += amount * multiplier;
        }
        const remainingPrepayment =
          item.remaining_prepayment ?? item.remainingPrepayment;
        const remainingMaterial =
          item.remaining_material ?? item.remainingMaterial;
        const hasCarryover =
          (remainingPrepayment !== null && remainingPrepayment !== undefined) ||
          (remainingMaterial !== null && remainingMaterial !== undefined);
        if (hasCarryover) {
          const writeoffDate =
            writeoffInfo.writeoff_date || writeoffInfo.writeoffDate;
          const timestamp = writeoffDate ? new Date(writeoffDate).getTime() : 0;
          if (timestamp >= accumulator.remainingTimestamp) {
            accumulator.remainingTimestamp = timestamp;
            accumulator.remainingPrepayment = parseFloat(
              remainingPrepayment || 0,
            );
            accumulator.remainingMaterial = parseFloat(remainingMaterial || 0);
          }
        }
        return accumulator;
      },
      {
        prepayment: 0,
        material: 0,
        remainingPrepayment: null,
        remainingMaterial: null,
        remainingTimestamp: 0,
      },
    );
    return {
      prepayment: roundAmount(result.prepayment),
      material: roundAmount(result.material),
      remainingPrepayment:
        result.remainingPrepayment !== null
          ? roundAmount(result.remainingPrepayment)
          : null,
      remainingMaterial:
        result.remainingMaterial !== null
          ? roundAmount(result.remainingMaterial)
          : null,
      hasCarryover:
        result.remainingPrepayment !== null ||
        result.remainingMaterial !== null,
    };
  } catch (error) {
    return { prepayment: 0, material: 0 };
  }
};

const buildSummaryRatioDetails = async (totalAmount) => {
  const baseBatchAmount = parseFloat(batchSummaryRaw.value.batchAmount || 0);
  const prepaymentRatio = getRatioValueByType("预付款");
  const materialRatio = getRatioValueByType("备料款");
  const arrivalRatio = getRatioValueByType("到货款");
  const acceptanceRatio = getRatioValueByType("验收款");
  const warrantyRatio = getRatioValueByType("质保款");
  const contractNo =
    selectedContractInfo.value?.value || verificationFormData.contractId || "";
  const verifiedAmounts = await fetchBatchVerifiedAmounts(
    contractNo,
    baseBatchAmount,
  );
  const expectedPrepayment = roundAmount(
    (baseBatchAmount * prepaymentRatio) / 100,
  );
  const expectedMaterial = roundAmount((baseBatchAmount * materialRatio) / 100);
  const remainingPrepayment = verifiedAmounts.hasCarryover
    ? Math.max(0, roundAmount(verifiedAmounts.remainingPrepayment || 0))
    : Math.max(0, roundAmount(expectedPrepayment - verifiedAmounts.prepayment));
  const remainingMaterial = verifiedAmounts.hasCarryover
    ? Math.max(0, roundAmount(verifiedAmounts.remainingMaterial || 0))
    : Math.max(0, roundAmount(expectedMaterial - verifiedAmounts.material));
  let remainingAmount = roundAmount(totalAmount);
  const prepaymentAlloc = Math.min(remainingAmount, remainingPrepayment);
  remainingAmount = roundAmount(remainingAmount - prepaymentAlloc);
  const materialAlloc = Math.min(remainingAmount, remainingMaterial);
  remainingAmount = roundAmount(remainingAmount - materialAlloc);
  const tailRatioTotal = arrivalRatio + acceptanceRatio + warrantyRatio;
  let arrivalAlloc = 0;
  let acceptanceAlloc = 0;
  let warrantyAlloc = 0;
  if (remainingAmount > 0 && tailRatioTotal > 0) {
    arrivalAlloc = roundAmount(
      (remainingAmount * arrivalRatio) / tailRatioTotal,
    );
    acceptanceAlloc = roundAmount(
      (remainingAmount * acceptanceRatio) / tailRatioTotal,
    );
    warrantyAlloc = roundAmount(
      remainingAmount - arrivalAlloc - acceptanceAlloc,
    );
  } else {
    arrivalAlloc = Math.max(0, remainingAmount);
  }
  summaryRemainingState.value = {
    prepayment: Math.max(0, roundAmount(remainingPrepayment - prepaymentAlloc)),
    material: Math.max(0, roundAmount(remainingMaterial - materialAlloc)),
  };
  const toRatio = (amount) => {
    if (!Number.isFinite(baseBatchAmount) || baseBatchAmount <= 0) {
      return 0;
    }
    return roundAmount((amount / baseBatchAmount) * 100);
  };
  const details = [];
  if (prepaymentAlloc > 0) {
    details.push({
      key: details.length + 1,
      paymentType: "预付款",
      ratio: toRatio(prepaymentAlloc),
      amount: roundAmount(prepaymentAlloc),
      description: "预付款核销",
      index: details.length,
    });
  }
  if (materialAlloc > 0) {
    details.push({
      key: details.length + 1,
      paymentType: "备料款",
      ratio: toRatio(materialAlloc),
      amount: roundAmount(materialAlloc),
      description: "备料款核销",
      index: details.length,
    });
  }
  if (arrivalAlloc > 0) {
    details.push({
      key: details.length + 1,
      paymentType: "到货款",
      ratio: toRatio(arrivalAlloc),
      amount: roundAmount(arrivalAlloc),
      description: "货款核销",
      index: details.length,
    });
  }
  if (acceptanceAlloc > 0) {
    details.push({
      key: details.length + 1,
      paymentType: "验收款",
      ratio: toRatio(acceptanceAlloc),
      amount: roundAmount(acceptanceAlloc),
      description: "验收款核销",
      index: details.length,
    });
  }
  if (warrantyAlloc > 0) {
    details.push({
      key: details.length + 1,
      paymentType: "质保款",
      ratio: toRatio(warrantyAlloc),
      amount: roundAmount(warrantyAlloc),
      description: "质保款核销",
      index: details.length,
    });
  }
  return details;
};

const generateRatioDetails = async () => {
  if (
    !verificationFormData.currentVerificationAmount ||
    verificationFormData.currentVerificationAmount <= 0
  ) {
    message.warning("请先输入有效的核销金额");
    return;
  }

  if (totalRatio.value !== 100) {
    message.error(
      `当前总比例为${totalRatio.value.toFixed(
        1,
      )}%，必须等于100%才能生成预览，请先调整比例配置`,
    );
    return;
  }

  if (!currentConfigInfo.value.isActive) {
    message.warning("当前比例配置未启用，请先启用配置后再生成预览");
    return;
  }

  // 验证是否有有效的比例配置数据
  if (!ratioConfigData.value || ratioConfigData.value.length === 0) {
    message.error("没有找到比例配置数据，请先配置付款比例");
    return;
  }

  // 验证是否有比例大于0的配置项
  const validConfigs = ratioConfigData.value.filter(
    (config) => config.ratio > 0,
  );
  if (validConfigs.length === 0) {
    message.error("所有付款类型的比例都为0，请先设置有效的比例配置");
    return;
  }

  const totalAmount = parseFloat(
    verificationFormData.currentVerificationAmount,
  );

  if (selectedBatch.value?.isSummary && totalAmount > 0) {
    const details = await buildSummaryRatioDetails(totalAmount);
    ratioVerificationDetails.value = details;
    selectedRatioItems.value = details.map((detail) => detail.key);
    message.success(`预览生成成功！将按顺序分配到${details.length}个付款类型`);
    return;
  }

  // 根据当前配置的比例计算各付款类型的核销金额
  const details = ratioConfigData.value.map((config, index) => {
    const amount = (totalAmount * config.ratio) / 100;
    return {
      key: index + 1, // 表格行key
      paymentType: config.paymentType,
      ratio: config.ratio,
      amount: amount,
      description: config.description || "",
      index: index, // 用于排序和标识
    };
  });

  // 更新按比例核销明细数据
  ratioVerificationDetails.value = details;
  summaryRemainingState.value = { prepayment: 0, material: 0 };

  // 验证总金额是否正确
  const calculatedTotal = details.reduce((sum, item) => sum + item.amount, 0);
  const difference = Math.abs(calculatedTotal - totalAmount);

  if (difference > 0.01) {
    // 如果存在舍入误差，调整最后一项的金额
    const lastIndex = details.length - 1;
    ratioVerificationDetails.value[lastIndex].amount =
      totalAmount -
      details.slice(0, lastIndex).reduce((sum, item) => sum + item.amount, 0);
  }

  message.success(`预览生成成功！将按比例分配到${details.length}个付款类型`);

  // 重置选中状态
  selectedRatioItems.value = [];
};

/**
 * 处理单个比例项目的选择
 */
const handleRatioItemSelect = (record, selected) => {
  if (selected) {
    if (!selectedRatioItems.value.includes(record.key)) {
      selectedRatioItems.value.push(record.key);
    }
  } else {
    const index = selectedRatioItems.value.indexOf(record.key);
    if (index > -1) {
      selectedRatioItems.value.splice(index, 1);
    }
  }
};

/**
 * 处理全选/取消全选
 */
const handleRatioSelectAll = (selected) => {
  if (selected) {
    selectedRatioItems.value = ratioVerificationDetails.value.map(
      (item) => item.key,
    );
  } else {
    selectedRatioItems.value = [];
  }
};

/**
 * 计算按比例核销明细（输入金额变化时自动计算）
 */
const calculateRatioDetails = async () => {
  if (
    verificationFormData.verificationMethod === "按比例核销" &&
    verificationFormData.currentVerificationAmount &&
    verificationFormData.currentVerificationAmount > 0 &&
    totalRatio.value === 100 &&
    currentConfigInfo.value.isActive
  ) {
    const totalAmount = parseFloat(
      verificationFormData.currentVerificationAmount,
    );

    if (selectedBatch.value?.isSummary && totalAmount > 0) {
      const details = await buildSummaryRatioDetails(totalAmount);
      ratioVerificationDetails.value = details;
      return;
    }

    const details = ratioConfigData.value.map((config, index) => {
      const amount = (totalAmount * config.ratio) / 100;
      return {
        key: index + 1,
        paymentType: config.paymentType,
        ratio: config.ratio,
        amount: amount,
        description: config.description || "",
        index: index,
      };
    });

    // 处理舍入误差
    const calculatedTotal = details.reduce((sum, item) => sum + item.amount, 0);
    const difference = Math.abs(calculatedTotal - totalAmount);

    if (difference > 0.01) {
      const lastIndex = details.length - 1;
      details[lastIndex].amount =
        totalAmount -
        details.slice(0, lastIndex).reduce((sum, item) => sum + item.amount, 0);
    }

    ratioVerificationDetails.value = details;
    summaryRemainingState.value = { prepayment: 0, material: 0 };
  } else {
    // 清空预览数据
    ratioVerificationDetails.value = [];
    summaryRemainingState.value = { prepayment: 0, material: 0 };
  }
};

/**
 * 计算按比例核销明细（已废弃，保留兼容性）
 * @param {number} totalAmount - 总核销金额
 */

/**
 * 核销确认处理
 */
const handleVerificationConfirm = async () => {
  // 防抖机制：防止快速连续点击（500ms内只允许一次操作）
  const currentTime = Date.now();
  if (currentTime - lastVerificationTime.value < 500) {
    return;
  }
  lastVerificationTime.value = currentTime;

  // 防止重复提交 - 在函数开始就设置loading状态
  if (verificationLoading.value) {
    return;
  }

  verificationLoading.value = true;

  try {
    // 表单验证
    await verificationFormRef.value.validateFields();

    // 验证核销明细项 - 根据核销方式选择不同的验证逻辑
    if (verificationFormData.verificationMethod === "手动核销") {
      if (!validateVerificationItems()) {
        message.error("请检查核销明细项的填写");
        verificationLoading.value = false;
        return;
      }
    } else if (verificationFormData.verificationMethod === "按比例核销") {
      // 按比例核销的验证逻辑已在后面的专门检查中处理
      // 这里不需要验证verificationItems，因为按比例核销使用ratioVerificationDetails
    }

    // 检查核销总金额是否超出可核销金额
    const totalAmount = getTotalVerificationAmount();
    const batchTypeMap = {
      到货款: "arrival",
      预付款: "prepayment",
      备料款: "material",
      验收款: "acceptance",
      质保款: "warranty",
    };

    if (totalAmount <= 0) {
      message.error("核销总金额必须大于0");
      verificationLoading.value = false;
      return;
    }

    // 检查是否选择了合同（对于到货款类型建议选择合同）
    if (
      verificationFormData.verificationType === "到货款" &&
      !verificationFormData.contractId
    ) {
      message.warning(
        "建议选择关联合同以获取发货批次信息，如果继续将以手动核销方式处理",
      );
    }

    // 如果选择了合同，检查合同状态和终止结算状态
    if (verificationFormData.contractId && selectedContractInfo.value) {
      const contractNo = verificationFormData.contractId;

      // 检查合同状态是否为已终止
      const contractStatus =
        selectedContractInfo.value.htzt || selectedContractInfo.value.status;
      if (contractStatus === "1" || contractStatus === 1) {
        message.error("该合同已终止，不能进行核销操作");
        verificationLoading.value = false;
        return;
      }

      // 检查合同是否已完成终止结算
      try {
        const settlementResponse = await getContractSettlements({
          contract: contractNo,
          status: "completed",
          page_size: 1,
        });

        if (
          settlementResponse &&
          settlementResponse.results &&
          settlementResponse.results.length > 0
        ) {
          message.error("该合同已完成终止结算，不能进行核销操作");
          verificationLoading.value = false;
          return;
        }
      } catch (error) {
        // 如果查询失败，记录日志但不阻止核销（避免影响正常流程）
        console.warn("检查合同终止结算记录失败:", error);
      }
    }

    // 按比例核销时验证总比例和预览数据
    if (verificationFormData.verificationMethod === "按比例核销") {
      // 验证核销金额
      if (
        !verificationFormData.currentVerificationAmount ||
        verificationFormData.currentVerificationAmount <= 0
      ) {
        message.error("请先输入有效的核销金额");
        verificationLoading.value = false;
        return;
      }

      // 验证比例配置是否启用
      if (!currentConfigInfo.value.isActive) {
        message.error("当前比例配置未启用，请先启用配置后再进行按比例核销");
        verificationLoading.value = false;
        return;
      }

      // 验证总比例
      if (totalRatio.value !== 100) {
        message.error(
          `总比例为${totalRatio.value.toFixed(
            1,
          )}%，必须等于100%，请先调整比例配置`,
        );
        verificationLoading.value = false;
        return;
      }

      // 验证是否生成了预览数据
      if (
        !ratioVerificationDetails.value ||
        ratioVerificationDetails.value.length === 0
      ) {
        message.error("请先点击'生成预览'按钮生成按比例核销明细");
        verificationLoading.value = false;
        return;
      }

      // 验证预览数据的总金额是否与当前核销金额一致
      const previewTotal = ratioVerificationDetails.value.reduce(
        (sum, item) => sum + item.amount,
        0,
      );
      const difference = Math.abs(
        previewTotal - verificationFormData.currentVerificationAmount,
      );
      if (difference > 0.01) {
        message.error(
          `预览数据总金额(￥${formatNumber(
            previewTotal,
          )})与当前核销金额(￥${formatNumber(
            verificationFormData.currentVerificationAmount,
          )})不一致，请重新生成预览`,
        );
        verificationLoading.value = false;
        return;
      }

      // 验证是否选择了核销项目
      if (!selectedRatioItems.value || selectedRatioItems.value.length === 0) {
        message.error("请选择要核销的项目");
        verificationLoading.value = false;
        return;
      }
    }

    // 构建发货批次数据 - 只包含用户实际选择的批次
    let pcdata = [];

    // 检查是否有选中的批次数据
    if (selectedBatch.value) {
      if (selectedBatch.value.isSummary) {
        const summaryChildren =
          selectedBatch.value.children || batchData.value?.[0]?.children || [];
        pcdata = summaryChildren.map((batch) => ({
          batchNo:
            batch.batchNumber ||
            batch.originalData?.batchNo ||
            batch.originalData?.batch_no ||
            "",
          deliveryDate:
            batch.shipmentDate ||
            batch.originalData?.deliveryDate ||
            batch.originalData?.delivery_date ||
            "",
          batchAmount:
            parseFloat(batch.batchAmount) ||
            parseFloat(batch.originalData?.batchAmount) ||
            parseFloat(batch.originalData?.amount) ||
            0,
          quantity: batch.quantity || batch.originalData?.quantity || 0,
          htbh:
            selectedContractInfo.value?.value ||
            verificationFormData.contractId ||
            "",
          userid: userStore.user?.id || 1,
          headzj: batch.originalData?.headzj || "",
          bobyzj: batch.originalData?.bobyzj || "",
          shouldVerify: parseFloat(batch.shouldVerify) || 0,
          verified: parseFloat(batch.verified) || 0,
          receivableAmount: parseFloat(batch.receivableAmount) || 0,
          totalVerified: parseFloat(batch.totalVerified) || 0,
          totalUnverified: parseFloat(batch.totalUnverified) || 0,
          verificationStatus: batch.verificationStatus || "未核销",
          originalData: batch.originalData || {},
          writeoffType:
            verificationFormData.verificationType === "到货款"
              ? "arrival"
              : "prepayment",
          description:
            verificationFormData.verificationDescription || "批次汇总核销",
          isBatchRelated: true,
          batchVerificationType:
            verificationFormData.verificationType || "到货款",
        }));
      } else {
        const batch = selectedBatch.value;
        pcdata = [
          {
            batchNo:
              batch.batchNumber ||
              batch.originalData?.batchNo ||
              batch.originalData?.batch_no ||
              "",
            deliveryDate:
              batch.shipmentDate ||
              batch.originalData?.deliveryDate ||
              batch.originalData?.delivery_date ||
              "",
            batchAmount:
              parseFloat(batch.batchAmount) ||
              parseFloat(batch.originalData?.batchAmount) ||
              parseFloat(batch.originalData?.amount) ||
              0,
            quantity: batch.quantity || batch.originalData?.quantity || 0,
            htbh:
              selectedContractInfo.value?.value ||
              verificationFormData.contractId ||
              "",
            userid: userStore.user?.id || 1,
            headzj: batch.originalData?.headzj || "",
            bobyzj: batch.originalData?.bobyzj || "",
            shouldVerify: parseFloat(batch.shouldVerify) || 0,
            verified: parseFloat(batch.verified) || 0,
            receivableAmount: parseFloat(batch.receivableAmount) || 0,
            totalVerified: parseFloat(batch.totalVerified) || 0,
            totalUnverified: parseFloat(batch.totalUnverified) || 0,
            verificationStatus: batch.verificationStatus || "未核销",
            originalData: batch.originalData || {},
            writeoffType:
              batchTypeMap[verificationFormData.verificationType] || "arrival",
            description:
              verificationFormData.verificationDescription || "批次核销",
            isBatchRelated: true,
            batchVerificationType:
              verificationFormData.verificationType || "到货款",
          },
        ];
      }
    } else if (batchData.value && batchData.value.length > 0) {
      // 如果没有选中特定批次，但有批次数据，则使用第一个批次作为默认选择
      // 注意：这里为了兼容性，如果用户没有点击批次核销按钮，直接点击总核销按钮
      message.warning(
        "建议先选择具体的发货批次进行核销，现在将以无批次方式处理",
      );
      pcdata = [];
    } else {
      // 如果没有发货批次数据，创建一个基础的核销记录
      pcdata = [
        {
          // 基础信息，使用合同和核销信息
          batchNo: "",
          deliveryDate: "",
          batchAmount: 0,

          // 核销相关信息
          htbh:
            selectedContractInfo.value?.value ||
            verificationFormData.contractId ||
            "",
          userid: userStore.user?.id || 1,

          // 核销金额信息
          shouldVerify: verificationFormData.currentVerificationAmount,
          verified: 0,
          receivableAmount: verificationFormData.currentVerificationAmount,
          totalVerified: 0,
          totalUnverified: verificationFormData.currentVerificationAmount,

          // 核销状态
          verificationStatus: "待核销",

          // 核销类型和描述
          writeoffType:
            batchTypeMap[verificationFormData.verificationType] || "arrival",
          description:
            verificationFormData.verificationDescription ||
            "手动核销（无发货批次）",

          // 标识这不是基于批次的核销
          isBatchRelated: false,
          batchVerificationType:
            verificationFormData.verificationType || "到货款",
        },
      ];
    }

    // 确保有有效的操作人ID
    if (!userStore.user?.id) {
      message.error("当前用户信息不存在，无法进行核销操作");
      return;
    }

    // 调用核销API
    const verificationData = {
      // === 核销记录主体信息 ===
      writeoff_date:
        verificationFormData.verificationDate?.format("YYYY-MM-DD") ||
        new Date().toISOString().split("T")[0],
      operator_id: userStore.user.id, // 操作员ID (必填)
      payment_id: selectedRecord.value.id, // 到款ID (必填)
      type: "writeoff", // 核销类型: "writeoff"(核销) / "reverse"(反核销)
      status: "confirmed", // 状态: "draft"(草稿) / "confirmed"(已确认)
      amount: totalAmount, // 核销总金额 (可选，会自动计算)
      contract_no:
        selectedContractInfo.value?.value ||
        verificationFormData.contractId ||
        "", // 合同编号 (可选)
      contract_total_amount: parseFloat(
        selectedContractInfo.value?.htjehs || 0,
      ), // 合同总金额 (用于自动创建合同)
      customer_name: selectedRecord.value.customerName || "", // 客户名称 (可选)
      remark: verificationFormData.verificationDescription || "", // 备注 (可选)

      // 添加调试信息
      debug_user_info: {
        current_user_id: userStore.user?.id,
        current_username: userStore.user?.username,
        is_logged_in: userStore.isLoggedIn,
      },

      // === 核销明细数据 ===
      items:
        verificationFormData.verificationMethod === "按比例核销" &&
        ratioVerificationDetails.value.length > 0
          ? // 按比例核销：只为用户选择的付款类型创建核销项目
            ratioVerificationDetails.value
              .filter((detail) => selectedRatioItems.value.includes(detail.key))
              .map((detail) => ({
                payment: selectedRecord.value.id, // 到款记录ID (必填)
                contract_no:
                  selectedContractInfo.value?.value ||
                  verificationFormData.contractId ||
                  "", // 合同编号 (可选)
                order: null, // 订单ID (可选)
                delivery: null, // 发货记录ID (可选)
                amount: detail.amount, // 该付款类型的核销金额 (必填，>0)
                writeoff_type:
                  detail.paymentType === "预付款"
                    ? "prepayment"
                    : detail.paymentType === "到货款"
                      ? "arrival"
                      : detail.paymentType === "验收款"
                        ? "acceptance"
                        : detail.paymentType === "备料款"
                          ? "material"
                          : detail.paymentType === "质保款"
                            ? "warranty"
                            : "arrival", // 根据付款类型设置核销类型
                type:
                  detail.paymentType === "预付款"
                    ? "prepayment"
                    : detail.paymentType === "到货款"
                      ? "arrival"
                      : detail.paymentType === "验收款"
                        ? "acceptance"
                        : detail.paymentType === "备料款"
                          ? "material"
                          : detail.paymentType === "质保款"
                            ? "warranty"
                            : "arrival", // 类型别名

                // 按比例核销特有字段
                payment_type: detail.paymentType, // 付款类型名称
                ratio_percentage: detail.ratio, // 核销比例
                ratio_verification: true, // 标记为比例核销
                description: `${detail.paymentType}按比例核销(${detail.ratio}%)`, // 核销说明

                // 批次核销相关字段 (可选)
                is_batch_related: batchData.value && batchData.value.length > 0, // 是否批次相关核销
                batch_verification_type:
                  batchTypeMap[verificationFormData.verificationType] ||
                  "arrival", // 批次核销类型

                // 应收账款相关字段 (可选)
                is_receivable: false, // 是否为应收账款记录
                batch_value: batchData.value.reduce(
                  (sum, batch) => sum + (parseFloat(batch.batchAmount) || 0),
                  0,
                ), // 批次货值
                receivable_percentage: 0, // 应收比例
                ...(selectedBatch.value?.isSummary
                  ? {
                      remaining_prepayment:
                        summaryRemainingState.value.prepayment,
                      remaining_material: summaryRemainingState.value.material,
                    }
                  : {}),
              }))
          : // 手动核销：使用多明细项数据结构
            verificationFormData.verificationItems.map((item) => ({
              payment: selectedRecord.value.id, // 到款记录ID (必填)
              contract_no:
                selectedContractInfo.value?.value ||
                verificationFormData.contractId ||
                "", // 合同编号 (可选)
              order: null, // 订单ID (可选)
              delivery: null, // 发货记录ID (可选)
              amount: parseFloat(item.amount) || 0, // 核销金额 (必填，>0)
              writeoff_type:
                item.writeoffType === "预付款"
                  ? "prepayment"
                  : item.writeoffType === "到货款"
                    ? "arrival"
                    : item.writeoffType === "验收款"
                      ? "acceptance"
                      : item.writeoffType === "备料款"
                        ? "material"
                        : item.writeoffType === "质保款"
                          ? "warranty"
                          : "arrival", // 核销类型 (必填)
              type:
                item.writeoffType === "预付款"
                  ? "prepayment"
                  : item.writeoffType === "到货款"
                    ? "arrival"
                    : item.writeoffType === "验收款"
                      ? "acceptance"
                      : item.writeoffType === "备料款"
                        ? "material"
                        : item.writeoffType === "质保款"
                          ? "warranty"
                          : "arrival", // 类型别名

              // 手动核销标记
              ratio_verification: false, // 标记为手动核销
              description:
                item.description ||
                verificationFormData.verificationDescription ||
                "手动核销", // 核销说明

              // 批次核销相关字段 (可选)
              is_batch_related: batchData.value && batchData.value.length > 0, // 是否批次相关核销
              batch_verification_type:
                batchTypeMap[item.writeoffType] || "arrival", // 批次核销类型
              ratio_percentage: 0, // 手动核销无比例

              // 应收账款相关字段 (可选)
              is_receivable: false, // 是否为应收账款记录
              batch_value: batchData.value.reduce(
                (sum, batch) => sum + (parseFloat(batch.batchAmount) || 0),
                0,
              ), // 批次货值
              receivable_percentage: 0, // 应收比例
            })),

      // === 发货数据 (用于自动创建出库记录) ===
      pcdata: pcdata.map((batch) => {
        const mappedBatch = {
          htbh:
            batch.htbh ||
            selectedContractInfo.value?.value ||
            verificationFormData.contractId ||
            "", // 合同编号 (必填)
          userid: batch.userid || userStore.user?.id || 1, // 用户ID (必填)
          deliveryDate:
            batch.deliveryDate || new Date().toISOString().split("T")[0], // 发货日期 (必填)
          batchNo: batch.batchNo || "", // 批次号 (必填)
          batchAmount: parseFloat(batch.batchAmount) || 0, // 批次金额 (必填)
          quantity: batch.quantity || 0, // 数量 (必填)
          headzj: batch.headzj || batch.originalData?.headzj || "", // 表头主键 (必填)
          bobyzj: batch.bobyzj || batch.originalData?.bobyzj || "", // 表体主键 (必填)
        };

        // 添加调试日志
        console.log("Debug: pcdata映射批次数据:", {
          原始quantity: batch.quantity,
          originalData_quantity: batch.originalData?.quantity,
          最终quantity: mappedBatch.quantity,
          批次号: mappedBatch.batchNo,
        });

        return mappedBatch;
      }),
    };
    await createVerification(verificationData);
    let successMessage = `核销成功！本次核销金额：￥${formatNumber(
      getTotalVerificationAmount(),
    )}`;
    if (
      verificationFormData.verificationMethod === "按比例核销" &&
      ratioVerificationDetails.value.length > 0 &&
      selectedRatioItems.value.length > 0
    ) {
      const selectedDetails = ratioVerificationDetails.value.filter((detail) =>
        selectedRatioItems.value.includes(detail.key),
      );
      const detailsText = selectedDetails
        .map(
          (detail) =>
            `${detail.paymentType}:￥${formatNumber(detail.amount)}(${
              detail.ratio
            }%)`,
        )
        .join("，");
      successMessage += `\n按比例分配详情：${detailsText}`;
    }
    message.success(successMessage);

    verificationModalVisible.value = false;
    resetVerificationForm();

    // 重新加载数据
    await loadPaymentList();

    // 核销成功后刷新应收账款数据
    try {
      await receivableStore.refreshAllData();
    } catch (error) {}
  } catch (error) {
    // 更详细的错误处理
    let errorMessage = "核销失败，请重试";

    if (error.response) {
      // 服务器返回了错误响应
      const responseData = error.response.data;

      if (responseData) {
        if (typeof responseData === "string") {
          errorMessage = responseData;
        } else if (responseData.error) {
          errorMessage = responseData.error;
        } else if (responseData.message) {
          errorMessage = responseData.message;
        } else if (responseData.detail) {
          errorMessage = responseData.detail;
        }
      }

      // 特殊状态码处理
      if (error.response.status === 400) {
        errorMessage = `请求参数错误: ${errorMessage}`;
      } else if (error.response.status === 401) {
        errorMessage = "登录已过期，请重新登录";
      } else if (error.response.status === 403) {
        errorMessage = "权限不足，无法执行核销操作";
      } else if (error.response.status === 500) {
        errorMessage = "服务器内部错误，请稍后重试";
      }
    } else if (error.request) {
      // 请求已发送但没有收到响应
      errorMessage = "网络错误，请检查网络连接";
    } else if (error.errorFields) {
      // 表单验证错误
      errorMessage = "请完善表单信息";
    } else {
      // 其他错误
      errorMessage = error.message || "核销失败，请重试";
    }

    message.error(errorMessage);
  } finally {
    verificationLoading.value = false;
  }
};

/**
 * 日期禁用函数
 * @param {Object} current - 当前日期
 * @returns {boolean} 是否禁用
 */
const disabledDate = (current) => {
  // 禁用未来日期
  return current && current > dayjs().endOf("day");
};

/**
 * 判断批次是否已全部核销
 * @param {Object} record - 批次记录
 * @returns {boolean} 是否已全部核销
 */
const isRecordFullyVerified = (record) => {
  const totalAmount = parseFloat(record.batchAmount || 0);
  const verifiedAmount = parseFloat(record.verified || 0);
  const remainingAmount = totalAmount - verifiedAmount;
  return remainingAmount <= 0;
};

const handleBatchSummaryVerification = () => {
  if (!batchData.value.length) {
    message.warning("暂无批次数据，无法选择汇总核销");
    return;
  }
  const remainingAmount = batchSummaryRemainingValue.value;
  if (remainingAmount <= 0) {
    message.warning("汇总金额已全部核销，无需再次核销");
    return;
  }
  selectedBatch.value = {
    batchNumber: "汇总",
    batchAmount: batchSummaryRaw.value.batchAmount,
    verified: batchSummaryRaw.value.verified,
    isSummary: true,
  };
  verificationFormData.currentVerificationAmount = remainingAmount;
  verificationFormData.verificationDate = dayjs();
  verificationFormData.verificationDescription = "批次汇总核销";
  message.success(`已选择汇总，可核销金额：￥${remainingAmount.toFixed(2)}`);
};

/**
 * 批次核销处理
 * @param {Object} record - 批次记录
 */
const handleBatchVerification = async (record) => {
  // 检查是否有可核销的金额
  const totalAmount = parseFloat(record.batchAmount || 0);
  const verifiedAmount = parseFloat(record.verified || 0);
  const remainingAmount = totalAmount - verifiedAmount;

  if (remainingAmount <= 0) {
    message.warning("该批次已全部核销，无需再次核销");
    return;
  }

  // 记录当前选中的批次
  selectedBatch.value = record;

  // 获取批次号，优先使用record中的batchNumber字段
  const batchNumber = record.batchNumber || record.batchNo || "unknown";
  // 设置当前批次的loading状态
  batchVerificationLoading.value[batchNumber] = true;

  try {
    // 设置默认核销金额为剩余金额
    verificationFormData.currentVerificationAmount = remainingAmount;
    verificationFormData.verificationDate = dayjs();
    verificationFormData.verificationDescription = `批次${batchNumber}核销`;

    // 模拟核销操作时间（实际应用中可能需要调用API）
    await new Promise((resolve) => setTimeout(resolve, 1000));

    message.success(
      `已选择批次 ${batchNumber}，可核销金额：￥${remainingAmount.toFixed(2)}`,
    );

    // 核销成功后，更新批次数据
    // 使用更精确的查找方式：通过key或者多个字段匹配
    const batchIndex = batchData.value.findIndex((batch) => {
      // 优先通过key匹配（如果存在）
      if (record.key && batch.key) {
        return batch.key === record.key;
      }
      // 其次通过批次号匹配
      return batch.batchNumber === batchNumber;
    });

    if (batchIndex !== -1) {
      // 更新已核销金额（这里为演示，实际应用中应该从后端获取更新数据）
      batchData.value[batchIndex].verified = formatNumber(totalAmount);
      batchData.value[batchIndex].verificationStatus = "已核销";
    } else {
      message.error("更新批次状态失败，未找到对应记录");
    }
  } catch (error) {
    message.error("批次核销失败，请重试");
  } finally {
    // 清除loading状态
    batchVerificationLoading.value[batchNumber] = false;
  }
};

/**
 * 核销取消处理
 */
const handleVerificationCancel = () => {
  verificationModalVisible.value = false;
  resetVerificationForm();
};

/**
 * 重置表单
 */
const resetForm = () => {
  formData.customerName = "";
  formData.arrivalDate = null;
  formData.arrivalAmount = null;
  formData.arrivalType = "";
  formData.arrivalType2 = "";
  formData.verificationStatus = "待核销";
  formRef.value?.resetFields();
};

/**
 * 重置核销表单
 */
const resetVerificationForm = () => {
  verificationFormData.contractInfo = "请选择关联合同";
  verificationFormData.contractId = null;
  verificationFormData.verificationType = "到货款";
  verificationFormData.verificationMethod = "手动核销";
  verificationFormData.currentVerificationAmount = null;
  verificationFormData.verificationDate = null;
  verificationFormData.verificationDescription = "";

  // 清空按比例核销明细和预览数据
  ratioVerificationDetails.value = [];

  // 清空合同相关数据
  contractList.value = [];
  selectedContractInfo.value = {};

  // 清空发货批次数据
  batchData.value = [];
  selectedBatch.value = null; // 清空选中的批次

  // 清空批次核销loading状态
  batchVerificationLoading.value = {};

  // 重置核销状态数据
  verificationStatusData.value = {
    verifiedAmount: 0,
    remainingAmount: 0,
    totalAmount: 0,
    verificationRate: 0,
  };

  // 重置核销明细项
  verificationFormData.verificationItems = [
    {
      id: 1,
      writeoffType: "到货款",
      amount: null,
      description: "",
    },
  ];

  // 清除表单验证状态
  if (verificationFormRef.value) {
    verificationFormRef.value.clearValidate();
  }
};

/**
 * 添加核销明细项
 */
const addVerificationItem = () => {
  const newId =
    Math.max(...verificationFormData.verificationItems.map((item) => item.id)) +
    1;
  verificationFormData.verificationItems.push({
    id: newId,
    writeoffType: "到货款",
    amount: null,
    description: "",
  });
  validateVerificationItems();
};

/**
 * 删除核销明细项
 * @param {number} index - 要删除的明细项索引
 */
const removeVerificationItem = (index) => {
  if (verificationFormData.verificationItems.length > 1) {
    verificationFormData.verificationItems.splice(index, 1);
    validateVerificationItems();
  }
};

/**
 * 计算核销明细总金额
 * @returns {number} 总金额
 */
const getTotalVerificationAmount = () => {
  if (verificationFormData.verificationMethod === "按比例核销") {
    // 按比例核销时只计算选中项目的金额
    if (ratioVerificationDetails.value && selectedRatioItems.value) {
      return ratioVerificationDetails.value
        .filter((detail) => selectedRatioItems.value.includes(detail.key))
        .reduce((total, detail) => total + (detail.amount || 0), 0);
    }
    return 0;
  } else {
    // 手动核销时使用明细项总和
    return verificationFormData.verificationItems.reduce((total, item) => {
      return total + (parseFloat(item.amount) || 0);
    }, 0);
  }
};

/**
 * 验证核销明细项
 */
const validateVerificationItems = () => {
  const totalAmount = getTotalVerificationAmount();
  // 检查是否有明细项
  if (verificationFormData.verificationItems.length === 0) {
    message.error("请至少添加一个核销明细项");
    return false;
  }

  // 检查总金额是否为0
  if (totalAmount <= 0) {
    message.error("核销总金额必须大于0");
    return false;
  }

  // 检查是否有空的金额或类型
  const hasEmptyItems = verificationFormData.verificationItems.some(
    (item) => !item.writeoffType || !item.amount || item.amount <= 0,
  );

  if (hasEmptyItems) {
    message.error("请填写完整的核销明细信息（类型和金额不能为空）");
    return false;
  }

  // 检查是否有重复的核销类型（可选验证）
  const typeCount = {};
  for (const item of verificationFormData.verificationItems) {
    typeCount[item.writeoffType] = (typeCount[item.writeoffType] || 0) + 1;
  }

  const duplicateTypes = Object.keys(typeCount).filter(
    (type) => typeCount[type] > 1,
  );
  if (duplicateTypes.length > 0) {
    message.warning(`存在重复的核销类型：${duplicateTypes.join("、")}`);
    // 注意：这里只是警告，不阻止提交，因为可能确实需要同一类型的多个明细
  }

  return true;
};

/**
 * 加载客户合同列表
 * @param {string} customerName - 客户名称
 */
const loadCustomerContracts = async (customerName) => {
  if (!customerName) {
    console.log("loadCustomerContracts: 客户名称为空");
    contractList.value = [];
    return;
  }

  try {
    contractLoading.value = true;
    console.log("loadCustomerContracts: 开始加载客户合同", customerName);

    const response = await getCustomerContracts({
      customer_name: customerName,
    });

    console.log("loadCustomerContracts: API响应", response);

    // 根据实际API响应结构处理数据
    let contractData = [];
    if (response && response.data && Array.isArray(response.data)) {
      contractData = response.data;
    } else if (
      response &&
      response.results &&
      Array.isArray(response.results)
    ) {
      contractData = response.results;
    }

    if (contractData.length > 0) {
      contractList.value = contractData.map((contract) => ({
        id: contract.id,
        value: contract.contract_no || contract.htbh, // 合同编号
        label: `${contract.contract_no || contract.htbh} - ${
          contract.contract_name || contract.htmc
        }`, // 显示标签
        htmc: contract.contract_name || contract.htmc, // 合同名称
        htjehs: contract.total_amount || contract.htjehs, // 合同金额
        htzt: contract.status || contract.htzt, // 合同状态
        qyrq: contract.sign_date || contract.qyrq, // 签订日期
      }));
    } else {
      contractList.value = [];
    }
  } catch (error) {
    message.error("加载客户合同失败，请重试");
    contractList.value = [];
  } finally {
    contractLoading.value = false;
  }
};

/**
 * 处理合同选择变化
 * @param {string} contractId - 合同编号
 */
const handleContractChange = async (contractId) => {
  if (!contractId || contractId === "请选择关联合同") {
    selectedContractInfo.value = {};
    batchData.value = []; // 清空批次数据
    return;
  }

  // 总是从服务器获取合同详情以确保数据完整性
  try {
    const detailResponse = await getContractDetail(contractId);

    if (detailResponse && detailResponse.data) {
      const contractData = detailResponse.data;

      selectedContractInfo.value = {
        id: contractData.contractNo,
        value: contractData.contractNo,
        label: `${contractData.contractNo} - ${contractData.contractName}`,
        htmc: contractData.contractName,
        htjehs: contractData.totalAmount,
        htzt: contractData.status,
        qyrq: contractData.qyrq,
      };

      // 检查合同状态，如果已终止则禁止选择
      if (contractData.status === "1" || contractData.status === 1) {
        message.error("该合同已终止，不能进行核销操作");
        // 清空选择
        verificationFormData.contractId = null;
        verificationFormData.contractInfo = "";
        selectedContractInfo.value = {};
        return;
      }

      verificationFormData.contractInfo = selectedContractInfo.value.label;
      verificationFormData.contractId = contractId;

      await loadContractDeliveries(contractId);
    } else {
      const contract = contractList.value.find(
        (item) => item.value === contractId,
      );
      if (contract) {
        selectedContractInfo.value = contract;
        verificationFormData.contractInfo = contract.label;
        verificationFormData.contractId = contractId;
        await loadContractDeliveries(contractId);
      }
    }
  } catch (error) {
    message.error("加载合同详情失败");

    const contract = contractList.value.find(
      (item) => item.value === contractId,
    );
    if (contract) {
      selectedContractInfo.value = contract;
      verificationFormData.contractInfo = contract.label;
      verificationFormData.contractId = contractId;
      await loadContractDeliveries(contractId);
    }
  }
};

// 图表数据计算
const chartData = computed(() => {
  const data = arrivalAmounts.value;

  // 趋势数据 - 按月统计
  const trendData = {};
  data.forEach((item) => {
    const month = dayjs(item.到款日期).format("YYYY-MM");
    if (!trendData[month]) {
      trendData[month] = 0;
    }
    trendData[month] += item.到款总金额;
  });

  const trendDates = Object.keys(trendData).sort();
  const trendAmounts = trendDates.map((date) => trendData[date]);

  // 类型分布数据
  const typeData = {};
  data.forEach((item) => {
    if (!typeData[item.到款类型]) {
      typeData[item.到款类型] = 0;
    }
    typeData[item.到款类型] += item.到款总金额;
  });

  const typeDistribution = Object.entries(typeData).map(([name, value]) => ({
    name,
    value,
  }));

  return {
    trend: { dates: trendDates, amounts: trendAmounts },
    typeDistribution,
  };
});

// 初始化图表
const initCharts = async () => {
  chartLoading.value = true;
  try {
    await nextTick();

    // 模拟图表加载延迟
    await new Promise((resolve) => setTimeout(resolve, 800));

    if (trendChartRef.value) {
      trendChart = echarts.init(trendChartRef.value);
      updateTrendChart();
    }

    if (typeChartRef.value) {
      typeChart = echarts.init(typeChartRef.value);
      updateTypeChart();
    }
  } finally {
    chartLoading.value = false;
  }
};

// 更新趋势图表
const updateTrendChart = () => {
  if (!trendChart) return;

  const option = {
    tooltip: {
      trigger: "axis",
      formatter: "{b}: {c}元",
    },
    xAxis: {
      type: "category",
      data: chartData.value.trend.dates,
      axisLabel: {
        rotate: 45,
      },
    },
    yAxis: {
      type: "value",
      axisLabel: {
        formatter: "{value}元",
      },
    },
    series: [
      {
        name: "到款金额",
        type: "line",
        data: chartData.value.trend.amounts,
        smooth: true,
        lineStyle: {
          color: "#1890ff",
        },
        itemStyle: {
          color: "#1890ff",
        },
        areaStyle: {
          color: {
            type: "linear",
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: "rgba(24, 144, 255, 0.3)",
              },
              {
                offset: 1,
                color: "rgba(24, 144, 255, 0.1)",
              },
            ],
          },
        },
      },
    ],
  };

  trendChart.setOption(option);
};

// 更新类型分布图表
const updateTypeChart = () => {
  if (!typeChart) return;

  const option = {
    tooltip: {
      trigger: "item",
      formatter: "{a} <br/>{b}: {c}元 ({d}%)",
    },
    legend: {
      orient: "vertical",
      left: "left",
    },
    series: [
      {
        name: "到款类型",
        type: "pie",
        radius: "50%",
        data: chartData.value.typeDistribution,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: "rgba(0, 0, 0, 0.5)",
          },
        },
      },
    ],
  };

  typeChart.setOption(option);
};

/**
 * 加载收款记录列表
 */
const loadPaymentList = async () => {
  try {
    loading.value = true;

    const params = {
      page: pagination.value.current,
      page_size: pagination.value.pageSize,
      search: searchForm.customerName || undefined,
      payment_date_after:
        searchForm.arrivalDateRange?.[0]?.format("YYYY-MM-DD"),
      payment_date_before:
        searchForm.arrivalDateRange?.[1]?.format("YYYY-MM-DD"),
      payment_type: searchForm.arrivalType || undefined,
      verification_status: searchForm.verificationStatus || undefined,
    };

    // 移除undefined值
    Object.keys(params).forEach((key) => {
      if (params[key] === undefined) {
        delete params[key];
      }
    });

    const response = await getPaymentList(params);

    let dataToProcess = [];
    if (response && response.results && Array.isArray(response.results)) {
      dataToProcess = response.results;
    } else if (response && Array.isArray(response)) {
      dataToProcess = response;
    } else {
      dataToProcess = [];
    }

    // 转换后端数据格式为前端显示格式
    const transformedData = dataToProcess.map((item) => {
      // 调试：打印每条数据的状态信息
      console.log(
        `数据ID ${item.id} - 原始状态: ${
          item.status
        }, 转换后: ${convertVerificationStatusToChina(item.status)}`,
      );

      return {
        id: item.id,
        customerName: item.customer?.name || item.customer_name || "未知客户",
        arrivalDate:
          item.payment_date || item.arrival_date
            ? dayjs(item.payment_date || item.arrival_date).format("YYYY-MM-DD")
            : "--",
        arrivalAmount: parseFloat(item.amount || item.arrival_amount || 0),
        arrivalType: item.type || item.arrival_type, // 保持原始英文值，在显示时转换
        arrivalType2: item.type2 || item.arrival_type2 || "--",
        // 确保使用后端返回的正确状态
        verificationStatus: convertVerificationStatusToChina(item.status),
        receivableAmount: parseFloat(item.receivable_amount || 0),
        contractNumber: item.contract || item.contract_number || "无",
        description: item.description || item.remark || "",
        // 添加原始状态用于调试
        originalStatus: item.status,
      };
    });

    arrivalAmounts.value = transformedData;
    originalArrivalAmounts.value = [...transformedData];

    // 同时加载统计数据
    await loadStatistics();
  } catch (error) {
    message.error(error.response?.data?.message || "加载数据失败，请重试");
  } finally {
    loading.value = false;
  }
};

/**
 * 搜索处理 - 重新加载数据
 */
const handleSearchWithAPI = async () => {
  pagination.value.current = 1;
  await loadPaymentList();
};

/**
 * 表格变化处理 - 重新加载数据
 */
const handleTableChangeWithAPI = async (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  await loadPaymentList();
};

// 页面加载时初始化数据
// 监听过滤后的数据变化，更新分页总数
watch(
  filteredArrivalAmounts,
  (newData) => {
    pagination.value.total = newData.length;
  },
  { immediate: true },
);

onMounted(async () => {
  loading.value = true;
  try {
    // 首先加载收款记录列表（包含统计数据）
    await loadPaymentList();

    // 然后初始化图表
    await initCharts();
  } catch (error) {
    message.error("页面加载失败，请刷新重试");
  } finally {
    loading.value = false;
  }

  // 监听窗口大小变化，自适应图表
  const handleResize = () => {
    if (trendChart) {
      trendChart.resize();
    }
    if (typeChart) {
      typeChart.resize();
    }
  };

  window.addEventListener("resize", handleResize);

  // 组件卸载时移除监听器
  return () => {
    window.removeEventListener("resize", handleResize);
    if (trendChart) {
      trendChart.dispose();
    }
    if (typeChart) {
      typeChart.dispose();
    }
  };
});
</script>

<style scoped lang="scss">
.amount-text {
  font-weight: 600;
  color: #1890ff;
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

.moduleCardStyle:hover {
  box-shadow: none;
  transform: none;
}

/* 页面整体布局优化 */
.arrival-amount-page {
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
  transition: all 0.3s ease;
}

.filter-form .ant-btn-primary {
  background: #1890ff;
  border: none;
  box-shadow: none;
}

.filter-form .ant-btn-primary:hover {
  background: #40a9ff;
  transform: none;
  box-shadow: none;
}

.filter-form .ant-btn-default {
  background: #ffffff;
  border: 1px solid #d9d9d9;
}

.filter-form .ant-btn-default:hover {
  border-color: #1890ff;
  color: #1890ff;
  transform: none;
}

/* 统计卡片样式 */
.statistics-card {
  text-align: center;
}

.statistics-card:hover {
  transform: none;
  box-shadow: none;
}

.statistics-card :deep(.ant-statistic-title) {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.statistics-card :deep(.ant-statistic-content) {
  font-size: 24px;
  font-weight: bold;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .statistics-card :deep(.ant-statistic-content) {
    font-size: 20px;
  }

  .statistics-card :deep(.ant-statistic-title) {
    font-size: 12px;
  }

  /* 移动端筛选区域优化 */
  .ant-form-item {
    margin-bottom: 12px;
  }

  /* 移动端表格优化 */
  .ant-table-wrapper {
    overflow-x: auto;
  }

  /* 移动端按钮组优化 */
  .ant-btn {
    margin-bottom: 8px;
  }
}

@media (max-width: 576px) {
  .statistics-card :deep(.ant-statistic-content) {
    font-size: 18px;
  }

  .statistics-card :deep(.ant-statistic-title) {
    font-size: 11px;
  }

  /* 超小屏幕下的图表高度调整 */
  .chart-container {
    height: 250px !important;
  }
}

/* 图表容器响应式 */
.chart-container {
  height: 300px;
  width: 100%;
}

@media (max-width: 1200px) {
  .chart-container {
    height: 280px;
  }
}

/* 筛选区域响应式优化 */
@media (max-width: 992px) {
  .filter-form .ant-col {
    margin-bottom: 8px;
  }
}

/* 表格响应式优化 */
.ant-table-wrapper {
  overflow-x: auto;
}

.ant-table-thead > tr > th,
.ant-table-tbody > tr > td {
  white-space: nowrap;
  font-size: 13px;
}

.batch-summary-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.summary-title {
  font-weight: 600;
  color: #1890ff;
}

.summary-item {
  color: #555;
}

.summary-toggle {
  margin-left: auto;
  color: #999;
}

@media (max-width: 768px) {
  .ant-table-thead > tr > th,
  .ant-table-tbody > tr > td {
    padding: 8px 4px;
    font-size: 12px;
  }

  .ant-btn-sm {
    padding: 0 4px;
    font-size: 11px;
  }
}

/* 表格交互效果 */
.ant-table-tbody > tr {
  transition: none;
}

.ant-table-tbody > tr:hover {
  background-color: #f5f5f5 !important;
  transform: none;
  box-shadow: none;
}

/* 按钮交互效果 */
.ant-btn {
  transition: none;
}

.ant-btn:hover {
  transform: none;
}

/* 统计卡片数字动画 */
.statistics-card :deep(.ant-statistic-content-value) {
  transition: all 0.5s ease;
}

/* 加载状态优化 */
.ant-spin-container {
  transition: opacity 0.3s ease;
}

/* 表单输入框聚焦效果 */
.ant-input:focus,
.ant-select-focused .ant-select-selector {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
  transform: scale(1.02);
  transition: all 0.3s ease;
}

/* 模态框动画优化 */
.ant-modal {
  .ant-modal-content {
    border-radius: 12px;
    overflow: hidden;
  }

  .ant-modal-header {
    background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
    border-bottom: 1px solid #f0f0f0;
  }
}

/* 页面进入动画 */
.arrival-amount-page {
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 卡片进入动画 */
.moduleCardStyle {
  animation: slideInUp 0.8s ease-out;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 统计卡片依次进入动画 */
.statistics-card:nth-child(1) {
  animation-delay: 0.1s;
}
.statistics-card:nth-child(2) {
  animation-delay: 0.2s;
}
.statistics-card:nth-child(3) {
  animation-delay: 0.3s;
}
.statistics-card:nth-child(4) {
  animation-delay: 0.4s;
}

/* 核销模态框样式 */
.verification-modal-content {
  padding: 8px 0;
}

.customer-section {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
  border-left: 4px solid #1890ff;
}

.customer-name {
  display: flex;
  align-items: center;
}

.customer-name .label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
  min-width: 80px;
}

.customer-name .value {
  font-size: 14px;
  color: #262626;
  font-weight: 500;
}

.contract-section {
  background: #fafafa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.info-item .label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
  min-width: 100px;
  flex-shrink: 0;
}

.info-item .value {
  font-size: 14px;
  color: #262626;
  font-weight: 500;
  flex: 1;
}

.info-item .value.highlight {
  color: #1890ff;
  font-weight: 600;
}

.batch-section {
  margin-bottom: 20px;
}

.batch-section h4 {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.verification-form-section {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
  border-left: 4px solid #52c41a;
}

.verification-form-section h4 {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.amount-hint {
  font-size: 12px;
  color: #ff4d4f;
  margin-top: 4px;
}

.verification-details-section {
  background: #fafafa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.verification-details-section h4 {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.details-summary {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #fff;
  border-radius: 6px;
  border: 1px solid #f0f0f0;
}

.summary-item .label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.summary-item .value {
  font-size: 14px;
  color: #262626;
  font-weight: 600;
}

.summary-item .value.highlight {
  color: #1890ff;
  font-size: 16px;
}

.verification-actions {
  text-align: right;
  padding-top: 16px;
  border-top: 1px solid #e8e8e8;
}

/* 自定义操作按钮样式 */
.btn-verification {
  background-color: #1890ff !important;
  border-color: #1890ff !important;
  color: white !important;
  font-size: 12px;
  padding: 4px 12px;
  height: 28px;
  border-radius: 4px;
}

.btn-verification:hover {
  background-color: #40a9ff !important;
  border-color: #40a9ff !important;
}

.btn-ratio {
  background-color: #52c41a !important;
  border-color: #52c41a !important;
  color: white !important;
  font-size: 12px;
  padding: 4px 12px;
  height: 28px;
  border-radius: 4px;
}

.btn-ratio:hover {
  background-color: #73d13d !important;
  border-color: #73d13d !important;
}

.btn-detail {
  background-color: #8c8c8c !important;
  border-color: #8c8c8c !important;
  color: white !important;
  font-size: 12px;
  padding: 4px 12px;
  height: 28px;
  border-radius: 4px;
}

.btn-detail:hover {
  background-color: #a6a6a6 !important;
  border-color: #a6a6a6 !important;
}

/* 比例调整模态框样式 */
.ratio-adjustment-modal-content {
  padding: 0;
}

.customer-info-section {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.customer-name-display {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.label-text {
  font-weight: 500;
  color: #262626;
}

.value-text {
  font-weight: 600;
  color: #1890ff;
  font-size: 16px;
}

.status-tag {
  margin: 0;
}

.last-update {
  color: #8c8c8c;
  font-size: 12px;
  margin-left: auto;
}

.contract-number-section {
  margin-bottom: 20px;
}

.ratio-config-section {
  margin-bottom: 20px;
}

.ratio-config-section h4 {
  margin-bottom: 12px;
  color: #262626;
  font-weight: 600;
}

.ratio-config-table {
  border-radius: 6px;
  overflow: hidden;
}

.ratio-input-group {
  display: flex;
  align-items: center;
  justify-content: center;
}

.ratio-input-group .ant-btn {
  width: 24px;
  height: 24px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.total-ratio-section {
  background: #f0f2f5;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.total-display {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: center;
}

.total-label {
  font-size: 16px;
  font-weight: 500;
  color: #262626;
}

.total-value {
  font-size: 20px;
  font-weight: 700;
}

.total-value.ratio-correct {
  color: #52c41a;
}

.info-row {
  display: flex;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.info-item-detail {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  width: 50%; /* Adjust as needed for responsiveness */

  .label {
    font-size: 14px;
    color: #666;
    margin-right: 8px;
    min-width: 70px;
    flex-shrink: 0;
  }

  .value {
    font-size: 14px;
    color: #262626;
    font-weight: 500;
    flex: 1;
  }
}

.customer-name-value {
  font-weight: 600;
  color: #1890ff;
  font-size: 14px;
}

.contract-number-value {
  font-weight: 500;
  color: #722ed1;
  font-size: 14px;
}

.amount-highlight {
  font-size: 16px;
  font-weight: 700;
  color: #f5222d;
}

.batch-number {
  font-family: "Courier New", monospace;
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.operator {
  color: #52c41a;
  font-weight: 500;
}

.status-tag-detail {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  color: #fff;
  background-color: #52c41a; /* 已核销 */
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
  .info-item-detail {
    width: 100%;
  }
}

.total-value.ratio-error {
  color: #ff4d4f;
}

.ratio-status {
  font-size: 14px;
  font-weight: 500;
}

.ratio-status.error {
  color: #ff4d4f;
}

.config-status-section,
.notes-section {
  margin-bottom: 20px;
}

.ratio-adjustment-actions {
  text-align: right;
  padding-top: 16px;
  border-top: 1px solid #e8e8e8;
}

/* 核销模态框响应式样式 */
@media (max-width: 768px) {
  .customer-section,
  .contract-section,
  .verification-form-section,
  .verification-details-section {
    padding: 12px;
  }

  .customer-name,
  .info-item {
    flex-direction: column;
    align-items: flex-start;
  }

  .customer-name .label,
  .info-item .label {
    min-width: auto;
    margin-bottom: 4px;
  }

  .summary-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }

  /* 比例调整模态框响应式 */
  .customer-name-display {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .last-update {
    margin-left: 0;
  }

  .total-display {
    flex-direction: column;
    gap: 4px;
  }

  .ratio-input-group {
    flex-wrap: wrap;
    gap: 4px;
  }
}

@media (max-width: 480px) {
  .verification-modal-content {
    padding: 0;
  }

  .batch-section,
  .verification-form-section,
  .verification-details-section {
    padding: 8px;
  }

  .customer-name .value,
  .info-item .value,
  .summary-item .value {
    font-size: 13px;
  }

  .summary-item .value.highlight {
    font-size: 14px;
  }

  /* 比例调整模态框小屏幕适配 */
  .customer-info-section,
  .total-ratio-section {
    padding: 12px;
  }

  .value-text {
    font-size: 14px;
  }

  .total-value {
    font-size: 18px;
  }

  .ratio-config-table {
    font-size: 12px;
  }
}
.custom-button {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}

.statistic-card {
  text-align: center;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
  margin-bottom: 16px; /* Add margin-bottom for spacing between cards */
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

.custom-button .anticon {
  display: flex;
  align-items: center;
}

.custom-button span {
  display: flex;
  align-items: center;
}

/* 比例配置按钮绿色样式 */
.ratio-config-btn {
  background-color: #52c41a !important;
  border-color: #52c41a !important;
  color: #ffffff !important;
}

.ratio-config-btn:hover {
  background-color: #73d13d !important;
  border-color: #73d13d !important;
  color: #ffffff !important;
}

.ratio-config-btn:focus {
  background-color: #52c41a !important;
  border-color: #52c41a !important;
  color: #ffffff !important;
  box-shadow: 0 0 0 2px rgba(82, 196, 26, 0.2) !important;
}

.ratio-config-btn:active {
  background-color: #389e0d !important;
  border-color: #389e0d !important;
  color: #ffffff !important;
}

/* 按比例核销预览表格样式 */
.ratio-preview-section {
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
  margin-top: 20px;
}

.preview-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.preview-title {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  position: relative;
  padding-left: 10px;
}

.preview-title::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 16px;
  background-color: #52c41a;
  border-radius: 2px;
}

.ratio-preview-table {
  background: #ffffff;
  border-radius: 6px;
  overflow: hidden;
}

.ratio-preview-table .ant-table-thead > tr > th {
  background: #f0f2f5;
  font-weight: 600;
  color: #262626;
  text-align: center;
  padding: 8px 12px;
  border-bottom: 2px solid #e8e8e8;
}

.ratio-preview-table .ant-table-tbody > tr > td {
  padding: 8px 12px;
  text-align: center;
}

.ratio-preview-table .ant-table-tbody > tr:hover {
  background-color: #f5f7fa;
}

.payment-type-text {
  font-weight: 500;
  color: #262626;
}

.ratio-text {
  color: #1890ff;
  font-weight: 600;
}

.planned-amount {
  color: #8c8c8c;
  font-family: "Courier New", monospace;
}

.actual-amount {
  font-weight: 600;
  font-family: "Courier New", monospace;
}

.green-text {
  color: #52c41a;
}

.description-text {
  font-size: 12px;
  color: #595959;
  font-weight: 400;
}

/* 核销明细表格样式 */
.verification-items-section {
  margin: 16px 0;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e8e8e8;
}

.section-header h4 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #262626;
  position: relative;
  padding-left: 10px;
}

.section-header h4::before {
  content: "";
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 16px;
  background-color: #1890ff;
  border-radius: 2px;
}

.total-amount-display {
  text-align: right;
  padding: 8px 0;
}

.total-amount-display .label {
  font-size: 14px;
  color: #595959;
  margin-right: 8px;
}

.total-amount-display .amount {
  font-size: 18px;
  font-weight: 600;
  color: #1890ff;
  font-family: "Courier New", monospace;
}

.total-amount-display .amount-hint {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ratio-preview-section {
    padding: 12px;
  }

  .verification-items-section {
    padding: 12px;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .total-amount-display {
    text-align: left;
  }

  .preview-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .ratio-preview-table .ant-table-thead > tr > th,
  .ratio-preview-table .ant-table-tbody > tr > td {
    padding: 6px 8px;
    font-size: 12px;
  }

  .preview-title {
    font-size: 14px;
  }
}

/* 搜索表单居中样式 */
.centered-search-form {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  flex-wrap: wrap;
  gap: 12px;
}

.form-item-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
}

.centered-form-item {
  margin-bottom: 0 !important;
  text-align: center;
}

.centered-form-item .ant-form-item-label {
  text-align: center;
  justify-content: center;
}

.centered-form-item .ant-form-item-control {
  text-align: center;
}

.centered-form-item .ant-select,
.centered-form-item .ant-select-selector {
  text-align: center;
}

/* 确保下拉框选项也居中 */
.ant-select-dropdown .ant-select-item {
  text-align: center;
}

.filter-form {
  align-items: center;
}

/* 响应式适配 */
@media (max-width: 768px) {
  .centered-search-form {
    justify-content: center;
  }

  .form-item-wrapper {
    width: 100%;
    justify-content: center;
  }
}
</style>
