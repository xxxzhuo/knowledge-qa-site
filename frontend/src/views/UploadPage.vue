<template>
  <div class="upload-page">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>📄 上传学习资料</span>
        </div>
      </template>

      <el-upload
        ref="uploadRef"
        drag
        action="/api/upload"
        :on-success="handleSuccess"
        :on-error="handleError"
        :before-upload="beforeUpload"
        :on-progress="handleProgress"
        accept=".pdf"
        :show-file-list="true"
        :limit="10"
      >
        <el-icon class="el-icon--upload" :size="60"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          拖拽 PDF 文件到此处，或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            仅支持 PDF 文件，上传后将自动解析、分块并向量化存储
          </div>
        </template>
      </el-upload>

      <div v-if="uploading" class="upload-status">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>正在处理文档（解析 → 分块 → 向量化），请耐心等待...</span>
      </div>
    </el-card>

    <el-card class="page-card" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>📚 已上传文档</span>
          <el-button type="primary" text @click="loadDocuments">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>

      <el-table :data="documents" stripe v-loading="loading">
        <el-table-column prop="name" label="文件名" />
        <el-table-column prop="created_at" label="上传时间" width="200">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-popconfirm title="确定删除此文档？" @confirm="deleteDoc(row.id)">
              <template #reference>
                <el-button type="danger" text size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!loading && documents.length === 0" description="暂无文档" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const documents = ref([])
const loading = ref(false)
const uploading = ref(false)
const uploadRef = ref()

const loadDocuments = async () => {
  loading.value = true
  try {
    const { data } = await api.get('/documents')
    documents.value = data
  } catch (e) {
    ElMessage.error('加载文档列表失败')
  } finally {
    loading.value = false
  }
}

const beforeUpload = (file) => {
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    ElMessage.error('仅支持 PDF 文件')
    return false
  }
  uploading.value = true
  return true
}

const handleProgress = () => {
  uploading.value = true
}

const handleSuccess = () => {
  uploading.value = false
  ElMessage.success('文档上传并处理成功！')
  loadDocuments()
}

const handleError = (err) => {
  uploading.value = false
  ElMessage.error('上传失败：' + (err.message || '未知错误'))
}

const deleteDoc = async (id) => {
  try {
    await api.delete(`/documents/${id}`)
    ElMessage.success('删除成功')
    loadDocuments()
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

const formatDate = (dt) => {
  if (!dt) return ''
  return new Date(dt).toLocaleString('zh-CN')
}

onMounted(loadDocuments)
</script>

<style scoped>
.upload-page {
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

.upload-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background-color: #e6f7ff;
  border-radius: 6px;
  color: #1890ff;
}
</style>
