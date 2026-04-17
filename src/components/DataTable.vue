<template>
  <div class="data-table">
    <!-- 表格工具栏 -->
    <div class="table-toolbar" v-if="showToolbar">
      <div class="toolbar-left">
        <slot name="toolbar-left">
          <!-- 批量操作按钮 -->
          <a-space v-if="selectedRowKeys.length > 0">
            <a-button
              type="primary"
              danger
              @click="handleBatchDelete"
              v-if="batchActions.includes('delete')"
            >
              <template #icon><DeleteOutlined /></template>
              批量删除 ({{ selectedRowKeys.length }})
            </a-button>
            <a-button
              @click="handleBatchExport"
              v-if="batchActions.includes('export')"
            >
              <template #icon><ExportOutlined /></template>
              批量导出
            </a-button>
          </a-space>
        </slot>
      </div>

      <div class="toolbar-right">
        <slot name="toolbar-right">
          <a-space>
            <!-- 搜索框 -->
            <a-input-search
              v-if="searchable"
              v-model:value="searchText"
              :placeholder="searchPlaceholder"
              :loading="loading"
              @search="handleSearch"
              @change="handleSearchChange"
              style="width: 250px"
            />

            <!-- 刷新按钮 -->
            <a-button @click="handleRefresh" :loading="loading">
              <template #icon><ReloadOutlined /></template>
            </a-button>

            <!-- 列设置 -->
            <a-dropdown v-if="columnSettable">
              <a-button>
                <template #icon><SettingOutlined /></template>
              </a-button>
              <template #overlay>
                <a-menu>
                  <a-menu-item
                    v-for="col in settableColumns"
                    :key="col.key"
                    @click="toggleColumn(col.key)"
                  >
                    <a-checkbox :checked="!hiddenColumns.includes(col.key)">
                      {{ col.title }}
                    </a-checkbox>
                  </a-menu-item>
                </a-menu>
              </template>
            </a-dropdown>

            <!-- 密度设置 -->
            <a-dropdown v-if="densitySettable">
              <a-button>
                <template #icon><ColumnHeightOutlined /></template>
              </a-button>
              <template #overlay>
                <a-menu @click="handleDensityChange">
                  <a-menu-item key="default">
                    <a-radio :checked="tableSize === 'default'">默认</a-radio>
                  </a-menu-item>
                  <a-menu-item key="middle">
                    <a-radio :checked="tableSize === 'middle'">中等</a-radio>
                  </a-menu-item>
                  <a-menu-item key="small">
                    <a-radio :checked="tableSize === 'small'">紧凑</a-radio>
                  </a-menu-item>
                </a-menu>
              </template>
            </a-dropdown>
          </a-space>
        </slot>
      </div>
    </div>

    <!-- 表格主体 -->
    <a-table
      :columns="visibleColumns"
      :data-source="dataSource"
      :loading="loading"
      :pagination="paginationConfig"
      :row-selection="rowSelectionConfig"
      :scroll="scroll"
      :size="tableSize"
      :row-key="rowKey"
      :bordered="bordered"
      :show-header="showHeader"
      @change="handleTableChange"
      @expand="handleExpand"
      @expandedRowsChange="handleExpandedRowsChange"
      v-bind="$attrs"
    >
      <!-- 动态插槽 -->
      <template v-for="(_, name) in $slots" #[name]="slotData">
        <slot :name="name" v-bind="slotData" />
      </template>

      <!-- 操作列 -->
      <template #action="{ record, index }" v-if="actionColumn">
        <a-space>
          <slot name="action" :record="record" :index="index">
            <a-button
              type="link"
              size="small"
              @click="handleEdit(record)"
              v-if="actions.includes('edit')"
            >
              编辑
            </a-button>
            <a-button
              type="link"
              size="small"
              @click="handleView(record)"
              v-if="actions.includes('view')"
            >
              查看
            </a-button>
            <a-popconfirm
              title="确定要删除这条记录吗？"
              @confirm="handleDelete(record)"
              v-if="actions.includes('delete')"
            >
              <a-button type="link" size="small" danger> 删除 </a-button>
            </a-popconfirm>
          </slot>
        </a-space>
      </template>
    </a-table>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import {
  DeleteOutlined,
  ExportOutlined,
  ReloadOutlined,
  SettingOutlined,
  ColumnHeightOutlined,
} from "@ant-design/icons-vue";
import { message } from "ant-design-vue";

/**
 * 数据表格组件
 * 提供统一的数据展示、搜索、分页、排序、筛选等功能
 */

// Props定义
const props = defineProps({
  // 表格数据
  dataSource: {
    type: Array,
    default: () => [],
  },

  // 表格列配置
  columns: {
    type: Array,
    required: true,
  },

  // 加载状态
  loading: {
    type: Boolean,
    default: false,
  },

  // 分页配置
  pagination: {
    type: [Object, Boolean],
    default: () => ({}),
  },

  // 行选择配置
  rowSelection: {
    type: [Object, Boolean],
    default: false,
  },

  // 行键
  rowKey: {
    type: [String, Function],
    default: "id",
  },

  // 是否显示工具栏
  showToolbar: {
    type: Boolean,
    default: true,
  },

  // 是否可搜索
  searchable: {
    type: Boolean,
    default: true,
  },

  // 搜索占位符
  searchPlaceholder: {
    type: String,
    default: "请输入搜索关键词",
  },

  // 是否可设置列
  columnSettable: {
    type: Boolean,
    default: true,
  },

  // 是否可设置密度
  densitySettable: {
    type: Boolean,
    default: true,
  },

  // 是否显示操作列
  actionColumn: {
    type: Boolean,
    default: true,
  },

  // 操作按钮
  actions: {
    type: Array,
    default: () => ["edit", "view", "delete"],
  },

  // 批量操作
  batchActions: {
    type: Array,
    default: () => ["delete", "export"],
  },

  // 表格滚动配置
  scroll: {
    type: Object,
    default: () => ({ x: "max-content" }),
  },

  // 是否显示边框
  bordered: {
    type: Boolean,
    default: true,
  },

  // 是否显示表头
  showHeader: {
    type: Boolean,
    default: true,
  },
});

// Emits定义
const emit = defineEmits([
  "search",
  "refresh",
  "change",
  "edit",
  "view",
  "delete",
  "batchDelete",
  "batchExport",
  "expand",
  "expandedRowsChange",
  "selectionChange",
]);

// 响应式数据
const searchText = ref("");
const selectedRowKeys = ref([]);
const selectedRows = ref([]);
const hiddenColumns = ref([]);
const tableSize = ref("default");
const expandedRowKeys = ref([]);

// 计算属性
const visibleColumns = computed(() => {
  let columns = props.columns.filter(
    (col) => !hiddenColumns.value.includes(col.key || col.dataIndex)
  );

  // 添加操作列
  if (props.actionColumn) {
    columns.push({
      title: "操作",
      key: "action",
      fixed: "right",
      width: 150,
      slots: { customRender: "action" },
    });
  }

  return columns;
});

const settableColumns = computed(() => {
  return props.columns.filter((col) => col.title && (col.key || col.dataIndex));
});

const paginationConfig = computed(() => {
  if (props.pagination === false) return false;

  return {
    showSizeChanger: true,
    showQuickJumper: true,
    showTotal: (total, range) =>
      `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
    ...props.pagination,
  };
});

const rowSelectionConfig = computed(() => {
  if (!props.rowSelection) return null;

  return {
    selectedRowKeys: selectedRowKeys.value,
    onChange: handleSelectionChange,
    onSelectAll: handleSelectAll,
    ...props.rowSelection,
  };
});

// 方法定义

/**
 * 处理搜索
 * @param {string} value - 搜索值
 */
const handleSearch = (value) => {
  emit("search", value);
};

/**
 * 处理搜索输入变化
 * @param {Event} e - 输入事件
 */
const handleSearchChange = (e) => {
  searchText.value = e.target.value;
};

/**
 * 处理刷新
 */
const handleRefresh = () => {
  emit("refresh");
};

/**
 * 处理表格变化
 * @param {Object} pagination - 分页信息
 * @param {Object} filters - 筛选信息
 * @param {Object} sorter - 排序信息
 */
const handleTableChange = (pagination, filters, sorter) => {
  emit("change", { pagination, filters, sorter });
};

/**
 * 处理行选择变化
 * @param {Array} selectedKeys - 选中的行键
 * @param {Array} selectedRows - 选中的行数据
 */
const handleSelectionChange = (selectedKeys, rows) => {
  selectedRowKeys.value = selectedKeys;
  selectedRows.value = rows;
  emit("selectionChange", { selectedKeys, selectedRows: rows });
};

/**
 * 处理全选
 * @param {boolean} selected - 是否选中
 * @param {Array} selectedRows - 选中的行
 * @param {Array} changeRows - 变化的行
 */
const handleSelectAll = (selected, selectedRows, changeRows) => {
  // 处理全选逻辑
};

/**
 * 处理编辑
 * @param {Object} record - 行数据
 */
const handleEdit = (record) => {
  emit("edit", record);
};

/**
 * 处理查看
 * @param {Object} record - 行数据
 */
const handleView = (record) => {
  emit("view", record);
};

/**
 * 处理删除
 * @param {Object} record - 行数据
 */
const handleDelete = (record) => {
  emit("delete", record);
};

/**
 * 处理批量删除
 */
const handleBatchDelete = () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请选择要删除的记录");
    return;
  }
  emit("batchDelete", {
    keys: selectedRowKeys.value,
    rows: selectedRows.value,
  });
};

/**
 * 处理批量导出
 */
const handleBatchExport = () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请选择要导出的记录");
    return;
  }
  emit("batchExport", {
    keys: selectedRowKeys.value,
    rows: selectedRows.value,
  });
};

/**
 * 切换列显示
 * @param {string} columnKey - 列键
 */
const toggleColumn = (columnKey) => {
  const index = hiddenColumns.value.indexOf(columnKey);
  if (index > -1) {
    hiddenColumns.value.splice(index, 1);
  } else {
    hiddenColumns.value.push(columnKey);
  }
};

/**
 * 处理密度变化
 * @param {Object} e - 菜单事件
 */
const handleDensityChange = (e) => {
  tableSize.value = e.key;
};

/**
 * 处理展开
 * @param {boolean} expanded - 是否展开
 * @param {Object} record - 行数据
 */
const handleExpand = (expanded, record) => {
  emit("expand", expanded, record);
};

/**
 * 处理展开行变化
 * @param {Array} expandedRows - 展开的行
 */
const handleExpandedRowsChange = (expandedRows) => {
  expandedRowKeys.value = expandedRows;
  emit("expandedRowsChange", expandedRows);
};

/**
 * 清空选择
 */
const clearSelection = () => {
  selectedRowKeys.value = [];
  selectedRows.value = [];
};

/**
 * 获取选中的数据
 * @returns {Object} 选中的数据
 */
const getSelection = () => {
  return {
    keys: selectedRowKeys.value,
    rows: selectedRows.value,
  };
};

/**
 * 设置选中的行
 * @param {Array} keys - 行键数组
 */
const setSelection = (keys) => {
  selectedRowKeys.value = keys;
  selectedRows.value = props.dataSource.filter((item) =>
    keys.includes(
      typeof props.rowKey === "function"
        ? props.rowKey(item)
        : item[props.rowKey]
    )
  );
};

// 暴露方法给父组件
defineExpose({
  clearSelection,
  getSelection,
  setSelection,
});

// 监听搜索文本变化
watch(
  searchText,
  (newValue) => {
    // 可以在这里添加防抖逻辑
  },
  { immediate: false }
);
</script>

<style scoped lang="less">
.data-table {
  background: #fff;
  border-radius: 6px;
}

.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.toolbar-left {
  flex: 1;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

:deep(.ant-table) {
  .ant-table-thead > tr > th {
    background: #fafafa;
    font-weight: 600;
  }

  .ant-table-tbody > tr:hover > td {
    background: #f5f5f5;
  }
}

:deep(.ant-table-pagination) {
  margin: 16px;
  text-align: right;
}
</style>
