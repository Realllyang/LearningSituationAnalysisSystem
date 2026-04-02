import pandas as pd
import matplotlib.pyplot as plt

# Load the integrated data
file_path = './integrated_learning_data.csv'
integrated_data = pd.read_csv(file_path)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False   # 解决负号显示问题

# 确认字体设置
print(plt.rcParams['font.sans-serif'])

# --- 学习参与度指标分析 ---

# 1. 任务完成分布
plt.figure(figsize=(10, 6))
plt.hist(integrated_data["task_completion_count"], bins=10, edgecolor="black", alpha=0.7)
plt.title("Task Completion Distribution", fontsize=16)
plt.xlabel("Number of Completed Tasks", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("task_completion_distribution.png")
plt.show()

# 2. 视频观看时长分布
plt.figure(figsize=(10, 6))
plt.hist(integrated_data["total_video_time"], bins=10, color="orange", edgecolor="black", alpha=0.7)
plt.title("Video Watching Time Distribution", fontsize=16)
plt.xlabel("Total Video Watching Time (Hours)", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("video_watching_time_distribution.png")
plt.show()

# --- 学习效果指标分析 ---

# 3. 综合成绩分布
plt.figure(figsize=(10, 6))
plt.hist(integrated_data["综合成绩_y"], bins=10, color="green", edgecolor="black", alpha=0.7)
plt.title("Comprehensive Score Distribution", fontsize=16)
plt.xlabel("Comprehensive Score", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("comprehensive_score_distribution.png")
plt.show()

# 4. 章节测验分数分布
plt.figure(figsize=(10, 6))
plt.hist(integrated_data["quiz_score"], bins=10, color="purple", edgecolor="black", alpha=0.7)
plt.title("Quiz Score Distribution", fontsize=16)
plt.xlabel("Quiz Score", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("quiz_score_distribution.png")
plt.show()

# --- 学习行为特征分析 ---

# 5. 学习时间段分布分析（如果有学习时间段的相关数据）
study_time_columns = [col for col in integrated_data.columns if "学习时间段" in col]

if study_time_columns:
    # 聚合学习时间分布数据
    study_time_distribution = integrated_data[study_time_columns].sum()

    plt.figure(figsize=(12, 6))
    study_time_distribution.plot(kind='bar', color="skyblue", edgecolor="black")
    plt.title("Study Time Distribution Across Time Periods", fontsize=16)
    plt.xlabel("Time Periods", fontsize=12)
    plt.ylabel("Total Study Time (Hours)", fontsize=12)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.savefig("study_time_distribution.png")
    plt.show()
else:
    print("No study time columns found for analysis.")

# --- 额外：保存处理后的分析结果 ---

# 添加参与度和效果指标的统计数据
integrated_data["engagement_index"] = (
    integrated_data["task_completion_count"] + integrated_data["total_video_time"]
)
integrated_data["performance_index"] = integrated_data["综合成绩_y"]

# 保存到新文件
integrated_data.to_csv("integrated_learning_analysis.csv", index=False)

print("Analysis complete. Charts saved and data exported to 'integrated_learning_analysis.csv'.")


import seaborn as sns
import matplotlib.pyplot as plt

# 选择用于相关性分析的关键指标
correlation_columns = [
    "task_completion_count",   # 任务完成数
    "total_video_time",        # 视频观看时长
    "综合成绩_y",               # 综合成绩
    "quiz_score",              # 测验分数
]

# 提取相关性数据
correlation_data = integrated_data[correlation_columns]

# --- 计算相关性矩阵 ---
correlation_matrix = correlation_data.corr()

# --- 可视化相关性矩阵 ---
plt.figure(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5)
plt.title("Correlation Matrix of Key Learning Metrics", fontsize=16)
plt.savefig("correlation_matrix.png")
plt.show()

# --- 学习行为与学习效果的关系 ---
# 示例 1：任务完成率与综合成绩的关系
plt.figure(figsize=(10, 6))
sns.scatterplot(
    x="task_completion_count",
    y="综合成绩_y",
    data=integrated_data,
    alpha=0.7,
    color="blue",
)
plt.title("Task Completion vs Comprehensive Score", fontsize=16)
plt.xlabel("Task Completion Count", fontsize=12)
plt.ylabel("Comprehensive Score", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.savefig("task_vs_score.png")
plt.show()

# 示例 2：视频观看时长与综合成绩的关系
plt.figure(figsize=(10, 6))
sns.scatterplot(
    x="total_video_time",
    y="综合成绩_y",
    data=integrated_data,
    alpha=0.7,
    color="orange",
)
plt.title("Video Watching Time vs Comprehensive Score", fontsize=16)
plt.xlabel("Total Video Watching Time (Hours)", fontsize=12)
plt.ylabel("Comprehensive Score", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.savefig("video_vs_score.png")
plt.show()
