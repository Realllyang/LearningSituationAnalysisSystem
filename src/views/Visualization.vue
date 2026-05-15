<template>
  <div class="visualization-container">
    <h2>数据可视化</h2>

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
            :stroke-width="8"
          />
          <p>正在处理数据，请稍候...</p>
        </div>
      </el-card>
    </div>

    <div v-else-if="error" class="error">
      <el-alert :title="error" type="error" show-icon />
    </div>

    <div v-else class="charts-container">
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

      <div class="distribution-charts">
        <el-card v-if="visualizationUrls.task_completion">
          <template #header>任务完成情况分布</template>
          <img :src="assetUrl(visualizationUrls.task_completion)" alt="任务完成分布" class="chart-image">
        </el-card>

        <el-card v-if="visualizationUrls.video_watching">
          <template #header>视频观看时长分布</template>
          <img :src="assetUrl(visualizationUrls.video_watching)" alt="视频观看分布" class="chart-image">
        </el-card>

        <el-card v-if="visualizationUrls.comprehensive_scores">
          <template #header>综合成绩分布</template>
          <img :src="assetUrl(visualizationUrls.comprehensive_scores)" alt="成绩分布" class="chart-image">
        </el-card>
      </div>

      <div class="progress-section">
        <el-card>
          <template #header>学习进度</template>
          <div class="progress-items">
            <div class="progress-item">
              <span>任务完成率</span>
              <el-progress :percentage="completion_rate" :format="percentageFormat" />
            </div>
            <div class="progress-item">
              <span>视频观看进度</span>
              <el-progress :percentage="video_progress" :format="percentageFormat" />
            </div>
          </div>
        </el-card>
      </div>

      <div class="analysis-section">
        <el-card v-if="visualizationUrls.score_components">
          <template #header>
            <div class="card-header">
              <span>成绩组成分析</span>
            </div>
          </template>
          <img :src="assetUrl(visualizationUrls.score_components)" alt="成绩组成分析" class="chart-image">
        </el-card>
      </div>

      <div class="analysis-section">
        <el-card v-if="visualizationUrls.class_distribution">
          <template #header>
            <div class="card-header">
              <span>班级分布情况</span>
            </div>
          </template>
          <img :src="assetUrl(visualizationUrls.class_distribution)" alt="班级分布" class="chart-image">
        </el-card>
      </div>

      <div class="analysis-section">
        <el-card v-if="visualizationUrls.learning_progress">
          <template #header>
            <div class="card-header">
              <span>学习进度趋势</span>
            </div>
          </template>
          <img :src="assetUrl(visualizationUrls.learning_progress)" alt="学习进度趋势" class="chart-image">
        </el-card>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import axios from 'axios'
import { Loading } from '@element-plus/icons-vue'
import { apiUrl, assetUrl } from '../config/api'

export default {
  name: 'Visualization',
  components: { Loading },
  setup() {
    const store = useStore()
    const router = useRouter()
    const loading = ref(true)
    const error = ref(null)
    const fileId = computed(() => store.state.uploadedFile?.id || localStorage.getItem('uploadedFileId'))
    const classStats = ref({
      average_score: 0,
      max_score: 0,
      min_score: 0,
    })
    const completion_rate = ref(0)
    const video_progress = ref(0)
    const visualizationUrls = ref({})

    const formatNumber = (num) => Number(num).toFixed(2)
    const percentageFormat = (percentage) => `${percentage.toFixed(1)}%`

    const fetchAnalysisData = async () => {
      if (!fileId.value) {
        error.value = '未找到上传的文件信息'
        loading.value = false
        router.push('/upload')
        return
      }

      try {
        const response = await axios.post(apiUrl(`/analyze?file_id=${fileId.value}`))
        classStats.value = response.data.class_stats || classStats.value
        completion_rate.value = response.data.completion_rate || 0
        video_progress.value = response.data.video_progress || 0
        visualizationUrls.value = response.data.visualization_urls || {}
      } catch (err) {
        error.value = '数据加载失败: ' + (err.response?.data?.detail || err.message)
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchAnalysisData()
    })

    return {
      loading,
      error,
      classStats,
      completion_rate,
      video_progress,
      formatNumber,
      percentageFormat,
      visualizationUrls,
      assetUrl,
    }
  },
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
