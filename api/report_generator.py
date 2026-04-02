import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime

# 注册中文字体
try:
    pdfmetrics.registerFont(TTFont('SimHei', 'SimHei.ttf'))
except:
    print("警告: 无法加载 SimHei 字体，将使用默认字体")

def generate_pdf_report(df):
    """生成PDF格式的学情分析报告"""
    # 创建报告文件名
    report_name = f"learning_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    report_path = os.path.join('downloads', report_name)
    
    # 创建PDF文档
    doc = SimpleDocTemplate(
        report_path,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # 创建内容列表
    elements = []
    
    # 添加标题
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        fontName='SimHei'
    )
    elements.append(Paragraph("学情分析报告", title_style))
    
    # 添加基本统计信息
    elements.append(Paragraph("基本统计信息", styles['Heading2']))
    elements.append(Spacer(1, 12))
    
    # 创建统计数据表格
    stats_data = [
        ["指标", "数值"],
        ["学生总数", str(len(df))],
        ["平均成绩", f"{df['综合成绩'].mean():.2f}"],
        ["最高成绩", f"{df['综合成绩'].max():.2f}"],
        ["最低成绩", f"{df['综合成绩'].min():.2f}"],
        ["平均视频观看时长", f"{df['视频观看时长'].str.rstrip('分钟').astype(float).mean():.2f}分钟"]
    ]
    
    stats_table = Table(stats_data)
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'SimHei'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'SimHei'),
        ('FONTSIZE', (0, 1), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 20))
    
    # 添加成绩分布图
    if os.path.exists("static/comprehensive_scores.png"):
        elements.append(Paragraph("成绩分布", styles['Heading2']))
        elements.append(Spacer(1, 12))
        elements.append(Image("static/comprehensive_scores.png", width=400, height=300))
        elements.append(Spacer(1, 20))
    
    # 添加学习行为分析
    if os.path.exists("static/task_completion.png"):
        elements.append(Paragraph("学习行为分析", styles['Heading2']))
        elements.append(Spacer(1, 12))
        elements.append(Image("static/task_completion.png", width=400, height=300))
        elements.append(Spacer(1, 20))
    
    # 生成PDF文件
    doc.build(elements)
    
    return report_name

def generate_excel_report(df):
    """生成Excel格式的学情分析报告"""
    # 创建报告文件名
    report_name = f"learning_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    report_path = os.path.join('downloads', report_name)
    
    # 创建Excel writer对象
    writer = pd.ExcelWriter(report_path, engine='xlsxwriter')
    
    # 写入原始数据
    df.to_excel(writer, sheet_name='原始数据', index=False)
    
    # 创建统计信息工作表
    stats_df = pd.DataFrame({
        '指标': ['学生总数', '平均成绩', '最高成绩', '最低成绩', '平均视频观看时长'],
        '数值': [
            len(df),
            df['综合成绩'].mean(),
            df['综合成绩'].max(),
            df['综合成绩'].min(),
            df['视频观看时长'].str.rstrip('分钟').astype(float).mean()
        ]
    })
    stats_df.to_excel(writer, sheet_name='统计信息', index=False)
    
    # 获取工作簿对象
    workbook = writer.book
    
    # 设置格式
    header_format = workbook.add_format({
        'bold': True,
        'font_size': 12,
        'bg_color': '#D3D3D3',
        'border': 1
    })
    
    cell_format = workbook.add_format({
        'font_size': 11,
        'border': 1
    })
    
    # 应用格式到统计信息工作表
    stats_sheet = writer.sheets['统计信息']
    stats_sheet.set_column('A:B', 20)
    stats_sheet.conditional_format('A1:B6', {'type': 'no_blanks', 'format': cell_format})
    stats_sheet.conditional_format('A1:B1', {'type': 'no_blanks', 'format': header_format})
    
    # 保存文件
    writer.close()
    
    return report_name