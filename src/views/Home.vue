<template>
  <div :style="{ background: 'transparent' }">
    <!-- 欢迎信息卡片 -->
    <a-card :style="moduleCardStyle" class="mb-4">
      <div
        style="
          display: flex;
          justify-content: space-between;
          align-items: center;
        "
      >
        <div>
          <h2 style="margin: 0; font-size: 24px; color: #262626">
            欢迎回来，{{ userStore.user?.username }}！
          </h2>
          <p style="margin: 8px 0 0 0; color: #8c8c8c">
            今天是 {{ currentDate }}，系统运行正常
          </p>
        </div>
        <div style="text-align: right">
          <a-tag color="success" style="margin: 0">
            <CheckCircleOutlined style="margin-right: 4px" />
            系统正常
          </a-tag>
        </div>
      </div>
    </a-card>

    <!-- 数据统计区域 -->
    <a-row :gutter="[16, 16]" class="mb-4">
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card :style="moduleCardStyle" :loading="loading">
          <a-statistic
            title="总用户数"
            :value="dashboardStats.total_users"
            :value-style="{ color: '#52c41a' }"
            :prefix="h(UserOutlined)"
            suffix="人"
          />
          <div style="margin-top: 8px">
            <ArrowUpOutlined style="color: #52c41a; margin-right: 4px" />
            <span style="color: #52c41a"
              >{{ dashboardStats.monthly_stats.user_growth_rate }}%</span
            >
            <span style="color: #8c8c8c; margin-left: 8px">较上月</span>
          </div>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card :style="moduleCardStyle" :loading="loading">
          <a-statistic
            title="在线用户"
            :value="dashboardStats.online_users"
            :value-style="{ color: '#1890ff' }"
            :prefix="h(TeamOutlined)"
            suffix="人"
          />
          <div style="margin-top: 8px">
            <span style="color: #1890ff">实时数据</span>
          </div>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card :style="moduleCardStyle" :loading="loading">
          <a-statistic
            title="系统角色"
            :value="dashboardStats.total_roles"
            :value-style="{ color: '#722ed1' }"
            :prefix="h(SafetyOutlined)"
            suffix="个"
          />
          <div style="margin-top: 8px">
            <span style="color: #722ed1">权限管理</span>
          </div>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card :style="moduleCardStyle" :loading="loading">
          <a-statistic
            title="权限数量"
            :value="dashboardStats.total_permissions"
            :value-style="{ color: '#fa8c16' }"
            :prefix="h(KeyOutlined)"
            suffix="项"
          />
          <div style="margin-top: 8px">
            <span style="color: #fa8c16">访问控制</span>
          </div>
        </a-card>
      </a-col>
    </a-row>

    <!-- 功能区域 -->
    <a-row
      :gutter="[16, 16]"
      style="display: flex; align-items: stretch"
      class="mb-4"
    >
      <a-col :xs="24" :lg="12" style="display: flex">
        <a-card
          title="快捷操作"
          :style="{
            width: '100%',
            display: 'flex',
            flexDirection: 'column',
          }"
          :body-style="{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
          }"
        >
          <a-row :gutter="[16, 16]">
            <a-col :span="24" v-for="action in quickActions" :key="action.key">
              <a-card
                size="small"
                hoverable
                @click="handleQuickAction(action.key)"
                style="cursor: pointer"
              >
                <div style="display: flex; align-items: center">
                  <component
                    :is="action.icon"
                    :style="{
                      fontSize: '24px',
                      color: action.color,
                      marginRight: '16px',
                    }"
                  />
                  <div>
                    <div style="font-weight: 500; margin-bottom: 4px">
                      {{ action.title }}
                    </div>
                    <div style="color: #8c8c8c; font-size: 12px">
                      {{ action.description }}
                    </div>
                  </div>
                </div>
              </a-card>
            </a-col>
          </a-row>
        </a-card>
      </a-col>

      <a-col :xs="24" :lg="12" style="display: flex">
        <a-card
          title="最近活动"
          :loading="loading"
          :style="{
            width: '100%',
            display: 'flex',
            flexDirection: 'column',
          }"
          :body-style="{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
          }"
        >
          <a-list :data-source="recentActivities" size="small">
            <template #renderItem="{ item }">
              <a-list-item>
                <a-list-item-meta>
                  <template #avatar>
                    <a-avatar
                      :style="{
                        backgroundColor: '#E6F4FF',
                        color: '#1677FF',
                      }"
                    >
                      {{ item.avatarText }}
                    </a-avatar>
                  </template>
                  <template #title>
                    <div
                      style="
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                      "
                    >
                      <span>{{ item.user }}</span>
                      <a-tag :color="item.actionColor" size="small">{{
                        item.action
                      }}</a-tag>
                    </div>
                  </template>
                  <template #description>
                    <div style="color: #8c8c8c; font-size: 12px">
                      {{ item.time }}
                    </div>
                  </template>
                </a-list-item-meta>
              </a-list-item>
            </template>
          </a-list>
        </a-card>
      </a-col>
    </a-row>
  
  </div>
</template>

<script setup>
import { computed, h, ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/user";
import { formatRelativeTime } from "@/lib/utils";
import { dashboardAPI } from "@/api/dashboard";
import { message } from "ant-design-vue";
import {
  CheckCircleOutlined,
  UserOutlined,
  TeamOutlined,
  SafetyOutlined,
  KeyOutlined,
  ArrowUpOutlined,
  PlusOutlined,
  EditOutlined,
  SettingOutlined,
} from "@ant-design/icons-vue";

const router = useRouter();
const userStore = useUserStore();

// 仪表板统计数据
const dashboardStats = ref({
  total_users: 0,
  online_users: 0,
  total_roles: 0,
  total_permissions: 0,
  monthly_stats: {
    user_growth_rate: 0,
  },
  server_status: {
    cpu_usage: 0,
    memory_usage: 0,
    disk_usage: 0,
  },
  visit_stats: {
    today_visits: 0,
    week_visits: 0,
    month_visits: 0,
  },
  recent_activities: [],
});

// 数据加载状态
const loading = ref(true);

// 当前日期
const currentDate = computed(() => {
  return new Date().toLocaleDateString("zh-CN", {
    year: "numeric",
    month: "long",
    day: "numeric",
    weekday: "long",
  });
});

// 快捷操作数据
const quickActions = [
  {
    key: "add-user",
    title: "新增用户",
    description: "快速添加系统用户",
    icon: PlusOutlined,
    color: "#52c41a",
  },
  {
    key: "edit-role",
    title: "角色管理",
    description: "管理用户角色权限",
    icon: EditOutlined,
    color: "#1890ff",
  },
  {
    key: "system-settings",
    title: "系统设置",
    description: "配置系统参数",
    icon: SettingOutlined,
    color: "#722ed1",
  },
];

/**
 * 获取活动类型对应的颜色
 * @param {string} activityType - 活动类型
 * @returns {string} 颜色值
 */
const getActivityColor = (activityType) => {
  const colorMap = {
    登录: "blue",
    编辑: "orange",
    新增: "green",
    删除: "red",
    修改: "purple",
    查看: "cyan",
    活跃: "blue", // 为"活跃"状态添加蓝色标签
  };
  return colorMap[activityType] || "default";
};

/**
 * 获取头像显示文本（中文显示第一个汉字，英文显示首字母）
 * @param {string} username - 用户名
 * @returns {string} 头像显示文本
 */
const getAvatarText = (username) => {
  const safeName = (username || "").trim();
  if (!safeName) {
    return "?";
  }

  const chineseMatch = safeName.match(/[\u4e00-\u9fff]/);
  if (chineseMatch) {
    return chineseMatch[0];
  }

  const englishMatch = safeName.match(/[a-zA-Z]/);
  if (englishMatch) {
    return englishMatch[0].toUpperCase();
  }

  return safeName.charAt(0).toUpperCase();
};

// 处理后的最近活动数据
const recentActivities = computed(() => {
  return dashboardStats.value.recent_activities.map((activity) => ({
    user: activity.username,
    action: activity.activity_type,
    actionColor: getActivityColor(activity.activity_type),
    time: activity.time_ago,
    avatarText: getAvatarText(activity.username),
  }));
});

// 模块卡片样式
const moduleCardStyle = {
  background: "#ffffff",
  borderRadius: "8px",
  boxShadow: "0 1px 4px rgba(0,21,41,.08)",
  border: "1px solid #f0f0f0",
  marginBottom: "16px",
};

/**
 * 模拟仪表板数据（用于API不可用时的fallback）
 */
const getMockDashboardData = () => {
  return {
    success: true,
    data: {
      total_users: 1234,
      online_users: 89,
      total_roles: 8,
      total_permissions: 45,
      monthly_stats: {
        user_growth_rate: 12.5,
      },
      server_status: {
        cpu_usage: 45.0,
        memory_usage: 67.0,
        disk_usage: 23.0,
      },
      visit_stats: {
        today_visits: 2345,
        week_visits: 15678,
        month_visits: 67890,
      },
      recent_activities: [
        {
          username: "张三",
          activity_type: "活跃",
          time_ago: "5分钟前",
        },
        {
          username: "李四",
          activity_type: "活跃",
          time_ago: "15分钟前",
        },
        {
          username: "王五",
          activity_type: "活跃",
          time_ago: "30分钟前",
        },
        {
          username: "赵六",
          activity_type: "活跃",
          time_ago: "1小时前",
        },
      ],
      system_info: {
        version: "1.0.0",
        uptime: "未知",
        database: "SQLite",
        framework: "Vue 3.4.0 + Django 4.2.7",
      },
    },
  };
};

/**
 * 获取仪表板统计数据
 */
const fetchDashboardStats = async () => {
  try {
    loading.value = true;

    const response = await dashboardAPI.getStats();

    if (response && response.success) {
      dashboardStats.value = response.data;
    } else {
      // 使用模拟数据作为fallback
      const mockData = getMockDashboardData();
      dashboardStats.value = mockData.data;
    }
  } catch (error) {
    // 使用模拟数据作为fallback
    const mockData = getMockDashboardData();
    dashboardStats.value = mockData.data;
  } finally {
    loading.value = false;
  }
};

// 快捷操作处理
const handleQuickAction = (key) => {
  switch (key) {
    case "add-user":
      router.push("/system/users");
      break;
    case "edit-role":
      router.push("/system/roles");
      break;
    case "system-settings":
      router.push("/system/permissions");
      break;
  }
};

// 组件挂载时获取数据
onMounted(() => {
  fetchDashboardStats();
});
</script>
