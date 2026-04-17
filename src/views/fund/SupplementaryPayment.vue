<template>
  <div class="supplementary-payment">
    <div class="page-header">
      <h2>补交管理</h2>
      <a-button type="primary" @click="showCreateModal">
        <template #icon><PlusOutlined /></template>
        新增补交
      </a-button>
    </div>

    <!-- 搜索筛选区域 -->
    <div class="search-section">
      <a-form layout="inline" :model="searchForm" @finish="handleSearch">
        <a-form-item label="合同编号">
          <a-input v-model:value="searchForm.contract_no" placeholder="请输入合同编号" />
        </a-form-item>
        <a-form-item label="补交状态">
          <a-select v-model:value="searchForm.status" placeholder="请选择状态" style="width: 120px">
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="pending">待补交</a-select-option>
            <a-select-option value="processing">补交中</a-select-option>
            <a-select-option value="completed">已完成</a-select-option>
            <a-select-option value="cancelled">已取消</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="支付方式">
          <a-select v-model:value="searchForm.payment_method" placeholder="请选择方式" style="width: 120px">
            <a-select-option value="">全部</a-select-option>
            <a-select-option value="bank_transfer">银行转账</a-select-option>
            <a-select-option value="cash">现金</a-select-option>
            <a-select-option value="check">支票</a-select-option>
            <a-select-option value="other">其他</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item label="补交日期">
          <a-range-picker v-model:value="searchForm.dateRange" />
        </a-form-item>
        <a-form-item>
          <a-button type="primary" html-type="submit">搜索</a-button>
          <a-button @click="resetSearch" style="margin-left: 8px">重置</a-button>
        </a-form-item>
      </a-form>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <a-row :gutter="16">
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="待补交金额"
              :value="stats.pending_amount"
              :precision="2"
              suffix="元"
              :value-style="{ color: '#fa8c16' }"
            />
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="已补交金额"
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
              title="本月补交"
              :value="stats.monthly_amount"
              :precision="2"
              suffix="元"
              :value-style="{ color: '#1890ff' }"
            />
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card>
            <a-statistic
              title="补交笔数"
              :value="stats.total_count"
              suffix="笔"
              :value-style="{ color: '#722ed1' }"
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
        :scroll="{ x: 1400 }"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'status'">
            <a-tag :color="getStatusColor(record.status)">
              {{ getStatusText(record.status) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'payment_method'">
            <a-tag :color="getPaymentMethodColor(record.payment_method)">
              {{ record.payment_method_text || getPaymentMethodText(record.payment_method) }}
            </a-tag>
          </template>
          <template v-else-if="column.key === 'amount'">
            <span class="amount-text">{{ formatCurrency(record.amount) }}</span>
          </template>
          <template v-else-if="column.key === 'action'">
            <a-space>
              <a-button type="link" size="small" @click="viewDetail(record)">查看</a-button>
              <a-button type="link" size="small" @click="editRecord(record)" v-if="record.status === 'pending'">编辑</a-button>
              <a-button type="link" size="small" @click="confirmPayment(record)" v-if="record.status === 'pending'">确认补交</a-button>
              <a-button type="link" size="small" danger @click="cancelPayment(record)" v-if="record.status === 'processing'">取消补交</a-button>
              <a-button type="link" size="small" danger @click="handleReturnToAmendment(record)" v-if="(record.status === 'pending' || record.status === 'cancelled') && record.amendment_no">退回合同变更</a-button>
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
            <a-form-item label="合同" name="contract">
              <a-select
                v-model:value="formData.contract"
                placeholder="请选择合同"
                show-search
                :filter-option="filterOption"
                @change="handleContractChange"
              >
                <a-select-option v-for="contract in contractOptions" :key="contract.id" :value="contract.id">
                  {{ contract.contract_no }} - {{ contract.contract_name }}
                </a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="合同变更" name="contract_amendment">
              <a-select
                v-model:value="formData.contract_amendment"
                placeholder="请选择合同变更"
                :disabled="!formData.contract"
              >
                <a-select-option v-for="amendment in amendmentOptions" :key="amendment.id" :value="amendment.id">
                  {{ amendment.amendment_no }} - {{ getAmendmentTypeText(amendment.amendment_type) }}
                </a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="补交金额" name="amount">
              <a-input-number
                v-model:value="formData.amount"
                :precision="2"
                :min="0"
                style="width: 100%"
                placeholder="请输入补交金额"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="支付方式" name="payment_method">
              <a-select v-model:value="formData.payment_method" placeholder="请选择支付方式">
                <a-select-option value="bank_transfer">银行转账</a-select-option>
                <a-select-option value="cash">现金</a-select-option>
                <a-select-option value="check">支票</a-select-option>
                <a-select-option value="other">其他</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="计划补交日期" name="payment_date">
              <a-date-picker
                v-model:value="formData.payment_date"
                style="width: 100%"
                placeholder="请选择补交日期"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="实际补交日期" name="actual_payment_date">
              <a-date-picker
                v-model:value="formData.actual_payment_date"
                style="width: 100%"
                placeholder="请选择实际补交日期"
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
      title="补交详情"
      width="800px"
      :footer="null"
    >
      <a-descriptions :column="2" bordered v-if="currentRecord">
        <a-descriptions-item label="补交编号">{{ currentRecord.payment_no }}</a-descriptions-item>
        <a-descriptions-item label="合同编号">{{ currentRecord.contract_no }}</a-descriptions-item>
        <a-descriptions-item label="合同名称">{{ currentRecord.contract_name }}</a-descriptions-item>
        <a-descriptions-item label="变更编号">{{ currentRecord.amendment_no }}</a-descriptions-item>
        <a-descriptions-item label="补交金额">{{ formatCurrency(currentRecord.amount) }}</a-descriptions-item>
        <a-descriptions-item label="支付方式">
          <a-tag :color="getPaymentMethodColor(currentRecord.payment_method)">
            {{ getPaymentMethodText(currentRecord.payment_method) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="状态">
          <a-tag :color="getStatusColor(currentRecord.status)">
            {{ getStatusText(currentRecord.status) }}
          </a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="计划补交日期">{{ formatDate(currentRecord.payment_date) }}</a-descriptions-item>
        <a-descriptions-item label="实际补交日期">{{ formatDate(currentRecord.actual_payment_date) }}</a-descriptions-item>
        <a-descriptions-item label="创建时间">{{ formatDateTime(currentRecord.created_at) }}</a-descriptions-item>
        <a-descriptions-item label="备注" :span="2">{{ currentRecord.remark || '无' }}</a-descriptions-item>
      </a-descriptions>
    </a-modal>

    <!-- 确认补交弹窗 -->
    <a-modal
      v-model:open="confirmModalVisible"
      title="确认补交"
      @ok="handleConfirmPayment"
      @cancel="confirmModalVisible = false"
    >
      <a-form layout="vertical" v-if="confirmRecord">
        <a-form-item label="补交金额">
          <a-input-number
            v-model:value="confirmData.amount"
            :precision="2"
            :min="0"
            style="width: 100%"
            placeholder="请输入实际补交金额"
          />
        </a-form-item>
        <a-form-item label="实际补交日期">
          <a-date-picker
            v-model:value="confirmData.payment_date"
            style="width: 100%"
            placeholder="请选择实际补交日期"
          />
        </a-form-item>
        <a-form-item label="备注">
          <a-textarea
            v-model:value="confirmData.remark"
            :rows="3"
            placeholder="请输入备注信息"
          />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { message, Modal } from 'ant-design-vue'
import { PlusOutlined } from '@ant-design/icons-vue'
import { 
  getSupplementaryPaymentList,
  getSupplementaryPaymentDetail,
  createSupplementaryPayment,
  updateSupplementaryPayment,
  deleteSupplementaryPayment,
  confirmSupplementaryPayment,
  cancelSupplementaryPayment,
  returnToAmendment
} from '@/api/fund'
import dayjs from 'dayjs'

/**
 * 补交管理组件
 * 提供补交款项的管理功能
 */

// 响应式数据
const loading = ref(false)
const dataSource = ref([])
const modalVisible = ref(false)
const detailModalVisible = ref(false)
const confirmModalVisible = ref(false)
const currentRecord = ref(null)
const confirmRecord = ref(null)
const formRef = ref()
const contractOptions = ref([])
const amendmentOptions = ref([])

// 统计数据
const stats = reactive({
  pending_amount: 0,
  completed_amount: 0,
  monthly_amount: 0,
  total_count: 0
})

// 搜索表单
const searchForm = reactive({
  contract_no: '',
  status: '',
  payment_method: '',
  dateRange: null
})

// 表单数据
const formData = reactive({
  contract: null,
  contract_amendment: null,
  amount: null,
  payment_method: '',
  payment_date: null,
  actual_payment_date: null,
  remark: ''
})

// 确认补交数据
const confirmData = reactive({
  amount: null,
  payment_date: null,
  remark: ''
})

// 分页配置
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total) => `共 ${total} 条记录`
})

// 表格列配置
const columns = [
  {
    title: '补交编号',
    dataIndex: 'payment_no',
    key: 'payment_no',
    width: 150,
    fixed: 'left'
  },
  {
    title: '合同编号',
    dataIndex: 'contract_no',
    key: 'contract_no',
    width: 150
  },
  {
    title: '合同名称',
    dataIndex: 'contract_name',
    key: 'contract_name',
    width: 200,
    ellipsis: true
  },
  {
    title: '变更编号',
    dataIndex: 'amendment_no',
    key: 'amendment_no',
    width: 150
  },
  {
    title: '补交金额',
    dataIndex: 'amount',
    key: 'amount',
    width: 120
  },
  {
    title: '支付方式',
    dataIndex: 'payment_method',
    key: 'payment_method',
    width: 100
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    width: 100
  },
  {
    title: '计划补交日期',
    dataIndex: 'payment_date',
    key: 'payment_date',
    width: 120,
    customRender: ({ text }) => formatDate(text)
  },
  {
    title: '实际补交日期',
    dataIndex: 'actual_payment_date',
    key: 'actual_payment_date',
    width: 120,
    customRender: ({ text }) => formatDate(text)
  },
  {
    title: '创建时间',
    dataIndex: 'created_at',
    key: 'created_at',
    width: 150,
    customRender: ({ text }) => formatDateTime(text)
  },
  {
    title: '操作',
    key: 'action',
    width: 200,
    fixed: 'right'
  }
]

// 表单验证规则
const formRules = {
  contract: [{ required: true, message: '请选择合同' }],
  amount: [{ required: true, message: '请输入补交金额' }],
  payment_method: [{ required: true, message: '请选择支付方式' }],
  payment_date: [{ required: true, message: '请选择计划补交日期' }]
}

// 计算属性
const modalTitle = computed(() => {
  return currentRecord.value ? '编辑补交' : '新增补交'
})

// 方法定义
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }
    
    // 处理搜索参数 - 使用search参数支持后端SearchFilter
    if (searchForm.contract_no) {
      params.search = searchForm.contract_no
    }
    
    // 处理筛选参数
    if (searchForm.status) {
      params.status = searchForm.status
    }
    if (searchForm.payment_method) {
      params.payment_method = searchForm.payment_method
    }
    
    // 处理日期范围
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0].format('YYYY-MM-DD')
      params.end_date = searchForm.dateRange[1].format('YYYY-MM-DD')
    }
    
    const response = await getSupplementaryPaymentList(params)
    
    // 检查响应数据结构并设置数据
    if (response && response.results) {
      dataSource.value = response.results
      pagination.total = response.count || 0
    } else {
      dataSource.value = []
      pagination.total = 0
    }
  } catch (error) {
    message.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  try {
    // 使用列表API获取所有数据来计算统计
    const response = await getSupplementaryPaymentList({
      page_size: 1000 // 获取足够的数据用于统计
    })
    
    if (response && response.results) {
      const records = response.results
      
      // 计算统计数据
      const pendingAmount = records
        .filter(record => record.status === 'pending')
        .reduce((sum, record) => sum + (record.amount || 0), 0)
      
      const completedAmount = records
        .filter(record => record.status === 'completed')
        .reduce((sum, record) => sum + (record.amount || 0), 0)
      
      // 计算本月金额（假设有created_at字段）
      const currentMonth = new Date().getMonth()
      const currentYear = new Date().getFullYear()
      const monthlyAmount = records
        .filter(record => {
          if (!record.created_at) return false
          const recordDate = new Date(record.created_at)
          return recordDate.getMonth() === currentMonth && recordDate.getFullYear() === currentYear
        })
        .reduce((sum, record) => sum + (record.amount || 0), 0)
      
      // 更新统计数据
      Object.assign(stats, {
        pending_amount: pendingAmount,
        completed_amount: completedAmount,
        monthly_amount: monthlyAmount,
        total_count: records.length
      })
    }
  } catch (error) {
    console.error('加载统计数据失败', error)
  }
}

const loadContracts = async () => {
  try {
    // 这里需要调用合同列表API
    contractOptions.value = []
  } catch (error) {
    message.error('加载合同列表失败')
  }
}

const handleSearch = () => {
  pagination.current = 1
  loadData()
}

const resetSearch = () => {
  Object.assign(searchForm, {
    contract_no: '',
    status: '',
    payment_method: '',
    dateRange: null
  })
  handleSearch()
}

const handleTableChange = (pag) => {
  pagination.current = pag.current
  pagination.pageSize = pag.pageSize
  loadData()
}

const showCreateModal = () => {
  currentRecord.value = null
  resetForm()
  modalVisible.value = true
}

const editRecord = (record) => {
  currentRecord.value = record
  Object.assign(formData, {
    contract: record.contract,
    contract_amendment: record.contract_amendment,
    amount: record.amount,
    payment_method: record.payment_method,
    payment_date: record.payment_date ? dayjs(record.payment_date) : null,
    actual_payment_date: record.actual_payment_date ? dayjs(record.actual_payment_date) : null,
    remark: record.remark
  })
  modalVisible.value = true
}

const viewDetail = (record) => {
  currentRecord.value = record
  detailModalVisible.value = true
}

const confirmPayment = (record) => {
  confirmRecord.value = record
  Object.assign(confirmData, {
    amount: record.amount,
    payment_date: dayjs(),
    remark: ''
  })
  confirmModalVisible.value = true
}

const handleConfirmPayment = async () => {
  try {
    // 数据验证
    if (!confirmData.amount || confirmData.amount <= 0) {
      message.error('请输入有效的补交金额')
      return
    }
    
    if (!confirmData.payment_date) {
      message.error('请选择实际补交日期')
      return
    }
    
    const data = { ...confirmData }
    
    // 处理日期格式
    if (data.payment_date) {
      data.payment_date = data.payment_date.format('YYYY-MM-DD')
    }
    
    // API参数
    const apiData = {
      payment_date: data.payment_date,
      comment: data.remark || '',
      amount: data.amount
    }
    
    console.log('确认补交请求数据:', apiData)
    
    await confirmSupplementaryPayment(confirmRecord.value.id, apiData)
    message.success('确认补交成功')
    confirmModalVisible.value = false
    
    // 重置确认数据
    Object.assign(confirmData, {
      amount: null,
      payment_date: null,
      remark: ''
    })
    
    loadData()
    loadStats()
  } catch (error) {
    console.error('确认补交失败:', error)
    
    // 详细的错误处理
    let errorMessage = '确认补交失败'
    
    if (error.response) {
      const { status, data } = error.response
      console.error('API错误详情:', { status, data })
      
      if (data) {
        if (typeof data === 'string') {
          errorMessage = data
        } else if (data.message) {
          errorMessage = data.message
        } else if (data.detail) {
          errorMessage = data.detail
        } else if (data.error) {
          errorMessage = data.error
        }
      }
      
      // 特定状态码处理
      if (status === 400) {
        errorMessage = `请求参数错误: ${errorMessage}`
      } else if (status === 404) {
        errorMessage = '补交记录不存在'
      } else if (status === 403) {
        errorMessage = '权限不足，无法确认补交'
      }
    } else if (error.code === 'ECONNABORTED') {
      errorMessage = '请求超时，请检查网络连接'
    } else if (error.code === 'NETWORK_ERROR') {
      errorMessage = '网络连接失败，请检查网络设置'
    }
    
    message.error(errorMessage)
  }
}

const cancelPayment = (record) => {
  Modal.confirm({
    title: '确认取消补交',
    content: `确定要取消补交 ${record.payment_no} 吗？`,
    onOk: async () => {
      try {
        await cancelSupplementaryPayment(record.id)
        message.success('取消补交成功')
        loadData()
        loadStats()
      } catch (error) {
        message.error('取消补交失败')
      }
    }
  })
}

const handleReturnToAmendment = (record) => {
  Modal.confirm({
    title: '确认退回合同变更',
    content: `确定要将补交记录 ${record.payment_no} 退回合同变更管理吗？退回后，可以在合同变更管理中重新处理。`,
    onOk: async () => {
      try {
        const response = await returnToAmendment(record.id)
        message.success(response.data?.message || '退回合同变更成功')
        
        // 如果返回了合同变更信息，可以提示用户
        if (response.data?.data?.amendment_no) {
          message.info(`合同变更编号：${response.data.data.amendment_no}，可在合同变更管理中重新处理`)
        }
        
        loadData()
        loadStats()
      } catch (error) {
        console.error('退回合同变更失败:', error)
        let errorMessage = '退回合同变更失败'
        
        if (error.response?.data) {
          const { error: errMsg, detail, message: msg } = error.response.data
          errorMessage = errMsg || detail || msg || errorMessage
        }
        
        message.error(errorMessage)
      }
    }
  })
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    const data = { ...formData }
    
    // 处理日期格式
    if (data.payment_date) {
      data.payment_date = data.payment_date.format('YYYY-MM-DD')
    }
    if (data.actual_payment_date) {
      data.actual_payment_date = data.actual_payment_date.format('YYYY-MM-DD')
    }
    
    if (currentRecord.value) {
      await updateSupplementaryPayment(currentRecord.value.id, data)
      message.success('更新成功')
    } else {
      await createSupplementaryPayment(data)
      message.success('创建成功')
    }
    
    modalVisible.value = false
    loadData()
    loadStats()
  } catch (error) {
    if (error.errorFields) {
      message.error('请检查表单输入')
    } else {
      message.error('操作失败')
    }
  }
}

const handleCancel = () => {
  modalVisible.value = false
  resetForm()
}

const resetForm = () => {
  Object.assign(formData, {
    contract: null,
    contract_amendment: null,
    amount: null,
    payment_method: '',
    payment_date: null,
    actual_payment_date: null,
    remark: ''
  })
  formRef.value?.resetFields()
}

const handleContractChange = (contractId) => {
  formData.contract_amendment = null
  amendmentOptions.value = []
  
  if (contractId) {
    // 加载该合同的变更记录
    loadAmendmentsByContract(contractId)
  }
}

const loadAmendmentsByContract = async (contractId) => {
  try {
    // 这里需要调用合同变更API
    amendmentOptions.value = []
  } catch (error) {
    message.error('加载合同变更失败')
  }
}

const filterOption = (input, option) => {
  return option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
}

// 工具函数
const getStatusColor = (status) => {
  const colors = {
    pending: 'default',
    processing: 'processing',
    completed: 'success',
    cancelled: 'error'
  }
  return colors[status] || 'default'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待补交',
    processing: '补交中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return texts[status] || status
}

const getPaymentMethodColor = (method) => {
  const colors = {
    bank_transfer: 'blue',
    cash: 'green',
    check: 'orange',
    other: 'default'
  }
  return colors[method] || 'default'
}

const getPaymentMethodText = (method) => {
  const texts = {
    bank_transfer: '银行转账',
    cash: '现金',
    check: '支票',
    separate: '单独补交',
    with_goods: '随货款补交',
    other: '其他'
  }
  return texts[method] || method
}

const getAmendmentTypeText = (type) => {
  const texts = {
    amount_increase: '金额增加',
    amount_decrease: '金额减少',
    content_change: '内容变更',
    schedule_change: '进度调整'
  }
  return texts[type] || type
}

const formatCurrency = (amount) => {
  if (amount == null) return '0.00'
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY'
  }).format(amount)
}

const formatDate = (date) => {
  if (!date) return ''
  return dayjs(date).format('YYYY-MM-DD')
}

const formatDateTime = (dateTime) => {
  if (!dateTime) return ''
  return dayjs(dateTime).format('YYYY-MM-DD HH:mm:ss')
}

// 生命周期
onMounted(() => {
  loadData()
  loadStats()
  loadContracts()
})
</script>

<style scoped>
.supplementary-payment {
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
  font-weight: 500;
  color: #1890ff;
}
</style>