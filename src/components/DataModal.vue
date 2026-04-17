<template>
  <a-modal
    v-model:open="visible"
    :title="title"
    :width="width"
    :centered="centered"
    :closable="closable"
    :mask-closable="maskClosable"
    :keyboard="keyboard"
    :destroy-on-close="destroyOnClose"
    :get-container="getContainer"
    :z-index="zIndex"
    :class="modalClass"
    @ok="handleOk"
    @cancel="handleCancel"
    @afterClose="handleAfterClose"
  >
    <!-- 自定义标题 -->
    <template #title v-if="$slots.title">
      <slot name="title" />
    </template>

    <!-- 模态框内容 -->
    <div class="modal-content" :style="contentStyle">
      <!-- 加载状态 -->
      <div v-if="loading" class="modal-loading">
        <a-spin size="large" :tip="loadingText" />
      </div>

      <!-- 错误状态 -->
      <div v-else-if="error" class="modal-error">
        <a-result status="error" :title="errorTitle" :sub-title="errorMessage">
          <template #extra>
            <a-button type="primary" @click="handleRetry" v-if="showRetry">
              重试
            </a-button>
          </template>
        </a-result>
      </div>

      <!-- 正常内容 -->
      <div v-else class="modal-body">
        <!-- 表单模式 -->
        <DataForm
          v-if="mode === 'form'"
          ref="formRef"
          :fields="formFields"
          :model-value="formData"
          :rules="formRules"
          :layout="formLayout"
          :label-col="formLabelCol"
          :wrapper-col="formWrapperCol"
          :loading="submitting"
          :show-actions="false"
          @update:model-value="handleFormChange"
          @submit="handleFormSubmit"
        />

        <!-- 表格模式 -->
        <DataTable
          v-else-if="mode === 'table'"
          ref="tableRef"
          :columns="tableColumns"
          :data-source="tableData"
          :loading="loading"
          :pagination="tablePagination"
          :row-selection="tableRowSelection"
          :show-toolbar="showTableToolbar"
          @change="handleTableChange"
          @edit="handleTableEdit"
          @view="handleTableView"
          @delete="handleTableDelete"
        />

        <!-- 详情模式 -->
        <div v-else-if="mode === 'detail'" class="modal-detail">
          <a-descriptions
            :title="detailTitle"
            :bordered="detailBordered"
            :column="detailColumn"
            :size="detailSize"
            :layout="detailLayout"
          >
            <a-descriptions-item
              v-for="item in detailItems"
              :key="item.key"
              :label="item.label"
              :span="item.span"
            >
              <!-- 自定义渲染 -->
              <template v-if="item.render">
                <component
                  :is="item.render"
                  :value="detailData[item.key]"
                  :record="detailData"
                />
              </template>

              <!-- 插槽渲染 -->
              <template v-else-if="item.slot">
                <slot
                  :name="item.slot"
                  :value="detailData[item.key]"
                  :record="detailData"
                />
              </template>

              <!-- 默认渲染 -->
              <template v-else>
                {{ formatValue(detailData[item.key], item.format) }}
              </template>
            </a-descriptions-item>
          </a-descriptions>
        </div>

        <!-- 自定义内容 -->
        <div v-else-if="mode === 'custom'" class="modal-custom">
          <slot name="content" :data="data" :loading="loading" />
        </div>

        <!-- 默认插槽 -->
        <div v-else class="modal-default">
          <slot :data="data" :loading="loading" />
        </div>
      </div>
    </div>

    <!-- 自定义底部 -->
    <template #footer v-if="$slots.footer || showFooter">
      <slot name="footer" :loading="loading" :submitting="submitting">
        <div class="modal-footer">
          <a-space>
            <!-- 取消按钮 -->
            <a-button
              v-if="showCancel"
              @click="handleCancel"
              :disabled="submitting"
            >
              {{ cancelText }}
            </a-button>

            <!-- 确定按钮 -->
            <a-button
              v-if="showOk"
              type="primary"
              @click="handleOk"
              :loading="submitting"
            >
              {{ okText }}
            </a-button>

            <!-- 自定义按钮 -->
            <template v-for="btn in customButtons" :key="btn.key">
              <a-button
                :type="btn.type"
                :danger="btn.danger"
                :disabled="btn.disabled || submitting"
                :loading="btn.loading"
                @click="handleCustomButton(btn)"
              >
                <template #icon v-if="btn.icon">
                  <component :is="btn.icon" />
                </template>
                {{ btn.text }}
              </a-button>
            </template>
          </a-space>
        </div>
      </slot>
    </template>
  </a-modal>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import DataForm from "./DataForm.vue";
import DataTable from "./DataTable.vue";
import { useValidation } from "@/composables/useValidation";

/**
 * 数据模态框组件
 * 提供统一的模态框展示、表单、表格、详情等功能
 */

// Props定义
const props = defineProps({
  // 是否显示
  open: {
    type: Boolean,
    default: false,
  },

  // 模态框标题
  title: {
    type: String,
    default: "",
  },

  // 模态框宽度
  width: {
    type: [String, Number],
    default: 520,
  },

  // 是否居中
  centered: {
    type: Boolean,
    default: true,
  },

  // 是否显示关闭按钮
  closable: {
    type: Boolean,
    default: true,
  },

  // 点击蒙层是否允许关闭
  maskClosable: {
    type: Boolean,
    default: true,
  },

  // 是否支持键盘esc关闭
  keyboard: {
    type: Boolean,
    default: true,
  },

  // 关闭时销毁子元素
  destroyOnClose: {
    type: Boolean,
    default: false,
  },

  // 指定Modal挂载的HTML节点
  getContainer: {
    type: [String, Function],
    default: undefined,
  },

  // 设置Modal的z-index
  zIndex: {
    type: Number,
    default: 1000,
  },

  // 模态框类名
  modalClass: {
    type: String,
    default: "",
  },

  // 内容样式
  contentStyle: {
    type: Object,
    default: () => ({}),
  },

  // 模式：form, table, detail, custom
  mode: {
    type: String,
    default: "custom",
    validator: (value) => ["form", "table", "detail", "custom"].includes(value),
  },

  // 数据
  data: {
    type: [Object, Array],
    default: () => ({}),
  },

  // 加载状态
  loading: {
    type: Boolean,
    default: false,
  },

  // 加载文本
  loadingText: {
    type: String,
    default: "加载中...",
  },

  // 错误状态
  error: {
    type: Boolean,
    default: false,
  },

  // 错误标题
  errorTitle: {
    type: String,
    default: "加载失败",
  },

  // 错误消息
  errorMessage: {
    type: String,
    default: "请稍后重试",
  },

  // 是否显示重试按钮
  showRetry: {
    type: Boolean,
    default: true,
  },

  // 是否显示底部
  showFooter: {
    type: Boolean,
    default: true,
  },

  // 是否显示确定按钮
  showOk: {
    type: Boolean,
    default: true,
  },

  // 是否显示取消按钮
  showCancel: {
    type: Boolean,
    default: true,
  },

  // 确定按钮文本
  okText: {
    type: String,
    default: "确定",
  },

  // 取消按钮文本
  cancelText: {
    type: String,
    default: "取消",
  },

  // 自定义按钮
  customButtons: {
    type: Array,
    default: () => [],
  },

  // 提交状态
  submitting: {
    type: Boolean,
    default: false,
  },

  // === 表单模式配置 ===
  formFields: {
    type: Array,
    default: () => [],
  },

  formData: {
    type: Object,
    default: () => ({}),
  },

  formRules: {
    type: Object,
    default: () => ({}),
  },

  formLayout: {
    type: String,
    default: "horizontal",
  },

  formLabelCol: {
    type: Object,
    default: () => ({ span: 6 }),
  },

  formWrapperCol: {
    type: Object,
    default: () => ({ span: 18 }),
  },

  // === 表格模式配置 ===
  tableColumns: {
    type: Array,
    default: () => [],
  },

  tableData: {
    type: Array,
    default: () => [],
  },

  tablePagination: {
    type: [Object, Boolean],
    default: false,
  },

  tableRowSelection: {
    type: [Object, Boolean],
    default: false,
  },

  showTableToolbar: {
    type: Boolean,
    default: false,
  },

  // === 详情模式配置 ===
  detailTitle: {
    type: String,
    default: "",
  },

  detailItems: {
    type: Array,
    default: () => [],
  },

  detailData: {
    type: Object,
    default: () => ({}),
  },

  detailBordered: {
    type: Boolean,
    default: true,
  },

  detailColumn: {
    type: Number,
    default: 2,
  },

  detailSize: {
    type: String,
    default: "default",
  },

  detailLayout: {
    type: String,
    default: "horizontal",
  },
});

// Emits定义
const emit = defineEmits([
  "update:open",
  "ok",
  "cancel",
  "afterClose",
  "retry",
  "formChange",
  "formSubmit",
  "tableChange",
  "tableEdit",
  "tableView",
  "tableDelete",
  "customButton",
]);

// 响应式数据
const formRef = ref();
const tableRef = ref();
const visible = ref(props.open);

// 计算属性
const { formatters: valueFormatters } = useValidation();

// 方法定义

/**
 * 格式化值
 * @param {any} value - 值
 * @param {string|Function} format - 格式化类型或函数
 * @returns {string} 格式化后的值
 */
const formatValue = (value, format) => {
  if (!format) return value;

  if (typeof format === "function") {
    return format(value);
  }

  if (
    typeof format === "string" &&
    valueFormatters &&
    valueFormatters[format]
  ) {
    return valueFormatters[format](value);
  }

  return value;
};

/**
 * 处理确定
 */
const handleOk = async () => {
  if (props.mode === "form" && formRef.value) {
    try {
      await formRef.value.validateFields();
      emit("ok", props.formData);
    } catch (error) {}
  } else {
    emit("ok", props.data);
  }
};

/**
 * 处理取消
 */
const handleCancel = () => {
  visible.value = false;
  emit("cancel");
};

/**
 * 处理关闭后
 */
const handleAfterClose = () => {
  emit("afterClose");
};

/**
 * 处理重试
 */
const handleRetry = () => {
  emit("retry");
};

/**
 * 处理表单变化
 * @param {Object} formData - 表单数据
 */
const handleFormChange = (formData) => {
  emit("formChange", formData);
};

/**
 * 处理表单提交
 * @param {Object} formData - 表单数据
 */
const handleFormSubmit = (formData) => {
  emit("formSubmit", formData);
};

/**
 * 处理表格变化
 * @param {Object} params - 变化参数
 */
const handleTableChange = (params) => {
  emit("tableChange", params);
};

/**
 * 处理表格编辑
 * @param {Object} record - 记录
 */
const handleTableEdit = (record) => {
  emit("tableEdit", record);
};

/**
 * 处理表格查看
 * @param {Object} record - 记录
 */
const handleTableView = (record) => {
  emit("tableView", record);
};

/**
 * 处理表格删除
 * @param {Object} record - 记录
 */
const handleTableDelete = (record) => {
  emit("tableDelete", record);
};

/**
 * 处理自定义按钮
 * @param {Object} button - 按钮配置
 */
const handleCustomButton = (button) => {
  emit("customButton", button);
};

/**
 * 显示模态框
 */
const show = () => {
  visible.value = true;
};

/**
 * 隐藏模态框
 */
const hide = () => {
  visible.value = false;
};

/**
 * 获取表单引用
 * @returns {Object} 表单引用
 */
const getFormRef = () => {
  return formRef.value;
};

/**
 * 获取表格引用
 * @returns {Object} 表格引用
 */
const getTableRef = () => {
  return tableRef.value;
};

// 暴露方法给父组件
defineExpose({
  show,
  hide,
  getFormRef,
  getTableRef,
});

// 监听open变化
watch(
  () => props.open,
  (newValue) => {
    visible.value = newValue;
  }
);

// 监听visible变化
watch(visible, (newValue) => {
  emit("update:open", newValue);
});
</script>

<style scoped lang="less">
.modal-content {
  position: relative;
  min-height: 100px;
}

.modal-loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
}

.modal-error {
  padding: 20px 0;
}

.modal-detail {
  padding: 16px 0;
}

.modal-footer {
  text-align: right;
}

/* 表单模式样式调整 */
:deep(.data-form) {
  padding: 0;
  background: transparent;
}

/* 表格模式样式调整 */
:deep(.data-table) {
  background: transparent;
}

:deep(.table-toolbar) {
  padding: 0 0 16px 0;
  border-bottom: none;
}

/* 详情模式样式调整 */
:deep(.ant-descriptions) {
  .ant-descriptions-item-label {
    font-weight: 500;
    color: rgba(0, 0, 0, 0.85);
  }

  .ant-descriptions-item-content {
    color: rgba(0, 0, 0, 0.65);
  }
}

/* 响应式调整 */
@media (max-width: 768px) {
  :deep(.ant-modal) {
    margin: 0;
    max-width: 100vw;
    top: 0;
  }

  :deep(.ant-modal-content) {
    border-radius: 0;
  }
}
</style>
