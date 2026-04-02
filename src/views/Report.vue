<template>
  <div class="report-container">
    <div class="report-header">
      <h2>学情分析报告生成</h2>
      <p class="subtitle">选择报告类型并生成相应的分析报告</p>
      <div class="header-decoration"></div>
    </div>

    <!-- 角色选择 -->
    <div class="role-selector">
      <el-radio-group v-model="selectedRole" @change="handleRoleChange" size="large">
<!--        &lt;!&ndash; 学生报告选项：对所有角色可见 &ndash;&gt;-->
<!--        <el-radio-button value="student">-->
<!--          <el-icon><User /></el-icon> 学生报告-->
<!--        </el-radio-button>-->
        
        <!-- 班级报告选项：仅教师和管理员可见 -->
        <el-radio-button 
          v-if="userRole === 'teacher' || userRole === 'admin'"
          value="teacher">
          <el-icon><School /></el-icon> 班级报告
        </el-radio-button>
        
        <!-- 学校报告选项：仅管理员可见 -->
        <el-radio-button 
          v-if="userRole === 'admin'"
          value="admin">
          <el-icon><OfficeBuilding /></el-icon> 学校报告
        </el-radio-button>
      </el-radio-group>
    </div>

    <!-- 角色说明 -->
    <div v-if="selectedRole" class="role-description">
      <el-alert
        :title="getRoleDescription"
        type="info"
        :closable="false"
        show-icon>
      </el-alert>
    </div>

    <!-- 根据角色显示不同的输入框 -->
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
        
        <!-- 学生报告输入框 -->
        <transition name="fade">
          <div v-if="selectedRole === 'student'" class="role-input">
            <el-input
              v-model="studentId"
              :placeholder="userRole === 'student' ? '将自动使用当前登录学号' : '请输入学号'"
              class="input-field"
              :disabled="userRole === 'student'"
              prefix-icon="el-icon-user"
              maxlength="20"
              show-word-limit>
            </el-input>
          </div>
        </transition>

        <!-- 教师报告输入框 -->
        <transition name="fade">
          <div v-if="selectedRole === 'teacher'" class="role-input">
            <el-input
              v-model="classId"
              placeholder="请输入班级编号"
              class="input-field"
              prefix-icon="el-icon-office-building"
              @input="validateClassId"
              maxlength="30"
              show-word-limit>
            </el-input>
          </div>
        </transition>

        <!-- 生成报告按钮 -->
        <div class="action-buttons">
          <el-button 
            type="primary" 
            @click="generateReport"
            :loading="generating"
            :disabled="!canGenerate"
            size="large">
            <template #icon>
              <el-icon><DocumentAdd /></el-icon>
            </template>
            {{ generating ? '正在生成报告...' : '生成分析报告' }}
          </el-button>
        </div>
      </el-card>
    </transition>

    <!-- 加载状态 -->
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
              :stroke-width="8">
            </el-progress>
            <p>正在生成分析报告，请稍候...</p>
          </div>
        </el-card>
      </div>
    </transition>

    <!-- 错误提示 -->
    <transition name="fade">
      <div v-if="error" class="error-container">
        <el-alert
          :title="error"
          type="error"
          show-icon
          :closable="true"
          @close="error = ''">
          <template #description>
            <p class="error-description">请检查输入信息是否正确，或稍后重试</p>
          </template>
        </el-alert>
      </div>
    </transition>

    <!-- 报告下载链接 -->
    <transition name="fade-slide">
      <div v-if="reportUrl" class="download-section">
        <el-card class="download-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="success-title">
                <i class="el-icon-success"></i> 报告生成成功
              </span>
              <el-button 
                type="primary"
                @click="downloadReport"
                :loading="loading">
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
                <p v-if="selectedRole === 'student'" class="info-detail">
                  <i class="el-icon-user"></i> 学号：{{ studentId }}
                </p>
                <p v-if="selectedRole === 'teacher'" class="info-detail">
                  <i class="el-icon-office-building"></i> 班级：{{ classId }}
                </p>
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
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { 
  User, 
  School, 
  OfficeBuilding,
  DocumentAdd,
  Download,
  Timer,
  Picture
} from '@element-plus/icons-vue'
import axios from 'axios'

const store = useStore()
const selectedRole = ref('')
const studentId = ref('')
const classId = ref('')
const loading = ref(false)
const generating = ref(false)
const error = ref('')
const reportUrl = ref('')

// 从 Vuex 获取用户角色
const userRole = computed(() => store.state.user?.role)
const currentUsername = computed(() => store.state.user?.username)

// 初始化时设置默认角色和ID
const initializeForm = () => {
  // 根据用户角色设置默认选项
  selectedRole.value = userRole.value
  if (userRole.value === 'student') {
    studentId.value = currentUsername.value
  }
}

// 在组件挂载时初始化
onMounted(() => {
  initializeForm()
})

// 计算属性：是否可以生成报告
const canGenerate = computed(() => {
  if (selectedRole.value === 'student') {
    return studentId.value.trim() !== ''
  }
  if (selectedRole.value === 'teacher') {
    return classId.value.trim() !== ''
  }
  return selectedRole.value === 'admin'
})

// 获取角色描述
const getRoleDescription = computed(() => {
  switch (selectedRole.value) {
    case 'student':
      return '生成学生个人学习情况分析报告，包含成绩分析和学习行为分析'
    case 'teacher':
      return '生成班级整体学习情况分析报告，包含班级成绩分布和学习进度分析'
    case 'admin':
      return '生成学校整体学习情况分析报告，包含各班级对比和整体表现分析'
    default:
      return ''
  }
})

// 处理角色变更
const handleRoleChange = () => {
  if (!hasPermission()) {
    error.value = '您没有权限生成此类型的报告'
    selectedRole.value = userRole.value // 重置为用户本身的角色
    return
  }

  studentId.value = userRole.value === 'student' ? currentUsername.value : ''
  classId.value = '' // 清空班级输入
  reportUrl.value = ''
  error.value = ''
}

// 生成报告
const generateReport = async () => {
  try {
    // 权限验证
    if (!hasPermission()) {
      error.value = '您没有权限生成此类型的报告'
      return
    }

    generating.value = true
    error.value = ''

    let response
    const baseUrl = 'http://localhost:8000'

    if (selectedRole.value === 'student') {
      response = await axios.get(
        `${baseUrl}/api/report/student/${studentId.value}`
      )
    } else if (selectedRole.value === 'teacher') {
      response = await axios.get(
        `${baseUrl}/api/report/teacher/${classId.value}`
      )
    } else if (selectedRole.value === 'admin') {
      response = await axios.get(
        `${baseUrl}/api/report/admin`
      )
    }

    if (response?.data?.report_url) {
      reportUrl.value = baseUrl + response.data.report_url
    } else {
      throw new Error('生成报告失败：未获取到报告URL')
    }
  } catch (err) {
    console.error('Report generation error:', err)
    error.value = err.response?.data?.detail || err.message || '生成报告失败'
  } finally {
    generating.value = false
  }
}

// 添加权限验证函数
const hasPermission = () => {
  switch (selectedRole.value) {
    case 'student':
      return true // 所有角色都可以生成学生报告
    case 'teacher':
      return userRole.value === 'teacher' || userRole.value === 'admin' // 只有教师和管理员可以生成班级报告
    case 'admin':
      return userRole.value === 'admin' // 只有管理员可以生成学校报告
    default:
      return false
  }
}

// 下载报告
const downloadReport = async () => {
  if (!reportUrl.value) {
    error.value = '没有可下载的报告';
    return;
  }

  try {
    // 开始下载
    loading.value = true;
    error.value = '';

    // 使用 axios 下载文件
    const response = await axios({
      url: reportUrl.value,
      method: 'GET',
      responseType: 'blob', // 重要：设置响应类型为 blob
    });

    // 创建 blob URL
    const blob = new Blob([response.data], { 
      type: response.headers['content-type'] 
    });
    const url = window.URL.createObjectURL(blob);

    // 创建临时下载链接
    const link = document.createElement('a');
    link.href = url;

    // 根据角色设置文件名
    const timestamp = new Date().getTime();
    let fileName = '';
    if (selectedRole.value === 'student') {
      fileName = `student_report_${studentId.value}_${timestamp}.png`;
    } else if (selectedRole.value === 'teacher') {
      fileName = `class_report_${classId.value}_${timestamp}.png`;
    } else {
      fileName = `school_report_${timestamp}.png`;
    }
    
    link.setAttribute('download', fileName);
    document.body.appendChild(link);
    link.click();
    
    // 清理
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);

  } catch (err) {
    console.error('Download error:', err);
    error.value = '下载报告失败，请重试';
  } finally {
    loading.value = false;
  }
};

// 验证班级编号
const validateClassId = (value) => {
  // 移除空格
  classId.value = value.trim();
  
  if (!classId.value) {
    error.value = '班级编号不能为空';
    return;
  }
  
  error.value = '';
};

// 计算属性：获取选中角色图标
const getSelectedRoleIcon = computed(() => {
  const role = {
    student: User,
    teacher: School,
    admin: OfficeBuilding
  }[selectedRole.value]
  return role
})

// 计算属性：获取选中角色标题
const getSelectedRoleTitle = computed(() => {
  switch (selectedRole.value) {
    case 'student': return '学生信息'
    case 'teacher': return '班级信息'
    case 'admin': return '学校信息'
    default: return ''
  }
})

// 计算属性：获取报告标题
const getReportTitle = computed(() => {
  switch (selectedRole.value) {
    case 'student': return '学生个人报告'
    case 'teacher': return '班级整体报告'
    case 'admin': return '学校综合报告'
    default: return ''
  }
})

// 计算属性：获取当前时间
const getCurrentTime = computed(() => {
  return new Date().toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
})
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
  padding: 0 20px;
}

.report-info {
  display: flex;
  align-items: flex-start;
  padding: 20px;
}

.report-icon {
  font-size: 40px;
  color: #67C23A;
  margin-right: 20px;
}

.info-text {
  flex: 1;
}

.info-text h4 {
  margin: 0 0 10px;
  color: #303133;
}

.info-text p {
  margin: 5px 0;
  color: #606266;
}

.tip {
  color: #909399;
  font-size: 14px;
  margin-top: 15px;
  font-style: italic;
}

.error-container {
  max-width: 500px;
  margin: 20px auto;
}

/* 添加一些动画效果 */
.download-card {
  transform: translateY(0);
  transition: all 0.3s ease;
}

.download-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

.el-button {
  transition: all 0.3s ease;
}

.el-button:not(:disabled):hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

/* 页面过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(20px);
}

/* 头部装饰 */
.header-decoration {
  width: 60px;
  height: 4px;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  margin: 20px auto;
  border-radius: 2px;
}

/* 角色描述 */
.role-description {
  max-width: 600px;
  margin: 20px auto;
}

/* 输入框样式增强 */
.input-field {
  transition: all 0.3s ease;
}

.input-field:focus {
  transform: translateY(-2px);
}

/* 成功标题样式 */
.success-title {
  color: #67C23A;
  font-weight: bold;
}

/* 报告元信息 */
.report-meta {
  display: flex;
  gap: 20px;
  margin: 15px 0;
  color: #909399;
  font-size: 14px;
}

.report-meta i {
  margin-right: 5px;
}

/* 信息详情样式 */
.info-detail {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 错误描述样式 */
.error-description {
  font-size: 14px;
  color: #F56C6C;
  margin: 5px 0 0;
}

/* 响应式优化 */
@media (max-width: 768px) {
  .role-selector {
    padding: 15px;
  }

  .el-radio-group {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .el-radio-button {
    margin-bottom: 10px;
  }

  .report-meta {
    flex-direction: column;
    gap: 10px;
  }
}
</style> 