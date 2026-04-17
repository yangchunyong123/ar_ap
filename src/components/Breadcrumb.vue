<template>
  <div :style="breadcrumbContainerStyle">
    <a-breadcrumb :style="breadcrumbStyle">
      <a-breadcrumb-item v-for="item in breadcrumbItems" :key="item.path">
        <template v-if="item.icon">
          <component :is="item.icon" :style="{ marginRight: '4px' }" />
        </template>
        <!-- 当前页面显示为普通文本 -->
        <span v-if="item.path === route.path">{{ item.title }}</span>
        <!-- 不可点击的父级菜单显示为普通文本 -->
        <span
          v-else-if="item.isParentMenu"
          :style="{ color: 'rgba(0, 0, 0, 0.65)' }"
          >{{ item.title }}</span
        >
        <!-- 可点击的链接 -->
        <router-link v-else :to="item.path" :style="{ color: '#1890ff' }">
          {{ item.title }}
        </router-link>
      </a-breadcrumb-item>
    </a-breadcrumb>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import {
  HomeOutlined,
  SettingOutlined,
  UserOutlined,
  SafetyOutlined,
  KeyOutlined,
  DollarOutlined,
  FileTextOutlined,
  MoneyCollectOutlined,
  WalletOutlined,
  CalculatorOutlined,
  PieChartOutlined,
  LinkOutlined,
  ShoppingOutlined,
  ContactsOutlined,
  EditOutlined,
  CheckCircleOutlined,
  PlusCircleOutlined,
  AuditOutlined,
  TeamOutlined,
} from "@ant-design/icons-vue";

const route = useRoute();

// 路由配置映射
const routeConfig = {
  "/": { title: "首页", icon: HomeOutlined },
  "/fund-verification": {
    title: "资金核销",
    icon: DollarOutlined,
    isParentMenu: true,
  },
  "/fund-verification/receivable-amount": {
    title: "应收账款",
    icon: MoneyCollectOutlined,
  },
  "/fund-verification/arrival-amount": {
    title: "到款金额",
    icon: WalletOutlined,
  },
  "/fund-verification/verification-record": {
    title: "核销记录",
    icon: AuditOutlined,
  },
  "/fund-verification/contract-settlement": {
    title: "合同终止结算",
    icon: CalculatorOutlined,
  },
  "/fund-verification/contract-amendment": {
    title: "合同变更管理",
    icon: EditOutlined,
  },
  "/fund-verification/prepayment-writeoff": {
    title: "核销执行管理",
    icon: CheckCircleOutlined,
  },
  "/fund-verification/supplementary-payment": {
    title: "补交管理",
    icon: PlusCircleOutlined,
  },
  "/system": { title: "系统管理", icon: SettingOutlined, isParentMenu: true },
  "/system/users": { title: "用户管理", icon: UserOutlined },
  "/system/roles": { title: "角色管理", icon: TeamOutlined },
  "/system/permissions": { title: "权限管理", icon: SafetyOutlined },
  "/project-management": {
    title: "项目管理",
    icon: FileTextOutlined,
    isParentMenu: true,
  },
  "/project-management/accounting": {
    title: "项目核算",
    icon: PieChartOutlined,
  },
  "/project-management/sales-binding": {
    title: "销售项目绑定",
    icon: LinkOutlined,
  },
  "/project-management/purchase-binding": {
    title: "采购项目绑定",
    icon: ShoppingOutlined,
  },
  "/project-management/customer-summary": {
    title: "客户汇总",
    icon: ContactsOutlined,
  },
};

// 面包屑容器样式 - 简洁设计
const breadcrumbContainerStyle = {
  marginBottom: "16px",
  // 重要：不设置 borderBottom、paddingBottom 等样式
  // 保持简洁的视觉效果
};

// 面包屑组件样式
const breadcrumbStyle = {
  fontSize: "14px",
};

// 生成面包屑项
const breadcrumbItems = computed(() => {
  const pathSegments = route.path.split("/").filter(Boolean);
  const items = [];

  // 添加首页
  items.push({
    path: "/",
    title: routeConfig["/"].title,
    icon: routeConfig["/"].icon,
  });

  // 构建路径并添加面包屑项
  let currentPath = "";
  for (const segment of pathSegments) {
    currentPath += `/${segment}`;
    const config = routeConfig[currentPath];
    if (config) {
      items.push({
        path: currentPath,
        title: config.title,
        icon: config.icon,
        isParentMenu: config.isParentMenu || false,
      });
    }
  }

  return items;
});
</script>
