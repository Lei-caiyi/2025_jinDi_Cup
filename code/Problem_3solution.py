import os
import shap
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
import os
import sys

# === 1. 数据整合评分计算 ===
# 数据文件路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
data_dir = os.path.join(project_root, 'data')

# 附件2目录
att2_dir = os.path.join(data_dir, '附件2')
# 附件3路径
threshold_path = os.path.join(data_dir, '附件3.xlsx')

files = ['dl.xlsx', 'sx.xlsx', 'yw.xlsx', 'yy.xlsx', 'zz.xlsx']
all_data = []

for file in files:
    # 直接取文件名（不含路径）作为学科名
    subject_name = os.path.splitext(file)[0]
    file_path = os.path.join(att2_dir, file)
    df = pd.read_excel(file_path, engine='openpyxl')
    df['学科'] = subject_name
    all_data.append(df)

# 合并所有数据
data = pd.concat(all_data, ignore_index=True)

# 重命名字段
data = data.rename(columns={
    '题号': '题号',
    '人工分': '人工评分',
    '一评': '一评',
    '二评': '二评',
    '智能算法1': 'AI_1',
    '智能算法2': 'AI_2',
    '对象编号': '对象编号',
})


# === 2. 重新定义指标计算 ===
def calculate_metrics(data, algo):
    # 准确性：负的绝对误差
    accuracy = -abs(data[algo] - data['人工评分'])

    # 稳定性：使用一评与二评差异的倒数（差异越小，稳定性越高）
    stability = 1 / (1 + abs(data['一评'] - data['二评']))

    # 公平性：人工评分为0时的保护
    fairness = 1 - abs(data[algo] - data['人工评分']) / data['人工评分'].replace(0, float('nan'))
    fairness = fairness.fillna(0)

    return accuracy, stability, fairness


# 计算AI_1和AI_2的指标
data['AI_1_准确性'], data['AI_1_稳定性'], data['AI_1_公平性'] = calculate_metrics(data, 'AI_1')
data['AI_2_准确性'], data['AI_2_稳定性'], data['AI_2_公平性'] = calculate_metrics(data, 'AI_2')

# === 3. 统一归一化处理（同一指标合并后归一化） ===
scaler = MinMaxScaler()
metrics = ['准确性', '稳定性', '公平性']

for metric in metrics:
    # 合并AI_1和AI_2的同一指标列
    cols = [f'AI_1_{metric}', f'AI_2_{metric}']
    data[cols] = scaler.fit_transform(data[cols])


# === 4. 调整AHP判断矩阵并计算权重 ===
def ahp_weight(matrix):
    eigvals, eigvecs = np.linalg.eig(matrix)
    max_index = np.argmax(np.real(eigvals))
    max_eigval = np.real(eigvals[max_index])
    weight = np.real(eigvecs[:, max_index])
    weight = weight / np.sum(weight)
    n = matrix.shape[0]
    CI = (max_eigval - n) / (n - 1)
    RI_dict = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12}
    CR = CI / RI_dict[n]
    print(f"\n[AHP] 一致性比率 CR = {CR:.4f}")
    if CR >= 0.1:
        print("⚠ 一致性检验未通过")
    return weight


# 调整后的判断矩阵（满足CR < 0.1）
A = np.array([
    [1, 2, 3],  # 准确性 > 稳定性 > 公平性
    [1 / 2, 1, 2],
    [1 / 3, 1 / 2, 1]
])

weights = ahp_weight(A)
print("\nAHP权重（准确性，稳定性，公平性）分别为：", np.round(weights, 4))

# === 5. 计算综合评分 ===
for algo in ['AI_1', 'AI_2']:
    data[f'{algo}_综合评分'] = (
            data[f'{algo}_准确性'] * weights[0] +
            data[f'{algo}_稳定性'] * weights[1] +
            data[f'{algo}_公平性'] * weights[2]
    )


# === 6. 可视化与分析 ===
# ① 热力图：算法在不同学科下的平均综合评分
def create_pivot(algo_name):
    return data.pivot_table(
        index='学科',
        columns='题号',
        values=f'{algo_name}_综合评分',
        aggfunc='mean'
    )


plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

for algo in ['AI_1', 'AI_2']:
    plt.figure(figsize=(22, 12))
    sns.heatmap(
        create_pivot(algo),
        annot=True,
        cmap='coolwarm',
        fmt=".3f",
        cbar_kws={'label': '综合评分'}
    )
    plt.title(f"{algo}各学科-题号综合评分热力图", fontsize=20)
    plt.xlabel("题号", fontsize=22)
    plt.ylabel("学科", fontsize=22)
    plt.xticks(rotation=45,fontsize=18)
    plt.yticks(fontsize=18)
    plt.tight_layout()
    plt.show()

# ② 箱线图：评分分布对比
for algo in ['AI_1', 'AI_2']:
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=data, x='学科', y=f'{algo}_综合评分')
    plt.title(f"{algo}在各学科中的评分分布", fontsize=22)
    plt.xlabel("学科", fontsize=22)
    plt.ylabel(f"{algo}_综合评分", fontsize=22)
    plt.xticks(rotation=45,fontsize=18)
    plt.yticks(fontsize=18)
    plt.tight_layout()
    plt.show()

# === 7. 学科推荐结果 ===
subject_group = data.groupby('学科')[['AI_1_综合评分', 'AI_2_综合评分']].mean()
subject_group['推荐AI'] = subject_group.apply(
    lambda row: 'AI_1' if row['AI_1_综合评分'] > row['AI_2_综合评分'] else 'AI_2',
    axis=1
)

print("\n各学科推荐使用的智能评阅AI为：")
print(subject_group[['AI_1_综合评分', 'AI_2_综合评分', '推荐AI']])


# === 8. SHAP特征重要性分析 ===
def shap_analysis(data, algo):
    features = [f'{algo}_准确性', f'{algo}_稳定性', f'{algo}_公平性']
    X = data[features]
    y = data[f'{algo}_综合评分']

    # 合并X和y，删除包含NaN的行
    combined = pd.concat([X, y], axis=1).dropna()
    X_clean = combined[features]
    y_clean = combined[f'{algo}_综合评分']

    # 抽样加速计算
    if len(X_clean) < 300:
        sample_size = len(X_clean)
    else:
        sample_size = 300
    sample_X = X_clean.sample(n=sample_size, random_state=42)
    sample_y = y_clean.loc[sample_X.index]

    # 训练模型
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(sample_X, sample_y)

    # SHAP分析
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(sample_X)

    # 可视化
    shap.summary_plot(shap_values, sample_X, plot_type="bar", show=False)
    plt.title(f"{algo}特征重要性（SHAP）", fontsize=15)
    plt.show()

    # 计算平均绝对SHAP值（特征重要性）
    shap_importance = np.abs(shap_values).mean(axis=0)
    # 按重要性排序
    sorted_indices = np.argsort(shap_importance)[::-1]
    sorted_features = [features[i] for i in sorted_indices]
    sorted_importance = [shap_importance[i] for i in sorted_indices]

    # 打印结果
    print(f"\n{algo} 的SHAP特征重要性分析结果：")
    for feature, importance in zip(sorted_features, sorted_importance):
        print(f"  - 特征 '{feature}': 平均绝对SHAP值 = {importance:.4f}")

shap_analysis(data, 'AI_1')
shap_analysis(data, 'AI_2')
