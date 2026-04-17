<template>
  <div class="prepayment-writeoff">
    <div class="page-header">
      <h2>核销执行管理</h2>
      <a-button type="primary" @click="showCreateModal">
        <template #icon><PlusOutlined /></template>
        新增核销
      </a-button>
    </div>

    <!-- 搜索筛选区域 -->
    <div class="search-section">
      <a-form layout="inline" :model="searchForm" @finish="handleSearch">
        <a-form-item label="合同编号">
          <a-input
            v-model:value="searchForm.contract_no"
            placeholder="请输入合同编号"
          />
        </a-form-item>
        <a-form-item label="核销状态">
          <a-select
            v-model:value="searchForm.status"
            placeholder="请选择状态"
            style="width: 120px"
          >
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="pending">待核销</a-select-option>
            <a-select-option value="processing">核销中</a-select-option>
            <a-select-option value="completed">已完成</a-select-option>
            <a-select-option value="cancelled">已取消</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="核销类型">
          <a-select
            v-model:value="searchForm.writeoff_type"
            placeholder="请选择类型"
            style="width: 120px"
          >
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="goods_payment">货款</a-select-option>
            <a-select-option value="acceptance_payment">验收款</a-select-option>
            <a-select-option value="quality_deposit">质保金</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="核销日期">
          <a-range-picker v-model:value="searchForm.dateRange" />
        </a-form-item>
        <a-form-item>
          <a-button type="primary" html-type="submit">搜索</a-button>
          <a-button @click="resetSearch" style="margin-left: 8px"
            >重置</a-button
          >
        </a-form-item>
      </a-form>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <a-row :gutter="16">
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="待核销金额"
              :value="stats.pending_amount"
              :precision="2"
              suffix="元"
              :value-style="{ color: '#1890ff' }"
            />
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="已核销金额"
              :value="stats.completed_amount"
              :precision="2"
              suffix="元"
              :value-style="{ color: '#52c41a' }"
            />
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="本月核销"
              :value="stats.monthly_amount"
              :precision="2"
              suffix="元"
              :value-style="{ color: '#722ed1' }"
            />
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="核销笔数"
              :value="stats.total_count"
              suffix="笔"
              :value-style="{ color: '#fa8c16' }"
            />
          </a-card>
        </a-col>
      </a-row>
    </div>

    <!-- 数据表格 -->
    <div class="table-section">
      <a-table
        :columns="columns"
        :data-source="dataSource"
        :loading="loading"
        :pagination="pagination"
        @change="handleTableChange"
        row-key="id"
        :scroll="{ x: 1500 }"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'writeoff_type'">
            <span>{{ getWriteoffTypeText(record.writeoff_type) }}</span>
          </template>
          <template v-else-if="column.key === 'payment_type'">
            <a-tag :color="getPaymentTypeColor(record.payment_type)">
              {{ getPaymentTypeText(record.payment_type) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'priority_order'">
            <a-badge
              :count="record.priority_order"
              :number-style="{ backgroundColor: '#52c41a' }"
            />
          </template>
          <template v-else-if="column.key === 'writeoff_amount'">
            <span class="amount-text">{{
              formatCurrency(record.writeoff_amount)
            }}</span>
          </template>
          <template v-else-if="column.key === 'batch_verified_total'">
            <span class="amount-text">{{
              record.batch_verified_total != null
                ? formatCurrency(Number(record.batch_verified_total))
                : "-"
            }}</span>
          </template>
          <template v-else-if="column.key === 'batch_payable_amount'">
            <span class="amount-text">{{
              record.batch_payable_amount != null
                ? formatCurrency(Number(record.batch_payable_amount))
                : "-"
            }}</span>
          </template>
          <template v-else-if="column.key === 'contract_remaining_receivable'">
            <span class="amount-text">{{
              record.contract_remaining_receivable != null
                ? formatCurrency(Number(record.contract_remaining_receivable))
                : "-"
            }}</span>
          </template>
          <template v-else-if="column.key === 'remaining_amount'">
            <span class="amount-text">{{
              formatCurrency(record.remaining_amount)
            }}</span>
          </template>
          <template v-else-if="column.key === 'action'">
            <a-space>
              <a-button type="link" size="small" @click="viewDetail(record)"
                >查看</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="editRecord(record)"
                v-if="record.status === 'pending'"
                >编辑</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="executeWriteoff(record)"
                v-if="record.status === 'pending'"
                >执行核销</a-button
              >
              <a-button
                type="link"
                size="small"
                danger
                @click="cancelWriteoff(record)"
                v-if="record.status === 'processing'"
                >取消核销</a-button
              >
            </a-space>
          </template>
        </template>
      </a-table>
    </div>

    <!-- 新增/编辑弹窗 -->
    <a-modal
      v-model:open="modalVisible"
      :title="modalTitle"
      width="900px"
      @ok="handleSubmit"
      @cancel="handleCancel"
    >
      <a-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        layout="vertical"
      >
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="合同" name="contract">
              <!-- 融合的复合搜索选择组件 -->
              <div class="integrated-contract-selector">
                <div
                  class="selector-input-container"
                  :class="{
                    focused: isDropdownVisible,
                    'has-value': selectedContractInfo,
                    searching: contractSearchText,
                  }"
                  @click="handleInputClick"
                  role="combobox"
                  :aria-expanded="isDropdownVisible"
                  :aria-haspopup="true"
                  :aria-owns="dropdownId"
                  :aria-describedby="dropdownId + '-description'"
                >
                  <!-- 主输入区域 -->
                  <div class="input-content">
                    <SearchOutlined class="search-icon" aria-hidden="true" />
                    <input
                      ref="searchInputRef"
                      v-model="contractSearchText"
                      :placeholder="
                        selectedContractInfo
                          ? `${selectedContractInfo.contract_no} - ${selectedContractInfo.contract_name}`
                          : '请输入合同编号或名称搜索，或点击选择'
                      "
                      class="search-input"
                      :class="{ 'has-selection': selectedContractInfo }"
                      @input="handleContractSearchInput"
                      @keydown="handleKeyDown"
                      @focus="handleInputFocus"
                      @blur="handleInputBlur"
                      role="searchbox"
                      :aria-label="
                        selectedContractInfo
                          ? '已选择合同: ' +
                            selectedContractInfo.contractNo +
                            ' - ' +
                            selectedContractInfo.contractName
                          : '搜索并选择合同'
                      "
                      :aria-activedescendant="
                        highlightedIndex >= 0
                          ? `${dropdownId}-option-${highlightedIndex}`
                          : null
                      "
                      :aria-autocomplete="'list'"
                      autocomplete="off"
                    />
                    <!-- 操作按钮区域 -->
                    <div class="action-buttons">
                      <CloseCircleOutlined
                        v-if="selectedContractInfo || contractSearchText"
                        class="clear-icon"
                        @click.stop="handleClear"
                        role="button"
                        :aria-label="
                          selectedContractInfo
                            ? '清除已选择的合同'
                            : '清除搜索内容'
                        "
                        tabindex="0"
                        @keydown.enter.space.prevent="handleClear"
                      />
                      <DownOutlined
                        class="dropdown-icon"
                        :class="{ rotated: isDropdownVisible }"
                        aria-hidden="true"
                      />
                    </div>
                  </div>

                  <!-- 可访问性描述 -->
                  <div :id="dropdownId + '-description'" class="sr-only">
                    使用上下箭头键导航选项，回车键选择，ESC键关闭下拉列表
                  </div>

                  <!-- 下拉选项列表 -->
                  <div
                    v-show="isDropdownVisible"
                    :id="dropdownId"
                    class="dropdown-options"
                    role="listbox"
                    :aria-label="
                      '合同选择列表，共' +
                      displayContractOptions.length +
                      '个选项'
                    "
                  >
                    <!-- 加载状态 -->
                    <div
                      v-if="contractLoading"
                      class="loading-option"
                      role="status"
                      aria-live="polite"
                      aria-label="正在加载合同数据"
                    >
                      <LoadingOutlined
                        class="loading-icon"
                        aria-hidden="true"
                      />
                      <span>加载中...</span>
                    </div>

                    <!-- 搜索结果提示 -->
                    <div
                      v-else-if="
                        contractSearchText && displayContractOptions.length > 0
                      "
                      class="search-result-tip"
                      role="status"
                      aria-live="polite"
                      :aria-label="
                        '搜索结果：找到' +
                        displayContractOptions.length +
                        '个匹配的合同'
                      "
                    >
                      找到 {{ displayContractOptions.length }} 个匹配结果
                    </div>

                    <!-- 选项列表 -->
                    <div
                      v-for="(contract, index) in displayContractOptions"
                      :key="contract.id"
                      :id="`${dropdownId}-option-${index}`"
                      class="dropdown-option"
                      :class="{
                        highlighted: index === highlightedIndex,
                        selected: formData.contract === contract.contract_no,
                      }"
                      @click="handleOptionClick(contract)"
                      @mouseenter="highlightedIndex = index"
                      role="option"
                      :aria-selected="
                        formData.contract === contract.contract_no
                      "
                      :aria-label="
                        '合同 ' +
                        contract.contract_no +
                        '，' +
                        contract.contract_name +
                        (formData.contract === contract.contract_no
                          ? '，已选择'
                          : '')
                      "
                      tabindex="-1"
                    >
                      <div class="option-content">
                        <div class="contract-no">
                          {{ contract.contract_no }}
                        </div>
                        <div class="contract-name">
                          {{ contract.contract_name }}
                        </div>
                      </div>
                      <CheckOutlined
                        v-if="formData.contract === contract.contract_no"
                        class="selected-icon"
                        aria-hidden="true"
                      />
                    </div>

                    <!-- 无结果状态 -->
                    <div
                      v-if="
                        !contractLoading && displayContractOptions.length === 0
                      "
                      class="no-results"
                      role="status"
                      aria-live="polite"
                      :aria-label="
                        contractSearchText ? '未找到匹配的合同' : '暂无可选合同'
                      "
                    >
                      <span v-if="contractSearchText">暂无匹配的合同</span>
                      <span v-else>暂无可选合同</span>
                    </div>
                  </div>
                </div>
              </div>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="合同变更" name="contract_amendment">
              <!-- 融合的复合搜索选择组件 -->
              <div class="integrated-contract-selector">
                <div
                  class="selector-input-container"
                  :class="{
                    focused: isAmendmentDropdownVisible,
                    'has-value': selectedAmendmentInfo,
                    searching: amendmentSearchText,
                    disabled: !formData.contract,
                  }"
                  @click="handleAmendmentInputClick"
                  role="combobox"
                  :aria-expanded="isAmendmentDropdownVisible"
                  :aria-haspopup="true"
                  :aria-owns="amendmentDropdownId"
                  :aria-describedby="amendmentDropdownId + '-description'"
                >
                  <!-- 主输入区域 -->
                  <div class="input-content">
                    <SearchOutlined class="search-icon" aria-hidden="true" />
                    <input
                      ref="amendmentInputRef"
                      v-model="amendmentSearchText"
                      :placeholder="
                        selectedAmendmentInfo
                          ? `${selectedAmendmentInfo.amendment_no || ''} - ${
                              selectedAmendmentInfo.title || ''
                            }`
                          : !formData.contract
                          ? '请先选择合同'
                          : '请输入变更编号或标题搜索，或点击选择'
                      "
                      class="search-input"
                      :class="{ 'has-selection': selectedAmendmentInfo }"
                      :disabled="!formData.contract"
                      @input="handleAmendmentSearchInput"
                      @keydown="handleAmendmentKeyDown"
                      @focus="handleAmendmentInputFocus"
                      @blur="handleAmendmentInputBlur"
                      role="searchbox"
                      :aria-label="
                        selectedAmendmentInfo
                          ? '已选择合同变更: ' +
                            (selectedAmendmentInfo.amendment_no || '') +
                            ' - ' +
                            (selectedAmendmentInfo.title || '')
                          : '搜索并选择合同变更'
                      "
                      :aria-activedescendant="
                        amendmentHighlightedIndex >= 0
                          ? `${amendmentDropdownId}-option-${amendmentHighlightedIndex}`
                          : null
                      "
                      :aria-autocomplete="'list'"
                      autocomplete="off"
                    />
                    <!-- 操作按钮区域 -->
                    <div class="action-buttons">
                      <CloseCircleOutlined
                        v-if="selectedAmendmentInfo || amendmentSearchText"
                        class="clear-icon"
                        @click.stop="handleAmendmentClear"
                        role="button"
                        :aria-label="
                          selectedAmendmentInfo
                            ? '清除已选择的合同变更'
                            : '清除搜索内容'
                        "
                        tabindex="0"
                        @keydown.enter.space.prevent="handleAmendmentClear"
                      />
                      <DownOutlined
                        class="dropdown-icon"
                        :class="{ rotated: isAmendmentDropdownVisible }"
                        aria-hidden="true"
                      />
                    </div>
                  </div>

                  <!-- 可访问性描述 -->
                  <div
                    :id="amendmentDropdownId + '-description'"
                    class="sr-only"
                  >
                    使用上下箭头键导航选项，回车键选择，ESC键关闭下拉列表
                  </div>

                  <!-- 下拉选项列表 -->
                  <div
                    v-show="isAmendmentDropdownVisible"
                    :id="amendmentDropdownId"
                    class="dropdown-options"
                    role="listbox"
                    :aria-label="
                      '合同变更选择列表，共' +
                      displayAmendmentOptions.length +
                      '个选项'
                    "
                  >
                    <!-- 加载状态 -->
                    <div
                      v-if="amendmentLoading"
                      class="loading-option"
                      role="status"
                      aria-live="polite"
                      aria-label="正在加载合同变更数据"
                    >
                      <LoadingOutlined
                        class="loading-icon"
                        aria-hidden="true"
                      />
                      <span>加载中...</span>
                    </div>

                    <!-- 搜索结果提示 -->
                    <div
                      v-else-if="
                        amendmentSearchText &&
                        displayAmendmentOptions.length > 0
                      "
                      class="search-result-tip"
                      role="status"
                      aria-live="polite"
                      :aria-label="
                        '搜索结果：找到' +
                        displayAmendmentOptions.length +
                        '个匹配的合同变更'
                      "
                    >
                      找到 {{ displayAmendmentOptions.length }} 个匹配结果
                    </div>

                    <!-- 选项列表 -->
                    <div
                      v-for="(amendment, index) in displayAmendmentOptions"
                      :key="amendment.id"
                      :id="`${amendmentDropdownId}-option-${index}`"
                      class="dropdown-option"
                      :class="{
                        highlighted: index === amendmentHighlightedIndex,
                        selected: formData.contract_amendment === amendment.id,
                      }"
                      @click="selectAmendment(amendment)"
                      @mouseenter="amendmentHighlightedIndex = index"
                      role="option"
                      :aria-selected="
                        formData.contract_amendment === amendment.id
                      "
                      :aria-label="
                        '合同变更 ' +
                        (amendment.amendment_no || '') +
                        '，' +
                        (amendment.title || '') +
                        (formData.contract_amendment === amendment.id
                          ? '，已选择'
                          : '')
                      "
                      tabindex="-1"
                    >
                      <div class="option-content">
                        <div class="contract-no">
                          {{ amendment.amendment_no }}
                        </div>
                        <div class="contract-name">
                          {{ amendment.title || "" }}
                        </div>
                        <div class="amendment-type">
                          {{ getAmendmentTypeText(amendment.amendment_type) }}
                        </div>
                        <div
                          class="amount-change"
                          :class="{
                            positive: amendment.amount_change > 0,
                            negative: amendment.amount_change < 0,
                          }"
                        >
                          {{ amendment.amount_change > 0 ? "+" : ""
                          }}{{ formatCurrency(amendment.amount_change) }}
                        </div>
                      </div>
                      <CheckOutlined
                        v-if="formData.contract_amendment === amendment.id"
                        class="selected-icon"
                        aria-hidden="true"
                      />
                    </div>

                    <!-- 无结果状态 -->
                    <div
                      v-if="
                        !amendmentLoading &&
                        displayAmendmentOptions.length === 0
                      "
                      class="no-results"
                      role="status"
                      aria-live="polite"
                      :aria-label="
                        !formData.contract
                          ? '请先选择合同'
                          : amendmentSearchText
                          ? '未找到匹配的合同变更'
                          : '该合同暂无变更记录'
                      "
                    >
                      <span v-if="!formData.contract">请先选择合同</span>
                      <span v-else-if="amendmentSearchText"
                        >暂无匹配的合同变更</span
                      >
                      <span v-else>暂无可选合同变更</span>
                    </div>
                  </div>
                </div>
              </div>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="8">
            <a-form-item label="核销类型" name="writeoff_type">
              <a-select
                v-model:value="formData.writeoff_type"
                placeholder="请选择核销类型"
              >
                <a-select-option value="excess_writeoff"
                  >超额核销</a-select-option
                >
                <a-select-option value="normal_writeoff"
                  >正常核销</a-select-option
                >
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="款项类型" name="payment_type">
              <a-select
                v-model:value="formData.payment_type"
                placeholder="请选择款项类型"
              >
                <a-select-option value="prepayment">预付款</a-select-option>
                <a-select-option value="material">备料款</a-select-option>
                <a-select-option value="arrival">到货款</a-select-option>
                <a-select-option value="acceptance">验收款</a-select-option>
                <a-select-option value="warranty">质保金</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="优先级" name="priority_order">
              <a-input-number
                v-model:value="formData.priority_order"
                :min="1"
                :max="10"
                style="width: 100%"
                placeholder="1-10"
              />
            </a-form-item>
          </a-col>
        </a-row>

        <!-- 发货批次信息表格 -->
        <div class="batch-section" v-if="formData.contract">
          <h4>发货批次信息</h4>
          <a-table
            :columns="batchColumns"
            :data-source="batchData"
            :pagination="false"
            size="small"
            bordered
            :loading="batchTableLoading"
          >
            <template #bodyCell="{ column, record }">
              <template v-if="column.key === 'operation'">
                <a-button
                  :type="
                    isRecordFullyVerified(record) || record.isSelected
                      ? 'default'
                      : 'primary'
                  "
                  size="small"
                  :loading="batchVerificationLoading[record.id]"
                  :disabled="isRecordFullyVerified(record) || record.isSelected"
                  @click="handleBatchVerification(record)"
                >
                  {{
                    isRecordFullyVerified(record)
                      ? "已核销"
                      : record.isSelected
                      ? "已选择"
                      : "核销"
                  }}
                </a-button>
              </template>
            </template>
          </a-table>
        </div>

        <a-row :gutter="16">
          <a-col :span="8" v-if="formData.writeoff_type === 'excess_writeoff'">
            <a-form-item label="总超额金额" name="total_excess_amount">
              <a-input-number
                v-model:value="formData.total_excess_amount"
                :precision="2"
                :min="0"
                style="width: 100%"
                placeholder="请输入总超额金额"
              />
            </a-form-item>
          </a-col>
          <a-col :span="formData.writeoff_type === 'excess_writeoff' ? 8 : 12">
            <a-form-item label="核销金额" name="writeoff_amount">
              <a-input-number
                v-model:value="formData.writeoff_amount"
                :precision="2"
                :min="0"
                style="width: 100%"
                placeholder="请输入核销金额"
              />
            </a-form-item>
          </a-col>
          <a-col :span="formData.writeoff_type === 'excess_writeoff' ? 8 : 12">
            <a-form-item label="核销日期" name="writeoff_date">
              <a-date-picker
                v-model:value="formData.writeoff_date"
                style="width: 100%"
                placeholder="请选择核销日期"
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-form-item label="备注" name="remark">
          <a-textarea
            v-model:value="formData.remark"
            :rows="3"
            placeholder="请输入备注信息"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 详情弹窗 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="核销详情"
      width="800px"
      :footer="null"
    >
      <a-descriptions :column="2" bordered v-if="currentRecord">
        <a-descriptions-item label="核销编号">{{
          currentRecord.writeoff_no
        }}</a-descriptions-item>
        <a-descriptions-item label="合同编号">{{
          currentRecord.contract_no
        }}</a-descriptions-item>
        <a-descriptions-item label="合同名称">{{
          currentRecord.contract_name
        }}</a-descriptions-item>
        <a-descriptions-item label="核销类型">{{
          getWriteoffTypeText(currentRecord.writeoff_type)
        }}</a-descriptions-item>
        <a-descriptions-item label="款项类型">
          <a-tag :color="getPaymentTypeColor(currentRecord.payment_type)">
            {{ getPaymentTypeText(currentRecord.payment_type) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="优先级">{{
          currentRecord.priority_order
        }}</a-descriptions-item>
        <a-descriptions-item label="核销金额">{{
          formatCurrency(currentRecord.writeoff_amount)
        }}</a-descriptions-item>
        <a-descriptions-item label="剩余金额">{{
          formatCurrency(currentRecord.remaining_amount)
        }}</a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusColor(currentRecord.status)">
            {{ getStatusText(currentRecord.status) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="核销日期">{{
          formatDate(currentRecord.writeoff_date)
        }}</a-descriptions-item>
        <a-descriptions-item label="操作员">{{
          currentRecord.operator_name
        }}</a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          formatDateTime(currentRecord.created_at)
        }}</a-descriptions-item>
        <a-descriptions-item label="备注" :span="2">{{
          currentRecord.remark || "无"
        }}</a-descriptions-item>
      </a-descriptions>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch, h } from "vue";
import { message, Modal } from "ant-design-vue";
import {
  PlusOutlined,
  SearchOutlined,
  CloseOutlined,
  CheckCircleOutlined,
  DownOutlined,
  CloseCircleOutlined,
  CheckOutlined,
  LoadingOutlined,
} from "@ant-design/icons-vue";
import { useUserStore } from "@/stores/user";
import {
  getPrepaymentWriteOffList,
  getPrepaymentWriteOffDetail,
  createPrepaymentWriteOff,
  updatePrepaymentWriteOff,
  deletePrepaymentWriteOff,
  executePrepaymentWriteOff,
  cancelPrepaymentWriteOff,
  getPrepaymentWriteOffAnalysis,
  getContractList,
  getContractAmendmentList,
  getPrepaymentContractDeliveries,
  getContractSettlements,
  getCustomerRatios,
} from "@/api/fund";
import dayjs from "dayjs";

/**
 * 预付款核销执行组件
 * 提供预付款核销的管理和执行功能
 */

// 用户Store
const userStore = useUserStore();

// 响应式数据
const loading = ref(false);
const dataSource = ref([]);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const currentRecord = ref(null);
const formRef = ref();
const contractOptions = ref([]);
const amendmentOptions = ref([]);
const contractLoading = ref(false); // 合同加载状态

// 合同搜索相关
const contractSearchText = ref(""); // 合同搜索文本
const filteredContractOptions = ref([]); // 过滤后的合同选项
const allContractOptions = ref([]); // 所有合同选项（用于搜索）
const selectedContractInfo = ref(null); // 已选择的合同信息
const ratioConfig = ref({}); // 客户付款比例配置

// 复合组件状态管理
const isDropdownVisible = ref(false); // 下拉框显示状态
const highlightedIndex = ref(-1); // 高亮选项索引
const searchInputRef = ref(null); // 搜索输入框引用
const dropdownId = ref("contract-dropdown-" + Date.now()); // 下拉框唯一ID

// 合同变更选择器状态管理
const amendmentSearchText = ref(""); // 合同变更搜索文本
const filteredAmendmentOptions = ref([]); // 过滤后的合同变更选项
const isAmendmentDropdownVisible = ref(false); // 合同变更下拉框显示状态
const amendmentHighlightedIndex = ref(-1); // 合同变更高亮选项索引
const amendmentInputRef = ref(null); // 合同变更搜索输入框引用
const amendmentDropdownId = ref("amendment-dropdown-" + Date.now()); // 合同变更下拉框唯一ID
const amendmentLoading = ref(false); // 合同变更加载状态
const selectedAmendmentInfo = ref(null); // 选中的合同变更信息

// 计算属性：显示在下拉框中的合同选项
const displayContractOptions = computed(() => {
  // 如果有搜索文本，显示过滤后的结果；否则显示所有选项
  return contractSearchText.value
    ? filteredContractOptions.value
    : allContractOptions.value;
});

// 计算属性：显示在合同变更下拉框中的选项
const displayAmendmentOptions = computed(() => {
  // 调试日志（只在开发环境或需要时启用）
  if (amendmentOptions.value.length > 0) {
    console.log("[displayAmendmentOptions] 计算属性被调用");
    console.log(
      "[displayAmendmentOptions] amendmentOptions.value 长度:",
      amendmentOptions.value.length
    );
    console.log(
      "[displayAmendmentOptions] amendmentSearchText.value:",
      amendmentSearchText.value
    );
  }

  if (!amendmentSearchText.value) {
    const result = amendmentOptions.value;
    if (result.length > 0) {
      console.log(
        "[displayAmendmentOptions] 无搜索文本，返回所有选项:",
        result.length
      );
    }
    return result;
  }

  const searchText = amendmentSearchText.value.toLowerCase().trim();
  const filtered = amendmentOptions.value.filter((amendment) => {
    const amendmentNo = amendment.amendment_no?.toLowerCase() || "";
    const title = amendment.title?.toLowerCase() || "";
    const amendmentType =
      getAmendmentTypeText(amendment.amendment_type)?.toLowerCase() || "";

    return (
      amendmentNo.includes(searchText) ||
      title.includes(searchText) ||
      amendmentType.includes(searchText)
    );
  });

  if (filtered.length > 0) {
    console.log(
      "[displayAmendmentOptions] 搜索过滤后返回:",
      filtered.length,
      "条记录"
    );
  }
  return filtered;
});

// 统计数据
const stats = reactive({
  pending_amount: 0,
  completed_amount: 0,
  monthly_amount: 0,
  total_count: 0,
});

// 搜索表单
const searchForm = reactive({
  contract_no: "",
  status: "",
  writeoff_type: "",
  dateRange: null,
});

// 表单数据
const formData = reactive({
  contract: null,
  contract_amendment: null,
  writeoff_type: "",
  payment_type: "",
  priority_order: 1,
  total_excess_amount: null,
  writeoff_amount: null,
  writeoff_date: dayjs(), // 默认为当前日期
  remark: "",
});

// 批次相关数据
const batchData = ref([]); // 发货批次数据
const selectedBatch = ref(null); // 当前选中的批次（用于核销）
const batchTableLoading = ref(false); // 批次表格加载状态
const batchVerificationLoading = ref({}); // 批次核销loading状态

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

// 分页配置
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total) => `共 ${total} 条记录`,
});

// 表格列配置
const columns = [
  {
    title: "核销编号",
    dataIndex: "writeoff_no",
    key: "writeoff_no",
    width: 150,
    fixed: "left",
  },
  {
    title: "合同编号",
    dataIndex: "contract_no",
    key: "contract_no",
    width: 150,
  },
  {
    title: "合同名称",
    dataIndex: "contract_name",
    key: "contract_name",
    width: 200,
    ellipsis: true,
  },
  {
    title: "核销类型",
    dataIndex: "writeoff_type",
    key: "writeoff_type",
    width: 100,
  },
  {
    title: "款项类型",
    dataIndex: "payment_type",
    key: "payment_type",
    width: 100,
  },
  {
    title: "优先级",
    dataIndex: "priority_order",
    key: "priority_order",
    width: 80,
  },
  {
    title: "核销金额",
    dataIndex: "writeoff_amount",
    key: "writeoff_amount",
    width: 120,
  },
  {
    title: "本批次合计核销",
    dataIndex: "batch_verified_total",
    key: "batch_verified_total",
    width: 140,
  },
  {
    title: "客户应付金额",
    dataIndex: "batch_payable_amount",
    key: "batch_payable_amount",
    width: 140,
  },
  {
    title: "合同剩余应收",
    dataIndex: "contract_remaining_receivable",
    key: "contract_remaining_receivable",
    width: 140,
  },
  {
    title: "剩余金额",
    dataIndex: "remaining_amount",
    key: "remaining_amount",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 100,
  },
  {
    title: "核销日期",
    dataIndex: "writeoff_date",
    key: "writeoff_date",
    width: 120,
    customRender: ({ text }) => formatDate(text),
  },
  {
    title: "操作员",
    dataIndex: "operator_name",
    key: "operator_name",
    width: 100,
  },
  {
    title: "操作",
    key: "action",
    width: 150,
    fixed: "right",
  },
];

// 表单验证规则（动态验证）
const formRules = computed(() => {
  const rules = {
    contract: [{ required: true, message: "请选择合同" }],
    writeoff_type: [{ required: true, message: "请选择核销类型" }],
    payment_type: [{ required: true, message: "请选择款项类型" }],
    writeoff_amount: [{ required: true, message: "请输入核销金额" }],
    writeoff_date: [{ required: true, message: "请选择核销日期" }],
  };

  // 只有超额核销时才要求填写总超额金额
  if (formData.writeoff_type === "excess_writeoff") {
    rules.total_excess_amount = [
      { required: true, message: "请输入总超额金额" },
    ];
  } else {
    rules.total_excess_amount = [];
  }

  return rules;
});

// 计算属性
const modalTitle = computed(() => {
  return currentRecord.value ? "编辑核销" : "新增核销";
});

// 监听核销类型变化，当选择正常核销时清空总超额金额
watch(
  () => formData.writeoff_type,
  (newType) => {
    if (newType === "normal_writeoff") {
      formData.total_excess_amount = null;
      // 清除该字段的验证错误
      formRef.value?.clearValidate("total_excess_amount");
    }
  }
);

// 获取客户付款比例配置
const getCustomerPaymentRatios = async (customerName, contractNo = null) => {
  try {
    const params = { customer_name: customerName };
    if (contractNo) {
      params.contract_no = contractNo;
    }

    const response = await getCustomerRatios(params);

    const defaultRatios = {
      prepayment_ratio: 10,
      material_ratio: 20,
      arrival_ratio: 40,
      acceptance_ratio: 20,
      warranty_ratio: 10,
    };

    if (response && response.status === "inactive") {
      return defaultRatios;
    }

    if (response && response.id) {
      return {
        prepayment_ratio: parseFloat(
          response.prepayment_ratio || defaultRatios.prepayment_ratio
        ),
        material_ratio: parseFloat(
          response.material_ratio || defaultRatios.material_ratio
        ),
        arrival_ratio: parseFloat(
          response.arrival_ratio || defaultRatios.arrival_ratio
        ),
        acceptance_ratio: parseFloat(
          response.acceptance_ratio || defaultRatios.acceptance_ratio
        ),
        warranty_ratio: parseFloat(
          response.warranty_ratio || defaultRatios.warranty_ratio
        ),
      };
    }

    return defaultRatios;
  } catch (error) {
    console.error("获取客户付款比例失败:", error);
    return defaultRatios;
  }
};

// 计算建议核销金额
const calculateWriteoffAmount = () => {
  if (
    !formData.contract ||
    !formData.payment_type ||
    !selectedContractInfo.value
  ) {
    return;
  }

  // 如果已选择批次，优先使用批次金额（不做自动计算覆盖）
  if (selectedBatch.value) {
    return;
  }

  const totalAmount = parseFloat(selectedContractInfo.value.total_amount || 0);
  if (totalAmount <= 0) return;

  const ratios = ratioConfig.value || {
    prepayment_ratio: 10,
    material_ratio: 20,
    arrival_ratio: 40,
    acceptance_ratio: 20,
    warranty_ratio: 10,
  };

  let ratio = 0;
  switch (formData.payment_type) {
    case "prepayment": // 预付款
      ratio = ratios.prepayment_ratio;
      break;
    case "material": // 备料款
      ratio = ratios.material_ratio;
      break;
    case "arrival": // 到货款
    case "goods_payment": // 兼容旧值
      ratio = ratios.arrival_ratio;
      break;
    case "acceptance": // 验收款
    case "acceptance_payment": // 兼容旧值
      ratio = ratios.acceptance_ratio;
      break;
    case "warranty": // 质保金
    case "quality_deposit": // 兼容旧值
      ratio = ratios.warranty_ratio;
      break;
  }

  if (ratio > 0) {
    const amount = (totalAmount * ratio) / 100;
    formData.writeoff_amount = parseFloat(amount.toFixed(2));
    console.log(
      `根据比例 ${ratio}% 自动计算核销金额: ${formData.writeoff_amount}`
    );
  }
};

// 监听款项类型变化，自动计算金额
watch(
  () => formData.payment_type,
  () => {
    calculateWriteoffAmount();
  }
);

// 方法定义
const loadData = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
      ...searchForm,
    };

    // 处理日期范围
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0].format("YYYY-MM-DD");
      params.end_date = searchForm.dateRange[1].format("YYYY-MM-DD");
    }

    const response = await getPrepaymentWriteOffList(params);

    // 检查响应数据结构并设置数据
    if (response && response.results) {
      dataSource.value = response.results;
      pagination.total = response.count || 0;
    } else {
      dataSource.value = [];
      pagination.total = 0;
    }
  } catch (error) {
    message.error("加载数据失败");
  } finally {
    loading.value = false;
  }
};

const loadStats = async () => {
  try {
    const response = await getPrepaymentWriteOffAnalysis();
    // 直接使用response而不是response.data
    if (response) {
      Object.assign(stats, response);
    }
  } catch (error) {
    console.error("加载统计数据失败", error);
  }
};

const loadContracts = async () => {
  try {
    console.log("开始加载合同列表...");
    contractLoading.value = true; // 设置加载状态
    const token = localStorage.getItem("access_token");

    if (!token) {
      console.error("用户未登录，无法加载合同列表");
      message.error("请先登录");
      return;
    }

    const response = await getContractList();
    console.log("合同列表API响应:", response);

    if (response.code === 200) {
      console.log("合同数据:", response.data);
      // 将合同数据转换为下拉选项格式
      contractOptions.value = response.data.map((contract) => ({
        id: contract.id,
        contract_no: contract.contract_no,
        contract_name: contract.contract_name,
        customer_name: contract.customer_name,
        total_amount: contract.total_amount,
        htzt: contract.htzt ?? contract.status ?? null,
      }));
      allContractOptions.value = contractOptions.value; // 保存所有合同选项
      console.log("转换后的合同选项:", contractOptions.value);
    } else {
      console.error("合同列表API返回错误:", response);
      message.error("加载合同列表失败");
      contractOptions.value = [];
    }
  } catch (error) {
    console.error("加载合同列表错误:", error);
    console.error("错误详情:", error.response);
    if (error.response?.status === 401) {
      message.error("登录已过期，请重新登录");
    } else {
      message.error("加载合同列表失败");
    }
    contractOptions.value = [];
  } finally {
    contractLoading.value = false; // 重置加载状态
  }
};

const handleSearch = () => {
  pagination.current = 1;
  loadData();
};

const resetSearch = () => {
  Object.assign(searchForm, {
    contract_no: "",
    status: "",
    writeoff_type: "",
    dateRange: null,
  });
  handleSearch();
};

const handleTableChange = (pag) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  loadData();
};

const showCreateModal = () => {
  currentRecord.value = null;
  resetForm();
  modalVisible.value = true;
};

const editRecord = async (record) => {
  currentRecord.value = record;
  Object.assign(formData, {
    contract: record.contract || record.contract_no, // 使用合同编号
    contract_amendment: record.contract_amendment,
    writeoff_type: record.writeoff_type,
    payment_type: record.payment_type,
    priority_order: record.priority_order,
    total_excess_amount: record.total_excess_amount,
    writeoff_amount: record.writeoff_amount,
    writeoff_date: record.writeoff_date ? dayjs(record.writeoff_date) : null,
    remark: record.remark,
  });

  // 如果编辑时已有合同，需要设置选中状态并加载相关数据
  if (formData.contract) {
    const contract = allContractOptions.value.find(
      (c) => c.contract_no === formData.contract
    );
    if (contract) {
      selectedContractInfo.value = contract;

      // 加载客户付款比例
      if (contract.customer_name) {
        getCustomerPaymentRatios(
          contract.customer_name,
          contract.contract_no
        ).then((ratios) => {
          ratioConfig.value = ratios;
        });
      }

      // 加载合同变更
      loadAmendmentsByContract(formData.contract);

      // 加载并自动选中批次
      try {
        await loadContractDeliveries(formData.contract);

        // 如果记录已有批次号，自动选中对应批次
        // 注意：record中可能没有batch_no字段，取决于后端返回的数据结构
        // 如果后端返回了batch_no，则进行自动选中
        if (record.batch_no) {
          const batch = batchData.value.find(
            (b) => b.batchNumber === record.batch_no
          );
          if (batch) {
            selectedBatch.value = batch;
            batch.isSelected = true;
            console.log("自动选中关联批次:", batch);
          }
        }
      } catch (e) {
        console.error("加载批次信息失败:", e);
      }
    }
  }

  modalVisible.value = true;
};

const viewDetail = (record) => {
  currentRecord.value = record;
  detailModalVisible.value = true;
};

/**
 * @description 渲染双阶段核销执行结果的展示内容
 * @param {object} data - 执行接口返回的 data 字段
 * @returns {import('vue').VNode} 弹窗内容节点
 */
const renderTwoStageResultContent = (data) => {
  const excessList = Array.isArray(data?.excess_writeoffs)
    ? data.excess_writeoffs
    : [];
  const excessLines = excessList.map((item) => {
    const paymentTypeText = getPaymentTypeText(item?.payment_type);
    const amountText = formatCurrency(Number(item?.writeoff_amount || 0));
    const noText = item?.writeoff_no || "-";
    return `${noText}｜${paymentTypeText}｜${amountText}`;
  });

  const lines = [
    `批次号：${data?.batch_no || "-"}`,
    `批次金额：${formatCurrency(Number(data?.batch_amount || 0))}`,
    `正常核销金额：${formatCurrency(Number(data?.normal_amount || 0))}`,
    `超额核销金额：${formatCurrency(Number(data?.excess_amount || 0))}`,
  ];

  if (excessLines.length > 0) {
    lines.push("超额核销明细：");
    lines.push(...excessLines.map((t) => `- ${t}`));
  }

  return h(
    "div",
    {
      style: {
        whiteSpace: "pre-line",
        wordBreak: "break-all",
      },
    },
    lines.join("\n")
  );
};

const executeWriteoff = (record) => {
  Modal.confirm({
    title: "确认执行核销",
    content: `确定要执行核销 ${record.writeoff_no} 吗？`,
    onOk: async () => {
      try {
        let payload = {};

        // 如果记录关联了批次号，尝试获取批次详情并构造pcdata
        // 注意：后端返回的字段可能是 batch_no 或 delivery_batch_no
        const batchNo = record.batch_no || record.delivery_batch_no;

        // 确保有合同信息
        if (batchNo && record.contract) {
          // record.contract 通常是ID，用于API调用
          // record.contract_no 是合同编号字符串，用于构造pcdata
          const contractId = record.contract;
          const contractNoStr = record.contract_no || record.contract;

          try {
            console.log(
              `准备获取批次详情: 合同ID=${contractId}, 批次号=${batchNo}`
            );
            // 获取该合同的所有批次
            const response = await getPrepaymentContractDeliveries(contractId);

            if (
              response.status === 200 &&
              response.data &&
              Array.isArray(response.data)
            ) {
              // 找到匹配的批次
              const targetBatch = response.data.find(
                (b) => b.batchNumber === batchNo
              );

              if (targetBatch) {
                // 构造pcdata
                const pcdata = [
                  {
                    htbh: contractNoStr, // 合同编号 (字符串)
                    userid: userStore.user?.id || 1, // 用户ID
                    deliveryDate:
                      targetBatch.shipmentDate ||
                      new Date().toISOString().split("T")[0], // 发货日期
                    batchNo: targetBatch.batchNumber || "", // 批次号
                    batchAmount: targetBatch.batchAmount || 0, // 批次金额
                    quantity: targetBatch.quantity || 0, // 数量
                    headzj: targetBatch.headzj || "", // 表头主键
                    bobyzj: targetBatch.bobyzj || "", // 表体主键
                  },
                ];

                payload.pcdata = pcdata;
                console.log("已构造发货批次数据:", pcdata);
              } else {
                console.warn(
                  `未在合同 ${contractNoStr} 下找到批次号 ${batchNo}`
                );
              }
            }
          } catch (e) {
            console.error("获取批次详情失败，将不带批次信息执行核销:", e);
          }
        }

        const response = await executePrepaymentWriteOff(record.id, payload);
        message.success(response?.message || "核销执行成功");
        if (response?.data?.normal_writeoff) {
          Modal.info({
            title: "补充协议核销逻辑（双阶段）",
            content: renderTwoStageResultContent(response.data),
            width: 680,
          });
        }
        loadData();
        loadStats();
      } catch (error) {
        const errorMessage =
          error.response?.data?.error ||
          error.response?.data?.message ||
          error.message ||
          "核销执行失败";
        message.error(errorMessage);
        console.error("执行核销失败:", error);
      }
    },
  });
};

const cancelWriteoff = (record) => {
  Modal.confirm({
    title: "确认取消核销",
    content: `确定要取消核销 ${record.writeoff_no} 吗？`,
    onOk: async () => {
      try {
        await cancelPrepaymentWriteOff(record.id);
        message.success("核销取消成功");
        loadData();
        loadStats();
      } catch (error) {
        message.error("核销取消失败");
      }
    },
  });
};

const handleSubmit = async () => {
  try {
    await formRef.value.validate();
    const data = { ...formData };

    // 处理日期格式
    if (data.writeoff_date) {
      data.writeoff_date = data.writeoff_date.format("YYYY-MM-DD");
    }

    // contract 字段已经存储的是合同编号（字符串），直接使用即可
    // 因为模型中的 contract 字段是 CharField，存储的是合同编号
    if (!data.contract) {
      message.error("请选择合同");
      return;
    }

    // 检查合同状态 - 只有执行中的合同可以核销
    // 注意：htzt/status 后端返回的是数字 0/1/2，不能直接用 ||，否则 0 会被当成 false
    if (selectedContractInfo.value) {
      const statusRaw =
        selectedContractInfo.value.htzt ?? selectedContractInfo.value.status;

      // 只有在后端确实返回状态时才做校验；如果没有状态字段则不拦截，由后端再次校验
      if (statusRaw !== undefined && statusRaw !== null && statusRaw !== "") {
        const contractStatus = statusRaw;
        if (contractStatus !== "0" && contractStatus !== 0) {
          const statusText =
            contractStatus === "1" || contractStatus === 1
              ? "终止"
              : contractStatus === "2" || contractStatus === 2
              ? "完成"
              : String(contractStatus);
          message.error(
            `该合同状态为"${statusText}"，只能对执行中的合同进行核销`
          );
          return;
        }
      }

      // 检查合同是否已完成终止结算
      const contractNo = data.contract;
      if (contractNo) {
        try {
          const settlementResponse = await getContractSettlements({
            contract_no: contractNo,
            status: "completed",
            page_size: 1,
          });

          if (
            settlementResponse &&
            settlementResponse.results &&
            settlementResponse.results.length > 0
          ) {
            message.error("该合同已完成终止结算，不能进行核销操作");
            return;
          }
        } catch (error) {
          // 如果查询失败，记录日志但不阻止核销（避免影响正常流程）
          console.warn("检查合同终止结算记录失败:", error);
        }
      }
    }

    // 确保 contract_amendment 是数字类型（变更ID）
    if (
      data.contract_amendment !== null &&
      data.contract_amendment !== undefined
    ) {
      data.contract_amendment = Number(data.contract_amendment);
    }

    // 处理 total_excess_amount：只有超额核销时才需要
    if (data.writeoff_type === "excess_writeoff") {
      // 超额核销时，确保 total_excess_amount 是数字类型
      if (
        data.total_excess_amount !== null &&
        data.total_excess_amount !== undefined
      ) {
        data.total_excess_amount = Number(data.total_excess_amount);
      }
    } else {
      // 正常核销时，不传 total_excess_amount
      delete data.total_excess_amount;
    }

    // 确保 writeoff_amount 是数字类型
    if (data.writeoff_amount !== null && data.writeoff_amount !== undefined) {
      data.writeoff_amount = Number(data.writeoff_amount);
    }

    // 添加当前登录用户作为操作人
    if (userStore.user?.id) {
      data.operator = userStore.user.id;
    } else {
      message.error("无法获取当前用户信息，请重新登录");
      return;
    }

    // 如果有选中的批次，构建 pcdata（发货批次数据）
    if (selectedBatch.value) {
      const batch = selectedBatch.value;
      const pcdata = [
        {
          htbh: data.contract, // 合同编号
          userid: userStore.user?.id || 1, // 用户ID
          deliveryDate:
            batch.shipmentDate ||
            formData.writeoff_date ||
            new Date().toISOString().split("T")[0], // 发货日期
          batchNo: batch.batchNumber || "", // 批次号
          batchAmount: batch.batchAmount || 0, // 批次金额
          quantity: batch.quantity || 0, // 数量
          headzj: batch.headzj || "", // 表头主键
          bobyzj: batch.bobyzj || "", // 表体主键
        },
      ];

      data.pcdata = pcdata;
      console.log("已添加发货批次数据到提交数据:", pcdata);
    }

    if (currentRecord.value) {
      await updatePrepaymentWriteOff(currentRecord.value.id, data);
      message.success("更新成功");
    } else {
      await createPrepaymentWriteOff(data);
      message.success("创建成功");
    }

    // 清空选中的批次，并重置批次选择状态
    if (selectedBatch.value) {
      const batchIndex = batchData.value.findIndex(
        (item) => item.id === selectedBatch.value.id
      );
      if (batchIndex !== -1) {
        batchData.value[batchIndex].isSelected = false;
      }
    }
    selectedBatch.value = null;
    modalVisible.value = false;
    loadData();
    loadStats();
  } catch (error) {
    console.error("提交失败:", error);
    if (error.errorFields) {
      message.error("请检查表单输入");
    } else if (error.response?.data) {
      // 处理后端返回的验证错误
      const errorData = error.response.data;
      if (typeof errorData === "object") {
        const errorMessages = [];
        const warnings = [];

        // 处理 errors 字段
        if (errorData.errors && Array.isArray(errorData.errors)) {
          errorMessages.push(...errorData.errors);
        } else if (errorData.errors && typeof errorData.errors === "string") {
          errorMessages.push(errorData.errors);
        }

        // 处理 warnings 字段
        if (errorData.warnings && Array.isArray(errorData.warnings)) {
          warnings.push(...errorData.warnings);
        } else if (
          errorData.warnings &&
          typeof errorData.warnings === "string"
        ) {
          warnings.push(errorData.warnings);
        }

        // 处理其他可能的错误字段
        for (const key in errorData) {
          if (key !== "errors" && key !== "warnings") {
            if (Array.isArray(errorData[key])) {
              errorMessages.push(...errorData[key]);
            } else if (typeof errorData[key] === "string") {
              errorMessages.push(errorData[key]);
            }
          }
        }

        // 显示错误信息
        if (errorMessages.length > 0) {
          // 检查是否有余额不足的错误，如果是正常核销，提示用户可以选择超额核销
          const balanceError = errorMessages.find(
            (msg) => msg.includes("余额不足") || msg.includes("超过可用余额")
          );
          if (balanceError && formData.writeoff_type === "normal_writeoff") {
            message.error({
              content: `${errorMessages.join(
                "; "
              )}\n提示：如果这是超额核销，请选择"超额核销"类型`,
              duration: 6,
            });
          } else {
            message.error(errorMessages.join("; "));
          }
        } else {
          message.error("操作失败");
        }

        // 显示警告信息（如果有）
        if (warnings.length > 0) {
          message.warning(warnings.join("; "));
        }
      } else {
        message.error(errorData || "操作失败");
      }
    } else {
      message.error("操作失败");
    }
  }
};

const handleCancel = () => {
  modalVisible.value = false;
  resetForm();
};

const resetForm = () => {
  // 清空选中的批次，并重置所有批次的选择状态
  if (selectedBatch.value) {
    const batchIndex = batchData.value.findIndex(
      (item) => item.id === selectedBatch.value.id
    );
    if (batchIndex !== -1) {
      batchData.value[batchIndex].isSelected = false;
    }
  }
  selectedBatch.value = null;
  // 重置所有批次的选择状态
  batchData.value.forEach((batch) => {
    if (batch.isSelected) {
      batch.isSelected = false;
    }
  });
  Object.assign(formData, {
    contract: null,
    contract_amendment: null,
    writeoff_type: "",
    payment_type: "",
    priority_order: 1,
    total_excess_amount: null,
    writeoff_amount: null,
    writeoff_date: dayjs(), // 重置为当前日期
    remark: "",
  });
  // 清空选中的合同和变更信息
  selectedContractInfo.value = null;
  selectedAmendmentInfo.value = null;
  contractSearchText.value = "";
  amendmentSearchText.value = "";
  formRef.value?.resetFields();
};

const handleContractChange = (contractNo) => {
  console.log("=== 合同变更处理调试 ===");
  console.log("handleContractChange接收到的contractNo:", contractNo);
  console.log("contractNo类型:", typeof contractNo);
  console.log("当前formData.contract值:", formData.contract);
  console.log("当前selectedContractInfo值:", selectedContractInfo.value);

  formData.contract_amendment = null;
  amendmentOptions.value = [];

  // 更新选中的合同信息
  if (contractNo) {
    // 通过合同编号查找合同
    const selectedContract = allContractOptions.value.find(
      (contract) => contract.contract_no === contractNo
    );
    console.log("查找到的合同信息:", selectedContract);

    if (selectedContract) {
      selectedContractInfo.value = selectedContract;
      console.log("更新selectedContractInfo为:", selectedContractInfo.value);

      // 获取客户付款比例配置
      if (selectedContract.customer_name) {
        getCustomerPaymentRatios(
          selectedContract.customer_name,
          selectedContract.contract_no
        ).then((ratios) => {
          ratioConfig.value = ratios;
          console.log("获取到客户付款比例:", ratios);
          // 如果已经选择了款项类型，重新计算金额
          if (formData.payment_type) {
            calculateWriteoffAmount();
          }
        });
      }

      // 加载该合同的变更记录 - 使用合同号
      loadAmendmentsByContract(contractNo);
      // 加载该合同的发货批次信息 - 使用合同号
      console.log("即将调用loadContractDeliveries，传入合同号:", contractNo);
      loadContractDeliveries(contractNo);
    } else {
      console.warn("未找到对应的合同信息，contractNo:", contractNo);
    }
  } else {
    console.log("contractNo为空，清空相关数据");
    selectedContractInfo.value = null;
    // 清空批次数据
    batchData.value = [];
  }
};

// 加载合同发货批次信息
const loadContractDeliveries = async (contractNo) => {
  try {
    console.log("=== 批次信息加载调试 ===");
    console.log("开始加载合同发货批次信息，合同号:", contractNo);
    console.log("contractNo类型:", typeof contractNo);
    console.log("即将调用getPrepaymentContractDeliveries，参数:", contractNo);

    // 设置表格加载状态
    batchTableLoading.value = true;

    // 调用真实的API获取NCC发货批次数据
    const response = await getPrepaymentContractDeliveries(contractNo);

    if (response.status === 200 && response.data) {
      batchData.value = response.data;
      console.log("发货批次数据加载成功:", batchData.value);
    } else {
      console.warn("API返回数据格式异常:", response);
      message.warning("发货批次数据格式异常");
      batchData.value = [];
    }
  } catch (error) {
    console.error("加载发货批次信息失败:", error);
    message.error("加载发货批次信息失败");
    batchData.value = [];
  } finally {
    // 无论成功还是失败，都要关闭加载状态
    batchTableLoading.value = false;
  }
};

// 判断批次是否已全部核销
const isRecordFullyVerified = (record) => {
  // 兼容后端/外部系统返回的符号差异与浮点误差：
  // - 有时外部视图会返回负数表示方向（导致直接 <= 0 判定为已核销产生误判）
  // - 我们采用容差判断：当未核销金额绝对值非常小（< tolerance）时视为已核销
  const unverified = Number(record.totalUnverified) || 0;
  const TOLERANCE = 0.01; // 小于 0.01 元视为已核销（避免浮点或方向带来的假阳性）
  if (record.verificationStatus === "已核销") return true;
  return Math.abs(unverified) < TOLERANCE;
};

// 处理批次选择（用于核销）
const handleBatchVerification = (record) => {
  try {
    console.log("开始选择批次:", record);

    // 检查可核销金额
    if (record.totalUnverified <= 0) {
      message.warning("该批次已全部核销完成");
      return;
    }

    // 记录选中的批次（不清空，保留到提交时使用）
    selectedBatch.value = record;

    // 预付款核销默认按预付款比例（默认10%）计算：批次货值 * 预付款比例
    // 其他款项类型保持按“未核销金额”填充
    const unverifiedAmount = Number(record.totalUnverified) || 0;
    const batchAmount =
      Number(
        record.batchAmount ?? record.batch_amount ?? record.shouldVerify
      ) || 0;
    const prepaymentRatio = Number(ratioConfig.value?.prepayment_ratio ?? 10);

    if (formData.payment_type === "prepayment" && batchAmount > 0) {
      const computed = (batchAmount * prepaymentRatio) / 100;
      const safeAmount = Math.min(computed, unverifiedAmount);
      formData.writeoff_amount = Number(safeAmount.toFixed(2));
    } else {
      // 将批次的未核销金额填充到核销金额输入框
      formData.writeoff_amount = unverifiedAmount;
    }
    console.log(
      "已将批次未核销金额填充到核销金额框:",
      formData.writeoff_amount
    );
    console.log("已选择批次信息:", record);

    // 更新批次数据，标记为已选择（用于UI显示，按钮变灰）
    const batchIndex = batchData.value.findIndex(
      (item) => item.id === record.id
    );
    if (batchIndex !== -1) {
      // 标记为已选择状态（用于UI显示，按钮变灰并显示"已选择"）
      batchData.value[batchIndex].isSelected = true;
    }

    // 提示用户
    message.success(
      `已选择批次 ${record.batchNumber}，核销金额已自动填充为 ${formData.writeoff_amount} 元。请点击"确定"按钮完成核销。`
    );
  } catch (error) {
    console.error("选择批次失败:", error);
    message.error("选择批次失败");
  }
};

const loadAmendmentsByContract = async (contractNo) => {
  try {
    console.log("=== 合同变更加载调试 ===");
    console.log("loadAmendmentsByContract接收到的contractNo:", contractNo);
    console.log("contractNo类型:", typeof contractNo);

    // 获取用户token
    const token = localStorage.getItem("access_token");
    if (!token) {
      message.error("请先登录");
      return;
    }

    // 设置加载状态
    amendmentLoading.value = true;
    // 清空之前的选项
    amendmentOptions.value = [];
    formData.contract_amendment = null;
    selectedAmendmentInfo.value = null;
    amendmentSearchText.value = "";

    // 调用合同变更API
    // 根据选择的合同号，查找所有相关的变更记录
    // 后端会同时匹配原合同编号(contract_no)和补充协议合同号(amended_contract_no)
    const params = {};
    if (contractNo) {
      // 传递合同号，后端会同时匹配原合同编号和补充协议合同号
      params.contract_no = contractNo;
    }
    // 不传status参数，获取所有状态的记录，然后在客户端过滤
    console.log("合同变更API调用参数:", params);

    const response = await getContractAmendmentList(params);

    // 调试：打印完整的API响应
    console.log("=== API响应调试 ===");
    console.log("完整响应对象:", response);
    console.log("response.data:", response?.data);
    console.log("response.data类型:", typeof response?.data);

    // 处理API响应数据
    let amendments = [];

    if (response) {
      // 处理不同的响应格式
      if (response.data) {
        // 适配StandardResultsSetPagination格式（分页响应）
        if (response.data.results && Array.isArray(response.data.results)) {
          amendments = response.data.results;
          console.log("使用分页格式，results数量:", amendments.length);
        }
        // 适配直接数组格式
        else if (Array.isArray(response.data)) {
          amendments = response.data;
          console.log("使用数组格式，数量:", amendments.length);
        }
        // 适配code/data格式（某些API可能返回这种格式）
        else if (
          response.code === 200 &&
          response.data &&
          Array.isArray(response.data)
        ) {
          amendments = response.data;
          console.log("使用code/data格式，数量:", amendments.length);
        }
      }
      // 如果response本身就是数组
      else if (Array.isArray(response)) {
        amendments = response;
        console.log("response本身就是数组，数量:", amendments.length);
      }
    }

    // 调试：打印所有获取到的记录
    console.log("=== 获取到的所有合同变更记录（过滤前） ===");
    console.log("记录数量:", amendments.length);
    console.log(
      "完整记录列表（JSON格式）:",
      JSON.parse(JSON.stringify(amendments))
    );

    // 详细打印每条记录
    amendments.forEach((amendment, index) => {
      console.log(`\n=== 记录 ${index + 1} 详细信息 ===`);
      console.log("完整对象:", JSON.parse(JSON.stringify(amendment)));
      console.log("ID:", amendment.id);
      console.log("变更编号:", amendment.amendment_no);
      console.log(
        "状态 (status):",
        amendment.status,
        "类型:",
        typeof amendment.status
      );
      console.log("原合同编号:", amendment.contract_no);
      console.log("补充协议合同号:", amendment.amended_contract_no);
      console.log("变更类型:", amendment.amendment_type);
      console.log("标题:", amendment.title || amendment.contract_name || "");
      console.log(
        "金额变更:",
        amendment.amount_difference || amendment.amount_change
      );

      // 检查状态是否匹配
      const isApproved = amendment.status === "approved";
      const isEffective = amendment.status === "effective";
      console.log("是否已审批:", isApproved);
      console.log("是否已生效:", isEffective);
      console.log("是否可通过过滤:", isApproved || isEffective);
    });

    // 显示所有状态的记录（如果需要只显示已审批和已生效的记录，可以取消下面的注释）
    // 过滤出"已审批"和"已生效"状态的记录（这两种状态都可以用于核销）
    // const filteredAmendments = amendments.filter(amendment =>
    //   amendment.status === 'approved' || amendment.status === 'effective'
    // )

    // 使用所有记录，不过滤
    const filteredAmendments = amendments;

    console.log("=== 状态过滤结果 ===");
    console.log("过滤后的记录数量:", filteredAmendments.length);
    console.log("过滤后的记录:", filteredAmendments);

    // 打印所有记录的状态以便调试
    if (amendments.length > 0) {
      console.log("所有记录的状态：");
      amendments.forEach((amendment, index) => {
        console.log(
          `记录 ${index + 1} 状态:`,
          amendment.status,
          "变更编号:",
          amendment.amendment_no
        );
      });
    }

    // 转换为下拉选项格式
    const mappedOptions = filteredAmendments.map((amendment) => ({
      id: amendment.id,
      amendment_no: amendment.amendment_no || "",
      amendment_type: amendment.amendment_type,
      title: amendment.title || amendment.contract_name || "",
      amount_change:
        amendment.amount_difference || amendment.amount_change || 0,
    }));

    console.log("=== 映射后的选项 ===");
    console.log("映射后的选项数量:", mappedOptions.length);
    console.log("映射后的选项内容:", JSON.parse(JSON.stringify(mappedOptions)));

    // 设置到响应式变量
    amendmentOptions.value = mappedOptions;

    console.log("=== 最终结果 ===");
    console.log("amendmentOptions.value 数量:", amendmentOptions.value.length);
    console.log(
      "amendmentOptions.value 内容:",
      JSON.parse(JSON.stringify(amendmentOptions.value))
    );
    console.log(
      "displayAmendmentOptions 计算属性将返回:",
      displayAmendmentOptions.value.length,
      "条记录"
    );

    // 如果找到变更记录，给用户提示
    if (amendmentOptions.value.length > 0) {
      console.log(
        `✅ 找到 ${amendmentOptions.value.length} 条相关的合同变更记录`
      );
    } else if (amendments.length > 0) {
      console.warn('⚠️ 该合同有变更记录，但都不是"已审批"或"已生效"状态');
    } else {
      console.warn("⚠️ 该合同暂无变更记录");
    }
  } catch (error) {
    console.error("加载合同变更失败:", error);
    amendmentOptions.value = [];
    const errorMessage =
      error.response?.data?.message || error.message || "未知错误";
    message.error("加载合同变更失败: " + errorMessage);
  } finally {
    // 无论成功还是失败，都要关闭加载状态
    amendmentLoading.value = false;
  }
};

// 合同选择器搜索过滤函数
const filterOption = (input, option) => {
  if (!input) return true;

  const searchText = input.toLowerCase().trim();
  const optionText = option.children.toLowerCase();

  // 获取合同数据
  const contractId = option.value;
  const contract = contractOptions.value.find((c) => c.id === contractId);

  if (!contract) return false;

  const contractNo = contract.contract_no?.toLowerCase() || "";
  const contractName = contract.contract_name?.toLowerCase() || "";

  // 支持多种搜索方式：
  // 1. 合同编号匹配
  // 2. 合同名称匹配
  // 3. 显示文本整体匹配
  return (
    contractNo.includes(searchText) ||
    contractName.includes(searchText) ||
    optionText.includes(searchText)
  );
};

// 工具函数
const getStatusColor = (status) => {
  const colors = {
    pending: "default",
    processing: "processing",
    completed: "success",
    cancelled: "error",
  };
  return colors[status] || "default";
};

const getStatusText = (status) => {
  const texts = {
    pending: "待核销",
    processing: "核销中",
    completed: "已完成",
    cancelled: "已取消",
  };
  return texts[status] || status;
};

const getWriteoffTypeText = (type) => {
  const texts = {
    excess_writeoff: "超额核销",
    normal_writeoff: "正常核销",
  };
  return texts[type] || type;
};

const getPaymentTypeColor = (type) => {
  const colors = {
    prepayment: "purple",
    material: "cyan",
    arrival: "blue",
    acceptance: "green",
    warranty: "orange",
  };
  return colors[type] || "default";
};

const getPaymentTypeText = (type) => {
  const texts = {
    prepayment: "预付款",
    material: "备料款",
    arrival: "到货款",
    acceptance: "验收款",
    warranty: "质保金",
  };
  return texts[type] || type;
};

const getAmendmentTypeText = (type) => {
  const texts = {
    amount_increase: "金额增加",
    amount_decrease: "金额减少",
    content_change: "内容变更",
    schedule_change: "进度调整",
  };
  return texts[type] || type;
};

const formatCurrency = (amount) => {
  if (amount == null) return "0.00";
  return new Intl.NumberFormat("zh-CN", {
    style: "currency",
    currency: "CNY",
  }).format(amount);
};

const formatDate = (date) => {
  if (!date) return "";
  return dayjs(date).format("YYYY-MM-DD");
};

const formatDateTime = (dateTime) => {
  if (!dateTime) return "";
  return dayjs(dateTime).format("YYYY-MM-DD HH:mm:ss");
};

// 复合组件交互方法
const handleInputClick = () => {
  if (!isDropdownVisible.value) {
    isDropdownVisible.value = true;
    highlightedIndex.value = -1;
    // 如果没有搜索文本，显示所有选项
    if (!contractSearchText.value) {
      // 确保显示所有可用选项
    }
  }
};

const handleInputFocus = () => {
  isDropdownVisible.value = true;
  highlightedIndex.value = -1;
};

const handleInputBlur = () => {
  // 延迟关闭，允许点击选项
  setTimeout(() => {
    isDropdownVisible.value = false;
    highlightedIndex.value = -1;
  }, 200);
};

const handleOptionClick = (contract) => {
  console.log("=== 合同选择调试信息 ===");
  console.log("选择的合同对象:", contract);
  console.log("合同ID:", contract.id);
  console.log("合同编号:", contract.contract_no);

  // 记录选择前的状态
  console.log("选择前的formData.contract:", formData.contract);
  console.log("选择前的selectedContractInfo:", selectedContractInfo.value);

  // 直接存储合同编号，而不是ID
  formData.contract = contract.contract_no;
  selectedContractInfo.value = contract;
  contractSearchText.value = ""; // 清空搜索文本
  isDropdownVisible.value = false;
  highlightedIndex.value = -1;

  console.log("设置后的formData.contract:", formData.contract);
  console.log("设置后的selectedContractInfo:", selectedContractInfo.value);
  console.log("设置后的formData完整对象:", JSON.stringify(formData));

  // 触发合同变更处理，传入合同编号
  console.log("即将调用handleContractChange，传入参数:", contract.contract_no);
  handleContractChange(contract.contract_no);
};

const handleClear = () => {
  contractSearchText.value = "";
  formData.contract = null;
  selectedContractInfo.value = null;
  filteredContractOptions.value = [];
  amendmentOptions.value = [];
  formData.contract_amendment = null;
  isDropdownVisible.value = false;
  highlightedIndex.value = -1;
};

// 键盘导航处理
const handleKeyDown = (event) => {
  const options = displayContractOptions.value;

  if (
    !isDropdownVisible.value &&
    (event.key === "ArrowDown" || event.key === "ArrowUp")
  ) {
    // 如果下拉框未打开，方向键打开下拉框
    isDropdownVisible.value = true;
    highlightedIndex.value = -1;
    event.preventDefault();
    return;
  }

  if (!isDropdownVisible.value) return;

  switch (event.key) {
    case "ArrowDown":
      event.preventDefault();
      highlightedIndex.value =
        highlightedIndex.value < options.length - 1
          ? highlightedIndex.value + 1
          : 0;
      break;

    case "ArrowUp":
      event.preventDefault();
      highlightedIndex.value =
        highlightedIndex.value > 0
          ? highlightedIndex.value - 1
          : options.length - 1;
      break;

    case "Enter":
      event.preventDefault();
      if (
        highlightedIndex.value >= 0 &&
        highlightedIndex.value < options.length
      ) {
        handleOptionClick(options[highlightedIndex.value]);
      } else if (options.length === 1) {
        // 如果只有一个选项，直接选择
        handleOptionClick(options[0]);
      }
      break;

    case "Escape":
      event.preventDefault();
      isDropdownVisible.value = false;
      highlightedIndex.value = -1;
      searchInputRef.value?.blur();
      break;

    case "Tab":
      // Tab键关闭下拉框
      isDropdownVisible.value = false;
      highlightedIndex.value = -1;
      break;
  }
};

// 合同搜索处理方法（更新为支持复合组件）
const handleContractSearchInput = () => {
  const searchText = contractSearchText.value.toLowerCase().trim();

  if (!searchText) {
    filteredContractOptions.value = [];
    isDropdownVisible.value = true; // 保持下拉框打开
    return;
  }

  // 实时过滤合同选项
  filteredContractOptions.value = allContractOptions.value.filter(
    (contract) => {
      const contractNo = contract.contract_no?.toLowerCase() || "";
      const contractName = contract.contract_name?.toLowerCase() || "";

      return (
        contractNo.includes(searchText) || contractName.includes(searchText)
      );
    }
  );

  // 显示下拉框
  isDropdownVisible.value = true;
  highlightedIndex.value = -1;
};

// 回车搜索
const handleContractSearchEnter = () => {
  if (filteredContractOptions.value.length === 1) {
    // 如果只有一个结果，自动选择
    const contract = filteredContractOptions.value[0];
    formData.contract = contract.contract_no;
    selectedContractInfo.value = contract;
    handleContractChange(contract.contract_no);
  }
};

// 下拉框显示状态变化处理
const handleDropdownVisibleChange = (visible) => {
  if (visible && !contractSearchText.value) {
    // 打开下拉框时，如果没有搜索文本，显示所有选项
    filteredContractOptions.value = [];
  }
};

// 选择合同（保留兼容性）
const selectContract = (contract) => {
  formData.contract = contract.contract_no;
  selectedContractInfo.value = contract;
  contractSearchText.value = "";
  filteredContractOptions.value = [];

  // 触发合同变更处理
  handleContractChange(contract.contract_no);
};

// 清除搜索
const clearContractSearch = () => {
  contractSearchText.value = "";
  filteredContractOptions.value = [];
};

// 清除已选择的合同（保留兼容性）
const clearSelectedContract = () => {
  formData.contract = null;
  selectedContractInfo.value = null;
  amendmentOptions.value = [];
  formData.contract_amendment = null;
};

// 合同搜索处理函数
const handleContractSearch = (searchValue) => {
  // 这里可以添加额外的搜索逻辑，比如防抖、远程搜索等
  console.log("搜索合同:", searchValue);
};

// 合同变更选择器交互方法
const handleAmendmentInputClick = () => {
  if (!formData.contract) {
    message.warning("请先选择合同");
    return;
  }

  if (!isAmendmentDropdownVisible.value) {
    isAmendmentDropdownVisible.value = true;
    amendmentHighlightedIndex.value = -1;
    // 如果没有搜索文本，显示所有选项
    if (!amendmentSearchText.value) {
      // 确保显示所有可用选项
    }
  }
};

const handleAmendmentInputFocus = () => {
  if (!formData.contract) {
    message.warning("请先选择合同");
    return;
  }

  isAmendmentDropdownVisible.value = true;
  amendmentHighlightedIndex.value = -1;
};

const handleAmendmentInputBlur = () => {
  // 延迟关闭，允许点击选项
  setTimeout(() => {
    isAmendmentDropdownVisible.value = false;
    amendmentHighlightedIndex.value = -1;
  }, 200);
};

const selectAmendment = (amendment) => {
  console.log("=== 合同变更选择调试信息 ===");
  console.log("选择的变更对象:", amendment);
  console.log("变更ID:", amendment.id);
  console.log("变更编号:", amendment.amendment_no);

  // 记录选择前的状态
  console.log(
    "选择前的formData.contract_amendment:",
    formData.contract_amendment
  );
  console.log("选择前的selectedAmendmentInfo:", selectedAmendmentInfo.value);

  formData.contract_amendment = amendment.id;
  selectedAmendmentInfo.value = {
    id: amendment.id,
    amendment_no: amendment.amendment_no || "",
    title: amendment.title || "",
  };
  amendmentSearchText.value = ""; // 清空搜索文本
  isAmendmentDropdownVisible.value = false;
  amendmentHighlightedIndex.value = -1;

  console.log(
    "设置后的formData.contract_amendment:",
    formData.contract_amendment
  );
  console.log("设置后的selectedAmendmentInfo:", selectedAmendmentInfo.value);
};

const handleAmendmentClear = () => {
  amendmentSearchText.value = "";
  formData.contract_amendment = null;
  selectedAmendmentInfo.value = null;
  filteredAmendmentOptions.value = [];
  isAmendmentDropdownVisible.value = false;
  amendmentHighlightedIndex.value = -1;
};

// 合同变更键盘导航处理
const handleAmendmentKeyDown = (event) => {
  if (!formData.contract) {
    return;
  }

  const options = displayAmendmentOptions.value;

  if (
    !isAmendmentDropdownVisible.value &&
    (event.key === "ArrowDown" || event.key === "ArrowUp")
  ) {
    // 如果下拉框未打开，方向键打开下拉框
    isAmendmentDropdownVisible.value = true;
    amendmentHighlightedIndex.value = -1;
    event.preventDefault();
    return;
  }

  if (!isAmendmentDropdownVisible.value) return;

  switch (event.key) {
    case "ArrowDown":
      event.preventDefault();
      amendmentHighlightedIndex.value =
        amendmentHighlightedIndex.value < options.length - 1
          ? amendmentHighlightedIndex.value + 1
          : 0;
      break;

    case "ArrowUp":
      event.preventDefault();
      amendmentHighlightedIndex.value =
        amendmentHighlightedIndex.value > 0
          ? amendmentHighlightedIndex.value - 1
          : options.length - 1;
      break;

    case "Enter":
      event.preventDefault();
      if (
        amendmentHighlightedIndex.value >= 0 &&
        amendmentHighlightedIndex.value < options.length
      ) {
        selectAmendment(options[amendmentHighlightedIndex.value]);
      } else if (options.length === 1) {
        // 如果只有一个选项，直接选择
        selectAmendment(options[0]);
      }
      break;

    case "Escape":
      event.preventDefault();
      isAmendmentDropdownVisible.value = false;
      amendmentHighlightedIndex.value = -1;
      amendmentInputRef.value?.blur();
      break;

    case "Tab":
      // Tab键关闭下拉框
      isAmendmentDropdownVisible.value = false;
      amendmentHighlightedIndex.value = -1;
      break;
  }
};

// 合同变更搜索处理方法
const handleAmendmentSearchInput = () => {
  if (!formData.contract) {
    return;
  }

  const searchText = amendmentSearchText.value.toLowerCase().trim();

  if (!searchText) {
    filteredAmendmentOptions.value = [];
    isAmendmentDropdownVisible.value = true; // 保持下拉框打开
    return;
  }

  // 实时过滤合同变更选项
  filteredAmendmentOptions.value = amendmentOptions.value.filter(
    (amendment) => {
      const amendmentNo = amendment.amendment_no?.toLowerCase() || "";
      const title = amendment.title?.toLowerCase() || "";
      const typeText =
        getAmendmentTypeText(amendment.amendment_type)?.toLowerCase() || "";

      return (
        amendmentNo.includes(searchText) ||
        title.includes(searchText) ||
        typeText.includes(searchText)
      );
    }
  );

  // 显示下拉框
  isAmendmentDropdownVisible.value = true;
  amendmentHighlightedIndex.value = -1;
};

// 生命周期
onMounted(() => {
  loadData();
  loadStats();
  loadContracts();
});
</script>

<style scoped>
.prepayment-writeoff {
  padding: 24px;
  background: #fff;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.search-section {
  background: #fafafa;
  padding: 16px;
  border-radius: 6px;
  margin-bottom: 16px;
}

.stats-section {
  margin-bottom: 16px;
}

.table-section {
  background: #fff;
}

.amount-text {
  font-weight: 600;
  color: #1890ff;
}

.status-tag {
  font-weight: 500;
}

/* 屏幕阅读器专用隐藏类 */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
.integrated-contract-selector {
  width: 100%;
  position: relative;
}

.selector-input-container {
  position: relative;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  background: #fff;
  transition: all 0.3s cubic-bezier(0.645, 0.045, 0.355, 1);
  cursor: text;
}

.selector-input-container:hover {
  border-color: #40a9ff;
}

.selector-input-container.focused {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
  outline: 0;
}

.selector-input-container.has-value {
  border-color: #52c41a;
}

.selector-input-container.searching {
  border-color: #1890ff;
}

.input-content {
  display: flex;
  align-items: center;
  padding: 4px 11px;
  min-height: 32px;
}

.search-icon {
  color: #bfbfbf;
  margin-right: 8px;
  font-size: 14px;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  line-height: 1.5715;
  color: rgba(0, 0, 0, 0.85);
  padding: 0;
}

.search-input::placeholder {
  color: #bfbfbf;
}

.search-input.has-selection {
  color: #52c41a;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
}

.clear-icon {
  color: #bfbfbf;
  cursor: pointer;
  font-size: 12px;
  padding: 2px;
  border-radius: 50%;
  transition: all 0.2s;
}

.clear-icon:hover {
  color: #8c8c8c;
  background-color: #f5f5f5;
}

.dropdown-icon {
  color: #bfbfbf;
  font-size: 12px;
  transition: transform 0.2s;
}

.dropdown-icon.rotated {
  transform: rotate(180deg);
}

.dropdown-options {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 1050;
  background: #fff;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  box-shadow: 0 6px 16px 0 rgba(0, 0, 0, 0.08),
    0 3px 6px -4px rgba(0, 0, 0, 0.12), 0 9px 28px 8px rgba(0, 0, 0, 0.05);
  margin-top: 4px;
  max-height: 256px;
  overflow-y: auto;
  animation: slideDown 0.2s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.loading-option {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
  color: #8c8c8c;
  font-size: 14px;
  gap: 8px;
}

.loading-icon {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.search-result-tip {
  padding: 8px 12px;
  font-size: 12px;
  color: #8c8c8c;
  background-color: #fafafa;
  border-bottom: 1px solid #f0f0f0;
}

.dropdown-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  cursor: pointer;
  transition: background-color 0.2s;
  border-bottom: 1px solid #f0f0f0;
}

.dropdown-option:last-child {
  border-bottom: none;
}

.dropdown-option:hover,
.dropdown-option.highlighted {
  background-color: #f5f5f5;
}

.dropdown-option.selected {
  background-color: #e6f7ff;
  color: #1890ff;
}

.option-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.contract-no {
  font-weight: 500;
  color: #1890ff;
  font-size: 13px;
  line-height: 1.4;
}

.contract-name {
  color: #666;
  font-size: 12px;
  line-height: 1.4;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.amendment-type {
  color: #8c8c8c;
  font-size: 11px;
  line-height: 1.4;
}

.amount-change {
  font-size: 11px;
  font-weight: 500;
  line-height: 1.4;
}

.amount-change.positive {
  color: #52c41a;
}

.amount-change.negative {
  color: #ff4d4f;
}

.selected-icon {
  color: #52c41a;
  font-size: 14px;
  flex-shrink: 0;
}

.no-results {
  padding: 12px;
  text-align: center;
  color: #8c8c8c;
  font-size: 14px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dropdown-options {
    max-height: 200px;
  }

  .dropdown-option {
    padding: 12px;
  }

  .contract-no {
    font-size: 12px;
  }

  .contract-name {
    font-size: 11px;
  }

  .search-result-tip {
    font-size: 11px;
    padding: 6px 12px;
  }
}

/* 高对比度模式支持 */
@media (prefers-contrast: high) {
  .selector-input-container {
    border-width: 2px;
  }

  .dropdown-option.highlighted {
    background-color: #000;
    color: #fff;
  }

  .dropdown-option.selected {
    background-color: #0066cc;
    color: #fff;
  }
}

/* 减少动画模式支持 */
@media (prefers-reduced-motion: reduce) {
  .selector-input-container,
  .clear-icon,
  .dropdown-icon,
  .dropdown-option {
    transition: none;
  }

  .dropdown-options {
    animation: none;
  }

  .loading-icon {
    animation: none;
  }
}
</style>
