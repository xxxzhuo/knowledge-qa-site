<template>
  <div class="exam-page">
    <!-- 考试试卷 -->
    <el-card v-if="!submitted" class="page-card">
      <template #header>
        <div class="card-header">
          <span>📋 在线考试</span>
          <el-button type="primary" @click="loadQuestions" :loading="loading">
            <el-icon><Refresh /></el-icon> 加载试题
          </el-button>
        </div>
      </template>

      <el-empty v-if="!loading && questions.length === 0" description="暂无试题，请先生成试题" />

      <div v-for="(q, idx) in questions" :key="q.id" class="exam-question">
        <div class="question-header">
          <el-tag :type="q.type === 'choice' ? 'primary' : 'success'" size="small">
            {{ q.type === 'choice' ? '单选题' : '简答题' }}
          </el-tag>
          <span class="question-num">第 {{ idx + 1 }} 题（10分）</span>
        </div>
        <div class="question-text">{{ q.question }}</div>

        <!-- 单选题 -->
        <div v-if="q.type === 'choice'" class="choice-group">
          <el-radio-group v-model="answers[q.id]">
            <el-radio
              v-for="opt in q.options"
              :key="opt"
              :value="opt.charAt(0)"
              class="choice-radio"
            >
              {{ opt }}
            </el-radio>
          </el-radio-group>
        </div>

        <!-- 简答题 -->
        <div v-else class="short-answer">
          <el-input
            v-model="answers[q.id]"
            type="textarea"
            :rows="4"
            placeholder="请输入你的答案..."
          />
        </div>
      </div>

      <div v-if="questions.length > 0" class="submit-area">
        <el-button type="primary" size="large" @click="submitExam" :loading="submitting">
          <el-icon><CircleCheck /></el-icon>
          提交试卷
        </el-button>
      </div>
    </el-card>

    <!-- 考试结果 -->
    <el-card v-else class="page-card">
      <template #header>
        <div class="card-header">
          <span>📊 考试结果</span>
          <el-button @click="resetExam">
            <el-icon><RefreshRight /></el-icon> 重新考试
          </el-button>
        </div>
      </template>

      <div class="score-display">
        <div class="score-number" :class="scoreClass">
          {{ result.score }} / {{ result.total }}
        </div>
        <div class="score-percent">
          得分率：{{ ((result.score / result.total) * 100).toFixed(1) }}%
        </div>
      </div>

      <el-divider />

      <div v-for="(d, idx) in result.detail" :key="idx" class="result-item">
        <div class="question-header">
          <el-tag :type="d.type === 'choice' ? 'primary' : 'success'" size="small">
            {{ d.type === 'choice' ? '单选题' : '简答题' }}
          </el-tag>
          <span class="question-num">第 {{ idx + 1 }} 题</span>
          <el-tag
            :type="d.score >= d.total * 0.6 ? 'success' : 'danger'"
            size="small"
          >
            {{ d.score }} / {{ d.total }} 分
          </el-tag>
        </div>
        <div class="question-text">{{ d.question }}</div>
        <div class="result-detail">
          <div><strong>你的答案：</strong>{{ d.user_answer }}</div>
          <div><strong>正确答案：</strong>{{ d.correct_answer }}</div>
          <div><strong>评语：</strong>{{ d.reason }}</div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const questions = ref([])
const answers = ref({})
const loading = ref(false)
const submitting = ref(false)
const submitted = ref(false)
const result = ref({})

const scoreClass = computed(() => {
  if (!result.value.total) return ''
  const rate = result.value.score / result.value.total
  if (rate >= 0.8) return 'score-high'
  if (rate >= 0.6) return 'score-mid'
  return 'score-low'
})

const loadQuestions = async () => {
  loading.value = true
  try {
    const { data } = await api.get('/questions')
    questions.value = data
    answers.value = {}
    ElMessage.success(`已加载 ${data.length} 道试题`)
  } catch (e) {
    ElMessage.error('加载试题失败')
  } finally {
    loading.value = false
  }
}

const submitExam = async () => {
  // 检查是否全部作答
  const unanswered = questions.value.filter((q) => !answers.value[q.id])
  if (unanswered.length > 0) {
    ElMessage.warning(`还有 ${unanswered.length} 题未作答`)
    return
  }

  submitting.value = true
  try {
    const payload = {
      answers: questions.value.map((q) => ({
        question_id: q.id,
        user_answer: answers.value[q.id] || '',
      })),
    }
    const { data } = await api.post('/submit_exam', payload)
    result.value = data
    submitted.value = true
    ElMessage.success('提交成功！')
  } catch (e) {
    ElMessage.error('提交失败：' + (e.response?.data?.detail || e.message))
  } finally {
    submitting.value = false
  }
}

const resetExam = () => {
  submitted.value = false
  result.value = {}
  answers.value = {}
}
</script>

<style scoped>
.exam-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: bold;
}

.exam-question {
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

.choice-group {
  padding-left: 8px;
}

.choice-radio {
  display: block;
  margin: 8px 0;
  line-height: 1.6;
}

.short-answer {
  margin-top: 8px;
}

.submit-area {
  text-align: center;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.score-display {
  text-align: center;
  padding: 30px;
}

.score-number {
  font-size: 48px;
  font-weight: bold;
}

.score-high { color: #67c23a; }
.score-mid { color: #e6a23c; }
.score-low { color: #f56c6c; }

.score-percent {
  font-size: 18px;
  color: #909399;
  margin-top: 8px;
}

.result-item {
  padding: 16px;
  margin-bottom: 16px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  background: #fafafa;
}

.result-detail {
  margin-top: 12px;
  padding: 12px;
  background: #fff;
  border-radius: 6px;
  line-height: 1.8;
  font-size: 14px;
}
</style>
