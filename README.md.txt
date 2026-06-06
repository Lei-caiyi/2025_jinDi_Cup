# 2025 山西省金地杯数学建模竞赛B题 —— 智能评阅系统分析与优化

本仓库包含参赛论文代码及数据说明，用于解决“智能评阅系统”中的评分一致性、算法评价与推荐等问题。

## 📁 项目结构

```text
2025_JinDi_Cup/
├── code/                      # 四个题目的 Python 源码
│   ├── Problem_1solution.py   # 问题1：描述性统计与精度分析
│   ├── Problem_2solution.py   # 问题2：AHP+雷达图综合评分
│   ├── Problem_3solution.py   # 问题3：多维度指标建模+SHAP分析
│   └── Problem_4solution.py   # 问题4：按难度自适应推荐评分策略
├── data/                      # 数据文件夹（已包含）
│   ├── 附件1/
│   │   └── 附件1wl.xlsx
│   ├── 附件2/
│   │   ├── dl.xlsx
│   │   ├── sx.xlsx
│   │   ├── yw.xlsx
│   │   ├── yy.xlsx
│   │   └── zz.xlsx
│   └── 附件3.xlsx
├── requirements.txt
├── .gitignore
└── README.md

🚀 快速开始
环境要求
Python 3.8 或更高版本

推荐使用虚拟环境（venv 或 conda）

安装依赖
bash
pip install -r requirements.txt
数据准备
数据文件已直接包含在本仓库的 data/ 文件夹中，无需额外下载。
文件夹结构请保持原样。

运行代码
所有脚本已使用相对路径，只需在项目根目录下运行：

bash
python code/Problem_1solution.py
python code/Problem_2solution.py
python code/Problem_3solution.py
python code/Problem_4solution.py
每个脚本会输出控制台结果，并弹出图形窗口（直方图、箱线图、雷达图、热力图等）。
Problem_4solution.py 还会在当前目录生成 全科目评分策略表.xlsx 和 人工评分占比统计表.xlsx。

📊 主要结果摘要
问题一：AI_1 评分与人工评分一致性较好（尤其填空题），AI_2 评分分布离散，简答题评分偏高。

问题二：AHP 综合评分显示，AI_1 总体更优，AI_2 更适合填空题；敏感性分析支持结论稳健。

问题三：地理（dl）、政治（zz）推荐 AI_1；数学（sx）、语文（yw）、英语（yy）推荐 AI_2；SHAP 显示准确性贡献最大。

问题四：困难题采用“AI+抽查”，中/简单题全 AI 评阅，输出各题推荐策略表，平衡效率与精度。

📝 注意事项
请在项目根目录（2025_JinDi_Cup 文件夹）下执行上述运行命令，确保 code 和 data 两个文件夹位于同一级目录。

运行过程中会弹出多个 matplotlib 图形窗口，需要交互关闭才能继续执行（也可以在脚本末尾添加 plt.savefig() 并取消 plt.show()）。

如果遇到 openpyxl 引擎错误，请确认已安装：pip install openpyxl。

📄 许可证
本项目采用 MIT 许可证，详情见 LICENSE 文件。

📮 联系方式
如有问题或建议，请联系：a16635439168@163.com

👥 团队信息
本项目由三人共同完成，分工如下：

- **刘潇霞**：问题1、问题2、问题3 建模与代码实现；论文排版与校订
- **王舒乐**：问题4 建模与代码实现；结果可视化
- **席海飞**：数据预处理；图表绘制；论文部分章节撰写

指导教师：郭婷婷

> 注：详细分工亦可查阅论文中的“作者贡献声明”。