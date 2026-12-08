<template>
  <div class="page">
    <h2>智能文档问答助手</h2>
    <el-tabs v-model="tab" class="tabs">
      <el-tab-pane label="问答" name="chat">
        <ChatView />
      </el-tab-pane>
      <el-tab-pane label="文档管理" name="docs">
        <UploadView />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ChatView from './views/ChatView.vue'
import UploadView from './views/UploadView.vue'

const tab = ref('chat')
</script>

<style>
body { margin: 0; background: #f5f7fa; }
.page { max-width: 900px; margin: 0 auto; padding: 24px; }
.tabs { background: #fff; padding: 16px 24px; border-radius: 8px; }
</style>