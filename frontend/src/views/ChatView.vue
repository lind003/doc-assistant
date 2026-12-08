<template>
  <div>
    <div class="messages">
      <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
        <div class="bubble">{{ msg.content }}</div>
        <!-- 引用来源卡片 -->
        <el-collapse v-if="msg.sources?.length" class="sources">
          <el-collapse-item :title="`引用来源（${msg.sources.length}）`">
            <div v-for="(s, j) in msg.sources" :key="j" class="source-item">
              <div class="source-meta">
                <el-tag size="small">{{ s.source }}</el-tag>
                <span>第 {{ s.page }} 页</span>
                <el-tag size="small" :type="s.source_type === 'ocr' ? 'warning' : 'success'">
                  {{ s.source_type === 'ocr' ? 'OCR 识别' : '文本提取' }}
                </el-tag>
              </div>
              <div class="source-content">{{ s.content }}</div>
            </div>
          </el-collapse-item>
        </el-collapse>
      </div>
      <div v-if="loading" class="msg assistant">
        <div class="bubble">正在检索并生成回答…</div>
      </div>
    </div>
    <div style="margin-top: 12px">
  <el-switch v-model="agentMode" />
  <span style="margin-left: 8px; color: #666; font-size: 14px">
    Agent 模式（LLM 自主选择检索 / OCR / 文档列表工具）
  </span>
</div>

    <div class="input-bar">
      <el-input
        v-model="question"
        placeholder="输入问题，回车发送"
        @keyup.enter="send"
        :disabled="loading"
      />
      <el-button type="primary" @click="send" :loading="loading">发送</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { askQuestion, askAgent } from '../api'

const messages = ref([])
const question = ref('')
const loading = ref(false)
const agentMode = ref(false)
async function send() {
  const q = question.value.trim()
  if (!q || loading.value) return
  messages.value.push({ role: 'user', content: q })
  question.value = ''
  loading.value = true
  console.log('当前模式:', agentMode.value ? 'Agent' : '普通')
  try {
    const { data } = agentMode.value ? await askAgent(q) : await askQuestion(q)
    messages.value.push({ role: 'assistant', content: data.answer, sources: data.sources })
  } catch (e) {
    ElMessage.error('请求失败，请确认后端服务已启动')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.messages { min-height: 400px; max-height: 55vh; overflow-y: auto; }
.msg { margin-bottom: 16px; }
.msg.user { text-align: right; }
.bubble {
  display: inline-block; padding: 10px 14px; border-radius: 8px;
  max-width: 80%; text-align: left; white-space: pre-wrap;
}
.user .bubble { background: #409eff; color: #fff; }
.assistant .bubble { background: #f0f2f5; }
.sources { margin-top: 8px; max-width: 80%; }
.source-item { border-bottom: 1px dashed #ddd; padding: 8px 0; }
.source-meta { display: flex; gap: 8px; align-items: center; margin-bottom: 4px; }
.source-content { color: #666; font-size: 13px; white-space: pre-wrap; }
.input-bar { display: flex; gap: 12px; margin-top: 16px; }
</style>