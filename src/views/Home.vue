<template>
  <div class="home">
    <div class="hero-section">
      <h1>学情分析系统</h1>
      <p class="subtitle">智能分析学习数据，助力教学决策</p>
    </div>

    <div class="features-container">
      <el-row :gutter="30" class="menu-cards">
        <el-col :xs="24" :sm="8">
          <el-card shadow="hover" @click="$router.push('/upload')" class="feature-card">
            <div class="icon-wrapper">
              <i class="el-icon-upload"></i>
            </div>
            <h2>数据上传</h2>
            <p>支持CSV或Excel格式的数据文件上传，轻松导入学习数据</p>
            <el-button type="primary" plain>开始上传</el-button>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="8">
          <el-card shadow="hover" @click="$router.push('/visualization')" class="feature-card">
            <div class="icon-wrapper">
              <i class="el-icon-data-line"></i>
            </div>
            <h2>数据可视化</h2>
            <p>直观展示学习数据趋势，多维度统计图表分析</p>
            <el-button type="success" plain>查看图表</el-button>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="8">
          <el-card shadow="hover" @click="$router.push('/analysis')" class="feature-card">
            <div class="icon-wrapper">
              <i class="el-icon-reading"></i>
            </div>
            <h2>学情分析</h2>
            <p>深度分析学习行为，智能生成个性化学情报告</p>
            <el-button type="warning" plain>开始分析</el-button>
          </el-card>
        </el-col>
      </el-row>
    </div>

    
  </div>
</template>

<style scoped>
.home {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.hero-section {
  text-align: center;
  padding: 40px 0;
  margin-bottom: 40px;
  background: linear-gradient(135deg, #409EFF11 0%, #67C23A11 100%);
  border-radius: 8px;
}

.hero-section h1 {
  font-size: 2.5em;
  color: #303133;
  margin-bottom: 16px;
}

.subtitle {
  font-size: 1.2em;
  color: #606266;
  margin: 0;
}

.features-container {
  margin-bottom: 40px;
}

.feature-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 30px 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.icon-wrapper {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: #409EFF11;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
}

.icon-wrapper i {
  font-size: 30px;
  color: #409EFF;
}

.feature-card h2 {
  font-size: 1.5em;
  color: #303133;
  margin: 16px 0;
}

.feature-card p {
  color: #606266;
  margin-bottom: 20px;
  flex-grow: 1;
}

.info-section {
  margin-top: 40px;
}

.info-card {
  height: 100%;
  transition: all 0.3s ease;
}

.info-card:hover {
  transform: translateY(-5px);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header span {
  font-size: 1.2em;
  font-weight: bold;
  color: #303133;
}

.info-card ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.info-card ul li {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  color: #606266;
}

.info-card ul li i {
  color: #67C23A;
  margin-right: 12px;
  font-size: 1.2em;
}

.info-card ol {
  padding-left: 24px;
  margin: 0;
}

.info-card ol li {
  color: #606266;
  margin-bottom: 16px;
  padding-left: 8px;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .hero-section {
    padding: 30px 0;
  }

  .hero-section h1 {
    font-size: 2em;
  }

  .feature-card {
    margin-bottom: 20px;
  }

  .info-card {
    margin-bottom: 20px;
  }

  .el-col-sm-12 {
    margin-bottom: 20px;
  }
}
</style>
