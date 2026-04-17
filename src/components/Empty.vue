<template>
  <div class="flex flex-col items-center justify-center py-12">
    <a-empty :description="description" :image="image">
      <template v-if="$slots.default" #default>
        <slot />
      </template>
    </a-empty>
  </div>
</template>

<script setup lang="ts">
interface Props {
  description?: string
  image?: string
}

withDefaults(defineProps<Props>(), {
  description: '暂无数据',
  image: undefined
})
</script>
