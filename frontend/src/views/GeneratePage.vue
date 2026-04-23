<template>
  <div class="generate-page">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>📝 自动生成试题</span>
        </div>
      </template>

      <el-form :model="form" label-width="100px" class="gen-form">
        <el-form-item label="专题方向">
          <el-input
            v-model="form.topic"
            placeholder="输入专题关键词（留空则随机出题）"
          />
        </el-form-item>
        <el-form-item label="单选题数量">
          <el-input-number v-model="form.num_choice" :min="1" :max="10" />
        </el-form-item>
        <el-form-item label="简答题数量">
          <el-input-number v-model="form.num_short" :min="0" :max="5" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="generate" :loading="generating">
            <el-icon><MagicStick /></el-icon>
            生成试题
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 生成结果 -->
    <el-card v-if="questions.length > 0" class="page-card" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>✅ 生成结果（共 {{ questions.length }} 题）</span>
        </div>
      </template>

      <div v-for="(q, idx) in questions" :key="q.id" class="question-item">
        <div class="question-header">
          <el-tag :type="q.type === 'choice' ? 'primary' : 'success'" size="small">
            {{ q.type === 'choice' ? '单选题' : '简答题' }}
          </el-tag>
          <span class="question-num">第 {{ idx + 1 }} 题</span>
        </div>
        <div class="question-text">{{ q.question }}</div>

        <div v-if="q.options && q.options.length" class="question-options">
          <div v-for="opt in q.options" :key="opt" class="option-item">
            {{ opt }}
          </div>
        </div>

        <el-collapse>
          <el-collapse-item title="查看答案与解析">
            <div class="answer-section">
              <div><strong>答案：</strong>{{ q.answer }}</div>
              <div v-if="q.explanation"><strong>解析：</strong>{{ q.explanation }}</div>
            </div>
          </el-collapse-item>
        </el-collapse>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const form = ref({
  topic: '',
  num_choice: 3,
  num_short: 1,
})

const questions = ref([])
const generating = ref(false)

const generate = async () => {
  generating.value = true
  try {
    const { data } = await api.post('/generate_questions', form.value)
    questions.value = data
    ElMessage.success(`成功生成 ${data.length} 道试题`)
  } catch (e) {
    ElMessage.error('生成失败：' + (e.response?.data?.detail || e.message))
  } finally {
    generating.value = false
  }
}
</script>

<style scoped>
.generate-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-card {
  border-radius: 8px;
}

.card-header {
  font-size: 16px;
  font-weight: bold;
}

.gen-form {
  max-width: 500px;
}

.question-item {
  padding: 16px;
  margin-bottom: 16px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background: #fafafa;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.question-num {
  font-weight: bold;
  color: #606266;
}

.question-text {
  font-size: 15px;
  line-height: 1.6;
  margin-bottom: 12px;
}

.question-options {
  margin-bottom: 12px;
}

.option-item {
  padding: 6px 12px;
  margin: 4px 0;
  background: #fff;
  border-radius: 4px;
  border: 1px solid #e4e7ed;
}

.answer-section {
  line-height: 1.8;
  color: #67c23a;
}
</style>
