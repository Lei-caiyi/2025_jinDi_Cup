import pandas as pd
import os
import sys

# 获取当前脚本所在目录（即 code 文件夹）
current_dir = os.path.dirname(os.path.abspath(__file__))
# 项目根目录 = code 的上一级
project_root = os.path.dirname(current_dir)
# 数据根目录
data_dir = os.path.join(project_root, 'data')

# 附件3（注意文件名中的冒号在Windows里是合法的，但建议以后重命名为 附件3.xlsx）
threshold_path = os.path.join(data_dir, '附件3.xlsx')
df_threshold = pd.read_excel(threshold_path, sheet_name='Sheet1', engine='openpyxl')

# 附件2
att2_dir = os.path.join(data_dir, '附件2')
dl = pd.read_excel(os.path.join(att2_dir, 'dl.xlsx'), engine='openpyxl')
sx = pd.read_excel(os.path.join(att2_dir, 'sx.xlsx'), engine='openpyxl')
yw = pd.read_excel(os.path.join(att2_dir, 'yw.xlsx'), engine='openpyxl')
yy = pd.read_excel(os.path.join(att2_dir, 'yy.xlsx'), engine='openpyxl')
zz = pd.read_excel(os.path.join(att2_dir, 'zz.xlsx'), engine='openpyxl')

# 附件1
att1_dir = os.path.join(data_dir, '附件1')
wl = pd.read_excel(os.path.join(att1_dir, '附件1wl.xlsx'), engine='openpyxl')
wl = (wl[["子对象编码", "人工测试最终成绩", "人工初测", "人工二评", "智能测试1", "智能测试2", "对象编码"]].rename
      (columns={"子对象编码": "题号", "人工测试最终成绩": "人工评分", "人工初测": "一评", "人工二评": "二评", "智能测试1": "AI_1", "智能测试2": "AI_2", "对象编码": "对象编号"}))
df_threshold_clean = df_threshold[["科目", "和数据表格对应", "分值", "评卷难度", "误差阈值"]].rename(
    columns={"和数据表格对应": "题号"}).dropna()
df_threshold_clean.at[33, '题号'] = 'T1_1'
# 数据清洗与计算
df_threshold_clean['评卷难度'] = df_threshold_clean['评卷难度'].str.strip()
df_threshold_clean['分值'] = pd.to_numeric(df_threshold_clean['分值'], errors='coerce')
# 将中等题与简单题统一处理
df_threshold_clean.loc[
    df_threshold_clean['评卷难度'].isin(['简单', '中等']),
    '误差阈值'
] = df_threshold_clean['分值'] * 0.5

# 按题号排序
df_threshold_clean['题号排序'] = df_threshold_clean['题号'].str.extract(r'(\d+)').astype(int)
df_threshold_clean = df_threshold_clean.sort_values(by=['科目', '题号排序']).drop(columns=['题号排序'])


def recommend_with_difficulty(row):
    difficulty = row["评卷难度"]
    ai1_err = row["AI_1_误差"]
    ai2_err = row["AI_2_误差"]
    threshold = row["误差阈值"]
    # 针对困难题，引入 ‘AI+抽查’机制
    if difficulty == "困难":
        if ai1_err <= threshold and ai2_err <= threshold:
            if ai1_err < ai2_err:
                return "AI_1+抽查"
            else:
                return "AI_2+抽查"
        elif ai1_err <= threshold:
            return "AI_1+抽查"
        elif ai2_err <= threshold:
            return "AI_2+抽查"
        else:
            return "人工"
    # 中等/简单题，沿用原启发式策略
    if ai1_err <= threshold and ai2_err <= threshold:
        return "AI_1" if ai1_err < ai2_err else "AI_2"
    elif ai1_err <= threshold:
        return "AI_1"
    elif ai2_err <= threshold:
        return "AI_2"
    else:
        return ""


def process_subject(subject_df, subject_name, threshold_df):
    subject_df = subject_df.rename(columns={
        '题号': '题号',
        '人工分': '人工评分',
        '一评': '一评',
        '二评': '二评',
        '智能算法1': 'AI_1',
        '智能算法2': 'AI_2',
        '对象编号': '对象编号',
    })
    subject_threshold = threshold_df[threshold_df['科目'] == subject_name]
    # 计算绝对误差
    subject_df['AI_1_误差'] = abs(subject_df['AI_1'] - subject_df['人工评分'])
    subject_df['AI_2_误差'] = abs(subject_df['AI_2'] - subject_df['人工评分'])
    # 按题号计算平均误差
    error_subject = subject_df.groupby('题号')[['AI_1_误差', 'AI_2_误差']].mean().reset_index()
    # 合并数据
    merged_subject = pd.merge(
        error_subject,
        subject_threshold,
        on="题号",
        how="inner"
    )
    merged_subject["推荐评分方式"] = merged_subject.apply(recommend_with_difficulty, axis=1)
    fin_subject = merged_subject.sort_values("题号")[
        ["科目", "题号", "分值", "误差阈值", "AI_1_误差", "AI_2_误差", "推荐评分方式", "评卷难度"]]
    fin_subject.reset_index(drop=True, inplace=True)
    print(f"\n{subject_name}最终评分策略表:")
    print(fin_subject)
    return fin_subject


# 处理每个科目
fin_dl = process_subject(dl, 'dl', df_threshold_clean)
fin_yw = process_subject(yw, 'yw', df_threshold_clean)
fin_sx = process_subject(sx, 'sx', df_threshold_clean)
fin_yy = process_subject(yy, 'yy', df_threshold_clean)
fin_zz = process_subject(zz, 'zz', df_threshold_clean)

# wl
target_id = 'wl'
df_threshold_clean = df_threshold_clean[df_threshold_clean['科目'] == target_id]
# 计算绝对误差
wl['AI_1_误差'] = abs(wl['AI_1'] - wl['人工评分'])
wl['AI_2_误差'] = abs(wl['AI_2'] - wl['人工评分'])
# 按题号计算平均误差
error_df2 = wl.groupby('题号')[['AI_1_误差', 'AI_2_误差']].mean().reset_index()
# 合并误差与题目阈值
merged_df2 = pd.merge(error_df2, df_threshold_clean, on="题号", how="inner")
merged_df2["推荐评分方式"] = merged_df2.apply(recommend_with_difficulty, axis=1)
fin_wl = merged_df2.sort_values("题号")[["科目", "题号", "分值", "误差阈值", "AI_1_误差", "AI_2_误差", "推荐评分方式", "评卷难度"]]
fin_wl.reset_index(drop=True, inplace=True)
print("\nwl最终评分策略表:")
print(fin_wl)
all_subjects = pd.concat([fin_dl, fin_yw, fin_sx, fin_yy, fin_zz, fin_wl], ignore_index=True)
print("\n所有科目合并后的最终评分策略表:")
print(all_subjects)


def calculate_manual_ratio(df):
    # 统计每个科目总题数
    total = df.groupby('科目')['题号'].count().reset_index(name='总题数')

    # 统计每个科目人工抽查题数（包含"抽查"关键词）
    manual = df[df['推荐评分方式'].str.contains('抽查', na=False, regex=False)] \
        .groupby('科目')['题号'].count().reset_index(name='人工题数')

    # 合并计算占比
    ratio = pd.merge(total, manual, on='科目', how='left').fillna(0)
    ratio['人工占比'] = round(ratio['人工题数'] / ratio['总题数'], 1)

    # 添加总科目统计
    total_all = df['题号'].count()
    manual_all = df['推荐评分方式'].str.contains('抽查', na=False, regex=False).sum()
    total_ratio = round(manual_all / total_all, 1)

    total_row = pd.DataFrame({
        "科目": ["总科目"],
        "总题数": [total_all],
        "人工题数": [manual_all],
        "人工占比": [total_ratio]
    })

    return pd.concat([ratio, total_row], ignore_index=True)


# 执行计算并展示结果
manual_ratio = calculate_manual_ratio(all_subjects)
print("\n各科目及总科目人工评分占比统计:")
print(manual_ratio)
# 横向合并到主数据表
all_subjects = pd.merge(all_subjects,
                        manual_ratio[['科目']],
                        on='科目',
                        how='left')

# 保存完整评分策略表到Excel
all_subjects.to_excel("全科目评分策略表.xlsx", index=False, engine='openpyxl')
# 保存人工评分占比统计表到Excel
manual_ratio.to_excel("人工评分占比统计表.xlsx", index=False, engine='openpyxl')