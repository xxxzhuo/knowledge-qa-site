<template>
  <div class="chat-page">
    <el-card class="chat-card">
      <template #header>
        <div class="card-header">
          <span>💬 知识库问答</span>
          <el-button text @click="clearChat">
            <el-icon><Delete /></el-icon> 清空对话
          </el-button>
        </div>
      </template>

      <!-- 对话区 -->
      <div class="chat-messages" ref="messagesRef">
        <div v-if="messages.length === 0" class="chat-empty">
          <el-icon :size="48" color="#c0c4cc"><ChatDotRound /></el-icon>
          <p>基于已上传的文档进行提问</p>
        </div>

        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          :class="['chat-msg', msg.role]"
        >
          <div class="msg-avatar">
            <el-icon v-if="msg.role === 'user'" :size="20"><User /></el-icon>
            <el-icon v-else :size="20"><Monitor /></el-icon>
          </div>
          <div class="msg-content">
            <div class="msg-text" v-html="renderMarkdown(msg.content)"></div>
            <div v-if="msg.sources && msg.sources.length" class="msg-sources">
              <div class="sources-title">📎 参考来源：</div>
              <div
                v-for="(src, i) in msg.sources"
                :key="i"
                class="source-item"
              >
                {{ i + 1 }}. {{ src }}
              </div>
            </div>
          </div>
        </div>

        <div v-if="thinking" class="chat-msg assistant">
          <div class="msg-avatar">
            <el-icon :size="20"><Monitor /></el-icon>
          </div>
          <div class="msg-content">
            <div class="msg-text thinking-dots">思考中<span>...</span></div>
          </div>
        </div>
      </div>

      <!-- 输入区 -->
      <div class="chat-input">
        <el-input
          v-model="input"
          placeholder="输入你的问题..."
          @keyup.enter="sendMessage"
          :disabled="thinking"
          size="large"
        >
          <template #append>
            <el-button
              type="primary"
              @click="sendMessage"
              :loading="thinking"
              :icon="Promotion"
            >
              发送
            </el-button>
          </template>
        </el-input>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Promotion } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import api from '../api'

const md = new MarkdownIt()

const messages = ref([])
const input = ref('')
const thinking = ref(false)
const messagesRef = ref()

const renderMarkdown = (text) => {
  return md.render(text || '')
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

const sendMessage = async () => {
  const question = input.value.trim()
  if (!question) return

  messages.value.push({ role: 'user', content: question })
  input.value = ''
  thinking.value = true
  scrollToBottom()

  try {
    const { data } = await api.post('/chat', { question })
    messages.value.push({
      role: 'assistant',
      content: data.answer,
      sources: data.sources,
    })
  } catch (e) {
    ElMessage.error('问答失败：' + (e.response?.data?.detail || e.message))
    messages.value.push({
      role: 'assistant',
      content: '抱歉，回答时出现错误，请稍后重试。',
    })
  } finally {
    thinking.value = false
    scrollToBottom()
  }
}

const clearChat = () => {
  messages.value = []
}
</script>

<style scoped>
.chat-page {
  max-width: 900px;
  margin: 0 auto;
  height: calc(100vh - 80px);
}

.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  border-radius: 8px;
}

.chat-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: bold;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.chat-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  gap: 12px;
}

.chat-msg {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.chat-msg.user {
  flex-direction: row-reverse;
}

.msg-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-msg.user .msg-avatar {
  background-color: #409eff;
  color: #fff;
}

.chat-msg.assistant .msg-avatar {
  background-color: #67c23a;
  color: #fff;
}

.msg-content {
  max-width: 70%;
}

.msg-text {
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
}

.chat-msg.user .msg-text {
  background-color: #409eff;
  color: #fff;
  border-top-right-radius: 2px;
}

.chat-msg.assistant .msg-text {
  background-color: #f4f4f5;
  color: #303133;
  border-top-left-radius: 2px;
}

.msg-text :deep(p) {
  margin: 0 0 8px 0;
}

.msg-text :deep(p:last-child) {
  margin-bottom: 0;
}

.msg-sources {
  margin-top: 8px;
  padding: 8px 12px;
  background-color: #fafafa;
  border-radius: 6px;
  font-size: 12px;
  color: #909399;
}

.sources-title {
  font-weight: bold;
  margin-bottom: 4px;
}

.source-item {
  margin: 2px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.thinking-dots span {
  animation: blink 1.4s infinite;
}

@keyframes blink {
  0%, 20% { opacity: 0; }
  50% { opacity: 1; }
  100% { opacity: 0; }
}

.chat-input {
  padding: 16px 20px;
  border-top: 1px solid #ebeef5;
}
</style>
