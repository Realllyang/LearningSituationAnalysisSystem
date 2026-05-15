<template>
  <div class="analysis-container">
    <h2>学情分析</h2>

    <div v-if="loading" class="loading">
      <el-spinner></el-spinner>
      <p>分析中...</p>
    </div>

    <div v-else-if="error" class="error">
      <el-alert :title="error" type="error" show-icon />
    </div>

    <div v-else>
      <div class="action-buttons">
        <el-button type="primary" :loading="loading" @click="startAnalysis">
          开始分析
        </el-button>
      </div>

      <div v-if="analysisComplete" class="analysis-results">
        <div class="cluster-summary">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>学习群组分析</span>
                <el-tooltip content="基于学习行为将学生分为不同群组" placement="top">
                  <i class="el-icon-question"></i>
                </el-tooltip>
              </div>
            </template>
            <div class="cluster-groups">
              <div v-for="(group, index) in clusterSummary" :key="index" class="cluster-group">
                <h4>群组 {{ index + 1 }}</h4>
                <ul>
                  <li>平均任务完成数：{{ formatNumber(group['任务完成数']) }}</li>
                  <li>平均视频观看时长：{{ formatNumber(group['视频观看时长']) }}分钟</li>
                  <li>平均综合成绩：{{ formatNumber(group['综合成绩']) }}</li>
                  <li>平均测验成绩：{{ formatNumber(group['章节测验(20%)']) }}</li>
                  <li>平均作业成绩：{{ formatNumber(group['作业(25%)']) }}</li>
                </ul>
              </div>
            </div>
          </el-card>
        </div>

        <div class="visualization-charts">
          <el-card v-if="visualizationUrls.task_vs_score_clusters">
            <template #header>任务完成与成绩关系分析</template>
            <img :src="assetUrl(visualizationUrls.task_vs_score_clusters)" alt="聚类分析" class="chart-image">
          </el-card>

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

          <el-card v-if="visualizationUrls.quiz_scores">
            <template #header>测验成绩分布</template>
            <img :src="assetUrl(visualizationUrls.quiz_scores)" alt="测验分布" class="chart-image">
          </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import axios from 'axios'
import { apiUrl, assetUrl } from '../config/api'

export default {
  name: 'Analysis',
  setup() {
    const store = useStore()
    const router = useRouter()
    const loading = ref(false)
    const error = ref(null)
    const analysisComplete = ref(false)
    const clusterSummary = ref([])
    const visualizationUrls = ref({})
    const fileId = computed(() => store.state.uploadedFile?.id || localStorage.getItem('uploadedFileId'))

    const formatNumber = (num) => Number(num).toFixed(2)

    const startAnalysis = async () => {
      if (!fileId.value) {
        error.value = '请先上传数据文件'
        router.push('/upload')
        return
      }

      loading.value = true
      error.value = null

      try {
        const response = await axios.post(apiUrl(`/cluster?file_id=${fileId.value}`))
        clusterSummary.value = response.data.cluster_summary
        visualizationUrls.value = response.data.visualization_urls
        analysisComplete.value = true
      } catch (err) {
        error.value = '分析失败: ' + (err.response?.data?.detail || err.message)
      } finally {
        loading.value = false
      }
    }

    return {
      loading,
      error,
      analysisComplete,
      clusterSummary,
      visualizationUrls,
      startAnalysis,
      formatNumber,
      assetUrl,
    }
  },
}
</script>

<style scoped>
.analysis-container {
  max-width: 1200px;
  margin: 20px auto;
  padding: 20px;
}

.action-buttons {
  margin: 20px 0;
  text-align: center;
}

.analysis-results {
  margin-top: 30px;
}

.cluster-summary {
  margin-bottom: 30px;
}

.cluster-groups {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.cluster-group {
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.cluster-group h4 {
  margin-top: 0;
  color: #409EFF;
}

.cluster-group ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.cluster-group li {
  margin: 8px 0;
  color: #606266;
}

.visualization-charts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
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

.el-card {
  transition: all 0.3s ease;
}

.el-card:hover {
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.2);
}
</style>
