# 学情分析系统

一个面向教学场景的学生学习数据分析平台，支持学习数据上传、统计分析、学习行为聚类和报告生成。当前仓库已经补齐本地运行、Docker 部署、接口测试和 GitHub Actions 自动化构建所需基础文件，适合继续做毕设包装、答辩演示和工程化展示。

## 当前能力

- 前端：Vue 3 + Vite
- 后端：FastAPI
- 分析能力：Pandas、Matplotlib、Seaborn、Scikit-learn
- 部署方式：本地运行、Docker Compose
- 自动化：Pytest 接口测试、GitHub Actions CI
- API 文档：FastAPI `/docs`、OpenAPI `/openapi.json`

## 目录结构

```text
student-learning-app/
├── api/
│   ├── main.py                 # FastAPI 主入口
│   ├── run.py                  # 本地开发启动脚本
│   ├── requirements.txt        # 后端运行依赖
│   ├── requirements-dev.txt    # 后端测试依赖
│   ├── tests/                  # 接口测试
│   ├── Dockerfile              # 后端镜像构建文件
│   ├── SimHei.ttf              # 中文字体
│   ├── sample_data_template.csv
│   └── sample_data_50.csv       # 50 条脱敏测试数据
├── src/                        # 前端源码
├── .github/workflows/ci.yml    # GitHub Actions
├── docker-compose.yml          # 本地容器化编排
├── frontend.Dockerfile         # 前端镜像构建文件
├── nginx.conf                  # 前端 Nginx 代理配置
├── .env.example                # 环境变量样例
└── docs/
    ├── api.md
    └── deployment.md
```

## 环境变量

项目默认值已经足够本地运行，但建议按 `.env.example` 明确配置。

### 前端

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | 前端请求后端接口的基础路径 |

### 后端

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `APP_CORS_ORIGINS` | `*` | 允许访问的前端来源 |
| `APP_DATA_DIR` | `uploaded_data` | 上传数据目录 |
| `APP_STATIC_DIR` | `static` | 图表输出目录 |
| `APP_DOWNLOAD_DIR` | `downloads` | 报告输出目录 |
| `APP_FONT_PATH` | `SimHei.ttf` | 中文字体路径 |
| `APP_PORT` | `8000` | 后端端口 |
| `APP_RELOAD` | `true` | 本地开发是否启用热重载 |

## 本地开发

### 1. 前端

```bash
npm install
npm run dev
```

Vite 已配置代理，默认将 `/api`、`/static`、`/downloads` 转发到 `http://localhost:8000`。

### 2. 后端

建议使用虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt -r api/requirements-dev.txt
cd api
python run.py
```

### 3. 接口文档

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- OpenAPI JSON: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

## Docker 本地部署

构建并启动：

```bash
mkdir -p runtime/uploaded_data runtime/static runtime/downloads
docker compose up --build
```

访问地址：

- 前端：`http://localhost:8080`
- 后端：`http://localhost:8000`
- API 文档：`http://localhost:8080/docs` 或 `http://localhost:8000/docs`

停止服务：

```bash
docker compose down
```

## 接口测试

运行接口测试：

```bash
pytest api/tests -q
```

当前测试覆盖：

- 文件上传
- 缺失字段校验
- 统计分析
- 聚类分析
- 学生/班级/学校报告生成

## 主要接口

| 方法 | 接口 | 说明 |
| --- | --- | --- |
| `POST` | `/api/upload` | 上传学习数据文件 |
| `POST` | `/api/analyze?file_id=...` | 生成统计分析结果 |
| `POST` | `/api/cluster?file_id=...` | 执行聚类分析 |
| `GET` | `/api/report/student/{student_id}?file_id=...` | 生成学生报告 |
| `GET` | `/api/report/teacher/{class_name}?file_id=...` | 生成班级报告 |
| `GET` | `/api/report/admin?file_id=...` | 生成学校报告 |
| `GET` | `/api/test` | 健康检查 |

注意：报告接口现在显式要求 `file_id`，避免不同测试轮次或不同用户之间共享同一个全局中间文件。

## 测试数据格式

上传文件必须包含以下字段：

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

字段格式示例：

- `任务完成数`：`18/20`
- `视频观看时长`：`260分钟`
- `课程视频进度`：`18/20`

可直接使用脱敏样例：

- [api/sample_data_template.csv](/Users/realllyang/毕设内容/student-learning-app/api/sample_data_template.csv)
- [api/sample_data_50.csv](/Users/realllyang/毕设内容/student-learning-app/api/sample_data_50.csv)

其中 `sample_data_50.csv` 包含 50 条学生记录，覆盖 2 个班级和多个学习表现层次，适合测试上传、分析、聚类和报告生成完整链路。

## GitHub Actions

当前 CI 工作流位于：

- [.github/workflows/ci.yml](/Users/realllyang/毕设内容/student-learning-app/.github/workflows/ci.yml)

执行内容：

1. 安装前端依赖并构建
2. 安装后端依赖并运行 pytest
3. 构建前后端 Docker 镜像

## 文档

- [docs/api.md](/Users/realllyang/毕设内容/student-learning-app/docs/api.md)
- [docs/deployment.md](/Users/realllyang/毕设内容/student-learning-app/docs/deployment.md)

## 当前已知限制

- 登录仍然是前端模拟登录，未接入真实认证
- 当前报告导出仍为 PNG，未做更完整的 PDF/Excel 产品化输出
- 前端主要面向管理员/教师视角，学生视角未完全开放

## 后续建议

- 增加数据库和真实用户权限体系
- 将图表和报告结果与用户会话进一步绑定
- 为前端增加更系统的单元测试和 E2E 测试
- 在 CI 中补充镜像推送、版本号和发布流程
