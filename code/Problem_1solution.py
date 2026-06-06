import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
import os

# ==== 1. 数据读取与增强预处理 ====

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)   # 回到项目根目录
data_dir = os.path.join(project_root, 'data')

# 然后读取文件
file_path = os.path.join(data_dir, '附件1', '附件1wl.xlsx')
df = pd.read_excel(file_path)
df = df.rename(columns={
    '人工测试最终成绩': '人工',
    '智能测试1': 'AI_1',
    '智能测试2': 'AI_2',
    '子对象编码': '题号'
})

# 题号对应题型 & 满分
score_map = {'T11': 6, 'T13': 9, 'T14': 14, 'T15': 16}
type_map = {'T11': '填空题', 'T13': '简答题', 'T14': '简答题', 'T15': '简答题'}
df['max_score'] = df['题号'].map(score_map)
df['question_type'] = df['题号'].map(type_map)

# 清洗缺失和非法值
df = df.dropna(subset=['人工', 'AI_1', 'AI_2', 'max_score'])
df = df[
    (df['人工'] >= 0) & (df['人工'] <= df['max_score']) &
    (df['AI_1'] >= 0) & (df['AI_1'] <= df['max_score']) &
    (df['AI_2'] >= 0) & (df['AI_2'] <= df['max_score'])
]

# ==== 2. 描述性统计函数 ====
def analyze_group(data, title_suffix='总体'):
    print(f"\n==== {title_suffix} 描述性统计 ====")
    print(data[['人工', 'AI_1', 'AI_2']].describe().T)

    # 直方图
    for col, name in [('人工', '人工'), ('AI_1', 'AI-1'), ('AI_2', 'AI-2')]:
        plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
        plt.rcParams['axes.unicode_minus'] = False  # 正确显示负号
        plt.figure()
        data[col].hist(bins=20)
        plt.title(f'{title_suffix} {name} 评分分布直方图')
        plt.xlabel('分数')
        plt.ylabel('频次')
        plt.grid(True)
        plt.show()

    # 箱线图
    plt.figure()
    plt.boxplot([data['人工'], data['AI_1'], data['AI_2']],
                labels=['人工', 'AI-1', 'AI-2'])
    plt.title(f'{title_suffix} 评分 箱线图对比')
    plt.ylabel('分数')
    plt.grid(True)
    plt.show()

    # 精度指标
    err_ai1 = data['AI_1'] - data['人工']
    err_ai2 = data['AI_2'] - data['人工']
    metrics = pd.DataFrame({
        'MAE': [np.mean(np.abs(err_ai1)), np.mean(np.abs(err_ai2))],
        'MSE': [np.mean(err_ai1**2), np.mean(err_ai2**2)],
        'Pearson_r': [
            pearsonr(data['AI_1'], data['人工'])[0],
            pearsonr(data['AI_2'], data['人工'])[0]
        ]
    }, index=['AI-1', 'AI-2'])
    print(f"\n==== {title_suffix} 精度误差与相关性指标 ====")
    print(metrics)

    # Bland–Altman 图
    for err, ai_score, label in [(err_ai1, data['AI_1'], 'AI-1'), (err_ai2, data['AI_2'], 'AI-2')]:
        mean_score = (data['人工'] + ai_score) / 2
        md, sd = np.mean(err), np.std(err)

        # 打印均值差和标准差
        print(f"{title_suffix} {label} vs 人工的均值差（MD）: {md:.2f}，标准差（σ）: {sd:.2f}")

        plt.figure()
        plt.scatter(mean_score, err, alpha=0.5)
        plt.axhline(md, linestyle='--', color='blue', label='均值差')
        plt.axhline(md + 1.96 * sd, linestyle='--', color='red', label='+1.96σ')
        plt.axhline(md - 1.96 * sd, linestyle='--', color='red', label='-1.96σ')
        plt.title(f'{title_suffix} Bland–Altman: {label} vs 人工')
        plt.xlabel('平均分数')
        plt.ylabel('差值 (AI - 人工)')
        plt.legend()
        plt.grid(True)
        plt.show()

# ==== 3. 对总体数据分析 ====
analyze_group(df, '总体')

# ==== 4. 对填空题分析 ====
df_fill = df[df['question_type'] == '填空题']
analyze_group(df_fill, '填空题')

# ==== 5. 对简答题分析 ====
df_short = df[df['question_type'] == '简答题']
analyze_group(df_short, '简答题')
