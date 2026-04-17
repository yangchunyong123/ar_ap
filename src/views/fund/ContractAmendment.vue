<template>
  <div class="contract-amendment">
    <div class="page-header">
      <h2>合同变更管理</h2>
      <a-button type="primary" @click="showCreateModal">
        <template #icon><PlusOutlined /></template>
        新增变更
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
        <a-form-item label="变更状态">
          <a-select
            v-model:value="searchForm.status"
            placeholder="请选择状态"
            style="width: 120px"
          >
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="draft">草稿</a-select-option>
            <a-select-option value="pending">待审批</a-select-option>
            <a-select-option value="approved">已批准</a-select-option>
            <a-select-option value="rejected">已拒绝</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="变更类型">
          <a-select
            v-model:value="searchForm.amendment_type"
            placeholder="请选择类型"
            style="width: 120px"
          >
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="amount_increase">金额增加</a-select-option>
            <a-select-option value="amount_decrease">金额减少</a-select-option>
            <a-select-option value="content_change">内容变更</a-select-option>
            <a-select-option value="schedule_change">进度调整</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item>
          <a-button type="primary" html-type="submit">搜索</a-button>
          <a-button @click="resetSearch" style="margin-left: 8px"
            >重置</a-button
          >
        </a-form-item>
      </a-form>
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
        :scroll="{ x: 1200 }"
        size="middle"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'contract_name'">
            <a-tooltip placement="topLeft">
              <template #title>{{ record.contract_name }}</template>
              <span>{{ record.contract_name }}</span>
            </a-tooltip>
          </template>
          <template v-else-if="column.key === 'amendment_type'">
            <span>{{ getAmendmentTypeText(record.amendment_type) }}</span>
          </template>
          <template v-else-if="column.key === 'amount_change'">
            <span
              :class="record.amount_change >= 0 ? 'text-green' : 'text-red'"
            >
              {{ record.amount_change >= 0 ? "+" : ""
              }}{{ formatCurrency(record.amount_change) }}
            </span>
          </template>
          <template v-else-if="column.key === 'action'">
            <a-space size="small">
              <a-button type="link" size="small" @click="viewDetail(record)"
                >查看</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="editRecord(record)"
                v-if="record.status === 'draft'"
                >编辑</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="approveRecord(record)"
                v-if="record.status === 'pending'"
                >审批</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="rejectRecord(record)"
                v-if="record.status === 'pending'"
                >拒绝</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="handleWriteoffProcess(record)"
                v-if="
                  (record.status === 'approved' ||
                    record.status === 'effective') &&
                  !record.writeoff_processed &&
                  (record.amount_difference > 0 ||
                    record.amendment_type === 'amount_increase')
                "
                >创建补交</a-button
              >
              <a-button
                type="link"
                size="small"
                @click="changeStatus(record)"
                v-if="record.status !== 'cancelled'"
                >状态</a-button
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
      width="800px"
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
            <a-form-item label="合同编号" name="contract_no">
              <!-- 集成搜索和下拉选择复合组件 -->
              <div
                class="integrated-contract-selector"
                role="combobox"
                :aria-expanded="dropdownVisible"
                aria-haspopup="listbox"
                :aria-owns="dropdownVisible ? 'contract-options-list' : null"
                aria-describedby="contract-selector-description"
              >
                <div class="input-container">
                  <input
                    ref="contractSearchInput"
                    v-model="contractSearchText"
                    type="text"
                    class="search-input"
                    placeholder="输入合同编号或名称搜索..."
                    role="searchbox"
                    aria-label="搜索合同编号或名称"
                    :aria-activedescendant="
                      highlightedIndex >= 0
                        ? `contract-option-${highlightedIndex}`
                        : null
                    "
                    aria-autocomplete="list"
                    @input="handleContractSearchInput"
                    @focus="handleInputFocus"
                    @blur="handleInputBlur"
                    @click="handleInputClick"
                    @keydown="handleKeyDown"
                  />
                  <div class="action-buttons">
                    <button
                      v-if="selectedContractInfo.contractNo"
                      type="button"
                      class="clear-button"
                      role="button"
                      aria-label="清除已选择的合同"
                      @click="handleClear"
                    >
                      <CloseOutlined aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      class="dropdown-button"
                      :class="{ active: dropdownVisible }"
                      role="button"
                      aria-label="展开合同选项列表"
                      @click="toggleDropdown"
                    >
                      <DownOutlined aria-hidden="true" />
                    </button>
                  </div>
                </div>

                <!-- 已选择合同信息显示 -->
                <div
                  v-if="selectedContractInfo.contractNo && !dropdownVisible"
                  class="selected-contract-display"
                >
                  <span class="contract-tag">
                    <span class="contract-no">{{
                      selectedContractInfo.contractNo
                    }}</span>
                    <span class="contract-name">{{
                      selectedContractInfo.contractName
                    }}</span>
                  </span>
                </div>

                <!-- 下拉选项列表 -->
                <div
                  v-if="dropdownVisible"
                  class="dropdown-options"
                  role="listbox"
                  id="contract-options-list"
                  aria-label="合同选项列表"
                >
                  <div
                    v-if="contractOptionsLoading"
                    class="loading-state"
                    role="status"
                    aria-live="polite"
                  >
                    <LoadingOutlined aria-hidden="true" />
                    <span>加载中...</span>
                  </div>
                  <div
                    v-else-if="filteredContractOptions.length === 0"
                    class="no-results"
                    role="status"
                    aria-live="polite"
                  >
                    暂无匹配的合同
                  </div>
                  <template v-else>
                    <div
                      v-for="(contract, index) in filteredContractOptions"
                      :key="contract.id"
                      :id="`contract-option-${index}`"
                      class="contract-option"
                      :class="{
                        highlighted: index === highlightedIndex,
                        selected: contract.contract_no === formData.contract_no,
                      }"
                      role="option"
                      :aria-selected="
                        contract.contract_no === formData.contract_no
                      "
                      tabindex="-1"
                      @click="handleOptionClick(contract)"
                      @mouseenter="highlightedIndex = index"
                    >
                      <div class="contract-info">
                        <div class="contract-no">
                          {{ contract.contract_no }}
                        </div>
                        <div class="contract-name">
                          {{ contract.contract_name }}
                        </div>
                        <div
                          v-if="contract.customer_name"
                          class="customer-name"
                        >
                          {{ contract.customer_name }}
                        </div>
                      </div>
                    </div>
                  </template>
                </div>

                <!-- 屏幕阅读器专用描述 -->
                <div id="contract-selector-description" class="sr-only">
                  使用上下箭头键导航选项，回车键选择，ESC键关闭下拉列表
                </div>
              </div>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="变更类型" name="amendment_type">
              <a-select
                v-model:value="formData.amendment_type"
                placeholder="请选择变更类型"
              >
                <a-select-option value="amount_increase"
                  >金额增加</a-select-option
                >
                <a-select-option value="amount_decrease"
                  >金额减少</a-select-option
                >
                <a-select-option value="terms_change">条款变更</a-select-option>
                <a-select-option value="content_change"
                  >内容变更</a-select-option
                >
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item
              :label="
                formData.amendment_type === 'content_change' ||
                formData.amendment_type === 'terms_change'
                  ? '原合同金额（可选）'
                  : '原合同金额'
              "
              name="original_amount"
            >
              <a-input-number
                v-model:value="formData.original_amount"
                :precision="2"
                :min="0"
                style="width: 100%"
                :placeholder="
                  formData.amendment_type === 'content_change' ||
                  formData.amendment_type === 'terms_change'
                    ? '内容变更和条款变更无需填写（可选）'
                    : '请输入原合同金额'
                "
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item
              :label="
                formData.amendment_type === 'content_change' ||
                formData.amendment_type === 'terms_change'
                  ? '变更后金额（可选）'
                  : '变更后金额'
              "
              name="new_amount"
            >
              <a-input-number
                v-model:value="formData.new_amount"
                :precision="2"
                :min="0"
                style="width: 100%"
                :placeholder="
                  formData.amendment_type === 'content_change' ||
                  formData.amendment_type === 'terms_change'
                    ? '内容变更和条款变更无需填写（可选）'
                    : '请输入变更后金额'
                "
              />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row
          :gutter="16"
          v-if="
            formData.amendment_type === 'content_change' ||
            formData.amendment_type === 'terms_change'
          "
        >
          <a-col :span="24">
            <a-alert
              message="提示"
              description="内容变更和条款变更不涉及金额变化，原合同金额和变更后金额为可选项，可不填写"
              type="info"
              show-icon
              :closable="false"
              style="margin-bottom: 0"
            />
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="补充协议合同号" name="amended_contract_no">
              <!-- 集成搜索和下拉选择复合组件 -->
              <div
                class="integrated-contract-selector"
                role="combobox"
                :aria-expanded="amendedContractDropdownVisible"
                aria-haspopup="listbox"
                :aria-owns="
                  amendedContractDropdownVisible
                    ? 'amended-contract-options-list'
                    : null
                "
                aria-describedby="amended-contract-selector-description"
              >
                <div class="input-container">
                  <input
                    ref="amendedContractSearchInput"
                    v-model="amendedContractSearchText"
                    type="text"
                    class="search-input"
                    placeholder="输入合同编号或名称搜索..."
                    role="searchbox"
                    aria-label="搜索补充协议合同编号或名称"
                    :aria-activedescendant="
                      amendedContractHighlightedIndex >= 0
                        ? `amended-contract-option-${amendedContractHighlightedIndex}`
                        : null
                    "
                    aria-autocomplete="list"
                    @input="handleAmendedContractSearchInput"
                    @focus="handleAmendedContractInputFocus"
                    @blur="handleAmendedContractInputBlur"
                    @click="handleAmendedContractInputClick"
                    @keydown="handleAmendedContractKeyDown"
                  />
                  <div class="action-buttons">
                    <button
                      v-if="selectedAmendedContractInfo.contractNo"
                      type="button"
                      class="clear-button"
                      role="button"
                      aria-label="清除已选择的补充协议合同"
                      @click="handleAmendedContractClear"
                    >
                      <CloseOutlined aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      class="dropdown-button"
                      :class="{ active: amendedContractDropdownVisible }"
                      role="button"
                      aria-label="展开补充协议合同选项列表"
                      @click="toggleAmendedContractDropdown"
                    >
                      <DownOutlined aria-hidden="true" />
                    </button>
                  </div>
                </div>

                <!-- 已选择合同信息显示 -->
                <div
                  v-if="
                    selectedAmendedContractInfo.contractNo &&
                    !amendedContractDropdownVisible
                  "
                  class="selected-contract-display"
                >
                  <span class="contract-tag">
                    <span class="contract-no">{{
                      selectedAmendedContractInfo.contractNo
                    }}</span>
                    <span class="contract-name">{{
                      selectedAmendedContractInfo.contractName
                    }}</span>
                  </span>
                </div>

                <!-- 下拉选项列表 -->
                <div
                  v-if="amendedContractDropdownVisible"
                  class="dropdown-options"
                  role="listbox"
                  id="amended-contract-options-list"
                  aria-label="补充协议合同选项列表"
                >
                  <div
                    v-if="amendedContractOptionsLoading"
                    class="loading-state"
                    role="status"
                    aria-live="polite"
                  >
                    <LoadingOutlined aria-hidden="true" />
                    <span>加载中...</span>
                  </div>
                  <div
                    v-else-if="filteredAmendedContractOptions.length === 0"
                    class="no-results"
                    role="status"
                    aria-live="polite"
                  >
                    暂无匹配的合同
                  </div>
                  <template v-else>
                    <div
                      v-for="(
                        contract, index
                      ) in filteredAmendedContractOptions"
                      :key="contract.id"
                      :id="`amended-contract-option-${index}`"
                      class="contract-option"
                      :class="{
                        highlighted: index === amendedContractHighlightedIndex,
                        selected:
                          contract.contract_no === formData.amended_contract_no,
                      }"
                      role="option"
                      :aria-selected="
                        contract.contract_no === formData.amended_contract_no
                      "
                      tabindex="-1"
                      @click="handleAmendedContractOptionClick(contract)"
                      @mouseenter="amendedContractHighlightedIndex = index"
                    >
                      <div class="contract-info">
                        <div class="contract-no">
                          {{ contract.contract_no }}
                        </div>
                        <div class="contract-name">
                          {{ contract.contract_name }}
                        </div>
                        <div
                          v-if="contract.customer_name"
                          class="customer-name"
                        >
                          {{ contract.customer_name }}
                        </div>
                      </div>
                    </div>
                  </template>
                </div>

                <!-- 屏幕阅读器专用描述 -->
                <div id="amended-contract-selector-description" class="sr-only">
                  使用上下箭头键导航选项，回车键选择，ESC键关闭下拉列表
                </div>
              </div>
              <template #extra>
                <span style="color: #8c8c8c; font-size: 12px">
                  补充协议签订后，OA系统生成的新合同号，发货时使用此合同号
                </span>
              </template>
            </a-form-item>
          </a-col>
        </a-row>
        <a-form-item label="变更原因" name="reason">
          <a-textarea
            v-model:value="formData.reason"
            :rows="3"
            placeholder="请输入变更原因"
          />
        </a-form-item>
        <a-form-item label="变更说明" name="description">
          <a-textarea
            v-model:value="formData.description"
            :rows="3"
            placeholder="请输入变更说明"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 详情弹窗 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="变更详情"
      width="1000px"
      :footer="null"
      :wrap-class-name="'contract-amendment-detail-modal'"
    >
      <a-descriptions :column="2" bordered v-if="currentRecord">
        <a-descriptions-item label="变更编号">{{
          currentRecord.amendment_no
        }}</a-descriptions-item>
        <a-descriptions-item label="原合同编号">{{
          currentRecord.contract_no
        }}</a-descriptions-item>
        <a-descriptions-item label="补充协议合同号">{{
          currentRecord.amended_contract_no || "未填写"
        }}</a-descriptions-item>
        <a-descriptions-item label="合同名称">{{
          currentRecord.contract_name
        }}</a-descriptions-item>
        <a-descriptions-item label="变更类型">{{
          getAmendmentTypeText(currentRecord.amendment_type)
        }}</a-descriptions-item>
        <a-descriptions-item label="原合同金额">{{
          formatCurrency(currentRecord.original_amount)
        }}</a-descriptions-item>
        <a-descriptions-item label="变更后金额">{{
          formatCurrency(currentRecord.amended_amount)
        }}</a-descriptions-item>
        <a-descriptions-item label="变更金额">
          <span
            :class="
              currentRecord.amount_difference >= 0 ? 'text-green' : 'text-red'
            "
          >
            {{ currentRecord.amount_difference >= 0 ? "+" : ""
            }}{{ formatCurrency(currentRecord.amount_difference) }}
          </span>
        </a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusColor(currentRecord.status)">
            {{ getStatusText(currentRecord.status) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="变更原因" :span="2">{{
          currentRecord.change_reason
        }}</a-descriptions-item>
        <a-descriptions-item label="变更说明" :span="2">{{
          currentRecord.change_description
        }}</a-descriptions-item>
        <a-descriptions-item label="创建时间">{{
          formatDateTime(currentRecord.created_at)
        }}</a-descriptions-item>
        <a-descriptions-item label="更新时间">{{
          formatDateTime(currentRecord.updated_at)
        }}</a-descriptions-item>
      </a-descriptions>

      <!-- 核销记录列表 -->
      <a-card
        title="核销记录"
        size="small"
        style="margin-top: 16px"
        :loading="writeoffRecordsLoading"
      >
        <!-- 核销统计信息 -->
        <div class="writeoff-statistics">
          <a-row :gutter="24">
            <a-col :span="8">
              <div class="stat-item">
                <div class="stat-label">补充协议合同金额</div>
                <div class="stat-value stat-primary">
                  {{ formatCurrency(currentRecord.amended_amount || 0) }}
                </div>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="stat-item">
                <div class="stat-label">累计核销金额</div>
                <div
                  class="stat-value"
                  :class="
                    totalWriteoffAmount >= (currentRecord.amended_amount || 0)
                      ? 'stat-success'
                      : 'stat-warning'
                  "
                >
                  {{ formatCurrency(totalWriteoffAmount) }}
                </div>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="stat-item">
                <div class="stat-label">剩余待核销金额</div>
                <div
                  class="stat-value"
                  :class="
                    (currentRecord.amended_amount || 0) - totalWriteoffAmount >
                    0
                      ? 'stat-warning'
                      : 'stat-success'
                  "
                >
                  {{
                    formatCurrency(
                      Math.max(
                        0,
                        (currentRecord.amended_amount || 0) -
                          totalWriteoffAmount
                      )
                    )
                  }}
                </div>
              </div>
            </a-col>
          </a-row>
        </div>

        <!-- 核销记录表格 -->
        <a-table
          :columns="writeoffRecordColumns"
          :data-source="writeoffRecords"
          :pagination="false"
          size="small"
          :row-key="(record) => record.id"
          class="writeoff-records-table"
          :scroll="{ x: 'max-content' }"
          :loading="writeoffRecordsLoading"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'status'">
              <a-tag
                :color="
                  record.status === 'completed'
                    ? 'green'
                    : record.status === 'processing'
                    ? 'blue'
                    : record.status === 'pending'
                    ? 'orange'
                    : 'default'
                "
              >
                {{
                  record.status === "completed"
                    ? "已完成"
                    : record.status === "processing"
                    ? "核销中"
                    : record.status === "pending"
                    ? "待核销"
                    : "已取消"
                }}
              </a-tag>
            </template>
            <template v-else-if="column.key === 'writeoff_type'">
              <span>{{
                record.writeoff_type === "excess_writeoff"
                  ? "超额核销"
                  : "正常核销"
              }}</span>
            </template>
            <template v-else-if="column.key === 'payment_type'">
              <span>{{
                record.payment_type === "prepayment"
                  ? "预付款"
                  : record.payment_type === "arrival"
                  ? "到货款"
                  : record.payment_type === "acceptance"
                  ? "验收款"
                  : record.payment_type === "material"
                  ? "备料款"
                  : record.payment_type === "warranty"
                  ? "质保金"
                  : record.payment_type
              }}</span>
            </template>
          </template>
          <template #emptyText>
            <a-empty
              description="暂无核销记录"
              :image="false"
              style="margin: 40px 0"
            />
          </template>
        </a-table>
      </a-card>
    </a-modal>

    <!-- 核销处理弹窗 -->
    <a-modal
      v-model:open="writeoffModalVisible"
      title="合同变更核销处理"
      width="900px"
      @ok="handleWriteoffSubmit"
      @cancel="handleWriteoffCancel"
      :confirm-loading="writeoffLoading"
    >
      <div v-if="writeoffData.amendment">
        <!-- 变更信息概览 -->
        <a-card title="变更信息" size="small" style="margin-bottom: 16px">
          <a-row :gutter="16">
            <a-col :span="8">
              <div class="info-item">
                <span class="label">合同编号：</span>
                <span class="value">{{
                  writeoffData.amendment.contract_no
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">变更类型：</span>
                <span class="value">{{
                  getAmendmentTypeText(writeoffData.amendment.amendment_type)
                }}</span>
              </div>
            </a-col>
            <a-col :span="8">
              <div class="info-item">
                <span class="label">变更金额：</span>
                <span
                  class="value"
                  :class="
                    writeoffData.amendment.amount_difference >= 0
                      ? 'text-green'
                      : 'text-red'
                  "
                >
                  {{ writeoffData.amendment.amount_difference >= 0 ? "+" : ""
                  }}{{
                    formatCurrency(writeoffData.amendment.amount_difference)
                  }}
                </span>
              </div>
            </a-col>
          </a-row>
        </a-card>

        <!-- 核销计算结果 -->
        <a-card title="核销计算" size="small" style="margin-bottom: 16px">
          <!-- 比例来源信息 -->
          <div
            class="ratio-source-info"
            style="
              margin-bottom: 12px;
              padding: 8px;
              background-color: #f6f8fa;
              border-radius: 4px;
            "
          >
            <span style="color: #666; font-size: 12px">
              <a-icon type="info-circle" style="margin-right: 4px" />
              预付款比例来源：{{
                writeoffData.calculation.ratio_source || "系统默认"
              }}
            </span>
          </div>
          <a-row :gutter="16">
            <a-col :span="12">
              <div class="calculation-item">
                <span class="label">原预付款比例：</span>
                <span class="value"
                  >{{
                    writeoffData.calculation.original_prepayment_ratio
                  }}%</span
                >
              </div>
              <div class="calculation-item">
                <span class="label">原预付款金额：</span>
                <span class="value">{{
                  formatCurrency(
                    writeoffData.calculation.original_prepayment_amount
                  )
                }}</span>
              </div>
              <div class="calculation-item">
                <span class="label">变更后预付款比例：</span>
                <span class="value"
                  >{{ writeoffData.calculation.new_prepayment_ratio }}%</span
                >
              </div>
              <div class="calculation-item">
                <span class="label">变更后预付款金额：</span>
                <span class="value">{{
                  formatCurrency(writeoffData.calculation.new_prepayment_amount)
                }}</span>
              </div>
            </a-col>
            <a-col :span="12">
              <div class="calculation-item highlight">
                <span class="label">预付款差额：</span>
                <span
                  class="value"
                  :class="
                    writeoffData.calculation.prepayment_difference >= 0
                      ? 'text-green'
                      : 'text-red'
                  "
                >
                  {{
                    writeoffData.calculation.prepayment_difference >= 0
                      ? "+"
                      : ""
                  }}{{
                    formatCurrency(
                      writeoffData.calculation.prepayment_difference
                    )
                  }}
                </span>
              </div>
              <div class="calculation-item">
                <span class="label">处理方式：</span>
                <span class="value">
                  <a-tag
                    :color="
                      writeoffData.calculation.prepayment_difference >= 0
                        ? 'green'
                        : 'orange'
                    "
                  >
                    {{
                      writeoffData.calculation.prepayment_difference >= 0
                        ? "补交预付款"
                        : "按货款核销"
                    }}
                  </a-tag>
                </span>
              </div>
            </a-col>
          </a-row>
        </a-card>

        <!-- 核销处理表单 -->
        <a-form
          ref="writeoffFormRef"
          :model="writeoffForm"
          :rules="writeoffFormRules"
          layout="vertical"
        >
          <a-row :gutter="16">
            <a-col :span="12">
              <a-form-item label="处理日期" name="process_date">
                <a-date-picker
                  v-model:value="writeoffForm.process_date"
                  style="width: 100%"
                  placeholder="请选择处理日期"
                />
              </a-form-item>
            </a-col>
            <a-col :span="12">
              <a-form-item label="处理金额" name="process_amount">
                <a-input-number
                  v-model:value="writeoffForm.process_amount"
                  :precision="2"
                  :min="0"
                  style="width: 100%"
                  placeholder="请输入处理金额"
                />
              </a-form-item>
            </a-col>
          </a-row>
          <a-form-item label="处理说明" name="process_note">
            <a-textarea
              v-model:value="writeoffForm.process_note"
              :rows="3"
              placeholder="请输入处理说明"
            />
          </a-form-item>
        </a-form>
      </div>
    </a-modal>

    <!-- 状态修改弹窗 -->
    <a-modal
      v-model:open="statusModalVisible"
      title="修改状态"
      @ok="handleStatusChange"
      @cancel="handleStatusCancel"
      :confirm-loading="loading"
      width="500px"
    >
      <div class="status-change-content">
        <a-form
          ref="statusFormRef"
          :model="statusForm"
          :rules="statusRules"
          layout="vertical"
        >
          <a-form-item label="当前记录">
            <a-descriptions :column="1" size="small">
              <a-descriptions-item label="合同编号">
                {{ statusRecord?.contract_no }}
              </a-descriptions-item>
              <a-descriptions-item label="变更类型">
                {{ getAmendmentTypeText(statusRecord?.amendment_type) }}
              </a-descriptions-item>
              <a-descriptions-item label="当前状态">
                <a-tag :color="getStatusColor(statusRecord?.status)">
                  {{ getStatusText(statusRecord?.status) }}
                </a-tag>
              </a-descriptions-item>
            </a-descriptions>
          </a-form-item>

          <a-form-item label="新状态" name="new_status">
            <a-select
              v-model:value="statusForm.new_status"
              placeholder="请选择新状态"
              style="width: 100%"
            >
              <a-select-option value="draft">草稿</a-select-option>
              <a-select-option value="pending">待审批</a-select-option>
              <a-select-option value="approved">已审批</a-select-option>
              <a-select-option value="effective">已生效</a-select-option>
              <a-select-option value="cancelled">已取消</a-select-option>
            </a-select>
          </a-form-item>

          <a-form-item label="修改原因" name="change_reason">
            <a-textarea
              v-model:value="statusForm.change_reason"
              :rows="3"
              placeholder="请输入状态修改的原因"
            />
          </a-form-item>
        </a-form>
      </div>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from "vue";
import { message, Modal, Alert, Tooltip } from "ant-design-vue";
import {
  PlusOutlined,
  CalculatorOutlined,
  EditOutlined,
  CloseOutlined,
  DownOutlined,
  LoadingOutlined,
} from "@ant-design/icons-vue";
import dayjs from "dayjs";
import { useUserStore } from "@/stores/user";
import {
  getContractAmendmentList,
  getContractAmendmentDetail,
  createContractAmendment,
  updateContractAmendment,
  deleteContractAmendment,
  approveContractAmendment,
  getContractAmendmentAnalysis,
  getContractList,
  processContractAmendmentWriteoff,
  getCustomerRatios,
  getPrepaymentWriteOffList,
} from "@/api/fund";

/**
 * 合同变更管理组件
 * 提供合同变更的增删改查功能
 */

// 初始化stores
const userStore = useUserStore();

// 响应式数据
const loading = ref(false);
const dataSource = ref([]);
const modalVisible = ref(false);
const detailModalVisible = ref(false);
const writeoffModalVisible = ref(false);
const writeoffLoading = ref(false);
const currentRecord = ref(null);
const formRef = ref();
const writeoffFormRef = ref();
const contractOptions = ref([]);
// 核销记录相关数据
const writeoffRecords = ref([]);
const writeoffRecordsLoading = ref(false);
const totalWriteoffAmount = ref(0);

// 复合组件相关数据
const contractSearchText = ref("");
const dropdownVisible = ref(false);
const highlightedIndex = ref(-1);
const contractOptionsLoading = ref(false);
const contractSearchInput = ref(null);

// 已选择合同信息
const selectedContractInfo = reactive({
  contractNo: "",
  contractName: "",
});

// 过滤后的合同选项
const filteredContractOptions = computed(() => {
  if (!contractSearchText.value.trim()) {
    return contractOptions.value;
  }

  const searchText = contractSearchText.value.toLowerCase();
  return contractOptions.value.filter((contract) => {
    const searchableText = `${contract.contract_no} ${contract.contract_name} ${
      contract.customer_name || ""
    }`.toLowerCase();
    return searchableText.includes(searchText);
  });
});

// 补充协议合同号复合组件相关数据
const amendedContractSearchText = ref("");
const amendedContractDropdownVisible = ref(false);
const amendedContractHighlightedIndex = ref(-1);
const amendedContractOptionsLoading = ref(false);
const amendedContractSearchInput = ref(null);

// 已选择补充协议合同信息
const selectedAmendedContractInfo = reactive({
  contractNo: "",
  contractName: "",
});

// 过滤后的补充协议合同选项
const filteredAmendedContractOptions = computed(() => {
  if (!amendedContractSearchText.value.trim()) {
    return contractOptions.value;
  }

  const searchText = amendedContractSearchText.value.toLowerCase();
  return contractOptions.value.filter((contract) => {
    const searchableText = `${contract.contract_no} ${contract.contract_name} ${
      contract.customer_name || ""
    }`.toLowerCase();
    return searchableText.includes(searchText);
  });
});

// 核销处理相关数据
const writeoffData = reactive({
  amendment: null,
  calculation: {
    original_prepayment_ratio: 0,
    original_prepayment_amount: 0,
    new_prepayment_ratio: 0,
    new_prepayment_amount: 0,
    prepayment_difference: 0,
  },
});

// 核销处理表单
const writeoffForm = reactive({
  process_date: null,
  process_amount: null,
  process_note: "",
});

// 核销表单验证规则
const writeoffFormRules = {
  process_date: [{ required: true, message: "请选择处理日期" }],
  process_amount: [{ required: true, message: "请输入处理金额" }],
  process_note: [{ required: true, message: "请输入处理说明" }],
};

// 状态修改相关数据
const statusModalVisible = ref(false);
const statusRecord = ref(null);
const statusFormRef = ref();

// 状态修改表单
const statusForm = reactive({
  new_status: "",
  change_reason: "",
});

// 状态修改表单验证规则
const statusRules = {
  new_status: [{ required: true, message: "请选择新状态" }],
  change_reason: [{ required: true, message: "请输入修改原因" }],
};

// 搜索表单
const searchForm = reactive({
  contract_no: "",
  status: "",
  amendment_type: "",
});

// 表单数据
const formData = reactive({
  amendment_no: "",
  contract_no: "",
  amended_contract_no: "", // 补充协议合同号（发货时使用的合同号）
  contract_name: "",
  amendment_type: "",
  original_amount: null,
  new_amount: null,
  reason: "",
  description: "",
});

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
    title: "变更编号",
    dataIndex: "amendment_no",
    key: "amendment_no",
    width: 140,
    ellipsis: true,
  },
  {
    title: "原合同编号",
    dataIndex: "contract_no",
    key: "contract_no",
    width: 140,
    ellipsis: true,
  },
  {
    title: "补充协议合同号",
    dataIndex: "amended_contract_no",
    key: "amended_contract_no",
    width: 160,
    ellipsis: true,
    customRender: ({ text }) => text || "-",
  },
  {
    title: "合同名称",
    dataIndex: "contract_name",
    key: "contract_name",
    width: 180,
    ellipsis: true,
  },
  {
    title: "变更类型",
    dataIndex: "amendment_type",
    key: "amendment_type",
    width: 100,
  },
  {
    title: "原金额",
    dataIndex: "original_amount",
    key: "original_amount",
    width: 110,
    customRender: ({ text }) => formatCurrency(text),
  },
  {
    title: "新金额",
    dataIndex: "amended_amount",
    key: "amended_amount",
    width: 110,
    customRender: ({ text }) => formatCurrency(text),
  },
  {
    title: "变更金额",
    dataIndex: "amount_difference",
    key: "amount_difference",
    width: 110,
    customRender: ({ text }) => formatCurrency(text),
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 90,
  },
  {
    title: "创建时间",
    dataIndex: "created_at",
    key: "created_at",
    width: 140,
    customRender: ({ text }) => formatDateTime(text),
  },
  {
    title: "操作",
    key: "action",
    width: 180,
    fixed: "right",
  },
];

// 核销记录表格列配置
const writeoffRecordColumns = [
  {
    title: "核销单号",
    dataIndex: "writeoff_no",
    key: "writeoff_no",
    width: 150,
  },
  {
    title: "核销日期",
    dataIndex: "writeoff_date",
    key: "writeoff_date",
    width: 120,
  },
  {
    title: "发货批次号",
    dataIndex: "batch_no",
    key: "batch_no",
    width: 150,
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
    title: "核销金额",
    dataIndex: "writeoff_amount",
    key: "writeoff_amount",
    width: 120,
    align: "right",
    customRender: ({ text }) => formatCurrency(text || 0),
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 100,
  },
  {
    title: "备注",
    dataIndex: "remark",
    key: "remark",
    ellipsis: true,
  },
];

// 表单验证规则（动态验证，根据变更类型决定金额字段是否必填）
const formRules = computed(() => {
  const isAmountChange =
    formData.amendment_type === "amount_increase" ||
    formData.amendment_type === "amount_decrease";

  return {
    contract_no: [{ required: true, message: "请选择合同" }],
    amended_contract_no: [{ required: true, message: "请选择补充协议合同号" }],
    amendment_type: [{ required: true, message: "请选择变更类型" }],
    original_amount: [
      {
        required: isAmountChange,
        message: "请输入原合同金额",
        trigger: "blur",
      },
      {
        type: "number",
        min: 0,
        message: "金额不能为负数",
        trigger: "blur",
      },
    ],
    new_amount: [
      {
        required: isAmountChange,
        message: "请输入变更后金额",
        trigger: "blur",
      },
      {
        type: "number",
        min: 0,
        message: "金额不能为负数",
        trigger: "blur",
      },
    ],
    reason: [
      { required: true, message: "请输入变更原因" },
      { min: 10, message: "变更原因至少需要10个字符，请详细说明" },
    ],
  };
});

// 计算属性
const modalTitle = computed(() => {
  return currentRecord.value ? "编辑变更" : "新增变更";
});

/**
 * 加载合同变更数据
 */
const loadData = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
      ...searchForm,
    };
    const response = await getContractAmendmentList(params);

    // 检查响应数据结构 - 适配StandardResultsSetPagination格式
    if (response && response.data && response.data.results) {
      dataSource.value = response.data.results;
      pagination.total = response.data.pagination.count || 0;
    } else if (response && response.results) {
      // 兼容旧格式
      dataSource.value = response.results;
      pagination.total = response.count || 0;
    } else {
      dataSource.value = [];
      pagination.total = 0;
    }
  } catch (error) {
    console.error("加载数据失败:", error);

    // 处理不同的错误状态码
    if (error.response) {
      const status = error.response.status;
      if (status === 401) {
        message.error("登录已过期，请重新登录");
        // 可以在这里添加跳转到登录页的逻辑
        // router.push('/login')
      } else if (status === 403) {
        message.error("权限不足，无法访问该页面");
      } else {
        message.error("加载数据失败");
      }
    } else {
      message.error("加载数据失败");
    }
  } finally {
    loading.value = false;
  }
};

const loadContracts = async () => {
  try {
    console.log("开始加载合同列表...");
    const token = localStorage.getItem("access_token");
    const refreshToken = localStorage.getItem("refresh_token");
    console.log("当前用户access_token:", token ? "存在" : "不存在");
    console.log("当前用户refresh_token:", refreshToken ? "存在" : "不存在");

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
      }));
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
    amendment_type: "",
  });
  handleSearch();
};

const handleTableChange = (pag) => {
  pagination.current = pag.current;
  pagination.pageSize = pag.pageSize;
  loadData();
};

const showCreateModal = async () => {
  currentRecord.value = null;
  resetForm();
  // 确保合同数据已加载
  if (contractOptions.value.length === 0) {
    await loadContracts();
  }
  modalVisible.value = true;
};

const editRecord = async (record) => {
  currentRecord.value = record;
  // 确保合同数据已加载
  if (contractOptions.value.length === 0) {
    await loadContracts();
  }

  Object.assign(formData, {
    amendment_no: record.amendment_no,
    contract_no: record.contract_no,
    amended_contract_no: record.amended_contract_no || "", // 补充协议合同号
    contract_name: record.contract_name,
    amendment_type: record.amendment_type,
    original_amount: record.original_amount,
    new_amount: record.amended_amount, // 后端字段是 amended_amount
    reason: record.change_reason, // 后端字段是 change_reason
    description: record.change_description, // 后端字段是 change_description
  });

  // 更新合同编号选择状态
  if (record.contract_no) {
    const contract = contractOptions.value.find(
      (c) => c.contract_no === record.contract_no
    );
    if (contract) {
      selectedContractInfo.contractNo = contract.contract_no;
      selectedContractInfo.contractName = contract.contract_name;
      contractSearchText.value = contract.contract_no;
    }
  }

  // 更新补充协议合同号选择状态
  if (record.amended_contract_no) {
    const amendedContract = contractOptions.value.find(
      (c) => c.contract_no === record.amended_contract_no
    );
    if (amendedContract) {
      selectedAmendedContractInfo.contractNo = amendedContract.contract_no;
      selectedAmendedContractInfo.contractName = amendedContract.contract_name;
      amendedContractSearchText.value = amendedContract.contract_no;
    }
  }

  modalVisible.value = true;
};

const viewDetail = async (record) => {
  currentRecord.value = record;
  detailModalVisible.value = true;
  // 加载该补充协议的核销记录
  await loadWriteoffRecords(record.id);
};

const approveRecord = async (record) => {
  try {
    await approveContractAmendment(record.id);
    message.success("审批成功");
    loadData();
  } catch (error) {
    message.error("审批失败");
  }
};

const deleteRecord = (record) => {
  Modal.confirm({
    title: "确认删除",
    content: "确定要删除这条变更记录吗？",
    onOk: async () => {
      try {
        await deleteContractAmendment(record.id);
        message.success("删除成功");
        loadData();
      } catch (error) {
        message.error("删除失败");
      }
    },
  });
};

/**
 * 显示状态修改弹窗
 * @param {Object} record - 要修改状态的记录
 */
const changeStatus = (record) => {
  statusRecord.value = record;
  statusForm.new_status = record.status; // 默认选择当前状态
  statusForm.change_reason = "";
  statusModalVisible.value = true;
};

/**
 * 处理状态修改确认
 */
const handleStatusChange = async () => {
  try {
    await statusFormRef.value.validate();

    const data = {
      status: statusForm.new_status,
      change_reason: statusForm.change_reason,
    };

    await updateContractAmendment(statusRecord.value.id, data);
    message.success("状态修改成功");
    statusModalVisible.value = false;
    loadData();
  } catch (error) {
    console.error("状态修改失败:", error);
    message.error("状态修改失败");
  }
};

/**
 * 取消状态修改
 */
const handleStatusCancel = () => {
  statusModalVisible.value = false;
  statusRecord.value = null;
  statusForm.new_status = "";
  statusForm.change_reason = "";
};

const handleSubmit = async () => {
  try {
    await formRef.value.validate();

    // 判断是否为金额变更类型
    const isAmountChange =
      formData.amendment_type === "amount_increase" ||
      formData.amendment_type === "amount_decrease";

    // 计算金额（仅金额变更类型需要）
    let originalAmount = 0;
    let amendedAmount = 0;

    if (isAmountChange) {
      originalAmount = parseFloat(formData.original_amount) || 0;
      amendedAmount = parseFloat(formData.new_amount) || 0;
    }

    // 映射前端字段名到后端字段名
    // 注意：amount_difference 不需要传递，后端会在 save() 方法中自动计算
    const data = {
      contract_no: formData.contract_no,
      amended_contract_no: formData.amended_contract_no || "", // 补充协议合同号
      contract_name: formData.contract_name,
      amendment_type: formData.amendment_type,
      original_amount: originalAmount,
      amended_amount: amendedAmount, // 前端 new_amount -> 后端 amended_amount
      // amount_difference 由后端自动计算，不需要前端传递
      change_reason: formData.reason, // 前端 reason -> 后端 change_reason
      change_description: formData.description || "", // 前端 description -> 后端 change_description
      amendment_date: new Date().toISOString().split("T")[0], // 当前日期作为签订日期
      status: "draft", // 默认状态为草稿
      created_by: userStore.user?.id, // 添加当前用户ID作为创建人
    };

    // 如果是编辑，包含变更编号；如果是新增，生成变更编号
    if (currentRecord.value) {
      data.amendment_no = formData.amendment_no;
    } else {
      const timestamp = Date.now();
      data.amendment_no = `AMD${timestamp}`;
    }

    if (currentRecord.value) {
      await updateContractAmendment(currentRecord.value.id, data);
      message.success("更新成功");
    } else {
      await createContractAmendment(data);
      message.success("创建成功");
    }

    modalVisible.value = false;
    loadData();
  } catch (error) {
    console.error("提交错误:", error);
    if (error.errorFields) {
      message.error("请检查表单输入");
    } else {
      const errorMsg =
        error.response?.data?.message || error.message || "操作失败";
      message.error(errorMsg);
    }
  }
};

const handleCancel = () => {
  modalVisible.value = false;
  resetForm();
};

const resetForm = () => {
  Object.assign(formData, {
    amendment_no: "",
    contract_no: "",
    amended_contract_no: "", // 补充协议合同号
    contract_name: "",
    amendment_type: "",
    original_amount: null,
    new_amount: null,
    reason: "",
    description: "",
  });

  // 重置合同编号选择状态
  selectedContractInfo.contractNo = "";
  selectedContractInfo.contractName = "";
  contractSearchText.value = "";

  // 重置补充协议合同号选择状态
  selectedAmendedContractInfo.contractNo = "";
  selectedAmendedContractInfo.contractName = "";
  amendedContractSearchText.value = "";

  formRef.value?.resetFields();
};

const handleContractChange = (contractNo) => {
  const contract = contractOptions.value.find(
    (c) => c.contract_no === contractNo
  );
  if (contract) {
    formData.contract_name = contract.contract_name;
    formData.original_amount = contract.total_amount;
  }
};

// 复合组件交互方法
const handleContractSearchInput = () => {
  dropdownVisible.value = true;
  highlightedIndex.value = -1;
};

const handleInputFocus = () => {
  dropdownVisible.value = true;
};

const handleInputBlur = () => {
  // 延迟关闭下拉框，允许点击选项
  setTimeout(() => {
    dropdownVisible.value = false;
    highlightedIndex.value = -1;
  }, 200);
};

const handleInputClick = () => {
  dropdownVisible.value = true;
};

const toggleDropdown = () => {
  dropdownVisible.value = !dropdownVisible.value;
  if (dropdownVisible.value) {
    contractSearchInput.value?.focus();
  }
};

const handleOptionClick = (contract) => {
  // 设置表单数据
  formData.contract_no = contract.contract_no;
  formData.contract_name = contract.contract_name;
  formData.original_amount = contract.total_amount;

  // 更新已选择合同信息
  selectedContractInfo.contractNo = contract.contract_no;
  selectedContractInfo.contractName = contract.contract_name;

  // 更新搜索文本
  contractSearchText.value = contract.contract_no;

  // 关闭下拉框
  dropdownVisible.value = false;
  highlightedIndex.value = -1;
};

const handleClear = () => {
  // 清空表单数据
  formData.contract_no = "";
  formData.contract_name = "";
  formData.original_amount = null;

  // 清空已选择合同信息
  selectedContractInfo.contractNo = "";
  selectedContractInfo.contractName = "";

  // 清空搜索文本
  contractSearchText.value = "";

  // 关闭下拉框
  dropdownVisible.value = false;
  highlightedIndex.value = -1;

  // 聚焦输入框
  contractSearchInput.value?.focus();
};

const handleKeyDown = (event) => {
  if (
    !dropdownVisible.value &&
    event.key !== "ArrowDown" &&
    event.key !== "Enter"
  ) {
    return;
  }

  switch (event.key) {
    case "ArrowDown":
      event.preventDefault();
      if (!dropdownVisible.value) {
        dropdownVisible.value = true;
        highlightedIndex.value = 0;
      } else {
        highlightedIndex.value = Math.min(
          highlightedIndex.value + 1,
          filteredContractOptions.value.length - 1
        );
      }
      break;

    case "ArrowUp":
      event.preventDefault();
      if (dropdownVisible.value) {
        highlightedIndex.value = Math.max(highlightedIndex.value - 1, 0);
      }
      break;

    case "Enter":
      event.preventDefault();
      if (dropdownVisible.value && highlightedIndex.value >= 0) {
        const selectedContract =
          filteredContractOptions.value[highlightedIndex.value];
        if (selectedContract) {
          handleOptionClick(selectedContract);
        }
      } else if (!dropdownVisible.value) {
        dropdownVisible.value = true;
      }
      break;

    case "Escape":
      event.preventDefault();
      dropdownVisible.value = false;
      highlightedIndex.value = -1;
      contractSearchInput.value?.blur();
      break;

    case "Tab":
      dropdownVisible.value = false;
      highlightedIndex.value = -1;
      break;
  }
};

const filterOption = (input, option) => {
  const contract = contractOptions.value.find(
    (c) => c.contract_no === option.value
  );
  if (!contract) return false;
  const searchText =
    `${contract.contract_no} ${contract.contract_name} ${contract.customer_name}`.toLowerCase();
  return searchText.indexOf(input.toLowerCase()) >= 0;
};

// 补充协议合同号复合组件交互方法
const handleAmendedContractSearchInput = () => {
  amendedContractDropdownVisible.value = true;
  amendedContractHighlightedIndex.value = -1;
};

const handleAmendedContractInputFocus = () => {
  amendedContractDropdownVisible.value = true;
};

const handleAmendedContractInputBlur = () => {
  // 延迟关闭下拉框，允许点击选项
  setTimeout(() => {
    amendedContractDropdownVisible.value = false;
    amendedContractHighlightedIndex.value = -1;
  }, 200);
};

const handleAmendedContractInputClick = () => {
  amendedContractDropdownVisible.value = true;
};

const toggleAmendedContractDropdown = () => {
  amendedContractDropdownVisible.value = !amendedContractDropdownVisible.value;
  if (amendedContractDropdownVisible.value) {
    amendedContractSearchInput.value?.focus();
  }
};

const handleAmendedContractOptionClick = (contract) => {
  // 设置表单数据
  formData.amended_contract_no = contract.contract_no;

  // 更新已选择合同信息
  selectedAmendedContractInfo.contractNo = contract.contract_no;
  selectedAmendedContractInfo.contractName = contract.contract_name;

  // 更新搜索文本
  amendedContractSearchText.value = contract.contract_no;

  // 关闭下拉框
  amendedContractDropdownVisible.value = false;
  amendedContractHighlightedIndex.value = -1;
};

const handleAmendedContractClear = () => {
  // 清空表单数据
  formData.amended_contract_no = "";

  // 清空已选择合同信息
  selectedAmendedContractInfo.contractNo = "";
  selectedAmendedContractInfo.contractName = "";

  // 清空搜索文本
  amendedContractSearchText.value = "";

  // 关闭下拉框
  amendedContractDropdownVisible.value = false;
  amendedContractHighlightedIndex.value = -1;

  // 聚焦输入框
  amendedContractSearchInput.value?.focus();
};

const handleAmendedContractKeyDown = (event) => {
  if (
    !amendedContractDropdownVisible.value &&
    event.key !== "ArrowDown" &&
    event.key !== "Enter"
  ) {
    return;
  }

  switch (event.key) {
    case "ArrowDown":
      event.preventDefault();
      if (!amendedContractDropdownVisible.value) {
        amendedContractDropdownVisible.value = true;
        amendedContractHighlightedIndex.value = 0;
      } else {
        amendedContractHighlightedIndex.value = Math.min(
          amendedContractHighlightedIndex.value + 1,
          filteredAmendedContractOptions.value.length - 1
        );
      }
      break;

    case "ArrowUp":
      event.preventDefault();
      if (amendedContractDropdownVisible.value) {
        amendedContractHighlightedIndex.value = Math.max(
          amendedContractHighlightedIndex.value - 1,
          0
        );
      }
      break;

    case "Enter":
      event.preventDefault();
      if (
        amendedContractDropdownVisible.value &&
        amendedContractHighlightedIndex.value >= 0
      ) {
        const selectedContract =
          filteredAmendedContractOptions.value[
            amendedContractHighlightedIndex.value
          ];
        if (selectedContract) {
          handleAmendedContractOptionClick(selectedContract);
        }
      } else if (!amendedContractDropdownVisible.value) {
        amendedContractDropdownVisible.value = true;
      }
      break;

    case "Escape":
      event.preventDefault();
      amendedContractDropdownVisible.value = false;
      amendedContractHighlightedIndex.value = -1;
      amendedContractSearchInput.value?.blur();
      break;

    case "Tab":
      amendedContractDropdownVisible.value = false;
      amendedContractHighlightedIndex.value = -1;
      break;
  }
};

// 工具函数
const getStatusColor = (status) => {
  const colors = {
    draft: "default",
    pending: "processing",
    approved: "success",
    effective: "green",
    cancelled: "error",
  };
  return colors[status] || "default";
};

const getStatusText = (status) => {
  const texts = {
    draft: "草稿",
    pending: "待审批",
    approved: "已审批",
    effective: "已生效",
    cancelled: "已取消",
  };
  return texts[status] || status;
};

const getAmendmentTypeText = (type) => {
  const texts = {
    amount_increase: "金额增加",
    amount_decrease: "金额减少",
    terms_change: "条款变更",
    content_change: "内容变更",
  };
  return texts[type] || type;
};

const formatCurrency = (amount) => {
  // 处理null、undefined、NaN等无效值
  if (amount == null || isNaN(amount) || !isFinite(amount)) {
    return "¥0.00";
  }

  // 确保是数字类型
  const numAmount = parseFloat(amount);
  if (isNaN(numAmount)) {
    return "¥0.00";
  }

  return new Intl.NumberFormat("zh-CN", {
    style: "currency",
    currency: "CNY",
  }).format(numAmount);
};

const formatDateTime = (dateTime) => {
  if (!dateTime) return "";
  return new Date(dateTime).toLocaleString("zh-CN");
};

/**
 * 处理合同变更核销
 * @param {Object} record - 合同变更记录
 */
const handleWriteoffProcess = async (record) => {
  try {
    // 设置变更信息
    writeoffData.amendment = record;
    // 计算核销金额（异步调用）
    await calculateWriteoffAmount(record);
    // 重置表单
    resetWriteoffForm();
    // 显示弹窗
    writeoffModalVisible.value = true;
  } catch (error) {
    message.error("加载核销信息失败");
  }
};

/**
 * 计算核销金额
 * @param {Object} amendment - 合同变更记录
 */
const calculateWriteoffAmount = async (amendment) => {
  try {
    // 确保金额字段存在且为有效数值
    const originalAmount = parseFloat(amendment.original_amount) || 0;
    const amendedAmount = parseFloat(amendment.amended_amount) || 0;

    console.log("计算核销金额:", {
      originalAmount,
      amendedAmount,
      amendment,
    });

    // 获取客户预付款比例配置
    let prepaymentRatio = 10; // 系统默认比例
    let ratioSource = "系统默认";

    try {
      // 尝试获取客户的预付款比例配置
      const ratioConfig = await getCustomerRatios({
        customer_name: amendment.contract_name,
        contract_no: amendment.contract_no,
      });

      if (ratioConfig && ratioConfig.prepayment_ratio) {
        prepaymentRatio = parseFloat(ratioConfig.prepayment_ratio);
        ratioSource = "客户配置";
        console.log("使用客户配置的预付款比例:", prepaymentRatio + "%");
      } else {
        console.log("未找到客户配置，使用系统默认比例:", prepaymentRatio + "%");
      }
    } catch (error) {
      console.warn("获取客户预付款比例配置失败，使用默认比例:", error);
    }

    // 计算原预付款
    const originalPrepaymentAmount = (originalAmount * prepaymentRatio) / 100;

    // 计算变更后预付款
    const newPrepaymentAmount = (amendedAmount * prepaymentRatio) / 100;

    // 计算差额
    const prepaymentDifference = newPrepaymentAmount - originalPrepaymentAmount;

    // 更新计算结果
    Object.assign(writeoffData.calculation, {
      original_prepayment_ratio: prepaymentRatio,
      original_prepayment_amount: originalPrepaymentAmount,
      new_prepayment_ratio: prepaymentRatio,
      new_prepayment_amount: newPrepaymentAmount,
      prepayment_difference: prepaymentDifference,
      ratio_source: ratioSource, // 添加比例来源信息
    });

    // 设置默认处理金额为差额的绝对值
    writeoffForm.process_amount = Math.abs(prepaymentDifference);
  } catch (error) {
    console.error("计算核销金额失败:", error);
    message.error("计算核销金额失败");
  }
};

/**
 * 提交核销处理
 */
const handleWriteoffSubmit = async () => {
  try {
    await writeoffFormRef.value.validate();
    writeoffLoading.value = true;

    const submitData = {
      processing_date: writeoffForm.process_date.format("YYYY-MM-DD"),
      writeoff_amount: writeoffForm.process_amount,
      notes: writeoffForm.process_note,
    };

    await processContractAmendmentWriteoff(
      writeoffData.amendment.id,
      submitData
    );
    message.success("核销处理成功");
    writeoffModalVisible.value = false;
    loadData(); // 刷新列表
    // 如果详情弹窗是打开的，刷新核销记录列表
    if (detailModalVisible.value && currentRecord.value) {
      await loadWriteoffRecords(currentRecord.value.id);
    }
  } catch (error) {
    if (error.errorFields) {
      message.error("请检查表单输入");
    } else {
      message.error("核销处理失败");
    }
  } finally {
    writeoffLoading.value = false;
  }
};

/**
 * 取消核销处理
 */
const handleWriteoffCancel = () => {
  writeoffModalVisible.value = false;
  resetWriteoffForm();
};

/**
 * 重置核销表单
 */
const resetWriteoffForm = () => {
  Object.assign(writeoffForm, {
    process_date: dayjs(),
    process_amount: null,
    process_note: "",
  });
  writeoffFormRef.value?.resetFields();
};

/**
 * 加载补充协议的核销记录
 * @param {number} amendmentId - 补充协议ID
 */
const loadWriteoffRecords = async (amendmentId) => {
  if (!amendmentId) {
    writeoffRecords.value = [];
    totalWriteoffAmount.value = 0;
    return;
  }

  writeoffRecordsLoading.value = true;
  try {
    const response = await getPrepaymentWriteOffList({
      contract_amendment: amendmentId,
      page_size: 1000, // 获取所有记录
    });

    if (response && response.results) {
      writeoffRecords.value = response.results;
      // 计算累计核销金额（只统计已完成和核销中的记录）
      totalWriteoffAmount.value = response.results
        .filter(
          (record) =>
            record.status === "completed" || record.status === "processing"
        )
        .reduce((sum, record) => {
          return sum + parseFloat(record.writeoff_amount || 0);
        }, 0);
    } else {
      writeoffRecords.value = [];
      totalWriteoffAmount.value = 0;
    }
  } catch (error) {
    console.error("加载核销记录失败:", error);
    writeoffRecords.value = [];
    totalWriteoffAmount.value = 0;
  } finally {
    writeoffRecordsLoading.value = false;
  }
};

// 监听详情弹窗关闭，清空核销记录
watch(detailModalVisible, (newVal) => {
  if (!newVal) {
    // 弹窗关闭时清空核销记录
    writeoffRecords.value = [];
    totalWriteoffAmount.value = 0;
  }
});

// 生命周期
onMounted(() => {
  loadData();
  loadContracts();
});
</script>

<style scoped>
.contract-amendment {
  padding: 24px;
  background: #fff;
  min-height: 100vh;
}

/* 集成合同选择器复合组件样式 */
.integrated-contract-selector {
  position: relative;
  width: 100%;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  background: #fff;
  transition: all 0.2s ease;
}

.integrated-contract-selector:hover {
  border-color: #40a9ff;
}

.integrated-contract-selector:focus-within {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.input-container {
  display: flex;
  align-items: center;
  min-height: 32px;
  padding: 4px 11px;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  line-height: 1.5715;
  color: rgba(0, 0, 0, 0.85);
}

.search-input::placeholder {
  color: #bfbfbf;
}

.action-buttons {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: 8px;
}

.clear-button,
.dropdown-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border: none;
  background: transparent;
  color: #bfbfbf;
  cursor: pointer;
  border-radius: 2px;
  transition: all 0.2s ease;
}

.clear-button:hover,
.dropdown-button:hover {
  color: #595959;
  background: rgba(0, 0, 0, 0.04);
}

.dropdown-button.active {
  color: #1890ff;
  transform: rotate(180deg);
}

.selected-contract-display {
  padding: 4px 11px 8px;
}

.contract-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 2px 8px;
  background: #f6ffed;
  border: 1px solid #b7eb8f;
  border-radius: 4px;
  font-size: 12px;
}

.contract-tag .contract-no {
  font-weight: 500;
  color: #389e0d;
}

.contract-tag .contract-name {
  color: #52c41a;
}

.dropdown-options {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 9999;
  max-height: 256px;
  overflow-y: auto;
  background: #fff;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  box-shadow: 0 6px 16px 0 rgba(0, 0, 0, 0.08),
    0 3px 6px -4px rgba(0, 0, 0, 0.12), 0 9px 28px 8px rgba(0, 0, 0, 0.05);
  margin-top: 4px;
}

.loading-state,
.no-results {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  color: #8c8c8c;
  font-size: 14px;
}

.contract-option {
  padding: 8px 12px;
  cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.2s ease;
}

.contract-option:last-child {
  border-bottom: none;
}

.contract-option:hover,
.contract-option.highlighted {
  background: #f5f5f5;
}

.contract-option.selected {
  background: #e6f7ff;
  color: #1890ff;
}

.contract-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.contract-info .contract-no {
  font-weight: 500;
  font-size: 14px;
  color: rgba(0, 0, 0, 0.85);
}

.contract-info .contract-name {
  font-size: 13px;
  color: rgba(0, 0, 0, 0.65);
}

.contract-info .customer-name {
  font-size: 12px;
  color: rgba(0, 0, 0, 0.45);
}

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

/* 响应式设计 */
@media (max-width: 768px) {
  .integrated-contract-selector {
    font-size: 16px; /* 防止移动端缩放 */
  }

  .dropdown-options {
    max-height: 200px;
  }
}

/* 高对比度模式支持 */
@media (prefers-contrast: high) {
  .integrated-contract-selector {
    border-color: #000;
  }

  .contract-option:hover,
  .contract-option.highlighted {
    background: #000;
    color: #fff;
  }
}

/* 减少动画模式支持 */
@media (prefers-reduced-motion: reduce) {
  .integrated-contract-selector,
  .clear-button,
  .dropdown-button,
  .contract-option {
    transition: none;
  }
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

.table-section {
  background: #fff;
  overflow-x: auto;
}

/* 响应式表格样式 */
@media (max-width: 1200px) {
  .table-section {
    margin: 0 -12px;
    padding: 0 12px;
  }

  .contract-amendment {
    padding: 16px 12px;
  }

  .search-section {
    padding: 12px;
    margin-bottom: 12px;
  }
}

@media (max-width: 768px) {
  .contract-amendment {
    padding: 12px 8px;
  }

  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .page-header h2 {
    font-size: 18px;
  }
}

/* 表格操作按钮样式优化 */
.table-section :deep(.ant-table-tbody .ant-btn-link) {
  padding: 0 4px;
  font-size: 12px;
}

/* 表格单元格内容省略号样式 */
.table-section :deep(.ant-table-cell) {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.text-green {
  color: #52c41a;
}

.text-red {
  color: #ff4d4f;
}

.text-orange {
  color: #fa8c16;
}

/* 核销记录统计信息样式 */
.writeoff-statistics {
  margin-bottom: 16px;
  padding: 16px;
  background: linear-gradient(135deg, #f5f7fa 0%, #f0f2f5 100%);
  border-radius: 8px;
  border: 1px solid #e8e8e8;
}

.stat-item {
  text-align: center;
  padding: 8px;
}

.stat-label {
  font-size: 13px;
  color: #8c8c8c;
  margin-bottom: 8px;
  font-weight: 400;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  line-height: 1.4;
  word-break: break-all;
}

.stat-primary {
  color: #1890ff;
}

.stat-success {
  color: #52c41a;
}

.stat-warning {
  color: #fa8c16;
}

.stat-danger {
  color: #ff4d4f;
}

/* 核销记录表格样式 */
.writeoff-records-table {
  margin-top: 16px;
}

.writeoff-records-table :deep(.ant-table-thead > tr > th) {
  background: #fafafa;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.85);
  border-bottom: 2px solid #e8e8e8;
}

.writeoff-records-table :deep(.ant-table-tbody > tr:hover > td) {
  background: #f5f5f5;
}

.writeoff-records-table :deep(.ant-table-tbody > tr > td) {
  border-bottom: 1px solid #f0f0f0;
  padding: 12px 16px;
}

.writeoff-records-table :deep(.ant-table-tbody > tr:last-child > td) {
  border-bottom: none;
}

/* 详情弹窗样式优化 */
:deep(.ant-modal-body) {
  max-height: calc(100vh - 200px);
  overflow-y: auto;
}

:deep(.ant-descriptions-item-label) {
  font-weight: 500;
  color: rgba(0, 0, 0, 0.85);
  background: #fafafa;
}

:deep(.ant-card-head-title) {
  font-weight: 600;
  font-size: 16px;
}

/* 详情弹窗响应式 */
.contract-amendment-detail-modal :deep(.ant-modal) {
  max-width: 90vw;
}

@media (max-width: 1200px) {
  .writeoff-statistics .ant-col {
    margin-bottom: 16px;
  }

  .stat-item {
    padding: 12px;
    border: 1px solid #e8e8e8;
    border-radius: 6px;
    background: #fff;
  }
}

@media (max-width: 768px) {
  .writeoff-statistics .ant-col {
    span: 24;
    margin-bottom: 12px;
  }

  .stat-value {
    font-size: 18px;
  }
}

/* 核销处理弹窗样式 */
.info-item {
  margin-bottom: 8px;
}

.info-item .label {
  font-weight: 500;
  color: #666;
}

.info-item .value {
  color: #333;
}

.calculation-item {
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #fafafa;
  border-radius: 4px;
}

.calculation-item.highlight {
  background: #f6ffed;
  border: 1px solid #b7eb8f;
}

.calculation-item .label {
  font-weight: 500;
  color: #666;
}

.calculation-item .value {
  font-weight: 600;
  color: #333;
}
</style>
