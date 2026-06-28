<template>
  <view class="page">
    <text>选择文件上传至知识库（H5）</text>
    <button @click="pick">选择文件</button>
  </view>
</template>

<script setup lang="ts">
function pick() {
  uni.chooseFile?.({
    count: 1,
    success: () => uni.showToast({ title: '请使用 Admin 端上传', icon: 'none' }),
  }) || uni.showToast({ title: '请使用 Admin 端上传', icon: 'none' })
}
</script>

<style scoped>
.page { padding: 24px; }
</style>
