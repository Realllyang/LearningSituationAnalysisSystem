<template>
  <div class="report-container">
    <div class="report-header">
      <h2>学情分析报告生成</h2>
      <p class="subtitle">选择报告类型并生成相应的分析报告</p>
      <div class="header-decoration"></div>
    </div>

    <div class="role-selector">
      <el-radio-group v-model="selectedRole" size="large" @change="handleRoleChange">
        <el-radio-button
          v-if="userRole === 'teacher' || userRole === 'admin'"
          value="teacher"
        >
          <el-icon><School /></el-icon> 班级报告
        </el-radio-button>

        <el-radio-button v-if="userRole === 'admin'" value="admin">
          <el-icon><OfficeBuilding /></el-icon> 学校报告
        </el-radio-button>
      </el-radio-group>
    </div>

    <div v-if="selectedRole" class="role-description">
      <el-alert :title="getRoleDescription" type="info" :closable="false" show-icon />
    </div>

    <transition name="fade-slide">
      <el-card v-if="selectedRole && !loading" class="input-card">
        <template #header>
          <div class="card-header">
            <span>
              <el-icon><component :is="getSelectedRoleIcon" /></el-icon>
              {{ getSelectedRoleTitle }}
            </span>
          </div>
        </template>

        <div v-if="selectedRole === 'teacher'" class="role-input">
          <el-input
            v-model="classId"
            placeholder="请输入班级编号"
            class="input-field"
            maxlength="30"
            show-word-limit
            @input="validateClassId"
          />
        </div>

        <div class="action-buttons">
          <el-button
            type="primary"
            size="large"
            :loading="generating"
            :disabled="!canGenerate"
            @click="generateReport"
          >
            <template #icon>
              <el-icon><DocumentAdd /></el-icon>
            </template>
            {{ generating ? '正在生成报告...' : '生成分析报告' }}
          </el-button>
        </div>
      </el-card>
    </transition>

    <transition name="fade">
      <div v-if="loading" class="loading-container">
        <el-card class="loading-card">
          <template #header>
            <div class="card-header">
              <span><i class="el-icon-loading"></i> 报告生成中</span>
            </div>
          </template>
          <div class="loading-content">
            <el-progress
              type="circle"
              :percentage="100"
              status="success"
              indeterminate
              :stroke-width="8"
            />
            <p>正在生成分析报告，请稍候...</p>
          </div>
        </el-card>
      </div>
    </transition>

    <transition name="fade">
      <div v-if="error" class="error-container">
        <el-alert :title="error" type="error" show-icon :closable="true" @close="error = ''">
          <template #description>
            <p class="error-description">请检查输入信息是否正确，或稍后重试</p>
          </template>
        </el-alert>
      </div>
    </transition>

    <transition name="fade-slide">
      <div v-if="reportUrl" class="download-section">
        <el-card class="download-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="success-title">
                <i class="el-icon-success"></i> 报告生成成功
              </span>
              <el-button type="primary" :loading="loading" @click="downloadReport">
                <template #icon>
                  <el-icon><Download /></el-icon>
                </template>
                下载报告
              </el-button>
            </div>
          </template>
          <div class="card-content">
            <div class="report-info">
              <i class="el-icon-document-checked report-icon"></i>
              <div class="info-text">
                <h4>{{ getReportTitle }}</h4>
                <p v-if="selectedRole === 'teacher'" class="info-detail">班级：{{ classId }}</p>
                <div class="report-meta">
                  <span>
                    <el-icon><Timer /></el-icon> {{ getCurrentTime }}
                  </span>
                  <span>
                    <el-icon><Picture /></el-icon> PNG格式
                  </span>
                </div>
                <p class="tip">点击上方按钮下载分析报告</p>
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useStore } from 'vuex'
import {
  School,
  OfficeBuilding,
  DocumentAdd,
  Download,
  Timer,
  Picture,
} from '@element-plus/icons-vue'
import axios from 'axios'
import { apiUrl, assetUrl } from '../config/api'

const store = useStore()
const selectedRole = ref('')
const classId = ref('')
const loading = ref(false)
const generating = ref(false)
const error = ref('')
const reportUrl = ref('')

const userRole = computed(() => store.state.user?.role)
const fileId = computed(() => store.state.uploadedFile?.id || localStorage.getItem('uploadedFileId'))

const initializeForm = () => {
  selectedRole.value = userRole.value
}

onMounted(() => {
  initializeForm()
})

const canGenerate = computed(() => {
  if (!fileId.value) return false
  if (selectedRole.value === 'teacher') return classId.value.trim() !== ''
  return selectedRole.value === 'admin'
})

const getRoleDescription = computed(() => {
  switch (selectedRole.value) {
    case 'teacher':
      return '生成班级整体学习情况分析报告，包含班级成绩分布和学习进度分析'
    case 'admin':
      return '生成学校整体学习情况分析报告，包含各班级对比和整体表现分析'
    default:
      return ''
  }
})

const handleRoleChange = () => {
  if (!hasPermission()) {
    error.value = '您没有权限生成此类型的报告'
    selectedRole.value = userRole.value
    return
  }
  classId.value = ''
  reportUrl.value = ''
  error.value = ''
}

const generateReport = async () => {
  if (!hasPermission()) {
    error.value = '您没有权限生成此类型的报告'
    return
  }
  if (!fileId.value) {
    error.value = '请先上传并完成分析数据'
    return
  }

  generating.value = true
  error.value = ''

  try {
    let response
    if (selectedRole.value === 'teacher') {
      response = await axios.get(apiUrl(`/report/teacher/${classId.value}?file_id=${fileId.value}`))
    } else if (selectedRole.value === 'admin') {
      response = await axios.get(apiUrl(`/report/admin?file_id=${fileId.value}`))
    }

    if (response?.data?.report_url) {
      reportUrl.value = assetUrl(response.data.report_url)
    } else {
      throw new Error('生成报告失败：未获取到报告URL')
    }
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || '生成报告失败'
  } finally {
    generating.value = false
  }
}

const hasPermission = () => {
  switch (selectedRole.value) {
    case 'teacher':
      return userRole.value === 'teacher' || userRole.value === 'admin'
    case 'admin':
      return userRole.value === 'admin'
    default:
      return false
  }
}

const downloadReport = async () => {
  if (!reportUrl.value) {
    error.value = '没有可下载的报告'
    return
  }

  try {
    loading.value = true
    error.value = ''
    const response = await axios({
      url: reportUrl.value,
      method: 'GET',
      responseType: 'blob',
    })

    const blob = new Blob([response.data], { type: response.headers['content-type'] })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    const timestamp = new Date().getTime()
    const fileName = selectedRole.value === 'teacher'
      ? `class_report_${classId.value}_${timestamp}.png`
      : `school_report_${timestamp}.png`

    link.setAttribute('download', fileName)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (err) {
    error.value = '下载报告失败，请重试'
  } finally {
    loading.value = false
  }
}

const validateClassId = (value) => {
  classId.value = value.trim()
  error.value = classId.value ? '' : '班级编号不能为空'
}

const getSelectedRoleIcon = computed(() => ({
  teacher: School,
  admin: OfficeBuilding,
}[selectedRole.value]))

const getSelectedRoleTitle = computed(() => {
  switch (selectedRole.value) {
    case 'teacher': return '班级信息'
    case 'admin': return '学校信息'
    default: return ''
  }
})

const getReportTitle = computed(() => {
  switch (selectedRole.value) {
    case 'teacher': return '班级整体报告'
    case 'admin': return '学校综合报告'
    default: return ''
  }
})

const getCurrentTime = computed(() => new Date().toLocaleString('zh-CN', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
}))
</script>

<style scoped>
.report-container {
  max-width: 800px;
  margin: 20px auto;
  padding: 20px;
}

.report-header {
  text-align: center;
  margin-bottom: 40px;
}

.report-header h2 {
  color: #303133;
  margin-bottom: 10px;
}

.subtitle {
  color: #909399;
  font-size: 14px;
}

.role-selector {
  margin: 30px 0;
  text-align: center;
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
}

.input-card {
  margin: 30px auto;
  max-width: 500px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.role-input {
  max-width: 300px;
  margin: 0 auto;
}

.input-field {
  margin-bottom: 20px;
}

.action-buttons {
  text-align: center;
  margin: 30px 0 10px;
}

.loading-container, .error-container {
  margin: 30px 0;
}

.loading-card {
  text-align: center;
  max-width: 400px;
  margin: 0 auto;
}

.loading-content {
  padding: 30px 0;
}

.loading-content p {
  margin-top: 20px;
  color: #909399;
}

.download-section {
  margin-top: 40px;
}

.download-card {
  max-width: 500px;
  margin: 0 auto;
  transition: all 0.3s ease;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-content {
  padding: 10px 0;
}

.report-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.report-icon {
  font-size: 48px;
  color: #67c23a;
}

.info-text h4 {
  margin: 0 0 10px;
  color: #303133;
}

.info-detail {
  margin: 8px 0;
  color: #606266;
}

.report-meta {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  color: #909399;
  font-size: 13px;
}

.tip {
  margin-top: 12px;
  color: #909399;
}
</style>
