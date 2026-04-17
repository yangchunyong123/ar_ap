<template>
  <div class="data-form">
    <a-form
      ref="formRef"
      :model="formData"
      :rules="formRules"
      :layout="layout"
      :label-col="labelCol"
      :wrapper-col="wrapperCol"
      :colon="colon"
      :disabled="disabled"
      @finish="handleSubmit"
      @finishFailed="handleSubmitFailed"
      @valuesChange="handleValuesChange"
      v-bind="$attrs"
    >
      <!-- 动态渲染表单项 -->
      <template v-for="field in fields" :key="field.name">
        <!-- 分组标题 -->
        <a-divider
          v-if="field.type === 'divider'"
          :orientation="field.orientation || 'left'"
        >
          {{ field.title }}
        </a-divider>

        <!-- 普通表单项 -->
        <a-form-item
          v-else
          :name="field.name"
          :label="field.label"
          :required="field.required"
          :help="field.help"
          :extra="field.extra"
          :label-col="field.labelCol || labelCol"
          :wrapper-col="field.wrapperCol || wrapperCol"
          :validate-status="getValidateStatus(field.name)"
          :has-feedback="field.hasFeedback"
        >
          <!-- 输入框 -->
          <a-input
            v-if="field.type === 'input'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :max-length="field.maxLength"
            :show-count="field.showCount"
            :allow-clear="field.allowClear !== false"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 密码输入框 -->
          <a-input-password
            v-else-if="field.type === 'password'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :max-length="field.maxLength"
            :show-count="field.showCount"
            :allow-clear="field.allowClear !== false"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 文本域 -->
          <a-textarea
            v-else-if="field.type === 'textarea'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :rows="field.rows || 4"
            :max-length="field.maxLength"
            :show-count="field.showCount"
            :allow-clear="field.allowClear !== false"
            :auto-size="field.autoSize"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 数字输入框 -->
          <a-input-number
            v-else-if="field.type === 'number'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :min="field.min"
            :max="field.max"
            :step="field.step"
            :precision="field.precision"
            :formatter="field.formatter"
            :parser="field.parser"
            style="width: 100%"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 选择框 -->
          <a-select
            v-else-if="field.type === 'select'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :mode="field.mode"
            :allow-clear="field.allowClear !== false"
            :show-search="field.showSearch"
            :filter-option="field.filterOption"
            :options="field.options"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          >
            <a-select-option
              v-for="option in field.options"
              :key="option.value"
              :value="option.value"
              :disabled="option.disabled"
            >
              {{ option.label }}
            </a-select-option>
          </a-select>

          <!-- 级联选择 -->
          <a-cascader
            v-else-if="field.type === 'cascader'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :options="field.options"
            :allow-clear="field.allowClear !== false"
            :show-search="field.showSearch"
            :expand-trigger="field.expandTrigger"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 日期选择器 -->
          <a-date-picker
            v-else-if="field.type === 'date'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :format="field.format"
            :value-format="field.valueFormat"
            :allow-clear="field.allowClear !== false"
            :show-time="field.showTime"
            style="width: 100%"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 日期范围选择器 -->
          <a-range-picker
            v-else-if="field.type === 'dateRange'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :format="field.format"
            :value-format="field.valueFormat"
            :allow-clear="field.allowClear !== false"
            :show-time="field.showTime"
            style="width: 100%"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 时间选择器 -->
          <a-time-picker
            v-else-if="field.type === 'time'"
            v-model:value="formData[field.name]"
            :placeholder="field.placeholder"
            :disabled="field.disabled || disabled"
            :format="field.format"
            :value-format="field.valueFormat"
            :allow-clear="field.allowClear !== false"
            style="width: 100%"
            @blur="handleFieldBlur(field.name)"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 单选框组 -->
          <a-radio-group
            v-else-if="field.type === 'radio'"
            v-model:value="formData[field.name]"
            :disabled="field.disabled || disabled"
            :button-style="field.buttonStyle"
            @change="handleFieldChange(field.name, $event)"
          >
            <a-radio
              v-for="option in field.options"
              :key="option.value"
              :value="option.value"
              :disabled="option.disabled"
            >
              {{ option.label }}
            </a-radio>
          </a-radio-group>

          <!-- 复选框组 -->
          <a-checkbox-group
            v-else-if="field.type === 'checkbox'"
            v-model:value="formData[field.name]"
            :disabled="field.disabled || disabled"
            :options="field.options"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 开关 -->
          <a-switch
            v-else-if="field.type === 'switch'"
            v-model:checked="formData[field.name]"
            :disabled="field.disabled || disabled"
            :checked-children="field.checkedChildren"
            :un-checked-children="field.unCheckedChildren"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 滑块 -->
          <a-slider
            v-else-if="field.type === 'slider'"
            v-model:value="formData[field.name]"
            :disabled="field.disabled || disabled"
            :min="field.min"
            :max="field.max"
            :step="field.step"
            :marks="field.marks"
            :range="field.range"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 评分 -->
          <a-rate
            v-else-if="field.type === 'rate'"
            v-model:value="formData[field.name]"
            :disabled="field.disabled || disabled"
            :count="field.count"
            :allow-half="field.allowHalf"
            :allow-clear="field.allowClear"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 文件上传 -->
          <a-upload
            v-else-if="field.type === 'upload'"
            v-model:file-list="formData[field.name]"
            :disabled="field.disabled || disabled"
            :action="field.action"
            :headers="field.headers"
            :data="field.data"
            :name="field.uploadName || 'file'"
            :multiple="field.multiple"
            :accept="field.accept"
            :max-count="field.maxCount"
            :before-upload="field.beforeUpload"
            @change="handleUploadChange(field.name, $event)"
          >
            <a-button v-if="field.uploadType !== 'dragger'">
              <template #icon><UploadOutlined /></template>
              {{ field.uploadText || "点击上传" }}
            </a-button>
            <template v-else>
              <p class="ant-upload-drag-icon">
                <InboxOutlined />
              </p>
              <p class="ant-upload-text">
                {{ field.uploadText || "点击或拖拽文件到此区域上传" }}
              </p>
              <p class="ant-upload-hint">{{ field.uploadHint }}</p>
            </template>
          </a-upload>

          <!-- 自定义组件 -->
          <component
            v-else-if="field.type === 'custom' && field.component"
            :is="field.component"
            v-model:value="formData[field.name]"
            v-bind="field.props"
            @change="handleFieldChange(field.name, $event)"
          />

          <!-- 插槽 -->
          <slot
            v-else-if="field.type === 'slot'"
            :name="field.slot"
            :field="field"
            :value="formData[field.name]"
            :form-data="formData"
            @change="handleFieldChange(field.name, $event)"
          />
        </a-form-item>
      </template>

      <!-- 表单操作按钮 -->
      <a-form-item
        v-if="showActions"
        :wrapper-col="actionWrapperCol"
        class="form-actions"
      >
        <slot name="actions" :loading="loading" :form-data="formData">
          <a-space>
            <a-button type="primary" html-type="submit" :loading="loading">
              {{ submitText }}
            </a-button>
            <a-button v-if="showReset" @click="handleReset" :disabled="loading">
              {{ resetText }}
            </a-button>
            <a-button
              v-if="showCancel"
              @click="handleCancel"
              :disabled="loading"
            >
              {{ cancelText }}
            </a-button>
          </a-space>
        </slot>
      </a-form-item>
    </a-form>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from "vue";
import { UploadOutlined, InboxOutlined } from "@ant-design/icons-vue";
import { useFormValidation } from "@/composables/useValidation";

/**
 * 数据表单组件
 * 提供统一的表单渲染、验证、提交等功能
 */

// Props定义
const props = defineProps({
  // 表单字段配置
  fields: {
    type: Array,
    required: true,
  },

  // 表单数据
  modelValue: {
    type: Object,
    default: () => ({}),
  },

  // 表单验证规则
  rules: {
    type: Object,
    default: () => ({}),
  },

  // 表单布局
  layout: {
    type: String,
    default: "horizontal",
    validator: (value) => ["horizontal", "vertical", "inline"].includes(value),
  },

  // 标签列配置
  labelCol: {
    type: Object,
    default: () => ({ span: 6 }),
  },

  // 包装列配置
  wrapperCol: {
    type: Object,
    default: () => ({ span: 18 }),
  },

  // 是否显示冒号
  colon: {
    type: Boolean,
    default: true,
  },

  // 是否禁用
  disabled: {
    type: Boolean,
    default: false,
  },

  // 是否显示操作按钮
  showActions: {
    type: Boolean,
    default: true,
  },

  // 是否显示重置按钮
  showReset: {
    type: Boolean,
    default: true,
  },

  // 是否显示取消按钮
  showCancel: {
    type: Boolean,
    default: false,
  },

  // 提交按钮文本
  submitText: {
    type: String,
    default: "提交",
  },

  // 重置按钮文本
  resetText: {
    type: String,
    default: "重置",
  },

  // 取消按钮文本
  cancelText: {
    type: String,
    default: "取消",
  },

  // 加载状态
  loading: {
    type: Boolean,
    default: false,
  },
});

// Emits定义
const emit = defineEmits([
  "update:modelValue",
  "submit",
  "reset",
  "cancel",
  "change",
  "fieldChange",
  "fieldBlur",
]);

// 响应式数据
const formRef = ref();
const formData = reactive({ ...props.modelValue });
const fieldErrors = reactive({});

// 表单验证
const { validateForm, validate, clearErrors } = useFormValidation(props.rules);

// 计算属性
const formRules = computed(() => {
  const rules = { ...props.rules };

  // 从字段配置中提取验证规则
  props.fields.forEach((field) => {
    if (field.rules && field.name) {
      rules[field.name] = field.rules;
    }
  });

  return rules;
});

const actionWrapperCol = computed(() => {
  if (props.layout === "horizontal") {
    return {
      offset: props.labelCol.span || 6,
      span: props.wrapperCol.span || 18,
    };
  }
  return {};
});

// 方法定义

/**
 * 获取字段验证状态
 * @param {string} fieldName - 字段名
 * @returns {string} 验证状态
 */
const getValidateStatus = (fieldName) => {
  if (fieldErrors[fieldName]) {
    return "error";
  }
  return "";
};

/**
 * 处理字段值变化
 * @param {string} fieldName - 字段名
 * @param {any} value - 字段值
 */
const handleFieldChange = (fieldName, value) => {
  formData[fieldName] = value;
  emit("update:modelValue", { ...formData });
  emit("fieldChange", { field: fieldName, value, formData: { ...formData } });

  // 清除字段错误
  if (fieldErrors[fieldName]) {
    delete fieldErrors[fieldName];
  }
};

/**
 * 处理字段失焦
 * @param {string} fieldName - 字段名
 */
const handleFieldBlur = async (fieldName) => {
  try {
    await validate(fieldName, formData[fieldName]);
    delete fieldErrors[fieldName];
  } catch (error) {
    fieldErrors[fieldName] = error.message;
  }

  emit("fieldBlur", { field: fieldName, value: formData[fieldName] });
};

/**
 * 处理文件上传变化
 * @param {string} fieldName - 字段名
 * @param {Object} info - 上传信息
 */
const handleUploadChange = (fieldName, info) => {
  formData[fieldName] = info.fileList;
  emit("update:modelValue", { ...formData });
  emit("fieldChange", {
    field: fieldName,
    value: info.fileList,
    formData: { ...formData },
  });
};

/**
 * 处理表单提交
 * @param {Object} values - 表单值
 */
const handleSubmit = async (values) => {
  try {
    const result = await validateForm(formData);
    if (result.valid) {
      emit("submit", { ...formData });
    }
  } catch (error) {}
};

/**
 * 处理表单提交失败
 * @param {Object} errorInfo - 错误信息
 */
const handleSubmitFailed = (errorInfo) => {};

/**
 * 处理表单值变化
 * @param {Object} changedValues - 变化的值
 * @param {Object} allValues - 所有值
 */
const handleValuesChange = (changedValues, allValues) => {
  emit("change", { changedValues, allValues });
};

/**
 * 处理重置
 */
const handleReset = () => {
  formRef.value?.resetFields();
  Object.keys(formData).forEach((key) => {
    formData[key] = props.modelValue[key];
  });
  clearErrors();
  emit("reset");
};

/**
 * 处理取消
 */
const handleCancel = () => {
  emit("cancel");
};

/**
 * 验证表单
 * @returns {Promise} 验证结果
 */
const validateFields = () => {
  return formRef.value?.validate();
};

/**
 * 验证指定字段
 * @param {Array} fields - 字段名数组
 * @returns {Promise} 验证结果
 */
const validateField = (fields) => {
  return formRef.value?.validateFields(fields);
};

/**
 * 重置字段
 * @param {Array} fields - 字段名数组
 */
const resetFields = (fields) => {
  formRef.value?.resetFields(fields);
};

/**
 * 清除验证
 * @param {Array} fields - 字段名数组
 */
const clearValidate = (fields) => {
  formRef.value?.clearValidate(fields);
};

/**
 * 设置字段值
 * @param {Object} values - 字段值对象
 */
const setFieldsValue = (values) => {
  Object.assign(formData, values);
  emit("update:modelValue", { ...formData });
};

/**
 * 获取字段值
 * @param {Array} fields - 字段名数组
 * @returns {Object} 字段值对象
 */
const getFieldsValue = (fields) => {
  if (fields) {
    const result = {};
    fields.forEach((field) => {
      result[field] = formData[field];
    });
    return result;
  }
  return { ...formData };
};

// 暴露方法给父组件
defineExpose({
  validateFields,
  validateField,
  resetFields,
  clearValidate,
  setFieldsValue,
  getFieldsValue,
});

// 监听modelValue变化
watch(
  () => props.modelValue,
  (newValue) => {
    Object.assign(formData, newValue);
  },
  { deep: true }
);

// 初始化表单数据
onMounted(() => {
  Object.assign(formData, props.modelValue);
});
</script>

<style scoped>
.data-form {
  background: #fff;
  padding: 24px;
  border-radius: 6px;
}

.form-actions {
  margin-top: 24px;
  text-align: center;
}

:deep(.ant-form-item) {
  margin-bottom: 24px;
}

:deep(.ant-form-item-label) {
  font-weight: 500;
}

:deep(.ant-upload-drag) {
  background: #fafafa;
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
}

:deep(.ant-upload-drag:hover) {
  border-color: #1890ff;
}
</style>
