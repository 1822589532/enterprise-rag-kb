<template>
  <view class="page">
    <view class="header">智知库 · 移动问答</view>
    <scroll-view scroll-y class="chat-area">
      <view v-for="(m, i) in messages" :key="i" :class="['msg', m.role]">
        {{ m.content }}
      </view>
    </view>
    <view class="input-bar">
      <input v-model="input" placeholder="输入问题..." class="input" />
      <button @click="send" size="mini" type="primary">发送</button>
      <button @click="chooseImage" size="mini">图片</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const KB_ID = '22222222-2222-2222-2222-222222222222'
const input = ref('')
const messages = ref<Array<{ role: string; content: string }>>([])

async function send() {
  if (!input.value.trim()) return
  messages.value.push({ role: 'user', content: input.value })
  const q = input.value
  input.value = ''
  try {
    const res = await fetch('/api/v1/chat/completions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + uni.getStorageSync('token') },
      body: JSON.stringify({ message: q, knowledge_base_id: KB_ID, stream: false }),
    })
    const data = await res.json()
    messages.value.push({ role: 'assistant', content: data.answer || '无回答' })
  } catch {
    messages.value.push({ role: 'assistant', content: '请求失败' })
  }
}

function chooseImage() {
  uni.chooseImage({
    count: 1,
    success: () => uni.showToast({ title: 'OCR 接口 Phase-2', icon: 'none' }),
  })
}
</script>

<style scoped>
.page { padding: 16px; min-height: 100vh; display: flex; flex-direction: column; }
.header { font-size: 18px; font-weight: bold; margin-bottom: 12px; }
.chat-area { flex: 1; max-height: 60vh; }
.msg { padding: 10px; margin: 8px 0; border-radius: 8px; }
.msg.user { background: #e6f4ff; text-align: right; }
.msg.assistant { background: #fff; }
.input-bar { display: flex; gap: 8px; margin-top: 12px; }
.input { flex: 1; border: 1px solid #ddd; padding: 8px; border-radius: 4px; }
</style>
