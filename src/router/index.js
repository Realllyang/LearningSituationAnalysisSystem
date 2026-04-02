import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Home from '../views/Home.vue'
import Upload from '../views/Upload.vue'
import Visualization from '../views/Visualization.vue'
import Analysis from '../views/Analysis.vue'
import Report from '../views/Report.vue'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { 
      title: '登录 - 学情分析系统'
    }
  },
  {
    path: '/home',
    name: 'Home',
    component: Home,
    meta: { 
      requiresAuth: true,
      title: '首页 - 学情分析系统'
    }
  },
  {
    path: '/upload',
    name: 'Upload',
    component: Upload,
    meta: { 
      requiresAuth: true,
      title: '数据上传 - 学情分析系统'
    }
  },
  {
    path: '/visualization',
    name: 'Visualization',
    component: Visualization,
    meta: { 
      requiresAuth: true,
      title: '数据可视化 - 学情分析系统'
    }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: Analysis,
    meta: { 
      requiresAuth: true,
      title: '学情分析 - 学情分析系统'
    }
  },
  {
    path: '/report',
    name: 'Report',
    component: Report,
    meta: { 
      requiresAuth: true,
      title: '报告生成 - 学情分析系统'
    }
  }
]

const router = createRouter({
  history: createWebHistory('/'),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title
  }

  const isAuthenticated = !!localStorage.getItem('user')
  
  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else {
    next()
  }
})

export default router 