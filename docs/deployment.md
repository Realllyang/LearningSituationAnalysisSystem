# 部署说明

## 目标

本项目提供两种部署方式：

1. 本地开发模式
2. Docker Compose 容器化部署

## 本地开发部署

### 前置条件

- Node.js 20 左右版本
- Python 3.11 左右版本
- `pip`

### 启动前端

```bash
npm install
npm run dev
```

默认地址：

- `http://localhost:5173`

### 启动后端

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt -r api/requirements-dev.txt
cd api
python run.py
```

默认地址：

- `http://localhost:8000`

## Docker Compose 部署

### 前置条件

- Docker
- Docker Compose Plugin

### 目录准备

```bash
mkdir -p runtime/uploaded_data runtime/static runtime/downloads
```

### 构建并启动

```bash
docker compose up --build
```

### 访问地址

- 前端：`http://localhost:8080`
- 后端：`http://localhost:8000`
- API 文档：`http://localhost:8080/docs`

本地 Docker 部署已完成实机验证：前端、后端探活接口和上传-分析-聚类-报告生成链路均可正常访问。首次构建会下载 Node、Nginx、Python 和科学计算依赖，耗时较长属于正常情况。

### 停止

```bash
docker compose down
```

## 数据持久化

Compose 已将后端运行产物映射到本地目录：

- `runtime/uploaded_data`
- `runtime/static`
- `runtime/downloads`

这意味着容器重建后，上传文件和生成报告不会直接丢失。

## GitHub Actions 流程

CI 文件：

- `.github/workflows/ci.yml`

默认执行：

1. 安装前端依赖
2. 构建前端
3. 安装后端依赖
4. 运行 `pytest api/tests -q`
5. 构建后端 Docker 镜像
6. 构建前端 Docker 镜像

## 建议的后续增强

- 使用 GitHub Container Registry 推送镜像
- 增加镜像版本号和标签策略
- 加入前端 E2E 测试
- 增加生产环境 `.env` 管理和密钥注入
