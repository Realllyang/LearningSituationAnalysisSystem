# 学情分析系统

一个面向教学场景的学生学习数据分析平台，支持学习数据上传、可视化展示、聚类分析与报告生成，适合作为毕设项目展示。项目采用前后端分离方式开发，前端基于 Vue 3 + Vite，后端基于 FastAPI。

## 项目简介

本项目围绕“学生学习行为与成绩分析”展开，目标是将课程学习平台中的数据进行结构化处理，并以图表和报告的形式辅助教师或管理员了解班级整体学习情况。

当前项目已经实现了以下主流程：

1. 登录进入系统
2. 上传 CSV / Excel 学习数据
3. 自动生成统计结果与图表
4. 基于学习行为进行聚类分析
5. 生成班级或学校层面的学情报告

## 功能模块

### 1. 登录模块

- 使用前端本地模拟登录
- 登录状态保存在 `localStorage` 与 Vuex 中
- 当前登录页界面默认开放管理员角色入口

### 2. 数据上传

- 支持上传 `.csv`、`.xlsx`、`.xls` 文件
- 后端对上传文件进行字段校验
- 上传成功后生成 `file_id`，供后续分析使用

### 3. 数据可视化

- 展示班级平均分、最高分、最低分
- 展示任务完成情况分布图
- 展示视频观看时长分布图
- 展示综合成绩分布图
- 展示学习进度百分比

### 4. 学情分析

- 基于 `KMeans` 对学生学习行为进行聚类
- 输出不同群组的学习特征摘要
- 展示任务完成数与综合成绩关系图
- 展示多类成绩分布图

### 5. 报告生成

- 支持生成班级报告
- 支持生成学校整体报告
- 报告以图片形式输出到后端 `downloads/` 目录

## 技术栈

### 前端

- Vue 3
- Vite
- Vue Router
- Vuex
- Element Plus
- Axios
- ECharts

### 后端

- FastAPI
- Uvicorn
- Pandas
- Matplotlib
- Seaborn
- Scikit-learn
- NumPy
- SciPy
- ReportLab

## 项目结构

```text
student-learning-app/
├── src/                      # 前端源码
│   ├── router/               # 路由配置
│   ├── store/                # Vuex 状态管理
│   ├── views/                # 页面视图
│   │   ├── Login.vue         # 登录页
│   │   ├── Home.vue          # 首页
│   │   ├── Upload.vue        # 数据上传
│   │   ├── Visualization.vue # 数据可视化
│   │   ├── Analysis.vue      # 聚类分析
│   │   └── Report.vue        # 报告生成
│   └── main.js               # 前端入口
├── public/                   # 前端静态资源
├── api/                      # FastAPI 后端
│   ├── main.py               # API 主入口
│   ├── run.py                # 本地启动脚本
│   ├── requirements.txt      # Python 依赖
│   ├── uploaded_data/        # 上传后的数据文件
│   ├── static/               # 分析生成的图表
│   └── downloads/            # 生成的报告文件
├── package.json              # 前端依赖
└── README.md
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/Realllyang/LearningSituationAnalysisSystem.git
cd LearningSituationAnalysisSystem
```

### 2. 启动前端

```bash
npm install
npm run dev
```

前端默认运行在：

```text
http://localhost:5173
```

### 3. 启动后端

建议新开一个终端：

```bash
cd api
pip install -r requirements.txt
python run.py
```

后端默认运行在：

```text
http://localhost:8000
```

### 4. 如果后端缺少额外依赖

根据当前源码，后端分析与绘图还会用到以下库；如果本地启动时报缺包，可补充安装：

```bash
pip install matplotlib seaborn scikit-learn numpy scipy openpyxl xlsxwriter
```

## 示例数据

出于隐私保护考虑，仓库中的真实学生数据、分析结果和导出报告已在公开上传前移除。

如果你想快速体验项目，可以参考脱敏模板文件：

```text
api/sample_data_template.csv
```

你也可以按 README 中的数据字段要求，准备自己的 CSV 或 Excel 文件进行测试。

## 使用流程

1. 打开前端页面并登录系统
2. 进入“数据上传”页面上传学习数据文件
3. 上传成功后跳转到“数据可视化”页面查看统计结果
4. 进入“学情分析”页面执行聚类分析
5. 进入“报告生成”页面下载班级或学校报告

## 数据格式要求

### 上传校验必需字段

后端上传接口会校验以下字段是否存在：

- `学生姓名`
- `学号/工号`
- `院系`
- `专业`
- `班级`
- `课程音视频(40%)`
- `章节测验(20%)`
- `作业(25%)`
- `考试(15%)`
- `综合成绩`

### 为保证分析与报告功能正常，建议同时包含以下字段

- `任务完成数`
- `视频观看时长`
- `课程视频进度`

### 字段示例

- `任务完成数`：`8/10`
- `视频观看时长`：`120分钟`
- `课程视频进度`：`15/20`

如果缺少上述行为数据字段，文件可能可以上传成功，但在可视化、聚类分析或报告生成阶段报错。

## 主要接口

| 方法 | 接口 | 说明 |
| --- | --- | --- |
| POST | `/api/upload` | 上传学习数据文件 |
| POST | `/api/analyze?file_id=xxx` | 生成统计分析结果 |
| POST | `/api/cluster?file_id=xxx` | 执行聚类分析 |
| GET | `/api/report/student/{student_id}` | 生成学生报告 |
| GET | `/api/report/teacher/{class_name}` | 生成班级报告 |
| GET | `/api/report/admin` | 生成学校报告 |
| GET | `/api/test` | 测试后端服务是否可用 |

## 当前项目特点

- 前后端分离，适合课程设计或毕设展示
- 支持从原始学习数据到分析结果的完整流程
- 输出结果直观，便于教师快速了解班级学习情况
- 包含图表与报告生成功能，适合答辩演示

## 当前已知情况

- 登录功能目前为前端模拟登录，未接入真实用户认证
- 前端当前主要围绕管理员视角进行展示
- 后端 `requirements.txt` 未完全覆盖源码中使用的所有分析依赖
- 公开仓库已移除真实学生数据、生成图表与报告文件

## 后续可拓展方向

- 接入真实数据库与用户权限系统
- 支持学生个人视角与教师视角的完整页面流程
- 增加更多预测模型与学习预警能力
- 优化报告样式，支持 PDF / Excel / 图片多格式导出
- 增加 Docker 部署与环境配置说明

## 适用场景

- 毕业设计展示
- 教学数据分析原型系统
- 学习行为分析课程项目
- 前后端分离项目练习

## License

如需开源发布，建议补充你的许可证信息，例如 `MIT`。
