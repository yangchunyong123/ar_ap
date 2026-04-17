<template>
  <div
    class="sales-project-binding"
    style="height: calc(100vh - 120px); display: flex; flex-direction: column"
  >
    <div
      class="action-buttons mb-4"
      style="
        padding: 10px;
        background: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
        margin-bottom: 10px;
      "
    >
      <a-button type="primary" @click="createSalesProject">
        <template #icon>
          <plus-outlined />
        </template>
        创建项目与OA项目引用关系
      </a-button>
      <a-button @click="exportData" style="margin-left: 10px">
        <template #icon>
          <export-outlined />
        </template>
        导出数据
      </a-button>
    </div>
    <a-layout style="background: #f0f2f5; flex: 1; min-height: 0">
      <a-layout-sider
        width="500"
        style="
          background: #fff;
          padding: 10px;
          border-radius: 8px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
          margin-right: 10px;
          height: 100%;
          display: flex;
          flex-direction: column;
        "
      >
        <!-- 搜索区域 -->
        <div class="search-area mb-4">
          <a-input-search
            v-model:value="searchText"
            allowClear
            placeholder="输入关键字进行过滤"
            style="width: 100%"
            @search="handleSearch"
          />
        </div>

        <!-- 项目树形结构 -->
        <div class="project-tree" style="flex: 1; overflow-y: auto">
          <a-tree
            v-model:expandedKeys="expandedKeys"
            v-model:selectedKeys="selectedKeys"
            :tree-data="displayTreeData"
            :field-names="{ children: 'children', title: 'title', key: 'key' }"
            @select="onSelect"
          >
            <template #title="{ title }">
              <span>{{ title }}</span>
            </template>
          </a-tree>
        </div>
      </a-layout-sider>
      <a-layout-content
        style="
          background: #fff;
          padding: 10px;
          border-radius: 8px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
          height: 100%;
          overflow-y: auto;
          display: flex;
          align-items: center;
          justify-content: center;
        "
      >
        <!-- 右侧内容显示区域 -->
        <div
          v-if="selectedContent"
          class="selected-content"
          style="width: 100%; height: 100%; overflow-y: auto; padding: 16px"
        >
          <!-- 项目详情区域已删除 -->

          <!-- 统计数据 -->
          <a-card title="统计数据" style="margin-bottom: 16px">
            <a-spin v-if="statsLoading" />
            <div v-else>
              <div class="stats-grid">
                <div class="stat-item">
                  <div class="stat-label">子项目数量</div>
                  <div class="stat-value">
                    {{ statisticsData?.subProjectCount ?? 0 }}
                  </div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">应收合同数</div>
                  <div class="stat-value">
                    {{ statisticsData?.receivableContractsCount ?? 0 }}
                  </div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">应收合同总额</div>
                  <div class="stat-value">
                    {{ statisticsData?.receivableTotal ?? 0 }}
                  </div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">销售合同数</div>
                  <div class="stat-value">
                    {{ statisticsData?.salesContractsCount ?? 0 }}
                  </div>
                </div>
                <div class="stat-item">
                  <div class="stat-label">销售合同总额</div>
                  <div class="stat-value">
                    {{ statisticsData?.salesTotal ?? 0 }}
                  </div>
                </div>
              </div>
            </div>
          </a-card>

          <a-card title="合同信息" style="margin-bottom: 16px">
            <a-spin v-if="statsLoading" />
            <div v-else>
              <a-table
                v-if="
                  selectedContent.backendContracts &&
                  selectedContent.backendContracts.length > 0
                "
                :columns="oaSalesContractColumns"
                :data-source="selectedContent.backendContracts"
                :pagination="false"
                size="small"
                :scroll="{ x: 'max-content' }"
                :expand-row-by-click="true"
                :row-key="
                  (record) => record.xshth || record.nccdjh || record.id
                "
              >
                <template #expandedRowRender="{ record }">
                  <a-descriptions size="small" bordered :column="3">
                    <a-descriptions-item
                      v-for="(val, key) in record"
                      :key="key"
                      :label="getContractFieldLabel(key)"
                    >
                      {{ formatCellValue(val) }}
                    </a-descriptions-item>
                  </a-descriptions>
                </template>
              </a-table>
              <a-empty v-else description="暂无合同信息" />
            </div>
          </a-card>

          <!-- 上级项目信息 -->
          <a-card
            v-if="selectedContent.parentProject"
            title="上级项目"
            style="margin-bottom: 16px"
          >
            <div class="detail-grid">
              <div class="detail-item">
                <span class="label">项目名称</span>
                <span class="value">{{
                  selectedContent.parentProject.name
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">项目编号</span>
                <span class="value">{{
                  selectedContent.parentProject.project_number
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">项目状态：</span>
                <span class="value">{{
                  selectedContent.parentProject.status
                }}</span>
              </div>
            </div>
          </a-card>

          <!-- 应收合同信息 -->
          <a-card
            v-if="
              selectedContent.receivableContracts &&
              selectedContent.receivableContracts.length > 0
            "
            title="应收合同"
            style="margin-bottom: 16px"
          >
            <a-table
              :columns="contractColumns"
              :data-source="selectedContent.receivableContracts"
              :pagination="false"
              size="small"
            />
          </a-card>

          <!-- 销售合同信息 -->
          <a-card
            v-if="
              selectedContent.salesContracts &&
              selectedContent.salesContracts.length > 0
            "
            title="销售合同"
            style="margin-bottom: 16px"
          >
            <a-table
              :columns="salesContractColumns"
              :data-source="selectedContent.salesContracts"
              :pagination="false"
              size="small"
            />
          </a-card>

          <!-- 合同账款信息 -->
          <a-card
            v-if="selectedContent.contractPayment"
            title="合同账款信息"
            style="margin-bottom: 16px"
          >
            <div class="detail-grid">
              <div class="detail-item">
                <span class="label">项目名称</span>
                <span class="value">{{
                  selectedContent.contractPayment.projectName || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">项目编号</span>
                <span class="value">{{
                  selectedContent.contractPayment.projectNumber || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">合计金额</span>
                <span class="value">{{
                  selectedContent.contractPayment.totalAmount || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">人民币合同金额：</span>
                <span class="value">{{
                  selectedContent.contractPayment.rmbContractAmount || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">本币合同金额</span>
                <span class="value">{{
                  selectedContent.contractPayment.localContractAmount || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">交易数量</span>
                <span class="value">{{
                  selectedContent.contractPayment.transactionQuantity || "-"
                }}</span>
              </div>
              <div class="detail-item">
                <span class="label">交易主数量：</span>
                <span class="value">{{
                  selectedContent.contractPayment.mainTransactionQuantity || "-"
                }}</span>
              </div>
            </div>

            <!-- 合同账款明细表格 -->
            <a-table
              v-if="
                selectedContent.contractPayment.details &&
                selectedContent.contractPayment.details.length > 0
              "
              :columns="contractPaymentColumns"
              :data-source="selectedContent.contractPayment.details"
              :pagination="false"
              size="small"
              style="margin-top: 16px"
              :row-key="(record) => record.id"
            />
          </a-card>
        </div>
        <a-empty v-else description="请从左侧选择一个项目以查看详情" />
      </a-layout-content>
    </a-layout>

    <!-- 创建销售项目绑定弹窗 -->
    <a-modal
      v-model:open="isModalVisible"
      title="创建项目引用关系"
      width="800px"
      @ok="handleOk"
      @cancel="handleCancel"
    >
      <div class="project-selection-form">
        <!-- 第一个项目选择 -->
        <div class="selection-row">
          <a-input
            v-model:value="formState.firstProject"
            placeholder="请选择上级项目"
            readonly
            class="project-input"
          />
          <a-button
            type="default"
            @click="selectFirstProject"
            class="select-btn"
          >
            选择
          </a-button>
        </div>

        <!-- 第二个项目选择 -->
        <div class="selection-row">
          <a-input
            v-model:value="formState.secondProject"
            placeholder="请选择OA相关项目"
            readonly
            class="project-input"
          />
          <a-button
            type="default"
            @click="selectSecondProject"
            class="select-btn"
          >
            选择
          </a-button>
        </div>
      </div>

      <template #footer>
        <a-button @click="handleCancel">取消</a-button>
        <a-button type="primary" @click="handleOk">确定</a-button>
      </template>
    </a-modal>

    <!-- 选择上级项目弹窗 -->
    <a-modal
      v-model:open="isFirstProjectSelectVisible"
      title="选择上级项目"
      width="1000px"
      @ok="confirmFirstProject"
      @cancel="cancelFirstProject"
    >
      <!-- 搜索区域 -->
      <div class="search-section">
        <a-input
          v-model:value="projectSearchText"
          placeholder="搜索"
          style="width: 300px"
          @change="handleProjectSearch"
        >
          <template #suffix>
            <search-outlined />
          </template>
        </a-input>
      </div>

      <!-- 项目列表表格 -->
      <a-table
        :columns="projectColumns"
        :data-source="projectList"
        :pagination="{
          ...projectPagination,
          onChange: handleProjectPageChange,
          onShowSizeChange: handleProjectPageChange,
        }"
        :row-selection="{
          type: 'radio',
          selectedRowKeys: selectedProjectKeys,
          onChange: onProjectRowSelect,
        }"
        :scroll="{ y: 300 }"
        size="small"
      >
      </a-table>

      <template #footer>
        <a-button @click="cancelFirstProject">取消</a-button>
        <a-button type="primary" @click="confirmFirstProject">确定</a-button>
      </template>
    </a-modal>

    <!-- 选择OA项目弹窗 -->
    <a-modal
      v-model:open="isSecondProjectSelectVisible"
      title="选择OA项目"
      width="1000px"
      @ok="confirmSecondProject"
      @cancel="cancelSecondProject"
    >
      <!-- 搜索区域 -->
      <div class="search-section">
        <a-input
          v-model:value="oaProjectSearchText"
          placeholder="搜索"
          style="width: 300px"
          @change="handleOAProjectSearch"
        >
          <template #suffix>
            <search-outlined />
          </template>
        </a-input>
      </div>

      <!-- OA项目列表表格 -->
      <a-table
        :columns="oaProjectColumns"
        :data-source="oaProjectList"
        :pagination="{
          ...oaProjectPagination,
          onChange: handleOAProjectPageChange,
          onShowSizeChange: handleOAProjectPageChange,
        }"
        :row-selection="{
          type: 'radio',
          selectedRowKeys: selectedOAProjectKeys,
          onChange: onOAProjectRowSelect,
        }"
        :scroll="{ y: 300 }"
        size="small"
      >
      </a-table>

      <template #footer>
        <a-button @click="cancelSecondProject">取消</a-button>
        <a-button type="primary" @click="confirmSecondProject">确定</a-button>
      </template>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from "vue";
import {
  PlusOutlined,
  ExportOutlined,
  FolderOutlined,
  FolderOpenOutlined,
  FileTextOutlined,
  SearchOutlined,
} from "@ant-design/icons-vue";
import { message } from "ant-design-vue";
import {
  createProjectBinding,
  getProjectDetail,
  getSubProjects,
  getParentProject,
  searchSalesProjectParent,
  searchSalesProjectOA,
  getProjectBindingData,
} from "@/api/project";
import {
  getOAReceivableContracts,
  // getContractDetail,
  // addContract,
  // updateContract,
  // deleteContract,
} from "@/api/project";
import { useUserStore } from "@/stores/user";

const userStore = useUserStore();

// 响应式数据
const searchText = ref("");
const expandedKeys = ref([]); // 默认折叠所有节点
const loading = ref(false); // 加载状态

const selectedKeys = ref([]);
const isModalVisible = ref(false);
const formRef = ref();
const selectedContent = ref(null);
// 统计数据
const statisticsData = ref(null);
const statsLoading = ref(false);
const statsError = ref(null);

const contractFieldLabelMap = {
  xshth: "销售合同号",
  xshtmc: "合同名称",
  xshtgjxmmc: "归集项目名称",
  xshtgjxmbh: "归集项目编号",
  khmc: "客户名称",
  khnccbm: "客户NCC编码",
  ywy: "业务员",
  ywyszbmnccbm: "业务员所属部门NCC编码",
  ywyszbmnccbm: "业务员所属部门NCC编码",
  qyrq: "签约日期",
  ywjz: "业务结转",
  djjz: "单据结转",
  hjzsl: "合计主数量",
  hjfsl: "合计辅数量",
  rmbhtjehs: "人民币含税金额",
  rmbhtjebhs: "人民币不含税金额",
  bbhtjehs: "本币含税金额",
  bbhtjebhs: "本币不含税金额",
  sfsl: "实发数量",
  sfzsl: "实发主数量",
  gg: "规格",
  xh: "型号",
  kxmc: "款项名称",
  fkbl: "付款比例",
  bbdjhs: "本币单价含税",
  bbdjbhs: "本币单价不含税",
  rmbdjhs: "人民币单价含税",
  rmbdjbhs: "人民币单价不含税",
  id: "ID",
};

const getContractFieldLabel = (key) => contractFieldLabelMap[key] || key;

const formatCellValue = (val) => {
  if (val === null || val === undefined) return "-";
  if (Array.isArray(val)) {
    const isCharArray =
      val.length > 1 &&
      val.every((v) => typeof v === "string" && v.length === 1);

    if (isCharArray) {
      return val.join("");
    }

    return val.map((v) => formatCellValue(v)).join(", ");
  }
  if (typeof val === "object") return JSON.stringify(val);
  return String(val);
};

// 项目选择相关数据
const isFirstProjectSelectVisible = ref(false);
const projectSearchText = ref("");
const selectedProjectKeys = ref([]);
const selectedProjectData = ref(null);

// OA项目选择相关数据
const isSecondProjectSelectVisible = ref(false);
const oaProjectSearchText = ref("");
const selectedOAProjectKeys = ref([]);
const selectedOAProjectData = ref(null);

// 表单数据
const formState = reactive({
  firstProject: "",
  secondProject: "",
});

// 表单验证规则
const rules = {
  firstProject: [
    { required: true, message: "请选择上级项目", trigger: "change" },
  ],
  secondProject: [
    { required: true, message: "请选择OA相关项目", trigger: "change" },
  ],
};

// 项目列表数据
const projectList = ref([]);

// 项目表格列定义
const projectColumns = [
  {
    title: "项目名称",
    dataIndex: "projectName",
    key: "projectName",
    width: 120,
  },
  {
    title: "项目编号",
    dataIndex: "projectNumber",
    key: "projectNumber",
    width: 120,
  },
  {
    title: "项目状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
  {
    title: "所属部门",
    dataIndex: "department",
    key: "department",
    width: 100,
  },
  {
    title: "项目类型",
    dataIndex: "projectType",
    key: "projectType",
    width: 100,
  },
  {
    title: "创建人",
    dataIndex: "creator",
    key: "creator",
    width: 80,
  },
  {
    title: "创建时间",
    dataIndex: "createTime",
    key: "createTime",
    width: 150,
  },
];

// OA项目列表数据
const oaProjectList = ref([
  {
    key: "1",
    projectName: "江西弋日新能源10MW分布式光伏组件采购项目",
    projectNumber: "FYXM202503190001",
    department: "51",
    creator: "680",
    createTime: "2025-03-20",
  },
  {
    key: "2",
    projectName: "江西弋日新能源10MW分布式光伏组件采购项目",
    projectNumber: "FYXM202503190001",
    department: "51",
    creator: "680",
    createTime: "2025-03-20",
  },
]);

// OA项目表格列定义
const oaProjectColumns = [
  {
    title: "项目名称",
    dataIndex: "projectName",
    key: "projectName",
    width: 200,
  },
  {
    title: "项目编号",
    dataIndex: "projectNumber",
    key: "projectNumber",
    width: 150,
  },
  {
    title: "所属部门",
    dataIndex: "department",
    key: "department",
    width: 100,
  },
  {
    title: "创建人",
    dataIndex: "creator",
    key: "creator",
    width: 80,
  },
  {
    title: "创建时间",
    dataIndex: "createTime",
    key: "createTime",
    width: 120,
  },
];

// 项目分页配置
const projectPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 100,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// OA项目分页配置
const oaProjectPagination = reactive({
  current: 1,
  pageSize: 10,
  // 初始化为 0，避免一开始就显示“共 50 条、5 页”
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// 应收合同表格列配置
const contractColumns = [
  {
    title: "合同编号",
    dataIndex: "contract_number",
    key: "contract_number",
  },
  {
    title: "合同名称",
    dataIndex: "contract_name",
    key: "contract_name",
  },
  {
    title: "合同金额",
    dataIndex: "contract_amount",
    key: "contract_amount",
  },
  {
    title: "签订日期",
    dataIndex: "sign_date",
    key: "sign_date",
  },
  {
    title: "合同状态",
    dataIndex: "status",
    key: "status",
  },
];

const oaSalesContractColumns = [
  {
    title: "销售合同号",
    dataIndex: "xshth",
    key: "xshth",
  },
  {
    title: "合同名称",
    dataIndex: "xshtmc",
    key: "xshtmc",
  },
  {
    title: "客户名称",
    dataIndex: "khmc",
    key: "khmc",
  },
  {
    title: "业务员",
    dataIndex: "ywy",
    key: "ywy",
  },
  {
    title: "签约日期",
    dataIndex: "qyrq",
    key: "qyrq",
  },
  {
    title: "人民币含税金额",
    dataIndex: "rmbhtjehs",
    key: "rmbhtjehs",
  },
  {
    title: "实发数量",
    dataIndex: "sfsl",
    key: "sfsl",
  },
  {
    title: "实发主数量",
    dataIndex: "sfzsl",
    key: "sfzsl",
  },
];

// 销售合同表格列配置
const salesContractColumns = [
  {
    title: "合同编号",
    dataIndex: "contract_number",
    key: "contract_number",
  },
  {
    title: "合同名称",
    dataIndex: "contract_name",
    key: "contract_name",
  },
  {
    title: "客户名称",
    dataIndex: "customer_name",
    key: "customer_name",
  },
  {
    title: "合同金额",
    dataIndex: "contract_amount",
    key: "contract_amount",
  },
  {
    title: "签订日期",
    dataIndex: "sign_date",
    key: "sign_date",
  },
  {
    title: "合同状态",
    dataIndex: "status",
    key: "status",
  },
];

// 合同账款明细表格列配置
const contractPaymentColumns = [
  {
    title: "销售合同号",
    dataIndex: "contractCode",
    key: "contractCode",
  },
  {
    title: "销售合同名称",
    dataIndex: "contractName",
    key: "contractName",
  },
  {
    title: "客户名称",
    dataIndex: "customerName",
    key: "customerName",
  },
  {
    title: "业务员",
    dataIndex: "salesPerson",
    key: "salesPerson",
  },
  {
    title: "规格",
    dataIndex: "specification",
    key: "specification",
  },
  {
    title: "型号",
    dataIndex: "model",
    key: "model",
  },
];

// 树形数据：销售项目绑定关系
// 结构：销售项目管理（根） -> 上级项目 -> OA 项目
const treeData = ref([
  {
    title: "销售项目管理",
    key: "sales-root",
    children: [],
  },
]);

const displayTreeData = ref(treeData.value);
let searchDebounceTimer = null;
const expandedKeysSnapshot = ref(null);

const filterTreeData = (nodes, query) => {
  const q = String(query || "")
    .trim()
    .toLowerCase();
  if (!q) {
    return { filtered: nodes, expanded: [] };
  }

  const expanded = [];

  const walk = (list) => {
    const result = [];
    for (const node of list || []) {
      const title = String(node?.title ?? "");
      const children = Array.isArray(node?.children) ? node.children : [];
      const matched = title.toLowerCase().includes(q);

      const filteredChildren = walk(children);
      if (matched || filteredChildren.length > 0) {
        if (filteredChildren.length > 0 && node?.key) {
          expanded.push(node.key);
        }
        result.push({
          ...node,
          children: filteredChildren,
        });
      }
    }
    return result;
  };

  return { filtered: walk(nodes), expanded };
};

const applyTreeFilter = (value, prevValue) => {
  const currentQuery = String(value || "").trim();
  const prevQuery = String(prevValue || "").trim();
  const isEnteringSearch = !prevQuery && !!currentQuery;
  const isLeavingSearch = !!prevQuery && !currentQuery;

  if (isEnteringSearch) {
    expandedKeysSnapshot.value = [...expandedKeys.value];
  }

  const { filtered, expanded } = filterTreeData(treeData.value, value);
  displayTreeData.value = filtered;
  if (currentQuery) {
    expandedKeys.value = Array.from(new Set(expanded));
  } else if (isLeavingSearch && expandedKeysSnapshot.value) {
    expandedKeys.value = expandedKeysSnapshot.value;
    expandedKeysSnapshot.value = null;
  }
};

const handleSearch = (value) => {
  searchText.value = value;
};

watch(
  [searchText, treeData],
  ([newSearchText], [oldSearchText]) => {
    if (searchDebounceTimer) {
      clearTimeout(searchDebounceTimer);
    }
    searchDebounceTimer = setTimeout(() => {
      applyTreeFilter(newSearchText, oldSearchText);
    }, 200);
  },
  { immediate: true }
);

/**
 * 从后端加载历史项目绑定关系并构建树形数据
 * 后端 xmbddata 接口已经按「本地项目 -> 子项目(=OA项目)」返回树状结构：
 * [
 *   { xmname, xmnumber, children: [ { xmname, xmnumber, ... }, ... ] },
 *   ...
 * ]
 */
const loadBindingTree = async () => {
  try {
    // data 参数代表 xmtype，1=销售项目，2=采购项目
    const response = await getProjectBindingData({ data: 1 });

    // xmbddata 直接返回数组
    const rawList = Array.isArray(response)
      ? response
      : Array.isArray(response?.data)
      ? response.data
      : [];

    const rootNode = {
      title: "销售项目管理",
      key: "sales-root",
      children: (rawList || []).map((proj, index) => ({
        title: proj.xmname || `项目${index + 1}`,
        key: proj.xmnumber || `proj-${index}`,
        children: (proj.children || []).map((child, cIndex) => ({
          title: child.xmname || `子项目${cIndex + 1}`,
          key: child.xmnumber || `child-${index}-${cIndex}`,
        })),
      })),
    };

    treeData.value = [rootNode];
  } catch (error) {
    console.error("加载绑定关系树失败:", error);
    message.error("加载项目绑定关系失败");
  }
};

/**
 * 处理树节点选择
 */
const onSelect = (selectedKeysValue, e) => {
  if (selectedKeysValue.length > 0) {
    const nodeKey = selectedKeysValue[0];

    // 合同账款信息模拟数据
    const contractPaymentData = {
      "0-0-1": {
        projectName: "江西弋日新能源10MW分布式光伏组件采购项目",
        projectNumber: "FYXM202503190001",
        totalAmount: "61860.0000",
        rmbContractAmount: "41227.20",
        localContractAmount: "36484.25",
        transactionQuantity: "61860",
        mainTransactionQuantity: "107",
        details: [
          {
            id: "1",
            contractCode: "2025YLD10059",
            contractName: "电科核合同—河北宏泰电子子技术有限公司",
            customerName: "河北宏泰电子子技术有限公司",
            salesPerson: "2488",
            specification: "434",
            model: "YL580CF72 e/2",
          },
          {
            id: "2",
            contractCode: "2025YLD10105",
            contractName: "电科核合同—上海晓电光电科技有限公司",
            customerName: "上海晓电光电科技有限公司",
            salesPerson: "4218",
            specification: "434",
            model: "YL55SD-49e 1500V 1/2",
          },
        ],
      },
    };

    selectedContent.value = {
      title: e.selectedNodes[0].title,
      key: nodeKey,
      id: nodeKey,
      detail: {
        project_number:
          nodeKey === "0-0-1" ? "FYXM202503190001" : `PRJ-${nodeKey}`,
        department: "销售部",
        project_type: "销售项目",
        creator: "张三",
        description: "这是一个示例项目描述，详细说明了项目的背景、目标和范围。",
      },
      // 添加合同账款信息（仅对特定项目）
      contractPayment: contractPaymentData[nodeKey] || null,
      backendContracts: [],
    };
    // 触发加载统计数据（异步，不阻塞界面）
    fetchStatistics(nodeKey);
  } else {
    selectedContent.value = null;
  }
};

const normalizeProjectKey = (projectKey) => {
  if (typeof projectKey !== "string") return projectKey;
  if (projectKey.startsWith("oa-")) return projectKey.slice(3);
  if (projectKey.startsWith("parent-")) return projectKey.slice(7);
  return projectKey;
};

/**
 * 获取并计算项目相关的统计数据（子项目数、应收/销售合同数及金额）
 * 尽量复用已有 API：getOAReceivableContracts、searchReceivableContracts、getSubProjects
 */
const fetchStatistics = async (projectKey) => {
  statsLoading.value = true;
  statsError.value = null;
  try {
    const normalizedKey = normalizeProjectKey(projectKey);
    const [contractsResp, directSubProjectsResp] = await Promise.all([
      getOAReceivableContracts({ xmbh: normalizedKey }).catch(() => null),
      getSubProjects({ data: normalizedKey }).catch(() => []),
    ]);

    const contractsList = Array.isArray(contractsResp?.data)
      ? contractsResp.data
      : [];

    const totalAmount = Number(contractsResp?.sum_dict?.rmbhtjehs || 0) || 0;

    let directSubProjects = [];
    if (
      directSubProjectsResp &&
      directSubProjectsResp.code === 200 &&
      Array.isArray(directSubProjectsResp.data)
    ) {
      directSubProjects = directSubProjectsResp.data;
    } else if (Array.isArray(directSubProjectsResp)) {
      directSubProjects = directSubProjectsResp;
    } else if (Array.isArray(directSubProjectsResp?.data)) {
      directSubProjects = directSubProjectsResp.data;
    }

    const uniqueDirectSubProjects = [];
    const directSeen = new Set();
    for (let i = 0; i < directSubProjects.length; i++) {
      const sp = directSubProjects[i];
      const keyCandidate = sp?.mxmbh ?? sp?.mxmid ?? sp?.id;
      const uniqueKey =
        keyCandidate !== null && keyCandidate !== undefined
          ? String(keyCandidate)
          : `${normalizedKey}-${i}`;

      if (!directSeen.has(uniqueKey)) {
        directSeen.add(uniqueKey);
        uniqueDirectSubProjects.push(sp);
      }
    }

    if (selectedContent.value?.key === projectKey) {
      selectedContent.value = {
        ...selectedContent.value,
        backendContracts: contractsList,
      };
    }

    statisticsData.value = {
      subProjectCount: uniqueDirectSubProjects.length,
      receivableContractsCount: contractsList.length,
      receivableTotal: totalAmount,
      salesContractsCount: contractsList.length,
      salesTotal: totalAmount,
      lastUpdated: new Date(),
    };
  } catch (error) {
    statsError.value = "加载统计失败";
    statisticsData.value = null;
  } finally {
    statsLoading.value = false;
  }
};

/**
 * 选择第一个项目
 */
const selectFirstProject = () => {
  isFirstProjectSelectVisible.value = true;
};

/**
 * 处理项目搜索
 */
const handleProjectSearch = async () => {
  try {
    loading.value = true;
    // 调用销售项目上级搜索API，获取xmtype=1的项目数据
    const response = await searchSalesProjectParent(projectPagination.current, {
      data: projectSearchText.value || "",
    });

    if (response && response.results) {
      // 将后端数据转换为前端需要的格式，同时保留原始数据以便绑定接口使用
      projectList.value = response.results.map((item, index) => ({
        key: item.id || index,
        projectName: item.xmname,
        projectNumber: item.xmnumber,
        status: item.xmstatus,
        department: item.ssbm,
        projectType: item.xmtype === "1" ? "销售项目" : "其他项目",
        creator: item.cjr,
        createTime: item.create_time,
        id: item.id,
        sjxmnumber: item.sjxmnumber,
        _raw: item,
      }));

      // 更新分页信息
      Object.assign(projectPagination, {
        current: response.current_page,
        total: response.total,
        pageSize: 20,
      });
    } else {
      projectList.value = [];
    }
  } catch (error) {
    message.error("搜索项目失败，请重试");
    projectList.value = [];
  } finally {
    loading.value = false;
  }
};

/**
 * 项目行选择
 */
const onProjectRowSelect = (selectedRowKeys, selectedRows) => {
  selectedProjectKeys.value = selectedRowKeys;
  selectedProjectData.value = selectedRows[0] || null;
};

/**
 * 确认选择项目
 */
const confirmFirstProject = () => {
  if (selectedProjectData.value) {
    formState.firstProject = selectedProjectData.value.projectName;
    message.success("已选择上级项目");
  } else {
    message.warning("请选择一个项目");
    return;
  }
  isFirstProjectSelectVisible.value = false;
  selectedProjectKeys.value = [];
  selectedProjectData.value = null;
};

/**
 * 取消选择项目
 */
const cancelFirstProject = () => {
  isFirstProjectSelectVisible.value = false;
  selectedProjectKeys.value = [];
  selectedProjectData.value = null;
  projectSearchText.value = "";
};

/**
 * 选择第二个项目
 */
const selectSecondProject = () => {
  isSecondProjectSelectVisible.value = true;
};

/**
 * 处理OA项目搜索
 */
const handleOAProjectSearch = async () => {
  // 搜索时重置到第一页并从后端重新加载
  oaProjectPagination.current = 1;
  await loadOAProjectList();
};

/**
 * 处理 OA 项目分页变化
 */
const handleOAProjectPageChange = (page, pageSize) => {
  oaProjectPagination.current = page;
  oaProjectPagination.pageSize = pageSize;
  loadOAProjectList();
};

/**
 * OA项目行选择
 */
const onOAProjectRowSelect = (selectedRowKeys, selectedRows) => {
  selectedOAProjectKeys.value = selectedRowKeys;
  selectedOAProjectData.value = selectedRows[0] || null;
};

/**
 * 确认选择OA项目
 */
const confirmSecondProject = () => {
  if (selectedOAProjectData.value) {
    formState.secondProject = selectedOAProjectData.value.projectName;
    message.success("已选择OA相关项目");
  } else {
    message.warning("请选择一个项目");
    return;
  }
  isSecondProjectSelectVisible.value = false;
  selectedOAProjectKeys.value = [];
  selectedOAProjectData.value = null;
};

/**
 * 取消选择OA项目
 */
const cancelSecondProject = () => {
  isSecondProjectSelectVisible.value = false;
  selectedOAProjectKeys.value = [];
  selectedOAProjectData.value = null;
  oaProjectSearchText.value = "";
};

/**
 * 创建销售项目绑定
 */
const createSalesProject = () => {
  isModalVisible.value = true;
};

/**
 * 导出数据
 */
const exportData = () => {
  message.info("导出功能开发中...");
};

/**
 * 处理弹窗确认
 */
const handleOk = async () => {
  if (!formState.firstProject || !formState.secondProject) {
    message.warning("请选择项目后再确定");
    return;
  }

  try {
    // 后端 xm_binding 视图期望的结构：{ sjzxm: {...}, oazxm: {...} }
    const sjzxm = {
      // 使用原始数据中的 sjxmnumber，没有则退回项目编号
      sjxmnumber:
        selectedProjectData.value?._raw?.sjxmnumber ||
        selectedProjectData.value?.sjxmnumber ||
        selectedProjectData.value?.projectNumber,
    };

    const oazxm = selectedOAProjectData.value || {};

    const payload = { sjzxm, oazxm };

    const response = await createProjectBinding(payload);

    if (response.success) {
      message.success("项目引用关系创建成功！");
      // 本地更新左侧树形菜单，避免重新进入页面才能看到
      addBindingToTree(bindingData);
      isModalVisible.value = false;
      resetForm();
    } else {
      message.error(response.message || "创建关系失败");
    }
  } catch (error) {
    if (error.response?.data?.message) {
      message.error(error.response.data.message);
    } else {
      message.error("创建关系失败，请稍后再试");
    }
  }
};

/**
 * 处理弹窗取消
 */
const handleCancel = () => {
  isModalVisible.value = false;
  resetForm();
};

/**
 * 重置表单
 */
const resetForm = () => {
  formState.firstProject = "";
  formState.secondProject = "";
};

/**
 * 根据绑定结果更新左侧树形菜单
 * 结构：销售项目管理（根） -> 上级项目 -> OA项目
 */
const addBindingToTree = (bindingData) => {
  if (!bindingData?.parent_project_name || !bindingData?.oa_project_name) {
    return;
  }

  // 确保根节点存在
  if (!Array.isArray(treeData.value) || treeData.value.length === 0) {
    treeData.value = [
      {
        title: "销售项目管理",
        key: "sales-root",
        children: [],
      },
    ];
  }

  const rootNode = treeData.value[0];
  if (!rootNode.children) {
    rootNode.children = [];
  }

  // 查找或创建上级项目节点
  let parentNode = rootNode.children.find(
    (node) => node.title === bindingData.parent_project_name
  );

  if (!parentNode) {
    parentNode = {
      title: bindingData.parent_project_name,
      key: `parent-${bindingData.parent_project || Date.now()}`,
      children: [],
    };
    rootNode.children.push(parentNode);
  }

  if (!Array.isArray(parentNode.children)) {
    parentNode.children = [];
  }

  // 在上级项目下添加一个 OA 项目节点
  parentNode.children.push({
    title: bindingData.oa_project_name,
    key: `oa-${bindingData.oa_project || Date.now()}`,
  });

  // 触发响应式更新
  treeData.value = [...treeData.value];
};

/**
 * 查看项目详情
 */
const viewProjectDetail = async (projectId) => {
  try {
    const response = await getProjectDetail(projectId);
    if (response.success) {
      selectedContent.value = {
        ...selectedContent.value,
        detail: response.data,
      };
      message.success("项目详情加载成功");
    } else {
      message.error(response.message || "获取项目详情失败");
    }
  } catch (error) {
    message.error("获取项目详情失败，请稍后再试");
  }
};

/**
 * 获取上级项目信息
 */
const getParentProjectHandler = async (projectId) => {
  try {
    const response = await getParentProject(projectId);
    if (response.success) {
      selectedContent.value = {
        ...selectedContent.value,
        parentProject: response.data,
      };
      message.success("上级项目信息加载成功");
    } else {
      message.error(response.message || "获取上级项目信息失败");
    }
  } catch (error) {
    message.error("获取上级项目信息失败，请稍后再试");
  }
};

/**
 * 查询应收合同
 */
const queryReceivableContracts = async (projectId) => {
  try {
    const response = await getOAReceivableContracts({ xmbh: projectId });
    if (response?.status) {
      selectedContent.value = {
        ...selectedContent.value,
        receivableContracts: Array.isArray(response.data) ? response.data : [],
      };
      message.success("应收合同加载成功");
    } else {
      message.error(response?.msg || "获取应收合同失败");
    }
  } catch (error) {
    message.error("获取应收合同失败，请稍后再试");
  }
};

/**
 * 查询销售合同
 */
const querySalesContracts = async (projectId) => {
  try {
    const response = await getOAReceivableContracts({ xmbh: projectId });
    if (response?.status) {
      selectedContent.value = {
        ...selectedContent.value,
        salesContracts: Array.isArray(response.data) ? response.data : [],
      };
      message.success("销售合同加载成功");
    } else {
      message.error(response?.msg || "获取销售合同失败");
    }
  } catch (error) {
    message.error("获取销售合同失败，请稍后再试");
  }
};

/**
 * 加载项目列表
 */
const loadProjectList = async () => {
  try {
    loading.value = true;
    // 使用销售项目上级搜索API，获取xmtype=1的项目数据
    const response = await searchSalesProjectParent(projectPagination.current, {
      data: projectSearchText.value || "",
    });

    if (response && response.results) {
      // 将后端数据转换为前端需要的格式
      projectList.value = response.results.map((item, index) => ({
        key: item.id || index,
        projectName: item.xmname,
        projectNumber: item.xmnumber,
        status: item.xmstatus,
        department: item.ssbm,
        projectType: item.xmtype === "1" ? "销售项目" : "其他项目",
        creator: item.cjr,
        createTime: item.create_time,
        id: item.id,
      }));

      // 更新分页信息
      Object.assign(projectPagination, {
        current: response.current_page,
        total: response.total,
        pageSize: 20,
      });
    } else {
      projectList.value = [];
    }
  } catch (error) {
    message.error("加载项目列表失败");
    projectList.value = [];
  } finally {
    loading.value = false;
  }
};

/**
 * 加载OA项目列表
 */
const loadOAProjectList = async () => {
  try {
    // 调用“销售项目OA搜索”接口：/xsxmoaserach/{page}/
    const response = await searchSalesProjectOA(oaProjectPagination.current, {
      data: oaProjectSearchText.value || "",
    });

    // 根据接口文档，返回结构示例：
    // {
    //   "data": [ { "id": 1, "mxmmc": "OA项目名称", "mxmbh": "OA001", "tbbm": "申报部门", "cjr": "创建人", "modedatacreatedate": "2024-01-01" } ],
    //   "total_count": 100,
    //   "total_pages": 10,
    //   "current_page": 1,
    //   "page_size": 10
    // }
    const rawList = Array.isArray(response?.data) ? response.data : [];

    // 将后端字段映射为表格列使用的字段，保证数据能正常显示
    oaProjectList.value = rawList.map((item, index) => ({
      key: item.id || index,
      projectName: item.mxmmc, // 项目名称
      projectNumber: item.mxmbh, // 项目编号
      department: item.tbbm, // 所属部门
      creator: item.cjr, // 创建人
      createTime: item.modedatacreatedate, // 创建时间
      _raw: item, // 保留原始数据，后续绑定时可用
    }));

    // 使用后端返回的分页信息，保证“共 X 条记录 / 第 Y 页”正确
    oaProjectPagination.current =
      response.current_page || oaProjectPagination.current;
    oaProjectPagination.pageSize =
      response.page_size || oaProjectPagination.pageSize;
    oaProjectPagination.total =
      typeof response.total_count === "number"
        ? response.total_count
        : oaProjectList.value.length;
  } catch (error) {
    message.error("加载OA项目列表失败");
  }
};

/**
 * 重置搜索条件
 */
const resetSearch = () => {
  searchText.value = "";
  projectSearchText.value = "";
  oaProjectSearchText.value = "";
  // 重新加载数据
  loadProjectList();
  loadOAProjectList();
  message.success("搜索条件已重置");
};

/**
 * 刷新数据
 */
const refreshData = async () => {
  try {
    await Promise.all([loadProjectList(), loadOAProjectList()]);
    message.success("数据刷新成功");
  } catch (error) {
    message.error("刷新数据失败，请稍后再试");
  }
};

/**
 * 组件挂载时的初始化操作
 */
onMounted(async () => {
  // 加载项目列表数据与OA项目列表
  await loadProjectList();
  await loadOAProjectList();
  // 加载历史绑定关系，构建左侧树形菜单
  await loadBindingTree();
});

/**
 * 处理项目列表分页变化
 */
const handleProjectPageChange = (page, pageSize) => {
  projectPagination.current = page;
  projectPagination.pageSize = pageSize;
  loadProjectList();
};
</script>

<style scoped>
.sales-project-binding {
  padding: 8px;
  background-color: #f0f2f5;
  height: calc(100vh - 120px); /* 调整为固定高度，避免滚动条 */
  overflow: hidden;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-area {
  margin-bottom: 20px;
}

.project-tree {
  background: none;
  padding: 20px;
  border-radius: 0;
  box-shadow: none;
}

/* 详情网格样式 */
.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px 24px;
  align-items: center;
  margin-bottom: 16px;
}

.detail-item {
  display: flex;
  align-items: center;
}

.detail-item.full-width {
  grid-column: 1 / -1;
  align-items: flex-start;
}

.detail-item .label {
  font-weight: 500;
  color: #666;
  min-width: 100px;
  margin-right: 8px;
}

.detail-item .value {
  color: #333;
  word-break: break-word;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* 调整Ant Design Vue组件的默认样式 */
.ant-btn {
  border-radius: 4px;
}

.ant-input-search .ant-input {
  border-radius: 4px;
}

.ant-tree {
  background: none;
}

.ant-modal-header {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 24px;
}

.ant-modal-title {
  font-size: 18px;
  font-weight: bold;
}

/* 项目选择表单样式 */
.project-selection-form {
  padding: 20px 0;
}

.selection-row {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  gap: 10px;
}

.project-input {
  flex: 1;
}

.select-btn {
  width: 80px;
}

.ant-modal-body {
  padding: 24px;
}

.ant-modal-footer {
  border-top: 1px solid #f0f0f0;
  padding: 10px 16px;
  text-align: right;
}

.ant-form-item-label > label {
  font-weight: bold;
}

/* 项目选择弹窗样式 */
.search-section {
  margin-bottom: 16px;
}

.select-btn {
  width: 80px;
}

.ant-table-tbody > tr.ant-table-row-selected > td {
  background-color: #e6f7ff;
}

/* 合同账款信息卡片样式 */
.ant-card-head-title {
  font-weight: 600;
  font-size: 16px;
}

.ant-table-small {
  margin-top: 12px;
}

.ant-table-thead > tr > th {
  background-color: #fafafa;
  font-weight: 600;
}

/* 统计面板样式 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}
.stat-item {
  background: #fafafa;
  padding: 12px;
  border-radius: 6px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}
.stat-label {
  color: #666;
  font-size: 12px;
}
.stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #1890ff;
  margin-top: 8px;
}
</style>
