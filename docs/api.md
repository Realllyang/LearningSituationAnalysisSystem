# API 文档

## 文档入口

- Swagger UI：`/docs`
- ReDoc：`/redoc`
- OpenAPI：`/openapi.json`

本地开发时：

- [http://localhost:8000/docs](http://localhost:8000/docs)

Docker 部署时：

- [http://localhost:8080/docs](http://localhost:8080/docs)

## 认证

当前版本未接入后端鉴权，接口默认开放。这适合课程项目演示，不适合直接用于生产环境。

## 接口总览

### `GET /api/test`

健康检查。

响应示例：

```json
{
  "message": "API 服务器运行正常"
}
```

### `POST /api/upload`

上传学习数据文件。

请求类型：

- `multipart/form-data`

字段：

- `file`

成功响应示例：

```json
{
  "message": "文件上传成功",
  "file_id": "20260515000101000000",
  "filename": "sample.csv"
}
```

### `POST /api/analyze?file_id=...`

对上传文件执行统计分析并生成基础图表。

返回内容包括：

- `class_stats`
- `component_stats`
- `completion_rate`
- `video_progress`
- `visualization_urls`

### `POST /api/cluster?file_id=...`

执行聚类分析并生成聚类图和分布图。

返回内容包括：

- `cluster_summary`
- `clustered_file_id`
- `visualization_urls`

### `GET /api/report/student/{student_id}?file_id=...`

生成学生报告，返回报告图片路径。

### `GET /api/report/teacher/{class_name}?file_id=...`

生成班级报告，返回报告图片路径。

### `GET /api/report/admin?file_id=...`

生成学校报告，返回报告图片路径。

## 样例调用

### 1. 上传数据

```bash
curl -F "file=@api/sample_data_template.csv" http://localhost:8000/api/upload
```

### 2. 分析

```bash
curl -X POST "http://localhost:8000/api/analyze?file_id=<file_id>"
```

### 3. 聚类

```bash
curl -X POST "http://localhost:8000/api/cluster?file_id=<file_id>"
```

### 4. 生成班级报告

```bash
curl "http://localhost:8000/api/report/teacher/软件技术2401?file_id=<file_id>"
```

## 数据要求

上传文件必须至少包含：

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
- `任务完成数`
- `视频观看时长`
- `课程视频进度`

## 错误处理

常见错误：

- `400`：文件格式不支持、字段缺失、字段内容格式错误
- `404`：`file_id` 对应数据不存在，或未先完成聚类分析
- `500`：后端绘图、文件读写或数据处理异常
