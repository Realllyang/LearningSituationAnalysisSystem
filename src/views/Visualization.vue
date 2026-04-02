<template>
  <div class="visualization-container">
    <h2>数据可视化</h2>

    <!-- 修改加载状态显示 -->
    <div v-if="loading" class="loading">
      <el-card class="loading-card">
        <template #header>
          <div class="card-header">
            <el-icon class="is-loading"><Loading /></el-icon>
            <span>数据加载中...</span>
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
          <p>正在处理数据，请稍候...</p>
        </div>
      </el-card>
    </div>

    <div v-else-if="error" class="error">
      <el-alert
        :title="error"
        type="error"
        show-icon>
      </el-alert>
    </div>

    <div v-else class="charts-container">
      <!-- 成绩统计卡片 -->
      <div class="stats-cards">
        <el-card class="stat-card">
          <template #header>班级平均成绩</template>
          <div class="stat-value">{{ formatNumber(classStats.average_score) }}</div>
        </el-card>
        <el-card class="stat-card">
          <template #header>最高成绩</template>
          <div class="stat-value">{{ formatNumber(classStats.max_score) }}</div>
        </el-card>
        <el-card class="stat-card">
          <template #header>最低成绩</template>
          <div class="stat-value">{{ formatNumber(classStats.min_score) }}</div>
        </el-card>
      </div>

      <!-- 成绩构成饼图 -->
<!--      <div class="chart-wrapper">-->
<!--        <div id="pieChart" ref="pieChart" class="chart"></div>-->
<!--      </div>-->

      <!-- 分布图展示 -->
      <div class="distribution-charts">
        <el-card v-if="visualizationUrls.task_completion">
          <template #header>任务完成情况分布</template>
          <img :src="baseUrl + visualizationUrls.task_completion" alt="任务完成分布" class="chart-image">
        </el-card>
        
        <el-card v-if="visualizationUrls.video_watching">
          <template #header>视频观看时长分布</template>
          <img :src="baseUrl + visualizationUrls.video_watching" alt="视频观看分布" class="chart-image">
        </el-card>
        
        <el-card v-if="visualizationUrls.comprehensive_scores">
          <template #header>综合成绩分布</template>
          <img :src="baseUrl + visualizationUrls.comprehensive_scores" alt="成绩分布" class="chart-image">
        </el-card>
      </div>

      <!-- 任务完成情况 -->
      <div class="progress-section">
        <el-card>
          <template #header>学习进度</template>
          <div class="progress-items">
            <div class="progress-item">
              <span>任务完成率</span>
              <el-progress 
                :percentage="completion_rate"
                :format="percentageFormat">
              </el-progress>
            </div>
            <div class="progress-item">
              <span>视频观看进度</span>
              <el-progress 
                :percentage="video_progress"
                :format="percentageFormat">
              </el-progress>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 成绩组成分析 -->
      <div class="analysis-section">
        <el-card v-if="visualizationUrls.score_components">
          <template #header>
            <div class="card-header">
              <span>成绩组成分析</span>
              <el-tooltip content="展示各个评分组成部分的平均得分情况" placement="top">
                <i class="el-icon-question"></i>
              </el-tooltip>
            </div>
          </template>
          <img :src="baseUrl + visualizationUrls.score_components" alt="成绩组成分析" class="chart-image">
        </el-card>
      </div>

      <!-- 班级分布 -->
      <div class="analysis-section">
        <el-card v-if="visualizationUrls.class_distribution">
          <template #header>
            <div class="card-header">
              <span>班级分布情况</span>
              <el-tooltip content="展示不同班级的学生人数分布" placement="top">
                <i class="el-icon-question"></i>
              </el-tooltip>
            </div>
          </template>
          <img :src="baseUrl + visualizationUrls.class_distribution" alt="班级分布" class="chart-image">
        </el-card>
      </div>

      <!-- 学习进度趋势 -->
      <div class="analysis-section">
        <el-card v-if="visualizationUrls.learning_progress">
          <template #header>
            <div class="card-header">
              <span>学习进度趋势</span>
              <el-tooltip content="展示学生视频观看时长的整体趋势" placement="top">
                <i class="el-icon-question"></i>
              </el-tooltip>
            </div>
          </template>
          <img :src="baseUrl + visualizationUrls.learning_progress" alt="学习进度趋势" class="chart-image">
        </el-card>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed, nextTick, onUnmounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import axios from 'axios'
import * as echarts from 'echarts'
import { Loading } from '@element-plus/icons-vue'

export default {
  name: 'Visualization',
  components: { Loading },
  setup() {
    const store = useStore()
    const router = useRouter()
    const loading = ref(true)
    const error = ref(null)
    const pieChart = ref(null)
    
    // 从store获取上传的文件ID
    const fileId = computed(() => {
      return store.state.uploadedFile?.id || localStorage.getItem('uploadedFileId')
    })

    // 数据状态
    const classStats = ref({
      average_score: 0,
      max_score: 0,
      min_score: 0
    })
    const componentStats = ref({
      video: 0,
      quiz: 0,
      homework: 0,
      exam: 0
    })
    const completion_rate = ref(0)
    const video_progress = ref(0)

    let chart = null

    const baseUrl = 'http://localhost:8000'
    const visualizationUrls = ref({})

    // 格式化数字
    const formatNumber = (num) => {
      return Number(num).toFixed(2)
    }

    // 格式化百分比
    const percentageFormat = (percentage) => {
      return percentage.toFixed(1) + '%'
    }

    // 初始化饼图
    const initPieChart = async () => {
      // 等待 DOM 更新
      await nextTick()
      
      // 如果已有实例，先销毁
      if (chart) {
        chart.dispose()
      }

      // 确保 DOM 元素存在
      const chartDom = document.getElementById('pieChart')
      if (!chartDom) {
        console.error('Chart DOM not found')
        return
      }

      // 初始化图表
      chart = echarts.init(chartDom)
      
      const option = {
        title: {
          text: '成绩构成分析',
          left: 'center'
        },
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c}分 ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left'
        },
        series: [{
          type: 'pie',
          radius: '60%',
          data: [
            { value: componentStats.value.video, name: '视频成绩(40%)' },
            { value: componentStats.value.quiz, name: '测验成绩(20%)' },
            { value: componentStats.value.homework, name: '作业成绩(25%)' },
            { value: componentStats.value.exam, name: '考试成绩(15%)' }
          ],
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
      
      // 设置图表配置
      chart.setOption(option)
    }

    // 获取分析数据
    const fetchAnalysisData = async () => {
      if (!fileId.value) {
        error.value = '未找到上传的文件信息'
        loading.value = false
        router.push('/upload')
        return
      }

      try {
        console.log('Analyzing file with ID:', fileId.value)
        const response = await axios.post(`${baseUrl}/api/analyze?file_id=${fileId.value}`)
        console.log('Analysis response:', response.data)

        if (!response.data) {
          throw new Error('服务器返回数据为空')
        }

        // 更新数据
        classStats.value = response.data.class_stats || {
          average_score: 0,
          max_score: 0,
          min_score: 0
        }
        componentStats.value = response.data.component_stats || {
          video: 0,
          quiz: 0,
          homework: 0,
          exam: 0
        }
        completion_rate.value = response.data.completion_rate || 0
        video_progress.value = response.data.video_progress || 0
        visualizationUrls.value = response.data.visualization_urls || {}

        // 初始化图表
        await initPieChart()
      } catch (err) {
        console.error('Analysis error:', err)
        error.value = '数据加载失败: ' + (err.response?.data?.detail || err.message)
        
        // 如果是 404 错误，可能是文件不存在，跳转回上传页面
        if (err.response?.status === 404) {
          localStorage.removeItem('uploadedFileId')
          store.commit('setUploadedFile', null)
          setTimeout(() => {
            router.push('/upload')
          }, 2000)
        }
      } finally {
        loading.value = false
      }
    }

    // 添加窗口大小变化监听
    onMounted(() => {
      fetchAnalysisData()
      window.addEventListener('resize', () => {
        if (chart) {
          chart.resize()
        }
      })
    })

    // 添加组件卸载时的清理
    onUnmounted(() => {
      if (chart) {
        chart.dispose()
      }
      window.removeEventListener('resize', () => {
        if (chart) {
          chart.resize()
        }
      })
    })

    return {
      loading,
      error,
      pieChart,
      classStats,
      completion_rate,
      video_progress,
      formatNumber,
      percentageFormat,
      baseUrl,
      visualizationUrls
    }
  }
}
</script>

<style scoped>
.visualization-container {
  max-width: 1200px;
  margin: 20px auto;
  padding: 20px;
}

.loading, .error {
  text-align: center;
  margin: 50px 0;
}

.charts-container {
  margin-top: 30px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  text-align: center;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-value {
  font-size: 24px;
  color: #409EFF;
  font-weight: bold;
}

.chart-wrapper {
  margin: 30px 0;
}

.chart {
  height: 400px;
  width: 100%;
}

.distribution-charts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.chart-image {
  width: 100%;
  height: auto;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.chart-image:hover {
  transform: scale(1.02);
}

.progress-section {
  margin: 30px 0;
}

.progress-items {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.progress-item {
  display: flex;
  align-items: center;
  gap: 20px;
}

.progress-item span {
  min-width: 100px;
}

.el-card {
  transition: all 0.3s ease;
}

.el-card:hover {
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.2);
}

.analysis-section {
  margin: 30px 0;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header .el-icon-question {
  font-size: 16px;
  color: #909399;
  cursor: pointer;
}

.card-header .el-icon-question:hover {
  color: #409EFF;
}

@media (min-width: 1200px) {
  .analysis-section {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }
}

@media (max-width: 768px) {
  .stats-cards {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    margin-bottom: 20px;
  }

  .distribution-charts {
    grid-template-columns: 1fr;
    margin-top: 15px;
  }

  .stat-value {
    font-size: 20px;
  }
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.loading-card {
  width: 100%;
  max-width: 400px;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px;
  gap: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style> 