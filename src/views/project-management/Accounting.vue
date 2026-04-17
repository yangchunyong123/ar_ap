<template>
  <div class="project-accounting-container">
    <!-- 面包屑导航将由全局组件提供，此处无需单独设置 -->

    <div class="content-card">
      <div class="search-form">
        <a-form layout="inline">
          <a-form-item label="项目名称">
            <a-input v-model:value="projectName" placeholder="请输入内容" />
          </a-form-item>
          <a-form-item>
            <a-button type="primary" @click="searchProjectsHandler"
              >查询</a-button
            >
            <a-button style="margin-left: 8px" @click="resetSearch"
              >重置</a-button
            >
            <a-button style="margin-left: 8px" @click="refreshData"
              >刷新</a-button
            >
          </a-form-item>
        </a-form>
      </div>

      <a-modal
        title="基本信息"
        v-model:open="isModalVisible"
        @ok="handleOk"
        @cancel="handleCancel"
        :width="600"
      >
        <a-form
          ref="formRef"
          :model="formState"
          :rules="rules"
          :label-col="{ span: 6 }"
          :wrapper-col="{ span: 16 }"
        >
          <a-form-item label="项目名称" name="projectName">
            <a-input
              v-model:value="formState.projectName"
              placeholder="请输入项目名称"
            />
          </a-form-item>
          <a-form-item label="项目编号" name="projectNumber">
            <a-input v-model:value="formState.projectNumber" readonly />
          </a-form-item>
          <a-form-item label="项目状态" name="projectStatus">
            <a-select
              v-model:value="formState.projectStatus"
              placeholder="请选择项目状态"
            >
              <a-select-option value="进行">进行</a-select-option>
              <a-select-option value="正常">正常</a-select-option>
              <a-select-option value="暂停">暂停</a-select-option>
              <a-select-option value="完成">完成</a-select-option>
              <a-select-option value="待开始">待开始</a-select-option>
              <a-select-option value="异常">异常</a-select-option>
              <a-select-option value="已取消">已取消</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item label="所属部门" name="department">
            <a-select v-model:value="formState.department" placeholder="请选择">
              <a-select-option value="战略运营部">战略运营部</a-select-option>
              <a-select-option value="人力资源部">人力资源部</a-select-option>
              <a-select-option value="内控合规部">内控合规部</a-select-option>
              <a-select-option value="信息管理部">信息管理部</a-select-option>
              <a-select-option value="行政管理部">行政管理部</a-select-option>
              <a-select-option value="财务管理部">财务管理部</a-select-option>
              <a-select-option value="电站业务部">电站业务部</a-select-option>
              <a-select-option value="招标采购部">招标采购部</a-select-option>
              <a-select-option value="生产管理部">生产管理部</a-select-option>
              <a-select-option value="国内销售部">国内销售部</a-select-option>
              <a-select-option value="国际销售部">国际销售部</a-select-option>
              <a-select-option value="品牌管理部">品牌管理部</a-select-option>
              <a-select-option value="装备管理部">装备管理部</a-select-option>
              <a-select-option value="技术管理部">技术管理部</a-select-option>
              <a-select-option value="质量管理部">质量管理部</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item label="项目类型" name="projectType">
            <a-select
              v-model:value="formState.projectType"
              placeholder="请选择"
            >
              <a-select-option value="采购项目">采购项目</a-select-option>
              <a-select-option value="销售项目">销售项目</a-select-option>
              <a-select-option value="研发项目">研发项目</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item label="项目概况" name="projectOverview">
            <a-textarea
              v-model:value="formState.projectOverview"
              placeholder="请输入项目概况"
              :rows="4"
            />
          </a-form-item>
          <a-form-item label="创建人" name="creator">
            <a-input
              v-model:value="formState.creator"
              placeholder="请输入创建人"
            />
          </a-form-item>
        </a-form>
      </a-modal>

      <div class="actions">
        <a-button type="primary" @click="createProject">
          <template #icon><PlusOutlined /></template>
          创建项目
        </a-button>
      </div>

      <a-table
        :columns="columns"
        :data-source="data"
        :pagination="pagination"
        :default-expand-all-rows="false"
        :indent-size="20"
        :expandRowByClick="false"
        :expandedRowKeys="expandedRowKeys"
        :rowKey="(record) => record.key"
        :expand-column-index="0"
        @change="handleTableChange"
        @expand="onExpand"
        :customRow="
          (record) => ({
            style: record.hasChildren ? {} : { cursor: 'default' },
          })
        "
      >
        <template #expandedRowRender>
          <!-- 展开内容已移除 -->
        </template>
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'projectName'">
            <div class="project-name-cell">
              <a-typography-text :strong="true">
                {{ record.projectName }}
              </a-typography-text>
            </div>
          </template>
          <template v-if="column.key === 'projectNumber'">
            <span>{{ record.projectNumber }}</span>
          </template>
          <template v-if="column.key === 'projectStatus'">
            <a-tag :color="getStatusColor(record.projectStatus)">
              {{ record.projectStatus }}
            </a-tag>
          </template>
          <template v-if="column.key === 'projectType'">
            <span>{{ record.projectType }}</span>
          </template>
          <template v-if="column.key === 'department'">
            <span>{{ record.department }}</span>
          </template>
          <template v-if="column.key === 'creator'">
            <span>{{ record.creator }}</span>
          </template>
          <template v-if="column.key === 'createDate'">
            <span>{{ formatDate(record.createDate) }}</span>
          </template>
          <!-- 操作列模板已移除 -->
        </template>
      </a-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, h } from "vue";
import { PlusOutlined } from "@ant-design/icons-vue";
import {
  Modal,
  Form,
  Input,
  Select,
  DatePicker,
  Textarea,
  message,
  Table, // 导入 Table 组件
} from "ant-design-vue";
import Breadcrumb from "@/components/Breadcrumb.vue";
import {
  addProject,
  searchProjects,
  getProjectDetail,
  getParentProject,
  getSubProjects,
  getProjectsByPage,
} from "@/api/project";

// 项目名称搜索框的值
const projectName = ref("");

// 模态框可见性
const isModalVisible = ref(false);

// 表单数据
const formState = reactive({
  projectName: "",
  projectNumber: "",
  projectStatus: undefined,
  department: undefined,
  projectType: undefined,
  projectOverview: "",
  creator: "", // 创建人将在打开弹窗时设置为当前登录用户
});

// 表单验证规则
const rules = {
  projectName: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
  // projectNumber: [{ required: true, message: '项目编号自动生成', trigger: 'blur' }], // 移除项目编号的验证规则
  projectStatus: [
    { required: true, message: "请选择项目状态", trigger: "change" },
  ],
  department: [
    { required: true, message: "请选择所属部门", trigger: "change" },
  ],
  projectType: [
    { required: true, message: "请选择项目类型", trigger: "change" },
  ],
  creator: [{ required: true, message: "请输入创建人", trigger: "blur" }],
};

// 表单引用
const formRef = ref();

// 表格列定义
const columns = [
  {
    title: "项目名称",
    dataIndex: "projectName",
    key: "projectName",
    width: 300,
  },
  {
    title: "项目编号",
    dataIndex: "projectNumber",
    key: "projectNumber",
  },
  {
    title: "项目状态",
    dataIndex: "projectStatus",
    key: "projectStatus",
  },
  {
    title: "项目类型",
    dataIndex: "projectType",
    key: "projectType",
  },
  {
    title: "所属部门",
    dataIndex: "department",
    key: "department",
  },
  {
    title: "创建人",
    dataIndex: "creator",
    key: "creator",
  },
  {
    title: "创建时间",
    dataIndex: "createDate",
    key: "createDate",
  },
  // 操作列已移除
];

// 表格数据 - 树形结构
const data = ref([]);

// 展开的行键
const expandedRowKeys = ref([]);

// 子项目表格列定义已移除

// 分页配置
const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showTotal: (total) => `共 ${total} 条`,
});

/**
 * 搜索项目
 */
const searchProjectsHandler = async () => {
  if (!projectName.value) {
    message.warning("请输入项目名称进行搜索");
    return;
  }

  try {
    // 显示加载状态
    message.loading({ content: "正在搜索项目...", key: "searchProjects" });

    const params = {
      search: projectName.value,
    };
    const response = await searchProjects(params);
    if (response.code === 200) {
      // 将搜索结果也进行字段映射
      const mappedData = (response.data || []).map((item, index) => ({
        key: item.id || index,
        id: item.id,
        projectName: item.xmname || item.mxmmc || "",
        projectNumber: item.xmnumber || item.mxmbh || "",
        projectStatus: item.xmstatus || "",
        projectType: formatProjectType(item.xmtype) || "",
        department: item.ssbm || "",
        creator: item.cjr || "",
        createDate: item.created_at || item.cjsj || "",
        projectOverview: item.xmgk || "",
        parentProject: item.sjxm || "",
        hasChildren: item.hasChildren === "true" || item.hasChildren === true,
        children: [],
      }));

      data.value = mappedData;
      pagination.value.total = mappedData.length;

      if (mappedData.length > 0) {
        message.success({
          content: `找到 ${mappedData.length} 个匹配项目`,
          key: "searchProjects",
        });
      } else {
        message.info({ content: "未找到匹配的项目", key: "searchProjects" });
      }

      console.log("搜索结果:", mappedData);
    } else {
      message.error({
        content: response.message || "搜索失败",
        key: "searchProjects",
      });
    }
  } catch (error) {
    console.error("搜索项目失败:", error);
    message.error({
      content: "搜索项目失败，请稍后重试",
      key: "searchProjects",
    });
    // 如果API调用失败，回退到模拟数据
    fetchData();
  }
};

/**
 * 创建项目
 */
const createProject = () => {
  const now = new Date();
  const year = now.getFullYear();
  const month = (now.getMonth() + 1).toString().padStart(2, "0");
  const day = now.getDate().toString().padStart(2, "0");
  const currentDate = `${year}${month}${day}`;

  let sequenceNum = 1;
  const lastDate = localStorage.getItem("lastProjectDate");
  let lastSequence = parseInt(
    localStorage.getItem("lastProjectSequence") || "0"
  );

  if (lastDate === currentDate) {
    sequenceNum = lastSequence + 1;
  } else {
    sequenceNum = 1;
  }

  localStorage.setItem("lastProjectDate", currentDate);
  localStorage.setItem("lastProjectSequence", sequenceNum.toString());

  const formattedSequence = sequenceNum.toString().padStart(3, "0");
  formState.projectNumber = `XM${currentDate}${formattedSequence}`;

  // 设置创建人为当前登录用户
  const userInfo = JSON.parse(localStorage.getItem("user") || "{}");
  formState.creator =
    userInfo.name || userInfo.username || userInfo.email || "未知用户";

  isModalVisible.value = true;
};

/**
 * 处理模态框确认
 */
const handleOk = async () => {
  try {
    await formRef.value.validateFields();

    // 构建API请求数据
    const projectData = {
      xmname: formState.projectName,
      xmnumber: formState.projectNumber,
      xmstatus: formState.projectStatus,
      ssbm: formState.department,
      xmtype: formState.projectType,
      xmgk: formState.projectOverview,
      cjr: formState.creator,
    };

    const response = await addProject(projectData);

    // 检查响应结构，处理不同格式的成功响应
    if (response.code === 200 || response.ret === true) {
      message.success(response.msg || "项目创建成功");
      isModalVisible.value = false;
      formRef.value.resetFields();
      // 重新加载数据
      await fetchData();
    } else {
      message.error(response.message || response.msg || "项目创建失败");
    }
  } catch (error) {
    if (error.errorFields) {
      console.error("表单验证失败:", error);
    } else {
      console.error("创建项目失败:", error);
      message.error("创建项目失败，请稍后重试");
    }
  }
};

/**
 * 处理模态框取消
 */
const handleCancel = () => {
  isModalVisible.value = false;
  formRef.value.resetFields();
};

/**
 * 处理表格分页、排序、过滤变化
 * @param {object} pag - 分页对象
 */
const handleTableChange = (pag) => {
  pagination.value.current = pag.current;
  pagination.value.pageSize = pag.pageSize;
  fetchData();
};

/**
 * 获取状态颜色
 * @param {string} status - 项目状态
 * @returns {string} 颜色值
 */
const getStatusColor = (status) => {
  const colorMap = {
    进行: "processing",
    正常: "success",
    暂停: "warning",
    完成: "success",
    待开始: "default",
    异常: "error",
    已取消: "error",
  };
  return colorMap[status] || "default";
};

/**
 * 格式化日期显示
 * @param {string} dateStr - 日期字符串
 * @returns {string} 格式化后的日期
 */
const formatDate = (dateStr) => {
  if (!dateStr) return "";

  try {
    const date = new Date(dateStr);
    if (isNaN(date.getTime())) return dateStr;

    return date.toLocaleString("zh-CN", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch (error) {
    return dateStr;
  }
};

/**
 * 格式化项目类型显示
 * @param {string|number} typeValue - 项目类型值
 * @returns {string} 格式化后的项目类型描述
 */
const formatProjectType = (typeValue) => {
  // 将字符串数字转换为数字
  const type =
    typeof typeValue === "string" && !isNaN(typeValue)
      ? parseInt(typeValue, 10)
      : typeValue;

  // 根据类型值返回对应的文字描述
  switch (type) {
    case 1:
    case "1":
      return "销售项目";
    case 2:
    case "2":
      return "采购项目";
    default:
      // 如果已经是文字描述或未知类型，则直接返回原值
      return typeValue || "";
  }
};

/**
 * 获取表格数据
 */
const fetchData = async () => {
  try {
    // 显示加载状态
    message.loading({ content: "正在加载项目数据...", key: "loadingProjects" });

    // 使用项目分页查询接口
    const response = await getProjectsByPage(pagination.value.current);

    if (response.data) {
      // 根据API文档，项目分页查询接口返回的data是直接的数组
      const projectList = response.data;

      // 将API返回的数据字段映射为表格需要的字段
      const mappedData = (Array.isArray(projectList) ? projectList : []).map(
        (item, index) => ({
          key: item.id || index,
          id: item.id,
          projectName: item.mxmmc || item.xmname || "",
          projectNumber: item.mxmbh || item.xmnumber || "",
          projectStatus: item.xmstatus || "",
          projectType: formatProjectType(item.xmtype) || "",
          department: item.ssbm || "",
          creator: item.cjr || "",
          createDate: item.create_time || "",
          projectOverview: item.xmgk || "",
          parentProject: item.sjxm || "",
          hasChildren: item.hasChildren === "true" || item.hasChildren === true,
          children: [],
        })
      );

      data.value = mappedData;

      // 项目分页查询接口没有返回分页信息，使用默认值
      pagination.value.total = mappedData.length;
      pagination.value.current = pagination.value.current || 1;

      // 更新加载状态
      message.success({
        content: `成功加载 ${mappedData.length} 条项目数据`,
        key: "loadingProjects",
      });
      return;
    } else {
      message.error({
        content: "获取项目数据失败：服务器返回数据格式错误",
        key: "loadingProjects",
      });
      data.value = [];
      pagination.value.total = 0;
    }
  } catch (error) {
    console.error("获取项目数据失败:", error);
    message.error({
      content: "无法连接到服务器，请检查网络连接或联系管理员",
      key: "loadingProjects",
    });
    data.value = [];
    pagination.value.total = 0;
  }
};

/**
 * 递归获取子项目数据
 * @param {Object} project 项目记录
 * @param {number} depth 当前递归深度
 * @param {number} maxDepth 最大递归深度
 * @returns {Promise<Array>} 子项目数据数组
 */
const fetchSubProjectsRecursively = async (
  project,
  depth = 1,
  maxDepth = 3
) => {
  // 防止无限递归，设置最大递归深度
  if (depth > maxDepth || !project.hasChildren) {
    return [];
  }

  try {
    const params = {
      data: project.projectNumber, // 根据接口文档，使用项目编号
    };
    const response = await getSubProjects(params);

    // 解析子项目数据
    let subProjectsData = [];
    if (response && response.code === 200 && Array.isArray(response.data)) {
      subProjectsData = response.data;
    } else if (Array.isArray(response)) {
      subProjectsData = response;
    }

    if (subProjectsData.length === 0) {
      return [];
    }

    // 将子项目数据映射为表格格式
    const subProjects = await Promise.all(
      subProjectsData.map(async (subItem, subIndex) => {
        const subProject = {
          key: `${project.key}-sub-${subItem.id || subIndex}`,
          id: subItem.id,
          projectName: subItem.mxmmc || "",
          projectNumber: subItem.mxmbh || "",
          projectStatus: subItem.xmstatus || "",
          projectType: formatProjectType(subItem.xmtype) || "",
          department: subItem.ssbm || "",
          creator: subItem.cjr || "",
          createDate: subItem.create_time || "",
          projectOverview: subItem.xmgk || "",
          parentProject: project.projectName,
          hasChildren:
            subItem.hasChildren === "true" || subItem.hasChildren === true,
          children: [],
        };

        // 递归获取子项目的子项目
        if (subProject.hasChildren) {
          subProject.children = await fetchSubProjectsRecursively(
            subProject,
            depth + 1,
            maxDepth
          );
        }

        return subProject;
      })
    );

    return subProjects;
  } catch (error) {
    console.error(`获取${project.projectName}的子项目失败:`, error);
    return [];
  }
};

/**
 * 处理表格展开事件
 * @param {boolean} expanded 是否展开
 * @param {Object} record 项目记录
 */
const onExpand = async (expanded, record) => {
  if (expanded) {
    // 展开：获取子项目数据
    try {
      // 显示加载状态
      message.loading({
        content: "正在加载子项目数据...",
        key: "loadingSubProjects",
      });

      // 递归获取子项目数据
      const subProjects = await fetchSubProjectsRecursively(record);

      if (subProjects.length > 0) {
        // 更新当前项目的子项目数据
        const currentProject = data.value.find(
          (item) => item.key === record.key
        );
        if (currentProject) {
          currentProject.children = subProjects;
        }

        // 添加到展开列表
        if (!expandedRowKeys.value.includes(record.key)) {
          expandedRowKeys.value.push(record.key);
        }

        message.success({
          content: `获取到 ${subProjects.length} 个子项目`,
          key: "loadingSubProjects",
        });
      } else {
        message.info({ content: "暂无子项目数据", key: "loadingSubProjects" });
      }
    } catch (error) {
      console.error("获取子项目失败:", error);
      message.error({
        content: "获取子项目失败，请稍后重试",
        key: "loadingSubProjects",
      });
    }
  } else {
    // 收起：从展开列表中移除
    expandedRowKeys.value = expandedRowKeys.value.filter(
      (key) => key !== record.key
    );
  }
};

/**
 * 查看项目详情
 * @param {Object} record 项目记录
 */
const viewProjectDetail = async (record) => {
  try {
    const response = await getProjectDetail(record.id || record.key);
    if (response.code === 200) {
      // 这里可以打开详情模态框或跳转到详情页面
      console.log("项目详情:", response.data);
      message.success("获取项目详情成功");
    } else {
      message.error(response.message || "获取项目详情失败");
    }
  } catch (error) {
    console.error("获取项目详情失败:", error);
    message.error("获取项目详情失败，请稍后重试");
  }
};

/**
 * 获取子项目
 * @param {Object} record 父项目记录
 */
const getSubProjectsHandler = async (record) => {
  try {
    const params = {
      parent_id: record.id || record.key,
    };
    const response = await getSubProjects(params);
    if (response.code === 200) {
      console.log("子项目列表", response.data);
      message.success("获取子项目成功");
      return response.data;
    } else {
      message.error(response.message || "获取子项目失败");
    }
  } catch (error) {
    console.error("获取子项目失败", error);
    message.error("获取子项目失败，请稍后重试");
  }
  return [];
};

/**
 * 获取上级项目信息
 * @param {Object} record 项目记录
 */
const getParentProjectHandler = async (record) => {
  try {
    const response = await getParentProject(record.id || record.key);
    if (response.code === 200) {
      console.log("上级项目信息:", response.data);
      message.success("获取上级项目信息成功");
      return response.data;
    } else {
      message.error(response.message || "获取上级项目信息失败");
    }
  } catch (error) {
    console.error("获取上级项目信息失败:", error);
    message.error("获取上级项目信息失败，请稍后重试");
  }
  return null;
};

/**
 * 重置搜索条件
 */
const resetSearch = () => {
  projectName.value = "";
  fetchData();
};

/**
 * 刷新数据
 */
const refreshData = () => {
  fetchData();
  message.success("数据已刷新");
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.project-accounting-container {
  padding: 16px;
}

.header {
  margin-bottom: 16px;
}

.content-card {
  background-color: #fff;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.09);
}

.search-form {
  margin-bottom: 24px;
}

.actions {
  margin-bottom: 16px;
}

/* 项目名称单元格样式 */
.project-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 子项目表格样式已移除 */

/* 树形表格样式 - 支持无限层级 */
:deep(.ant-table-tbody > tr.ant-table-row-level-1 > td) {
  background-color: #fafafa;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-1:hover > td) {
  background-color: #f0f0f0;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-2 > td) {
  background-color: #f5f5f5;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-2:hover > td) {
  background-color: #ebebeb;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-3 > td) {
  background-color: #f0f0f0;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-3:hover > td) {
  background-color: #e6e6e6;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-4 > td) {
  background-color: #ebebeb;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-4:hover > td) {
  background-color: #e1e1e1;
}

/* 各层级缩进样式*/
:deep(.ant-table-tbody > tr.ant-table-row-level-1 > td:first-child) {
  padding-left: 40px;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-2 > td:first-child) {
  padding-left: 60px;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-3 > td:first-child) {
  padding-left: 80px;
}

:deep(.ant-table-tbody > tr.ant-table-row-level-4 > td:first-child) {
  padding-left: 100px;
}

/* 通用深层级样式*/
:deep(.ant-table-tbody > tr[class*="ant-table-row-level-"]) {
  transition: background-color 0.2s ease;
}

/* 树形展开图标样式 */
:deep(.ant-table-row-expand-icon) {
  color: #1890ff;
  border: 1px solid #1890ff;
  background: #fff;
}

:deep(.ant-table-row-expand-icon:hover) {
  color: #40a9ff;
  border-color: #40a9ff;
}

:deep(.ant-table-row-expand-icon-expanded) {
  background: #1890ff;
  color: #fff;
}

:deep(.ant-table-row-expand-icon-collapsed) {
  background: #fff;
  color: #1890ff;
}
</style>
