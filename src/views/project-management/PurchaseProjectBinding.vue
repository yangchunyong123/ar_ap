<template>
  <div
    class="purchase-project-binding"
    style="height: calc(100vh - 120px); display: flex; flex-direction: column"
  >
    <div
      class="action-buttons mb-4"
      style="
        padding: 10px;
        background: #fff;
        border-radius: 8px;
        margin-bottom: 10px;
      "
    >
      <a-button type="primary" @click="createProject">
        <template #icon>
          <plus-outlined />
        </template>
        创建新项目
      </a-button>
      <a-button @click="createPurchaseProject" style="margin-left: 10px">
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
            placeholder="输入关键字进行过滤"
            style="width: 100%; margin-bottom: 8px"
            @search="handleSearch"
          />

        </div>

        <!-- 项目树形结构 -->
        <div class="project-tree" style="flex: 1; overflow-y: auto">
          <a-tree
            v-model:expandedKeys="expandedKeys"
            v-model:selectedKeys="selectedKeys"
            :tree-data="treeData"
            :field-names="{ children: 'children', title: 'title', key: 'key' }"
            @select="onTreeSelect"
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
          padding: 20px;
          border-radius: 8px;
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
          style="width: 100%; align-self: flex-start"
        >
          <div class="project-details-display">
            <a-card title="项目详情" style="margin-bottom: 16px">
              <p><strong>项目名称:</strong> {{ selectedContent.title }}</p>
              <p><strong>节点标识:</strong> {{ selectedContent.key }}</p>
              <div v-if="selectedContent.detail">
                <p v-if="selectedContent.detail.xmnumber">
                  <strong>项目编号:</strong>
                  {{ selectedContent.detail.xmnumber }}
                </p>
                <p v-if="selectedContent.detail.xmstatus">
                  <strong>项目状态</strong>
                  {{ selectedContent.detail.xmstatus }}
                </p>
                <p v-if="selectedContent.detail.ssbm">
                  <strong>所属部门</strong> {{ selectedContent.detail.ssbm }}
                </p>
                <p v-if="selectedContent.detail.xmtype">
                  <strong>项目类型:</strong> {{ selectedContent.detail.xmtype }}
                </p>
                <p v-if="selectedContent.detail.cjr">
                  <strong>创建人</strong> {{ selectedContent.detail.cjr }}
                </p>
                <p v-if="selectedContent.detail.xmgk">
                  <strong>项目概况:</strong> {{ selectedContent.detail.xmgk }}
                </p>
              </div>
              <div style="margin-top: 16px">
                <a-button
                  size="small"
                  @click="viewProjectDetail(selectedContent.key)"
                  style="margin-right: 8px"
                  >详情</a-button
                >
                <a-button
                  size="small"
                  @click="getSubProjectsHandler(selectedContent.key)"
                  style="margin-right: 8px"
                  >子项目</a-button
                >
                <a-button
                  size="small"
                  @click="getParentProjectHandler(selectedContent.key)"
                  >上级项目</a-button
                >
              </div>
            </a-card>

            <!-- 子项目信息 -->
            <a-card
              v-if="
                selectedContent.subProjects &&
                selectedContent.subProjects.length > 0
              "
              title="子项目"
              style="margin-bottom: 16px"
            >
              <a-table
                :columns="subProjectColumns"
                :data-source="selectedContent.subProjects"
                :pagination="false"
                size="small"
              />
            </a-card>

            <!-- 上级项目信息 -->
            <a-card
              v-if="selectedContent.parentProject"
              title="上级项目"
              style="margin-bottom: 16px"
            >
              <p>
                <strong>项目名称:</strong>
                {{ selectedContent.parentProject.xmname }}
              </p>
              <p>
                <strong>项目编号:</strong>
                {{ selectedContent.parentProject.xmnumber }}
              </p>
              <p>
                <strong>项目状态</strong>
                {{ selectedContent.parentProject.xmstatus }}
              </p>
            </a-card>

            <!-- 采购合同信息 -->
            <a-card
              v-if="
                selectedContent.contracts &&
                selectedContent.contracts.length > 0
              "
              title="采购合同"
              style="margin-bottom: 16px"
            >
              <a-table
                :columns="contractColumns"
                :data-source="selectedContent.contracts"
                :pagination="false"
                size="small"
              />
            </a-card>

            <!-- 应付合同信息 -->
            <a-card
              v-if="
                selectedContent.payableContracts &&
                selectedContent.payableContracts.length > 0
              "
              title="应付合同"
            >
              <a-table
                :columns="payableContractColumns"
                :data-source="selectedContent.payableContracts"
                :pagination="false"
                size="small"
              />
            </a-card>
          </div>
        </div>
        <a-empty v-else description="请从左侧选择一个项目以查看详情" />
      </a-layout-content>
    </a-layout>

    <!-- 创建新项目弹窗 -->
    <a-modal
      v-model:open="isCreateProjectModalVisible"
      title="创建新项目"
      width="600px"
      @ok="handleCreateProject"
      @cancel="handleCreateProjectCancel"
    >
      <a-form
        ref="createProjectFormRef"
        :model="createProjectForm"
        :rules="createProjectRules"
        layout="vertical"
      >
        <a-form-item label="项目名称" name="xmname">
          <a-input
            v-model:value="createProjectForm.xmname"
            placeholder="请输入项目名称"
          />
        </a-form-item>

        <a-form-item label="项目编号" name="xmnumber">
          <a-input
            v-model:value="createProjectForm.xmnumber"
            placeholder="请输入项目编号"
          />
        </a-form-item>

        <a-form-item label="项目状态" name="xmstatus">
          <a-select
            v-model:value="createProjectForm.xmstatus"
            placeholder="请选择项目状态"
          >
            <a-select-option value="进行中">进行中</a-select-option>
            <a-select-option value="计划中">计划中</a-select-option>
            <a-select-option value="已完成">已完成</a-select-option>
            <a-select-option value="暂停">暂停</a-select-option>
          </a-select>
        </a-form-item>

        <a-form-item label="所属部门" name="ssbm">
          <a-input
            v-model:value="createProjectForm.ssbm"
            placeholder="请输入所属部门"
          />
        </a-form-item>

        <a-form-item label="项目类型" name="xmtype">
          <a-select
            v-model:value="createProjectForm.xmtype"
            placeholder="请选择项目类型"
          >
            <a-select-option value="采购项目">采购项目</a-select-option>
            <a-select-option value="销售项目">销售项目</a-select-option>
            <a-select-option value="研发项目">研发项目</a-select-option>
            <a-select-option value="服务项目">服务项目</a-select-option>
          </a-select>
        </a-form-item>

        <a-form-item label="上级项目" name="sjxm">
          <a-input
            v-model:value="createProjectForm.sjxm"
            placeholder="请输入上级项目ID（可选）"
          />
        </a-form-item>

        <a-form-item label="上级项目名称" name="sjxmname">
          <a-input
            v-model:value="createProjectForm.sjxmname"
            placeholder="请输入上级项目名称（可选）"
          />
        </a-form-item>

        <a-form-item label="上级项目编号" name="sjxmnumber">
          <a-input
            v-model:value="createProjectForm.sjxmnumber"
            placeholder="请输入上级项目编号（可选）"
          />
        </a-form-item>

        <a-form-item label="项目概况" name="xmgk">
          <a-textarea
            v-model:value="createProjectForm.xmgk"
            placeholder="请输入项目概况"
            :rows="3"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 创建采购项目绑定弹窗 -->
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
      v-model:visible="isFirstProjectSelectVisible"
      title="选择上级项目"
      width="1000px"
      @ok="confirmFirstProject"
      @cancel="cancelFirstProject"
    >
      <!-- 搜索框 -->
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
        :pagination="projectPagination"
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
      v-model:visible="isSecondProjectSelectVisible"
      title="选择OA项目"
      width="1000px"
      @ok="confirmSecondProject"
      @cancel="cancelSecondProject"
    >
      <!-- 搜索框 -->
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
        :pagination="oaProjectPagination"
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
import { ref, reactive, onMounted } from "vue";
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
  addProject,
  getProjectList,
  getOAProject,
  createProjectBinding,
  exportProjectData,
  getProjectDetail,
  getSubProjects,
  getParentProject,
  updateProject,
  deleteProject,
} from "@/api/project";
import {
  getOAPurchaseContracts,
  searchPayableContracts,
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

const selectedKeys = ref([]);
const isModalVisible = ref(false);
const formRef = ref();
const selectedContent = ref(null);

// 创建项目相关数据
const isCreateProjectModalVisible = ref(false);
const createProjectFormRef = ref();
const createProjectForm = reactive({
  xmname: "",
  xmnumber: "",
  xmstatus: "",
  ssbm: "",
  xmtype: "",
  sjxm: "",
  sjxmname: "",
  sjxmnumber: "",
  xmgk: "",
  cjr: "", // 创建人将从用户store中获取
});

// 创建项目表单验证规则
const createProjectRules = {
  xmname: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
  xmnumber: [{ required: true, message: "请输入项目编号", trigger: "blur" }],
  xmstatus: [{ required: true, message: "请选择项目状态", trigger: "change" }],
  ssbm: [{ required: true, message: "请输入所属部门", trigger: "blur" }],
  xmtype: [{ required: true, message: "请选择项目类型", trigger: "change" }],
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

// 项目列表数据 - 采购项目相关
const projectList = ref([
  {
    key: "1",
    projectName: "测试采购项目",
    projectNumber: "XM202504071",
    projectCode: "44408944",
    status: "正常",
    department: "采购管理部",
    projectType: "采购项目",
    creator: "张三",
    createTime: "2025-04-07 14:44:35",
  },
]);

// 项目表格列配置
const projectColumns = [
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
    title: "项目代码",
    dataIndex: "projectCode",
    key: "projectCode",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
  {
    title: "部门",
    dataIndex: "department",
    key: "department",
    width: 120,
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

// 项目分页配置
const projectPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 100,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// OA项目列表数据
const oaProjectList = ref([
  {
    key: "1",
    projectName: "OA采购管理系统",
    projectNumber: "OA202504001",
    projectCode: "OA001",
    status: "进行中",
    department: "IT部门",
    projectType: "OA项目",
    creator: "李四",
    createTime: "2025-04-01 10:00:00",
  },
  {
    key: "2",
    projectName: "OA供应商管理系统",
    projectNumber: "OA202504002",
    projectCode: "OA002",
    status: "计划中",
    department: "IT部门",
    projectType: "OA项目",
    creator: "王五",
    createTime: "2025-04-02 11:30:00",
  },
]);

// OA项目表格列配置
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
    title: "项目代码",
    dataIndex: "projectCode",
    key: "projectCode",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
  {
    title: "部门",
    dataIndex: "department",
    key: "department",
    width: 120,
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

// OA项目分页配置
const oaProjectPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 50,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total, range) => `共 ${total} 条记录`,
});

// 子项目表格列配置
const subProjectColumns = [
  {
    title: "项目名称",
    dataIndex: "xmname",
    key: "xmname",
    width: 200,
  },
  {
    title: "项目编号",
    dataIndex: "xmnumber",
    key: "xmnumber",
    width: 150,
  },
  {
    title: "项目状态",
    dataIndex: "xmstatus",
    key: "xmstatus",
    width: 100,
  },
  {
    title: "所属部门",
    dataIndex: "ssbm",
    key: "ssbm",
    width: 120,
  },
  {
    title: "项目类型",
    dataIndex: "xmtype",
    key: "xmtype",
    width: 100,
  },
];

// 合同表格列配置
const contractColumns = [
  {
    title: "合同编号",
    dataIndex: "contractNumber",
    key: "contractNumber",
    width: 150,
  },
  {
    title: "合同名称",
    dataIndex: "contractName",
    key: "contractName",
    width: 200,
  },
  {
    title: "合同类型",
    dataIndex: "contractType",
    key: "contractType",
    width: 100,
  },
  {
    title: "合同金额",
    dataIndex: "contractAmount",
    key: "contractAmount",
    width: 120,
  },
  {
    title: "签订日期",
    dataIndex: "signDate",
    key: "signDate",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
];

// 应付合同表格列配置
const payableContractColumns = [
  {
    title: "合同编号",
    dataIndex: "contractNumber",
    key: "contractNumber",
    width: 150,
  },
  {
    title: "合同名称",
    dataIndex: "contractName",
    key: "contractName",
    width: 200,
  },
  {
    title: "供应商",
    dataIndex: "supplier",
    key: "supplier",
    width: 150,
  },
  {
    title: "合同金额",
    dataIndex: "contractAmount",
    key: "contractAmount",
    width: 120,
  },
  {
    title: "应付金额",
    dataIndex: "payableAmount",
    key: "payableAmount",
    width: 120,
  },
  {
    title: "状态",
    dataIndex: "status",
    key: "status",
    width: 80,
  },
];

// 树形数据 - 采购项目结构
const treeData = ref([
  {
    title: "采购项目管理",
    key: "purchase-root",
    children: [
      {
        title: "原材料采购",
        key: "material-purchase",
        children: [
          {
            title: "钢材采购项目",
            key: "steel-purchase",
          },
          {
            title: "电子元件采购",
            key: "electronic-purchase",
          },
        ],
      },
      {
        title: "设备采购",
        key: "equipment-purchase",
        children: [
          {
            title: "生产设备采购",
            key: "production-equipment",
          },
          {
            title: "办公设备采购",
            key: "office-equipment",
          },
        ],
      },
      {
        title: "服务采购",
        key: "service-purchase",
        children: [
          {
            title: "物流服务采购",
            key: "logistics-service",
          },
          {
            title: "维护服务采购",
            key: "maintenance-service",
          },
        ],
      },
    ],
  },
]);

/**
 * 处理搜索 - 前端树形结构过滤
 */
const handleSearch = () => {
  // 前端树形结构过滤，实时过滤树节点
  // 搜索逻辑在树组件中通过filterTreeNode属性实现
  // 这里可以添加额外的搜索处理逻辑
  if (searchText.value) {
    // 如果有搜索文本，可以展开所有匹配的节点
    // 树组件会自动过滤显示匹配的节点
  }
};

/**
 * 处理树形节点选择
 */
const onTreeSelect = (selectedKeys, e) => {
  if (selectedKeys.length > 0) {
    selectedContent.value = {
      title: e.selectedNodes[0].title,
      key: selectedKeys[0],
    };
  } else {
    selectedContent.value = null;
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
  projectPagination.current = 1; // 重置到第一页
  await loadProjectList();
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
  oaProjectPagination.current = 1; // 重置到第一页
  await loadOAProjectList();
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
 * 创建新项目
 */
const createProject = () => {
  isCreateProjectModalVisible.value = true;
  // 设置创建人为当前登录用户
  createProjectForm.cjr = userStore.user?.username || "系统管理员";
};

/**
 * 处理创建项目
 */
const handleCreateProject = async () => {
  try {
    // 表单验证
    await createProjectFormRef.value.validate();

    // 调用API创建项目
    const response = await addProject(createProjectForm);

    if (response.success) {
      message.success("项目创建成功");
      isCreateProjectModalVisible.value = false;
      resetCreateProjectForm();
      // 刷新项目列表
      await loadProjectList();
    } else {
      message.error(response.message || "项目创建失败");
    }
  } catch (error) {
    if (error.response?.data?.message) {
      message.error(error.response.data.message);
    } else {
      message.error("创建项目失败，请稍后再试");
    }
  }
};

/**
 * 取消创建项目
 */
const handleCreateProjectCancel = () => {
  isCreateProjectModalVisible.value = false;
  resetCreateProjectForm();
};

/**
 * 重置创建项目表单
 */
const resetCreateProjectForm = () => {
  Object.keys(createProjectForm).forEach((key) => {
    if (key !== "cjr") {
      createProjectForm[key] = "";
    }
  });
  createProjectFormRef.value?.resetFields();
};

/**
 * 加载项目列表
 */
const loadProjectList = async () => {
  try {
    const response = await getProjectList({
      page: projectPagination.current,
      page_size: projectPagination.pageSize,
      search: projectSearchText.value,
    });

    if (response.success) {
      projectList.value = response.data.results || [];
      projectPagination.total = response.data.total || 0;
    }
  } catch (error) {
    message.error("加载项目列表失败");
  }
};

/**
 * 加载OA项目列表
 */
const loadOAProjectList = async () => {
  try {
    const response = await getOAProject(oaProjectPagination.current);

    if (response.success) {
      oaProjectList.value = response.data.results || [];
      oaProjectPagination.total = response.data.total || 0;
    }
  } catch (error) {
    message.error("加载OA项目列表失败");
  }
};

/**
 * 创建采购项目绑定
 */
const createPurchaseProject = () => {
  isModalVisible.value = true;
};

/**
 * 导出数据
 */
const exportData = async () => {
  try {
    const response = await exportProjectData();

    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([response]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute(
      "download",
      `项目数据_${new Date().toISOString().slice(0, 10)}.xlsx`
    );
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);

    message.success("数据导出成功");
  } catch (error) {
    message.error("导出数据失败，请稍后再试");
  }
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
    // 准备绑定数据
    const bindingData = {
      parent_project:
        selectedProjectData.value?.key ||
        selectedProjectData.value?.projectNumber,
      oa_project:
        selectedOAProjectData.value?.key ||
        selectedOAProjectData.value?.projectNumber,
      parent_project_name: formState.firstProject,
      oa_project_name: formState.secondProject,
      creator: userStore.user?.username || "系统管理员",
      created_at: new Date().toISOString(),
    };

    const response = await createProjectBinding(bindingData);

    if (response.success) {
      message.success("项目引用关系创建成功");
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
 * 查看项目详情
 */
const viewProjectDetail = async (projectId) => {
  try {
    const response = await getProjectDetail(projectId);
    if (response.success) {
      // 更新选中内容显示项目详情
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
 * 递归获取所有子项目
 * @param {string} projectNumber 项目编号
 * @param {Array} allSubProjects 累积的子项目数组
 * @returns {Promise<Array>} 所有子项目数据
 */
const getAllSubProjectsRecursively = async (projectNumber, allSubProjects = []) => {
  try {
    const params = { data: projectNumber };
    const response = await getSubProjects(params);
    
    let subProjectsData = [];
    if (response && response.code === 200 && Array.isArray(response.data)) {
      subProjectsData = response.data;
    } else if (Array.isArray(response)) {
      subProjectsData = response;
    }
    
    if (subProjectsData.length > 0) {
      // 将当前层级的子项目添加到累积数组
      allSubProjects.push(...subProjectsData);
      
      // 递归获取每个子项目的子项目
      for (const subProject of subProjectsData) {
        if (subProject.hasChildren === 'true' && subProject.mxmbh) {
          await getAllSubProjectsRecursively(subProject.mxmbh, allSubProjects);
        }
      }
    }
    
    return allSubProjects;
  } catch (error) {
    throw error;
  }
};

/**
 * 获取子项目（递归获取所有层级）
 */
const getSubProjectsHandler = async (projectId) => {
  try {
    // 首先获取项目编号
    let projectNumber = projectId;
    if (selectedContent.value && selectedContent.value.detail && selectedContent.value.detail.xmnumber) {
      projectNumber = selectedContent.value.detail.xmnumber;
    }
    
    message.loading('正在获取所有子项目...', 0);
    
    // 递归获取所有子项目
    const allSubProjects = await getAllSubProjectsRecursively(projectNumber);
    
    message.destroy();
    
    if (allSubProjects.length > 0) {
      // 将子项目数据映射为表格格式
      const formattedSubProjects = allSubProjects.map((subItem, index) => ({
        key: `sub-${subItem.id || index}`,
        id: subItem.id,
        projectName: subItem.mxmmc || '',
        projectNumber: subItem.mxmbh || '',
        department: subItem.ssbm || '',
        creator: subItem.cjr || '',
        createTime: subItem.create_time || '',
        hasChildren: subItem.hasChildren
      }));
      
      selectedContent.value = {
        ...selectedContent.value,
        subProjects: formattedSubProjects,
      };
      
      message.success(`成功获取了${allSubProjects.length} 个子项目（包含所有层级）`);
    } else {
      selectedContent.value = {
        ...selectedContent.value,
        subProjects: [],
      };
      message.info('该项目暂无子项目');
    }
  } catch (error) {
    message.destroy();
    message.error('获取子项目失败，请稍后再试');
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
 * 查询采购合同
 */
const queryPurchaseContracts = async (projectId) => {
  try {
    const response = await getOAPurchaseContracts({ project_id: projectId });
    if (response.success) {
      selectedContent.value = {
        ...selectedContent.value,
        contracts: response.data,
      };
      message.success("采购合同加载成功");
    } else {
      message.error(response.message || "获取采购合同失败");
    }
  } catch (error) {
    message.error("获取采购合同失败，请稍后再试");
  }
};

/**
 * 查询应付合同
 */
const queryPayableContracts = async (projectId) => {
  try {
    const response = await searchPayableContracts({ project_id: projectId });
    if (response.success) {
      selectedContent.value = {
        ...selectedContent.value,
        payableContracts: response.data,
      };
      message.success("应付合同加载成功");
    } else {
      message.error(response.message || "获取应付合同失败");
    }
  } catch (error) {
    message.error("获取应付合同失败，请稍后再试");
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
  // 加载项目列表数据
  await loadProjectList();
  await loadOAProjectList();
});
</script>

<style scoped>
.purchase-project-binding {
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
  background-color: #fff;
  padding: 20px;
  border-radius: 8px;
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
</style>
