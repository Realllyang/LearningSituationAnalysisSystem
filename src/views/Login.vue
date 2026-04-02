<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <div class="logo-container">
          <i class="el-icon-data-analysis logo-icon"></i>
        </div>
        <h1>学情分析系统</h1>
        <p class="subtitle">智能分析学习数据，助力教学决策</p>
        <div class="header-decoration"></div>
      </div>

      <el-form 
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        class="login-form"
        @keyup.enter="handleLogin">
        
        <!-- 角色选择 -->
        <el-form-item prop="role">
          <el-radio-group v-model="loginForm.role" size="large" class="role-group">
<!--            <el-radio-button label="student">-->
<!--              <el-icon><User /></el-icon> 学生-->
<!--            </el-radio-button>-->
<!--            <el-radio-button label="teacher">-->
<!--              <el-icon><School /></el-icon> 教师-->
<!--            </el-radio-button>-->
            <el-radio-button label="admin">
              <el-icon><Setting /></el-icon> 管理员
            </el-radio-button>
          </el-radio-group>
        </el-form-item>

        <!-- 用户名 -->
        <el-form-item prop="username">
          <el-input
            v-model.trim="loginForm.username"
            :placeholder="usernamePlaceholder"
            size="large"
            clearable>
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 密码 -->
        <el-form-item prop="password">
          <el-input
            v-model.trim="loginForm.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            show-password
            clearable>
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <!-- 记住我 -->
        <el-form-item>
          <div class="remember-forgot">
            <el-checkbox v-model="loginForm.remember">记住我</el-checkbox>
            <el-button type="primary" link @click="forgotPassword">忘记密码？</el-button>
          </div>
        </el-form-item>

        <!-- 登录按钮 -->
        <el-form-item>
          <el-button 
            type="primary" 
            :loading="loading"
            class="login-button"
            size="large"
            @click="handleLogin">
            <template #icon>
              <el-icon v-if="!loading"><Right /></el-icon>
            </template>
            {{ loading ? '登录中...' : '登录' }}
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 错误提示 -->
      <el-alert
        v-if="error"
        :title="error"
        type="error"
        show-icon
        :closable="true"
        @close="error = ''">
        <template #description>
          <p class="error-description">请检查输入信息是否正确</p>
        </template>
      </el-alert>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { User, Lock, School, Setting, Right } from '@element-plus/icons-vue'

const store = useStore()
const router = useRouter()
const loginFormRef = ref(null)

const loginForm = reactive({
  role: 'student',
  username: '',
  password: '',
  remember: false
})

const loading = ref(false)
const error = ref('')

// 根据角色显示不同的用户名提示
const usernamePlaceholder = computed(() => {
  switch (loginForm.role) {
    case 'student': return '请输入学号'
    case 'teacher': return '请输入工号'
    case 'admin': return '请输入管理员账号'
    default: return '请输入用户名'
  }
})

// 表单验证规则
const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在 6 到 20 个字符', trigger: 'blur' }
  ]
}

// 处理登录
const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
    
    loading.value = true
    error.value = ''

    // 模拟登录请求
    await new Promise(resolve => setTimeout(resolve, 1000))

    // 存储用户信息到 Vuex
    store.commit('setUser', {
      role: loginForm.role,
      username: loginForm.username
    })

    // 跳转到主页
    router.push('/home')
  } catch (err) {
    error.value = '登录失败：' + (err.message || '请检查输入信息')
  } finally {
    loading.value = false
  }
}

// 忘记密码
const forgotPassword = () => {
  // 实现忘记密码功能
  console.log('Forgot password clicked')
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #409EFF11 0%, #67C23A11 100%);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
}

.login-box {
  width: 100%;
  max-width: 460px;
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.logo-container {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: #409EFF11;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-icon {
  font-size: 40px;
  color: #409EFF;
}

.login-header h1 {
  font-size: 28px;
  color: #303133;
  margin: 0 0 10px;
}

.subtitle {
  color: #909399;
  font-size: 16px;
  margin: 10px 0;
}

.header-decoration {
  width: 60px;
  height: 4px;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  margin: 20px auto;
  border-radius: 2px;
}

.login-form {
  margin-top: 30px;
}

.role-group {
  width: 100%;
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
  gap: 10px;
}

.remember-forgot {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.login-button {
  width: 100%;
  height: 44px;
  font-size: 16px;
  letter-spacing: 2px;
}

.error-description {
  font-size: 12px;
  color: #F56C6C;
  margin: 5px 0 0;
}

/* 输入框样式优化 */
:deep(.el-input__wrapper) {
  padding: 0 15px;
}

:deep(.el-input__inner) {
  height: 44px;
}

:deep(.el-input__prefix) {
  font-size: 18px;
}

/* 动画效果 */
.login-box {
  animation: slideUp 0.5s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-box {
    margin: 20px;
    padding: 20px;
  }

  .role-group {
    flex-direction: column;
  }

  .el-radio-button {
    margin-bottom: 10px;
  }

  .remember-forgot {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
}
</style> 