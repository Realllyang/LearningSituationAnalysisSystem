from fastapi import FastAPI, UploadFile, File, HTTPException, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from typing import Optional
import pandas as pd
import io
import json
from datetime import datetime
import os
import matplotlib.pyplot as plt
import matplotlib as mpl
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import seaborn as sns
from report_generator import generate_pdf_report, generate_excel_report
from func2_study_report import (
    generate_student_report,
    generate_class_report, 
    generate_school_report
)
import numpy as np
from scipy import stats
# from matplotlib import font_manager
from pathlib import Path
from matplotlib.font_manager import FontProperties

# 设置中文字体
# 指定字体路径
font_path = "./SimHei.ttf"  # 你可以放在项目 fonts 文件夹下
my_font = FontProperties(fname=font_path)

# 应用字体
# plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
mpl.rcParams['font.family'] = ['SimHei']      # 设置全局字体

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有请求头
)

# 创建数据存储目录
DATA_DIR = Path("uploaded_data")
DATA_DIR.mkdir(exist_ok=True)

# 添加静态文件服务
app.mount("/static", StaticFiles(directory="static"), name="static")

# 确保static目录存在
if not os.path.exists("static"):
    os.makedirs("static")

# 添加下载目录的静态文件服务
app.mount("/downloads", StaticFiles(directory="downloads"), name="downloads")

# 确保downloads目录存在
if not os.path.exists("downloads"):
    os.makedirs("downloads")

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # 检查文件扩展名
        if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
            return JSONResponse(
                status_code=400,
                content={"detail": "不支持的文件格式，请上传 CSV 或 Excel 文件"}
            )

        # 读取文件内容
        contents = await file.read()
        
        try:
            # 根据文件类型处理数据
            if file.filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(contents), encoding='utf-8')
            else:
                df = pd.read_excel(io.BytesIO(contents))
            
            # 验证数据格式
            required_columns = ['学生姓名', '学号/工号', '院系', '专业', '班级', 
                              '课程音视频(40%)', '章节测验(20%)', '作业(25%)', 
                              '考试(15%)', '综合成绩']
            if not all(col in df.columns for col in required_columns):
                return JSONResponse(
                    status_code=400,
                    content={"detail": f"数据格式不正确，需要包含以下列：{', '.join(required_columns)}"}
                )
            
            # 生成文件ID并保存数据
            file_id = datetime.now().strftime("%Y%m%d%H%M%S")
            file_path = DATA_DIR / f"{file_id}.csv"
            df.to_csv(file_path, index=False)
            
            return JSONResponse(
                status_code=200,
                content={
                    "message": "文件上传成功",
                    "file_id": file_id,
                    "filename": file.filename
                }
            )
            
        except Exception as e:
            print(f"数据处理错误: {str(e)}")
            return JSONResponse(
                status_code=400,
                content={"detail": f"数据处理错误: {str(e)}"}
            )
            
    except Exception as e:
        print(f"文件上传错误: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"文件上传错误: {str(e)}"}
        )

# 添加一个测试端点
@app.get("/api/test")
async def test():
    return {"message": "API 服务器运行正常"}

@app.post("/api/analyze")
async def analyze_data(file_id: str):
    try:
        # 从文件系统读取数据
        file_path = DATA_DIR / f"{file_id}.csv"
        print(f"尝试读取文件: {file_path}")  # 添加日志
        
        if not file_path.exists():
            print(f"文件不存在: {file_path}")  # 添加日志
            raise HTTPException(status_code=404, detail="数据不存在")
            
        try:
            df = pd.read_csv(file_path)
            print(f"成功读取文件，列名: {df.columns.tolist()}")  # 添加日志
        except Exception as e:
            print(f"读取CSV文件失败: {str(e)}")  # 添加日志
            raise HTTPException(status_code=500, detail=f"读取文件失败: {str(e)}")

        # 验证必要的列是否存在
        required_columns = ['综合成绩', '课程音视频(40%)', '章节测验(20%)', '作业(25%)', '考试(15%)']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"缺少必要的列: {missing_columns}")  # 添加日志
            raise HTTPException(status_code=400, detail=f"数据缺少必要的列: {', '.join(missing_columns)}")

        try:
            # 数据预处理
            # 处理任务完成数
            try:
                task_completion = df['任务完成数'].str.split('/').str[0].astype(float)
                total_tasks = df['任务完成数'].str.split('/').str[1].astype(float)
            except Exception as e:
                print(f"处理任务完成数错误: {str(e)}")
                task_completion = pd.Series([0] * len(df))
                total_tasks = pd.Series([1] * len(df))
            
            # 处理视频观看时长
            try:
                video_time = df['视频观看时长'].str.rstrip('分钟').astype(float)
            except Exception as e:
                print(f"处理视频观看时长错误: {str(e)}")
                video_time = pd.Series([0] * len(df))
            
            # 处理视频进度
            try:
                video_progress_current = df['课程视频进度'].str.split('/').str[0].astype(float)
                video_progress_total = df['课程视频进度'].str.split('/').str[1].astype(float)
            except Exception as e:
                print(f"处理视频进度错误: {str(e)}")
                video_progress_current = pd.Series([0] * len(df))
                video_progress_total = pd.Series([1] * len(df))

            # 确保目录存在
            os.makedirs("static", exist_ok=True)
            
            # 设置图表全局样式
            plt.style.use('seaborn-v0_8')
            
            # 1. 任务完成分布图
            plt.figure(figsize=(10, 6))
            plt.hist(task_completion, 
                    bins=10, 
                    alpha=0.7, 
                    edgecolor="black",
                    color='#409EFF')
            plt.title("任务完成情况分布", fontsize=14, pad=20)
            plt.xlabel("已完成任务数", fontsize=12)
            plt.ylabel("学生人数", fontsize=12)
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/task_completion.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 2. 视频观看进度分布图
            plt.figure(figsize=(10, 6))
            plt.hist(video_time, 
                    bins=10, 
                    alpha=0.7, 
                    edgecolor="black",
                    color='#67C23A')
            plt.title("视频观看时长分布", fontsize=14, pad=20)
            plt.xlabel("观看时长（分钟）", fontsize=12)
            plt.ylabel("学生人数", fontsize=12)
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/video_watching.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 3. 综合成绩分布图
            try:
                plt.figure(figsize=(10, 6))
                plt.hist(df['综合成绩'],
                        bins=10, 
                        alpha=0.7, 
                        edgecolor="black",
                        color='#E6A23C')
                plt.title("综合成绩分布", fontsize=14, pad=20)
                plt.xlabel("成绩", fontsize=12)
                plt.ylabel("学生人数", fontsize=12)
                plt.grid(True, linestyle='--', alpha=0.7)
                plt.tight_layout()
                plt.savefig("static/comprehensive_scores.png", dpi=300, bbox_inches='tight')
                plt.close()
            except Exception as e:
                print(f"绘制综合成绩分布图错误: {str(e)}")

            # 计算统计数据
            try:
                analysis_result = {
                    "class_stats": {
                        "average_score": float(df['综合成绩'].mean()),
                        "max_score": float(df['综合成绩'].max()),
                        "min_score": float(df['综合成绩'].min()),
                    },
                    "component_stats": {
                        "video": float(df['课程音视频(40%)'].mean()) if '课程音视频(40%)' in df.columns else 0,
                        "quiz": float(df['章节测验(20%)'].mean()) if '章节测验(20%)' in df.columns else 0,
                        "homework": float(df['作业(25%)'].mean()) if '作业(25%)' in df.columns else 0,
                        "exam": float(df['考试(15%)'].mean()) if '考试(15%)' in df.columns else 0
                    },
                    "completion_rate": float((task_completion.mean() / total_tasks.mean()) * 100),
                    "video_progress": float((video_progress_current.mean() / video_progress_total.mean()) * 100),
                    "visualization_urls": {
                        "task_completion": "/static/task_completion.png",
                        "video_watching": "/static/video_watching.png",
                        "comprehensive_scores": "/static/comprehensive_scores.png"
                    }
                }
                return analysis_result
            except Exception as e:
                print(f"计算统计数据错误: {str(e)}")
                raise HTTPException(
                    status_code=500,
                    detail=f"计算统计数据错误: {str(e)}"
                )
            
        except Exception as e:
            print(f"数据处理错误: {str(e)}")
            import traceback
            print(traceback.format_exc())  # 打印完整的错误堆栈
            raise HTTPException(
                status_code=500,
                detail=f"数据处理错误: {str(e)}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"分析接口错误: {str(e)}")
        import traceback
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"分析接口错误: {str(e)}"
        )
    
@app.post("/api/cluster")
async def cluster_data(file_id: str):
    try:
        # 从文件系统读取数据
        file_path = DATA_DIR / f"{file_id}.csv"
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="数据不存在")
        
        df = pd.read_csv(file_path)

        try:
            # 数据预处理：提取数字部分
            df['任务完成数_处理'] = df['任务完成数'].str.split('/').str[0].astype(float)
            
            # 处理视频观看时长：移除"分钟"并转换为数值
            df['视频观看时长_处理'] = df['视频观看时长'].str.rstrip('分钟').astype(float)
            
            # 选择用于聚类的特征
            cluster_columns = [
                "任务完成数_处理",
                "视频观看时长_处理",
                "综合成绩",
                "章节测验(20%)",
                "作业(25%)"
            ]
            
            # 准备聚类数据
            cluster_data = df[cluster_columns].copy()
            
            # 数据标准化
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(cluster_data)
            
            # 使用 KMeans 聚类
            kmeans = KMeans(n_clusters=3, random_state=42)
            df['cluster'] = kmeans.fit_predict(scaled_data)
            
            # 保存带有聚类结果的数据到CSV文件
            df.to_csv('integrated_learning_with_clusters.csv', index=False, encoding='utf-8')
            
            # 可视化聚类结果
            plt.figure(figsize=(10, 6))
            sns.scatterplot(
                data=df,
                x='任务完成数_处理',
                y='综合成绩',
                hue='cluster',
                palette="Set1",
                alpha=0.8
            )
            plt.title("Task Completion vs Comprehensive Score", fontsize=14, pad=20)
            plt.xlabel("Number of Completed Tasks", fontsize=12)
            plt.ylabel("Comprehensive Score", fontsize=12)
            plt.grid(True, linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/task_vs_score_clusters.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 任务完成分布
            plt.figure(figsize=(10, 6))
            plt.hist(df['任务完成数_处理'], bins=10, alpha=0.7, edgecolor="black", color='#409EFF')
            plt.title("Task Completion Distribution", fontsize=14, pad=20)
            plt.xlabel("Number of Completed Tasks", fontsize=12)
            plt.ylabel("Number of Students", fontsize=12)
            plt.grid(True, linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/task_completion_distribution.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 视频观看时长分布
            plt.figure(figsize=(10, 6))
            plt.hist(df['视频观看时长_处理'], bins=10, alpha=0.7, edgecolor="black", color='#67C23A')
            plt.title("Video Watching Time Distribution", fontsize=14, pad=20)
            plt.xlabel("Watch Time (minutes)", fontsize=12)
            plt.ylabel("Number of Students", fontsize=12)
            plt.grid(True, linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/video_watching_time_distribution.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 综合成绩分布
            plt.figure(figsize=(10, 6))
            plt.hist(df['综合成绩'], bins=10, alpha=0.7, edgecolor="black", color='#E6A23C')
            plt.title("Comprehensive Score Distribution", fontsize=14, pad=20)
            plt.xlabel("Score", fontsize=12)
            plt.ylabel("Number of Students", fontsize=12)
            plt.grid(True, linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/comprehensive_scores_distribution.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 测验分数分布
            plt.figure(figsize=(10, 6))
            plt.hist(df['章节测验(20%)'], bins=10, alpha=0.7, edgecolor="black", color='#F56C6C')
            plt.title("Quiz Score Distribution", fontsize=14, pad=20)
            plt.xlabel("Score", fontsize=12)
            plt.ylabel("Number of Students", fontsize=12)
            plt.grid(True, linestyle="--", alpha=0.7)
            plt.tight_layout()
            plt.savefig("static/quiz_scores_distribution.png", dpi=300, bbox_inches='tight')
            plt.close()

            # 计算每个聚类的统计信息
            cluster_summary = []
            for i in range(3):
                cluster_df = df[df['cluster'] == i]
                summary = {
                    '任务完成数': float(cluster_df['任务完成数_处理'].mean()),
                    '视频观看时长': float(cluster_df['视频观看时长_处理'].mean()),
                    '综合成绩': float(cluster_df['综合成绩'].mean()),
                    '章节测验(20%)': float(cluster_df['章节测验(20%)'].mean()),
                    '作业(25%)': float(cluster_df['作业(25%)'].mean())
                }
                cluster_summary.append(summary)

            # 返回分析结果
            return {
                "cluster_summary": cluster_summary,
                "visualization_urls": {
                    "task_vs_score_clusters": "/static/task_vs_score_clusters.png",
                    "task_completion": "/static/task_completion_distribution.png",
                    "video_watching": "/static/video_watching_time_distribution.png",
                    "comprehensive_scores": "/static/comprehensive_scores_distribution.png",
                    "quiz_scores": "/static/quiz_scores_distribution.png"
                }
            }
        
        except Exception as e:
            print(f"聚类分析错误: {str(e)}")
            import traceback
            print(traceback.format_exc())  # 打印详细的错误堆栈
            raise HTTPException(
                status_code=500, 
                detail=f"聚类分析错误: {str(e)}"
            )
            
    except Exception as e:
        print(f"分析接口错误: {str(e)}")
        import traceback
        print(traceback.format_exc())  # 打印详细的错误堆栈
        raise HTTPException(
            status_code=500, 
            detail=f"分析接口错误: {str(e)}"
        )

    

# --- 学生报告 ---
def generate_student_report(student_id: int):
    # 加载数据
    file_path = './integrated_learning_with_clusters.csv'
    integrated_data = pd.read_csv(file_path)

    student_data = integrated_data[integrated_data["学号/工号"] == student_id]
    if student_data.empty:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 的学生数据未找到。")
    
    student_name = student_data["学生姓名"].values[0]
    report_name = f"{student_name}_student_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    report_path = os.path.join("downloads", report_name)

    # 综合成绩与班级平均分对比
    class_average = integrated_data["综合成绩"].mean()
    student_score = student_data["综合成绩"].values[0]
    
    plt.figure(figsize=(8, 6))
    plt.bar(["班级平均分", student_name], [class_average, student_score], color=["skyblue", "orange"])
    plt.title(f"{student_name} 的综合成绩对比", fontsize=16, fontproperties=my_font)
    plt.ylabel("综合成绩", fontsize=12, fontproperties=my_font)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.savefig(report_path)
    plt.close()
    
    return {"report_url": f"/downloads/{report_name}"}

# --- 教师报告 ---
def generate_teacher_report(class_name: str):
    try:
        # 加载数据
        file_path = './integrated_learning_with_clusters.csv'
        integrated_data = pd.read_csv(file_path)

        class_data = integrated_data[integrated_data["班级"] == class_name]
        if class_data.empty:
            raise HTTPException(status_code=404, detail=f"班级 {class_name} 的数据未找到。")
        
        report_name = f"{class_name}_teacher_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        report_path = os.path.join("downloads", report_name)

        # 确保目录存在
        os.makedirs("downloads", exist_ok=True)

        # 成绩分布图
        plt.figure(figsize=(10, 6))
        
        # 使用 matplotlib 的 hist 函数
        scores = class_data["综合成绩"].values  # 获取成绩数据
        plt.hist(scores, 
                bins=10, 
                color="green", 
                edgecolor="black", 
                alpha=0.7,
                density=True)  # density=True 使直方图显示密度而不是计数
        
        # 添加核密度估计曲线
        density = stats.gaussian_kde(scores)
        xs = np.linspace(scores.min(), scores.max(), 200)
        plt.plot(xs, density(xs), 'r-', lw=2, label='密度曲线')
        
        plt.title(f"班级 {class_name} 的综合成绩分布", fontsize=16, fontproperties=my_font)
        plt.xlabel("综合成绩", fontsize=12, fontproperties=my_font)
        plt.ylabel("频率", fontsize=12, fontproperties=my_font)
        plt.grid(True, linestyle="--", alpha=0.7)
        plt.legend()
        
        # 添加一些统计信息
        mean_score = scores.mean()
        std_score = scores.std()
        plt.axvline(mean_score, color='blue', linestyle='--', alpha=0.5)
        plt.text(mean_score, plt.ylim()[1], f'平均分: {mean_score:.1f}', 
                rotation=0, ha='right', va='bottom')
        
        plt.tight_layout()  # 自动调整布局
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return {"report_url": f"/downloads/{report_name}"}
        
    except Exception as e:
        print(f"生成教师报告错误: {str(e)}")
        import traceback
        print(traceback.format_exc())  # 打印详细的错误堆栈
        raise HTTPException(status_code=500, detail=f"生成报告失败: {str(e)}")

# --- 管理员报告 ---
def generate_admin_report():
    # 加载数据
    file_path = './integrated_learning_with_clusters.csv'
    integrated_data = pd.read_csv(file_path)

    report_name = f"admin_report_class_average_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    report_path = os.path.join("downloads", report_name)

    # 各班级成绩均值对比
    class_average_scores = integrated_data.groupby("班级")["综合成绩"].mean().sort_values()
    
    plt.figure(figsize=(12, 8))
    class_average_scores.plot(kind="bar", color="skyblue", edgecolor="black")
    plt.title("全校各班级综合成绩均值对比", fontsize=16, fontproperties=my_font)
    plt.xlabel("班级", fontsize=12, fontproperties=my_font)
    plt.ylabel("综合成绩均值", fontsize=12, fontproperties=my_font)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.savefig(report_path)
    plt.close()
    
    return {"report_url": f"/downloads/{report_name}"}


@app.get("/api/report/student/{student_id}")
async def student_report(student_id: int):
    try:
        return generate_student_report(student_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/report/teacher/{class_name}")
async def teacher_report(class_name: str):
    try:
        return generate_teacher_report(class_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/report/admin")
async def admin_report():
    try:
        return generate_admin_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))