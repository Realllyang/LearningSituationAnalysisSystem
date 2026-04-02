import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

import matplotlib.font_manager as fm

for font in fm.findSystemFonts(fontpaths=None, fontext='ttf'):
    try:
        print(fm.FontProperties(fname=font).get_name())
    except Exception as e:
        print(f"跳过损坏字体: {font} -> {e}")



# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimSun']  # 宋体

# plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False   # 解决负号显示问题

def generate_student_report(student_data):
    """生成单个学生的学情报告"""
    try:
        # 读取带有聚类结果的数据
        full_data = pd.read_csv('integrated_learning_with_clusters.csv')
        
        # 获取学生ID
        student_id = student_data['学号/工号'].iloc[0]
        
        # 获取该学生的完整数据（包括聚类结果）
        student_full_data = full_data[full_data['学号/工号'] == student_id]
        
        # 准备报告数据
        report_data = {
            '学生信息': {
                '姓名': student_data['学生姓名'].iloc[0],
                '学号': student_id,
                '班级': student_data['班级'].iloc[0],
                '专业': student_data['专业'].iloc[0],
            },
            '学习表现': {
                '综合成绩': float(student_data['综合成绩'].iloc[0]),
                '课程音视频': float(student_data['课程音视频(40%)'].iloc[0]),
                '章节测验': float(student_data['章节测验(20%)'].iloc[0]),
                '作业成绩': float(student_data['作业(25%)'].iloc[0]),
                '考试成绩': float(student_data['考试(15%)'].iloc[0]),
            },
            '学习行为': {
                '任务完成数': student_data['任务完成数'].iloc[0],
                '视频观看时长': student_data['视频观看时长'].iloc[0],
                '学习模式类别': int(student_full_data['cluster'].iloc[0])
            }
        }
        
        return report_data
        
    except Exception as e:
        raise Exception(f"生成学生报告失败: {str(e)}")

def generate_class_report(class_data):
    """生成班级学情报告"""
    try:
        # 读取带有聚类结果的数据
        full_data = pd.read_csv('integrated_learning_with_clusters.csv')
        
        # 获取班级ID
        class_id = class_data['班级'].iloc[0]
        
        # 获取该班级的完整数据（包括聚类结果）
        class_full_data = full_data[full_data['班级'] == class_id]
        
        # 准备报告数据
        report_data = {
            '班级信息': {
                '班级': class_id,
                '学生人数': len(class_data),
                '专业': class_data['专业'].iloc[0],
            },
            '成绩统计': {
                '平均成绩': float(class_data['综合成绩'].mean()),
                '最高成绩': float(class_data['综合成绩'].max()),
                '最低成绩': float(class_data['综合成绩'].min()),
                '课程音视频平均分': float(class_data['课程音视频(40%)'].mean()),
                '章节测验平均分': float(class_data['章节测验(20%)'].mean()),
                '作业平均分': float(class_data['作业(25%)'].mean()),
                '考试平均分': float(class_data['考试(15%)'].mean()),
            },
            '学习行为分析': {
                '各类别学生人数': class_full_data['cluster'].value_counts().to_dict(),
                '平均视频观看时长': class_data['视频观看时长'].str.rstrip('分钟').astype(float).mean()
            }
        }
        
        return report_data
        
    except Exception as e:
        raise Exception(f"生成班级报告失败: {str(e)}")

def generate_school_report(school_data):
    """生成全校学情报告"""
    try:
        # 读取带有聚类结果的数据
        full_data = pd.read_csv('integrated_learning_with_clusters.csv')
        
        # 准备报告数据
        report_data = {
            '学校概况': {
                '总学生人数': len(school_data),
                '班级数量': len(school_data['班级'].unique()),
                '专业数量': len(school_data['专业'].unique()),
            },
            '整体成绩分析': {
                '平均成绩': float(school_data['综合成绩'].mean()),
                '最高成绩': float(school_data['综合成绩'].max()),
                '最低成绩': float(school_data['综合成绩'].min()),
                '课程音视频平均分': float(school_data['课程音视频(40%)'].mean()),
                '章节测验平均分': float(school_data['章节测验(20%)'].mean()),
                '作业平均分': float(school_data['作业(25%)'].mean()),
                '考试平均分': float(school_data['考试(15%)'].mean()),
            },
            '学习行为分析': {
                '学习模式分布': full_data['cluster'].value_counts().to_dict(),
                '平均视频观看时长': school_data['视频观看时长'].str.rstrip('分钟').astype(float).mean(),
                '各专业平均成绩': school_data.groupby('专业')['综合成绩'].mean().to_dict()
            }
        }
        
        return report_data
        
    except Exception as e:
        raise Exception(f"生成全校报告失败: {str(e)}")
