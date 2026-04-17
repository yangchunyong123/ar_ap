<template>
  <span class="default-avatar" :style="avatarStyle">
    {{ initial }}
  </span>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  username: {
    type: String,
    required: true,
  },
  size: {
    type: Number,
    default: 40,
  },
  backgroundColor: {
    type: String,
    default: "#ccc",
  },
  textColor: {
    type: String,
    default: "#fff",
  },
});

/**
 * @function initial
 * @description 计算用户名的首字母。
 * @returns {string} 用户名的首字母，如果用户名为空则返回空字符串。
 */
const initial = computed(() => {

  const char = props.username ? props.username.charAt(0).toUpperCase() : "";

  return char;
});

/**
 * @function avatarStyle
 * @description 计算头像的样式，包括大小、背景色和文字颜色。
 * @returns {object} 包含头像样式的对象。
 */
const avatarStyle = computed(() => ({
  width: `${props.size}px`,
  height: `${props.size}px`,
  lineHeight: `${props.size}px`,
  backgroundColor: props.backgroundColor,
  color: props.textColor,
  fontSize: `${props.size / 2}px`,
}));
</script>

<style>
.default-avatar {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  border-radius: 50%;
  font-weight: bold;
  text-align: center;
  flex-shrink: 0;
}
</style>
