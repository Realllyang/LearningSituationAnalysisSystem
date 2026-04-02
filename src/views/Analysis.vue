<template>
    <div class="analysis-container">
      <h2>学情分析</h2>
  
      <!-- 加载状态 -->
      <div v-if="loading" class="loading">
        <el-spinner></el-spinner>
        <p>分析中...</p>
      </div>
  
      <div v-else-if="error" class="error">
        <el-alert
          :title="error"
          type="error"
          show-icon>
        </el-alert>
      </div>
  
      <div v-else>
        <!-- 分析按钮 -->
        <div class="action-buttons">
          <el-button 
            type="primary" 
            @click="startAnalysis"
            :loading="loading">
            开始分析
          </el-button>
        </div>
  
        <!-- 分析结果展示 -->
        <div v-if="analysisComplete" class="analysis-results">
          <!-- 聚类结果总结 -->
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
  
          <!-- 可视化图表展示 -->
          <div class="visualization-charts">
            <!-- 聚类散点图 -->
            <el-card v-if="visualizationUrls.task_vs_score_clusters">
              <template #header>任务完成与成绩关系分析</template>
              <img :src="baseUrl + visualizationUrls.task_vs_score_clusters" alt="聚类分析" class="chart-image">
            </el-card>
  
            <!-- 其他分布图 -->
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
  
            <el-card v-if="visualizationUrls.quiz_scores">
              <template #header>测验成绩分布</template>
              <img :src="baseUrl + visualizationUrls.quiz_scores" alt="测验分布" class="chart-image">
            </el-card>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref, computed } from 'vue'
  import { useStore } from 'vuex'
  import { useRouter } from 'vue-router'
  import axios from 'axios'
  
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
      const baseUrl = 'http://localhost:8000'
  
      // 从store获取上传的文件ID
      const fileId = computed(() => store.state.uploadedFile?.id)
  
      // 格式化数字
      const formatNumber = (num) => {
        return Number(num).toFixed(2)
      }
  
      // 开始分析
      const startAnalysis = async () => {
        if (!fileId.value) {
          error.value = '请先上传数据文件'
          return
        }
  
        loading.value = true
        error.value = null
  
        try {
          const response = await axios.post(`${baseUrl}/api/cluster?file_id=${fileId.value}`)
          console.log('Cluster analysis response:', response.data)
  
          // 更新数据
          clusterSummary.value = response.data.cluster_summary
          visualizationUrls.value = response.data.visualization_urls
          analysisComplete.value = true
  
        } catch (err) {
          console.error('Analysis error:', err)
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
        baseUrl,
        startAnalysis,
        formatNumber
      }
    }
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