import pandas as pd
import matplotlib.pyplot as plt

# Load the integrated data
file_path = './integrated_learning_data.csv'
integrated_data_visualization = pd.read_csv(file_path)

# Visualization 1: Task Completion Distribution
plt.figure(figsize=(10, 6))
plt.hist(integrated_data_visualization["task_completion_count"], bins=10, alpha=0.7, edgecolor="black")
plt.title("Task Completion Distribution", fontsize=16)
plt.xlabel("Task Completion Count", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("task_completion_distribution.png")
plt.show()

# Visualization 2: Video Watching Time Distribution
plt.figure(figsize=(10, 6))
plt.hist(integrated_data_visualization["total_video_time"], bins=10, alpha=0.7, edgecolor="black", color="orange")
plt.title("Video Watching Time Distribution", fontsize=16)
plt.xlabel("Total Video Watching Time", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("video_watching_time_distribution.png")
plt.show()

# Visualization 3: Comprehensive Scores Distribution
plt.figure(figsize=(10, 6))
plt.hist(integrated_data_visualization["综合成绩_x"], bins=10, alpha=0.7, edgecolor="black", color="green")
plt.title("Comprehensive Scores Distribution", fontsize=16)
plt.xlabel("Comprehensive Score", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("comprehensive_scores_distribution.png")
plt.show()

# Visualization 4: Quiz Scores Distribution
plt.figure(figsize=(10, 6))
plt.hist(integrated_data_visualization["quiz_score"], bins=10, alpha=0.7, edgecolor="black", color="purple")
plt.title("Quiz Scores Distribution", fontsize=16)
plt.xlabel("Quiz Score", fontsize=12)
plt.ylabel("Number of Students", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.savefig("quiz_scores_distribution.png")
plt.show()
