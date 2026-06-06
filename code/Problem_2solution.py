import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import MinMaxScaler
from math import pi
import os


# === 1. 数据读取 ===
# 获取当前脚本所在目录（即 code 文件夹）
current_dir = os.path.dirname(os.path.abspath(__file__))
# 项目根目录 = code 的上一级
project_root = os.path.dirname(current_dir)
# 数据根目录
data_dir = os.path.join(project_root, 'data')

file_path = os.path.join(data_dir, '附件1', '附件1wl.xlsx')
df = pd.read_excel(file_path)
df.columns = ["对象编码", "题号", "人工评分", "人工初测", "人工二评", "AI_1", "AI_2"]
df = df.dropna(subset=["人工评分", "AI_1", "AI_2"])

# === 2. 指标计算函数 ===
def calculate_metrics(df, algo_col, true_col="人工评分"):
    mae = np.mean(np.abs(df[algo_col] - df[true_col]))
    mse = np.mean((df[algo_col] - df[true_col]) ** 2)
    r = df[algo_col].corr(df[true_col])
    variance = np.var(df[algo_col])
    accuracy = np.mean(np.abs(df[algo_col] - df[true_col]) <= 1)
    return {
        "MAE": mae,
        "MSE": mse,
        "相关性": r,
        "评分方差": variance,
        "一致率": accuracy
    }

# === 3. 整体原始指标计算 ===
metrics_dict = {
    "AI_1": calculate_metrics(df, "AI_1"),
    "AI_2": calculate_metrics(df, "AI_2")
}
metrics_df = pd.DataFrame(metrics_dict).T

# === 4. AHP权重计算 ===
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

# 构建AHP判断矩阵
A = np.array([
    [1,   1,   1/3, 3,   1/2],
    [1,   1,   1/3, 3,   1/2],
    [3,   3,   1,   5,   2],
    [1/3, 1/3, 1/5, 1,   1/3],
    [2,   2,   1/2, 3,   1]
])
weights = ahp_weight(A)
weights_dict = dict(zip(metrics_df.columns, weights))
print("\nAHP权重：")
for k, v in weights_dict.items():
    print(f"{k}: {v:.4f}")

# === 5. 归一化与整体综合评分 ===
scaler = MinMaxScaler()
norm_metrics = scaler.fit_transform(metrics_df)
norm_df = pd.DataFrame(norm_metrics, index=metrics_df.index, columns=metrics_df.columns)
norm_df["综合评分"] = norm_df.apply(lambda x: np.dot(x, weights), axis=1)

# === 6. 题型识别函数 ===
def get_question_type(qid):
    return "填空题" if qid == "T11" else "简答题"
df["题型"] = df["题号"].apply(get_question_type)

# === 7. 按题型分析并可视化 ===
group_results = {}
for qtype, group in df.groupby("题型"):
    print(f"\n=====【{qtype}】分析结果=====")
    group_metrics = {
        "AI_1": calculate_metrics(group, "AI_1"),
        "AI_2": calculate_metrics(group, "AI_2")
    }
    gdf = pd.DataFrame(group_metrics).T
    print("▶ 原始指标：\n", gdf)

    norm_gdf = pd.DataFrame(MinMaxScaler().fit_transform(gdf), index=gdf.index, columns=gdf.columns)
    norm_gdf["综合评分"] = norm_gdf.apply(lambda x: np.dot(x, weights), axis=1)
    print("▶ 综合评分：\n", norm_gdf["综合评分"])
    print(f"▶ 最佳算法：{norm_gdf['综合评分'].idxmax()}")
    group_results[qtype] = norm_gdf

    # 柱状图
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
    plt.rcParams['axes.unicode_minus'] = False  # 正确显示负号
    plt.figure(figsize=(6, 4))
    sns.barplot(x=norm_gdf.index, y=norm_gdf["综合评分"], palette="pastel")
    plt.title(f"{qtype} - 综合评分对比")
    plt.ylabel("综合评分")
    plt.ylim(0, 1)
    plt.show()

# === 8. 雷达图函数 ===
def plot_radar(df, title):
    labels = df.columns.tolist()
    categories = len(labels)
    angles = [n / float(categories) * 2 * pi for n in range(categories)]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
    for algo in df.index:
        values = df.loc[algo].tolist()
        values += values[:1]
        ax.plot(angles, values, label=algo)
        ax.fill(angles, values, alpha=0.2)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels)
    ax.set_title(title, size=14)
    ax.legend(loc='upper right')
    plt.show()

# 分题型雷达图
for qtype, df_scores in group_results.items():
    plot_radar(df_scores.drop(columns=["综合评分"]), f"{qtype} - 指标雷达图")

# === 9. 整体综合评分柱状图 ===
plt.figure(figsize=(8, 5))
sns.barplot(x=norm_df.index, y=norm_df["综合评分"], palette="Set2")
plt.title("AI评分算法 - 综合评分（总体）")
plt.ylabel("综合评分")
plt.show()

print("\n【总体原始指标】\n", metrics_df)
print("\n【总体综合评分】\n", norm_df["综合评分"])
print(f"【总体最佳算法】：{norm_df['综合评分'].idxmax()}")

# === 10. 敏感性分析（多因素） ===
print("\n=== 敏感性分析（多因素） ===")
np.random.seed(42)
algo1_scores = []
algo2_scores = []
diffs = []
for _ in range(1000):
    rand_weights = np.random.rand(5)
    rand_weights /= rand_weights.sum()
    s1 = np.dot(norm_df.loc["AI_1"][:-1], rand_weights)
    s2 = np.dot(norm_df.loc["AI_2"][:-1], rand_weights)
    algo1_scores.append(s1)
    algo2_scores.append(s2)
    diffs.append(s1 - s2)

count1 = sum(np.array(diffs) > 0)
count2 = sum(np.array(diffs) <= 0)

print(f"AI_1胜出次数：{count1}")
print(f"AI_2胜出次数：{count2}")

plt.figure(figsize=(7, 5))
sns.histplot(diffs, bins=30, kde=True, color='skyblue')
plt.axvline(0, color='red', linestyle='--')
plt.title("敏感性分析：AI_1 - AI_2 综合评分差值分布")
plt.xlabel("评分差值（AI_1 - AI_2）")
plt.show()

# === 10.1 针对不同题型的敏感性分析 ===
print("\n=== 针对不同题型的敏感性分析 ===")
for qtype, group in df.groupby("题型"):
    print(f"\n=====【{qtype}】敏感性分析结果=====")

    # 计算当前题型的指标
    group_metrics = {
        "AI_1": calculate_metrics(group, "AI_1"),
        "AI_2": calculate_metrics(group, "AI_2")
    }
    gdf = pd.DataFrame(group_metrics).T

    # 归一化指标
    norm_gdf = pd.DataFrame(
        MinMaxScaler().fit_transform(gdf),
        index=gdf.index,
        columns=gdf.columns
    )

    diffs = []
    for _ in range(1000):
        rand_weights = np.random.rand(5)
        rand_weights /= rand_weights.sum()
        s1 = np.dot(norm_gdf.loc["AI_1"], rand_weights)
        s2 = np.dot(norm_gdf.loc["AI_2"], rand_weights)
        diffs.append(s1 - s2)

    count1 = sum(np.array(diffs) > 0)
    count2 = sum(np.array(diffs) <= 0)

    print(f"AI_1胜出次数：{count1}")
    print(f"AI_2胜出次数：{count2}")

    plt.figure(figsize=(7, 5))
    sns.histplot(diffs, bins=30, kde=True, color='skyblue')
    plt.axvline(0, color='red', linestyle='--')
    plt.title(f"{qtype} - 敏感性分析：AI_1 - AI_2 综合评分差值分布")
    plt.xlabel("评分差值（AI_1 - AI_2）")
    plt.show()
