<template>
  <a-config-provider :locale="locale">
    <div id="app">
      <!-- 全局加载组件 -->
      <GlobalLoading />

      <!-- 全局错误处理组件 -->
      <GlobalError ref="globalErrorRef" />

      <!-- 登录页面 -->
      <router-view v-if="route.path === '/login'" />

      <!-- 主布局 -->
      <a-layout v-else style="min-height: 100vh">
        <!-- 侧边栏 -->
        <a-layout-sider
          v-model:collapsed="collapsed"
          :trigger="null"
          collapsible
          :style="{ background: '#fff' }"
        >
          <!-- Logo区域 -->
          <div :style="logoStyle">
            {{ collapsed ? "YS" : "应收系统" }}
          </div>

          <!-- 菜单组件 - 使用动态生成的菜单 -->
          <a-menu
            theme="light"
            mode="inline"
            :selectedKeys="[route.path]"
            @click="handleMenuClick"
            :style="menuStyle"
          >
            <template v-for="item in menuItems" :key="item.key">
              <!-- 有子菜单的情况 -->
              <a-sub-menu
                v-if="item.children && item.children.length > 0"
                :key="`sub-${item.key}`"
              >
                <template #icon>
                  <component :is="item.icon" />
                </template>
                <template #title>{{ item.label }}</template>
                <a-menu-item v-for="child in item.children" :key="child.key">
                  <template #icon>
                    <component :is="child.icon" />
                  </template>
                  {{ child.label }}
                </a-menu-item>
              </a-sub-menu>
              <!-- 没有子菜单的情况 -->
              <a-menu-item v-else :key="item.key">
                <template #icon>
                  <component :is="item.icon" />
                </template>
                {{ item.label }}
              </a-menu-item>
            </template>
          </a-menu>
        </a-layout-sider>

        <a-layout>
          <!-- 顶部标题栏 -->
          <a-layout-header :style="headerStyle">
            <div
              style="
                display: flex;
                align-items: center;
                justify-content: space-between;
              "
            >
              <!-- 折叠按钮 -->
              <a-button
                type="text"
                :icon="collapsed ? h(MenuUnfoldOutlined) : h(MenuFoldOutlined)"
                @click="() => (collapsed = !collapsed)"
                :style="{ fontSize: '16px', width: '64px', height: '64px' }"
              />

              <!-- 用户菜单 -->
              <a-dropdown>
                <a-space style="cursor: pointer">
                  <DefaultAvatar
                    username="Admin"
                    :size="30"
                    backgroundColor="#E6F4FF"
                    textColor="#1677FF"
                    style="margin-right: 8px"
                  />
                  <span>{{ userStore.user?.username }}</span>
                  <DownOutlined />
                </a-space>
                <template #overlay>
                  <a-menu>
                    <a-menu-item key="logout" @click="handleLogout">
                      <LogoutOutlined />
                      退出登录
                    </a-menu-item>
                  </a-menu>
                </template>
              </a-dropdown>
            </div>
          </a-layout-header>

          <!-- 主内容区域 -->
          <a-layout-content :style="contentStyle">
            <Breadcrumb />
            <router-view />
          </a-layout-content>
        </a-layout>
      </a-layout>
    </div>
  </a-config-provider>
</template>

<script setup>
import { ref, h, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useUserStore } from "@/stores/user";
import { Modal, message } from "ant-design-vue";
import Breadcrumb from "@/components/Breadcrumb.vue";
import GlobalLoading from "@/components/GlobalLoading.vue";
import GlobalError from "@/components/GlobalError.vue";
import zhCN from "ant-design-vue/es/locale/zh_CN";
import {
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  HomeOutlined,
  SettingOutlined,
  UserOutlined,
  SafetyOutlined,
  KeyOutlined,
  DownOutlined,
  LogoutOutlined,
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
} from "@ant-design/icons-vue";

const route = useRoute();
const router = useRouter();
const userStore = useUserStore();

const collapsed = ref(false);
const locale = zhCN;
const globalErrorRef = ref(null);

/**
 * 检查用户是否有访问菜单的权限
 * @param {Array} permissions - 权限数组
 * @returns {boolean} 是否有权限
 */
const hasMenuPermission = (permissions) => {
  if (!permissions || permissions.length === 0) return true;
  return userStore.hasAnyPermission(permissions);
};

/**
 * 根据权限过滤菜单项
 * @param {Array} menuItems - 菜单项数组
 * @returns {Array} 过滤后的菜单项
 */
const filterMenuByPermissions = (menuItems) => {
  return menuItems.filter((item) => {
    // 检查当前菜单项权限
    if (!hasMenuPermission(item.permissions)) {
      return false;
    }

    // 如果有子菜单，递归过滤子菜单
    if (item.children && item.children.length > 0) {
      item.children = filterMenuByPermissions(item.children);
      // 如果所有子菜单都被过滤掉了，则隐藏父菜单
      return item.children.length > 0;
    }

    return true;
  });
};

// 原始菜单配置（包含权限信息，与路由配置同步）
// 注意：icon 直接使用组件对象，不使用 h() 函数，因为 <component :is> 需要组件对象
const originalMenuItems = [
  {
    key: "/",
    icon: HomeOutlined,
    label: "首页",
    permissions: [], // 首页无权限限制
  },
  {
    key: "/fund-verification",
    icon: DollarOutlined,
    label: "资金核销",
    permissions: [], // 父菜单无权限限制，由子菜单控制
    children: [
      {
        key: "/fund-verification/receivable-amount",
        icon: MoneyCollectOutlined,
        label: "应收账款",
        permissions: ["fund:receivable:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/arrival-amount",
        icon: WalletOutlined,
        label: "到款金额",
        permissions: ["fund:arrival:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/verification-record",
        icon: DollarOutlined,
        label: "核销记录",
        permissions: ["fund:verification:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/contract-settlement",
        icon: CalculatorOutlined,
        label: "合同终止结算",
        permissions: ["fund:settlement:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/contract-amendment",
        icon: EditOutlined,
        label: "合同变更管理",
        permissions: ["fund:amendment:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/prepayment-writeoff",
        icon: CheckCircleOutlined,
        label: "核销执行管理",
        permissions: ["fund:writeoff:view"], // 与路由配置同步
      },
      {
        key: "/fund-verification/supplementary-payment",
        icon: PlusCircleOutlined,
        label: "补交管理",
        permissions: ["fund:supplement:view"], // 与路由配置同步
      },
    ],
  },
  {
    key: "/system",
    icon: SettingOutlined,
    label: "系统管理",
    permissions: ["system"], // 与路由配置同步
    children: [
      {
        key: "/system/users",
        icon: UserOutlined,
        label: "用户管理",
        permissions: ["system:user:view"], // 与路由配置同步
      },
      {
        key: "/system/roles",
        icon: SafetyOutlined,
        label: "角色管理",
        permissions: ["system:role:view"], // 与路由配置同步
      },
      {
        key: "/system/permissions",
        icon: KeyOutlined,
        label: "权限管理",
        permissions: ["system:permission:view"], // 与路由配置同步
      },
    ],
  },
  {
    key: "/project-management",
    icon: FileTextOutlined,
    label: "项目管理",
    permissions: ["project"], // 与路由配置同步
    children: [
      {
        key: "/project-management/accounting",
        icon: PieChartOutlined,
        label: "项目核算",
        permissions: ["project:accounting:view"], // 与路由配置同步
      },
      {
        key: "/project-management/sales-binding",
        icon: LinkOutlined,
        label: "销售项目绑定",
        permissions: ["project:sales:view"], // 与路由配置同步
      },
      // {
      //   key: "/project-management/purchase-binding",
      //   icon: ShoppingOutlined,
      //   label: "采购项目绑定",
      //   permissions: ['project:purchase:view'], // 与路由配置同步
      // },
      {
        key: "/project-management/customer-summary",
        icon: ContactsOutlined,
        label: "客户汇总",
        permissions: ["project:customer:view"], // 与路由配置同步
      },
    ],
  },
];

// 根据用户权限动态生成菜单
const menuItems = computed(() => {
  return filterMenuByPermissions(JSON.parse(JSON.stringify(originalMenuItems)));
});

// 样式配置
const logoStyle = {
  height: "32px",
  margin: "16px",
  background: "#f0f2f5",
  borderRadius: "6px",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  color: "#1890ff",
  fontWeight: "bold",
};

const menuStyle = {
  background: "#fff",
  border: "none",
};

const headerStyle = {
  background: "#fff",
  padding: 0,
  boxShadow: "0 1px 4px rgba(0,21,41,.08)",
};

const contentStyle = {
  background: "transparent",
  margin: "16px",
  minHeight: "calc(100vh - 112px)",
};

// 菜单点击处理
const handleMenuClick = ({ key }) => {
  router.push(key);
};

/**
 * 退出登录处理
 * 显示确认对话框，确认后执行登出操作并跳转到登录页面
 */
const handleLogout = () => {
  Modal.confirm({
    title: "确认退出",
    content: "您确定要退出登录吗？",
    okText: "确定",
    cancelText: "取消",
    onOk: async () => {
      try {
        // 执行登出操作（不显示内部消息）
        await userStore.logout(false);
        // 跳转到登录页面
        await router.push("/login");
        // 显示成功消息
        message.success("已安全退出登录");
      } catch (error) {
        message.error("退出登录失败，请重试");
      }
    },
  });
};
</script>
