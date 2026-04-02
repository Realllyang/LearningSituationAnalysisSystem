import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False   # 解决负号显示问题

# 加载数据
file_path = './integrated_learning_data.csv'
integrated_data = pd.read_csv(file_path)

# --- 数据预处理 ---
# 选择用于聚类的关键指标
cluster_columns = [
    "task_completion_count",   # 任务完成数
    "total_video_time",        # 视频观看时长
    "综合成绩_y",               # 综合成绩
    "quiz_score",              # 测验分数
]

# 提取需要的列，并去除缺失值
cluster_data = integrated_data[cluster_columns].dropna()

# 数据标准化
scaler = StandardScaler()
scaled_data = scaler.fit_transform(cluster_data)

# --- 使用 K-Means 聚类 ---
# 设置聚类的组数
kmeans = KMeans(n_clusters=3, random_state=42)
cluster_data['cluster'] = kmeans.fit_predict(scaled_data)

# 添加聚类标签到原始数据
integrated_data['cluster'] = kmeans.predict(scaler.transform(integrated_data[cluster_columns].fillna(0)))

# --- 可视化聚类结果 ---
# 可视化不同聚类组的学习模式
plt.figure(figsize=(10, 6))
sns.scatterplot(
    x=cluster_data["task_completion_count"],
    y=cluster_data["综合成绩_y"],
    hue=cluster_data["cluster"],
    palette="Set1",
    alpha=0.8
)
plt.title("任务完成数与综合成绩的聚类分布", fontsize=16)
plt.xlabel("任务完成数", fontsize=12)
plt.ylabel("综合成绩", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.savefig("task_vs_score_clusters.png")
plt.show()

# --- 分析每个聚类的学习模式 ---
cluster_summary = cluster_data.groupby("cluster").mean()
cluster_summary.reset_index(inplace=True)

# 输出聚类总结
print("聚类学习模式总结：")
print(cluster_summary)

# 保存分类后的数据
integrated_data.to_csv("integrated_learning_with_clusters.csv", index=False)

print("聚类分析完成，结果已保存到 'integrated_learning_with_clusters.csv'")
