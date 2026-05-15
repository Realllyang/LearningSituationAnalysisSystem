import io
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

import matplotlib

matplotlib.use("Agg")

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from matplotlib.font_manager import FontProperties
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


API_DIR = Path(__file__).resolve().parent


def _resolve_env_path(env_name: str, default_relative_path: str) -> Path:
    value = Path(os.getenv(env_name, default_relative_path))
    if value.is_absolute():
        return value
    return API_DIR / value


@dataclass
class AppSettings:
    data_dir: Path
    static_dir: Path
    downloads_dir: Path
    font_path: Path
    cors_origins: list[str]

    def raw_file_path(self, file_id: str) -> Path:
        return self.data_dir / f"{file_id}.csv"

    def clustered_file_path(self, file_id: str) -> Path:
        return self.data_dir / f"{file_id}_clustered.csv"

    def static_file_path(self, file_id: str, filename: str) -> Path:
        target_dir = self.static_dir / file_id
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / filename

    def static_file_url(self, file_id: str, filename: str) -> str:
        return f"/static/{file_id}/{filename}"

    def download_file_path(self, file_id: str, filename: str) -> Path:
        target_dir = self.downloads_dir / file_id
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / filename

    def download_file_url(self, file_id: str, filename: str) -> str:
        return f"/downloads/{file_id}/{filename}"


def get_settings() -> AppSettings:
    raw_origins = os.getenv("APP_CORS_ORIGINS", "*")
    cors_origins = ["*"] if raw_origins.strip() == "*" else [item.strip() for item in raw_origins.split(",") if item.strip()]
    settings = AppSettings(
        data_dir=_resolve_env_path("APP_DATA_DIR", "uploaded_data"),
        static_dir=_resolve_env_path("APP_STATIC_DIR", "static"),
        downloads_dir=_resolve_env_path("APP_DOWNLOAD_DIR", "downloads"),
        font_path=_resolve_env_path("APP_FONT_PATH", "SimHei.ttf"),
        cors_origins=cors_origins,
    )
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.static_dir.mkdir(parents=True, exist_ok=True)
    settings.downloads_dir.mkdir(parents=True, exist_ok=True)
    return settings


UPLOAD_REQUIRED_COLUMNS = [
    "学生姓名",
    "学号/工号",
    "院系",
    "专业",
    "班级",
    "课程音视频(40%)",
    "章节测验(20%)",
    "作业(25%)",
    "考试(15%)",
    "综合成绩",
    "任务完成数",
    "视频观看时长",
    "课程视频进度",
]

ANALYSIS_REQUIRED_COLUMNS = [
    "综合成绩",
    "课程音视频(40%)",
    "章节测验(20%)",
    "作业(25%)",
    "考试(15%)",
    "任务完成数",
    "视频观看时长",
    "课程视频进度",
]


def configure_matplotlib(font_path: Path) -> FontProperties:
    plt.rcParams["axes.unicode_minus"] = False
    if font_path.exists():
        mpl.rcParams["font.family"] = ["SimHei"]
        return FontProperties(fname=str(font_path))
    mpl.rcParams["font.family"] = ["sans-serif"]
    return FontProperties()


def validate_required_columns(df: pd.DataFrame, required_columns: list[str], error_prefix: str) -> None:
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"{error_prefix}缺少必要字段: {', '.join(missing_columns)}",
        )


def parse_ratio_series(series: pd.Series, field_name: str) -> tuple[pd.Series, pd.Series]:
    try:
        current = series.astype(str).str.split("/").str[0].astype(float)
        total = series.astype(str).str.split("/").str[1].astype(float)
        return current, total
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"{field_name}格式错误，应为 已完成/总数。原始错误: {exc}") from exc


def parse_minutes_series(series: pd.Series, field_name: str) -> pd.Series:
    try:
        return series.astype(str).str.rstrip("分钟").astype(float)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"{field_name}格式错误，应为 xxx分钟。原始错误: {exc}") from exc


def read_uploaded_dataframe(file: UploadFile, contents: bytes) -> pd.DataFrame:
    if file.filename.endswith(".csv"):
        return pd.read_csv(io.BytesIO(contents), encoding="utf-8")
    return pd.read_excel(io.BytesIO(contents))


def load_dataframe(csv_path: Path, error_message: str) -> pd.DataFrame:
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail=error_message)
    try:
        return pd.read_csv(csv_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"读取文件失败: {exc}") from exc


def save_histogram(values: pd.Series, path: Path, title: str, xlabel: str, ylabel: str, color: str) -> None:
    plt.figure(figsize=(10, 6))
    plt.hist(values, bins=10, alpha=0.7, edgecolor="black", color=color)
    plt.title(title, fontsize=14, pad=20)
    plt.xlabel(xlabel, fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()


def save_cluster_scatter(df: pd.DataFrame, path: Path) -> None:
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df,
        x="任务完成数_处理",
        y="综合成绩",
        hue="cluster",
        palette="Set1",
        alpha=0.8,
    )
    plt.title("Task Completion vs Comprehensive Score", fontsize=14, pad=20)
    plt.xlabel("Number of Completed Tasks", fontsize=12)
    plt.ylabel("Comprehensive Score", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_student_report(settings: AppSettings, font: FontProperties, file_id: str, student_id: int) -> dict:
    clustered_df = load_dataframe(settings.clustered_file_path(file_id), "未找到聚类结果，请先执行聚类分析")
    student_data = clustered_df[clustered_df["学号/工号"] == student_id]
    if student_data.empty:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 的学生数据未找到")

    student_name = student_data["学生姓名"].values[0]
    filename = f"{student_name}_student_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    report_path = settings.download_file_path(file_id, filename)

    class_average = clustered_df["综合成绩"].mean()
    student_score = student_data["综合成绩"].values[0]

    plt.figure(figsize=(8, 6))
    plt.bar(["班级平均分", student_name], [class_average, student_score], color=["skyblue", "orange"])
    plt.title(f"{student_name} 的综合成绩对比", fontsize=16, fontproperties=font)
    plt.ylabel("综合成绩", fontsize=12, fontproperties=font)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(report_path, dpi=300, bbox_inches="tight")
    plt.close()

    return {"report_url": settings.download_file_url(file_id, filename)}


def generate_teacher_report(settings: AppSettings, font: FontProperties, file_id: str, class_name: str) -> dict:
    clustered_df = load_dataframe(settings.clustered_file_path(file_id), "未找到聚类结果，请先执行聚类分析")
    class_data = clustered_df[clustered_df["班级"] == class_name]
    if class_data.empty:
        raise HTTPException(status_code=404, detail=f"班级 {class_name} 的数据未找到")

    filename = f"{class_name}_teacher_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    report_path = settings.download_file_path(file_id, filename)

    scores = class_data["综合成绩"].values
    plt.figure(figsize=(10, 6))
    plt.hist(scores, bins=10, color="green", edgecolor="black", alpha=0.7, density=True)

    if len(scores) > 1:
        density = stats.gaussian_kde(scores)
        xs = np.linspace(scores.min(), scores.max(), 200)
        plt.plot(xs, density(xs), "r-", lw=2, label="密度曲线")
        plt.legend()

    mean_score = scores.mean()
    plt.axvline(mean_score, color="blue", linestyle="--", alpha=0.5)
    plt.text(mean_score, plt.ylim()[1], f"平均分: {mean_score:.1f}", rotation=0, ha="right", va="bottom")
    plt.title(f"班级 {class_name} 的综合成绩分布", fontsize=16, fontproperties=font)
    plt.xlabel("综合成绩", fontsize=12, fontproperties=font)
    plt.ylabel("频率", fontsize=12, fontproperties=font)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(report_path, dpi=300, bbox_inches="tight")
    plt.close()

    return {"report_url": settings.download_file_url(file_id, filename)}


def generate_admin_report(settings: AppSettings, font: FontProperties, file_id: str) -> dict:
    clustered_df = load_dataframe(settings.clustered_file_path(file_id), "未找到聚类结果，请先执行聚类分析")
    class_average_scores = clustered_df.groupby("班级")["综合成绩"].mean().sort_values()
    filename = f"admin_report_class_average_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    report_path = settings.download_file_path(file_id, filename)

    plt.figure(figsize=(12, 8))
    class_average_scores.plot(kind="bar", color="skyblue", edgecolor="black")
    plt.title("全校各班级综合成绩均值对比", fontsize=16, fontproperties=font)
    plt.xlabel("班级", fontsize=12, fontproperties=font)
    plt.ylabel("综合成绩均值", fontsize=12, fontproperties=font)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(report_path, dpi=300, bbox_inches="tight")
    plt.close()

    return {"report_url": settings.download_file_url(file_id, filename)}


def create_app(settings: Optional[AppSettings] = None) -> FastAPI:
    settings = settings or get_settings()
    font = configure_matplotlib(settings.font_path)

    app = FastAPI(
        title="Learning Situation Analysis API",
        description="学生学习数据上传、分析、聚类和报告生成接口",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")
    app.mount("/downloads", StaticFiles(directory=str(settings.downloads_dir)), name="downloads")

    @app.get("/api/test", tags=["health"], summary="健康检查")
    async def test() -> dict:
        return {"message": "API 服务器运行正常"}

    @app.post("/api/upload", tags=["pipeline"], summary="上传学习数据文件")
    async def upload_file(file: UploadFile = File(...)) -> JSONResponse:
        if not file.filename or not file.filename.endswith((".csv", ".xlsx", ".xls")):
            return JSONResponse(status_code=400, content={"detail": "不支持的文件格式，请上传 CSV 或 Excel 文件"})

        try:
            contents = await file.read()
            df = read_uploaded_dataframe(file, contents)
            validate_required_columns(df, UPLOAD_REQUIRED_COLUMNS, "上传文件")

            file_id = datetime.now().strftime("%Y%m%d%H%M%S%f")
            file_path = settings.raw_file_path(file_id)
            df.to_csv(file_path, index=False)

            return JSONResponse(
                status_code=200,
                content={"message": "文件上传成功", "file_id": file_id, "filename": file.filename},
            )
        except HTTPException:
            raise
        except Exception as exc:
            return JSONResponse(status_code=400, content={"detail": f"数据处理错误: {exc}"})

    @app.post("/api/analyze", tags=["pipeline"], summary="统计分析与图表生成")
    async def analyze_data(file_id: str = Query(..., description="上传后返回的文件 ID")) -> dict:
        df = load_dataframe(settings.raw_file_path(file_id), "数据不存在")
        validate_required_columns(df, ANALYSIS_REQUIRED_COLUMNS, "分析文件")

        task_completion, total_tasks = parse_ratio_series(df["任务完成数"], "任务完成数")
        video_time = parse_minutes_series(df["视频观看时长"], "视频观看时长")
        video_progress_current, video_progress_total = parse_ratio_series(df["课程视频进度"], "课程视频进度")

        plt.style.use("seaborn-v0_8")
        save_histogram(
            task_completion,
            settings.static_file_path(file_id, "task_completion.png"),
            "任务完成情况分布",
            "已完成任务数",
            "学生人数",
            "#409EFF",
        )
        save_histogram(
            video_time,
            settings.static_file_path(file_id, "video_watching.png"),
            "视频观看时长分布",
            "观看时长（分钟）",
            "学生人数",
            "#67C23A",
        )
        save_histogram(
            df["综合成绩"],
            settings.static_file_path(file_id, "comprehensive_scores.png"),
            "综合成绩分布",
            "成绩",
            "学生人数",
            "#E6A23C",
        )

        return {
            "class_stats": {
                "average_score": float(df["综合成绩"].mean()),
                "max_score": float(df["综合成绩"].max()),
                "min_score": float(df["综合成绩"].min()),
            },
            "component_stats": {
                "video": float(df["课程音视频(40%)"].mean()),
                "quiz": float(df["章节测验(20%)"].mean()),
                "homework": float(df["作业(25%)"].mean()),
                "exam": float(df["考试(15%)"].mean()),
            },
            "completion_rate": float((task_completion.mean() / total_tasks.mean()) * 100),
            "video_progress": float((video_progress_current.mean() / video_progress_total.mean()) * 100),
            "visualization_urls": {
                "task_completion": settings.static_file_url(file_id, "task_completion.png"),
                "video_watching": settings.static_file_url(file_id, "video_watching.png"),
                "comprehensive_scores": settings.static_file_url(file_id, "comprehensive_scores.png"),
            },
        }

    @app.post("/api/cluster", tags=["pipeline"], summary="聚类分析")
    async def cluster_data(file_id: str = Query(..., description="上传后返回的文件 ID")) -> dict:
        df = load_dataframe(settings.raw_file_path(file_id), "数据不存在")
        validate_required_columns(df, ANALYSIS_REQUIRED_COLUMNS, "聚类文件")

        df["任务完成数_处理"], _ = parse_ratio_series(df["任务完成数"], "任务完成数")
        df["视频观看时长_处理"] = parse_minutes_series(df["视频观看时长"], "视频观看时长")

        cluster_columns = [
            "任务完成数_处理",
            "视频观看时长_处理",
            "综合成绩",
            "章节测验(20%)",
            "作业(25%)",
        ]
        cluster_features = df[cluster_columns].copy()
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(cluster_features)
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        df["cluster"] = kmeans.fit_predict(scaled_data)

        clustered_file = settings.clustered_file_path(file_id)
        df.to_csv(clustered_file, index=False, encoding="utf-8")

        plt.style.use("seaborn-v0_8")
        save_cluster_scatter(df, settings.static_file_path(file_id, "task_vs_score_clusters.png"))
        save_histogram(
            df["任务完成数_处理"],
            settings.static_file_path(file_id, "task_completion_distribution.png"),
            "Task Completion Distribution",
            "Number of Completed Tasks",
            "Number of Students",
            "#409EFF",
        )
        save_histogram(
            df["视频观看时长_处理"],
            settings.static_file_path(file_id, "video_watching_time_distribution.png"),
            "Video Watching Time Distribution",
            "Watch Time (minutes)",
            "Number of Students",
            "#67C23A",
        )
        save_histogram(
            df["综合成绩"],
            settings.static_file_path(file_id, "comprehensive_scores_distribution.png"),
            "Comprehensive Score Distribution",
            "Score",
            "Number of Students",
            "#E6A23C",
        )
        save_histogram(
            df["章节测验(20%)"],
            settings.static_file_path(file_id, "quiz_scores_distribution.png"),
            "Quiz Score Distribution",
            "Score",
            "Number of Students",
            "#F56C6C",
        )

        cluster_summary = []
        for cluster_index in sorted(df["cluster"].unique().tolist()):
            cluster_df = df[df["cluster"] == cluster_index]
            cluster_summary.append(
                {
                    "任务完成数": float(cluster_df["任务完成数_处理"].mean()),
                    "视频观看时长": float(cluster_df["视频观看时长_处理"].mean()),
                    "综合成绩": float(cluster_df["综合成绩"].mean()),
                    "章节测验(20%)": float(cluster_df["章节测验(20%)"].mean()),
                    "作业(25%)": float(cluster_df["作业(25%)"].mean()),
                }
            )

        return {
            "cluster_summary": cluster_summary,
            "clustered_file_id": file_id,
            "visualization_urls": {
                "task_vs_score_clusters": settings.static_file_url(file_id, "task_vs_score_clusters.png"),
                "task_completion": settings.static_file_url(file_id, "task_completion_distribution.png"),
                "video_watching": settings.static_file_url(file_id, "video_watching_time_distribution.png"),
                "comprehensive_scores": settings.static_file_url(file_id, "comprehensive_scores_distribution.png"),
                "quiz_scores": settings.static_file_url(file_id, "quiz_scores_distribution.png"),
            },
        }

    @app.get("/api/report/student/{student_id}", tags=["reports"], summary="生成学生报告")
    async def student_report(
        student_id: int,
        file_id: str = Query(..., description="聚类分析对应的文件 ID"),
    ) -> dict:
        return generate_student_report(settings, font, file_id, student_id)

    @app.get("/api/report/teacher/{class_name}", tags=["reports"], summary="生成班级报告")
    async def teacher_report(
        class_name: str,
        file_id: str = Query(..., description="聚类分析对应的文件 ID"),
    ) -> dict:
        return generate_teacher_report(settings, font, file_id, class_name)

    @app.get("/api/report/admin", tags=["reports"], summary="生成学校报告")
    async def admin_report(file_id: str = Query(..., description="聚类分析对应的文件 ID")) -> dict:
        return generate_admin_report(settings, font, file_id)

    return app


app = create_app()
