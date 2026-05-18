import matplotlib.pyplot as plt
import numpy as np

# 1. 填入真实实验数据
m_labels = ['m=16', 'm=32', 'm=64']
x = np.arange(len(m_labels))
width = 0.3  

# 延迟数据 (Latency) - 单位：ms
latency_base = [151.30, 391.69, 794.03]
latency_opt = [480.47, 122.02, 314.64]

# 召回率数据 (Recall) - 单位：%
recall_base = [20.0, 60.0, 80.0]
recall_opt = [0.0, 40.0, 100.0]

# 2. 完美解决中英文字体混排的配置 (优先黑体)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial'] 
plt.rcParams['axes.unicode_minus'] = False

# 3. 创建画布 (600 DPI 印刷级清晰度)
fig, ax1 = plt.subplots(figsize=(9, 5.5), dpi=600) 

# --- 绘制左轴：Latency ---
rects1 = ax1.bar(x - width/2, latency_base, width, label='基准延迟 (Latency)', alpha=0.7, color='#4C72B0', edgecolor='black', linewidth=0.8)
rects2 = ax1.bar(x + width/2, latency_opt, width, label='优化后延迟 (JIT)', alpha=0.9, color='#55A868', edgecolor='black', linewidth=0.8)

ax1.set_xlabel('子空间切分数量 (m)', fontsize=12, fontweight='bold', labelpad=10)
ax1.set_ylabel('密态计算延迟 (单位: ms)', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(m_labels, fontsize=11)
ax1.tick_params(axis='y', labelsize=11)
ax1.set_ylim(0, 950) 

# --- 绘制右轴：Recall ---
ax2 = ax1.twinx()  
line1 = ax2.plot(x, recall_base, marker='s', markersize=7, linestyle='--', linewidth=1.5, color='#C44E52', label='基准召回率 (Recall)')
line2 = ax2.plot(x, recall_opt, marker='o', markersize=9, linestyle='-', linewidth=2.5, color='#8172B3', label='优化后召回率 (OPQ)')

ax2.set_ylabel('检索召回率 (单位: %)', fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelsize=11)
# 【修改点1】稍微调高 Y 轴上限，给顶部的文字留出呼吸空间
ax2.set_ylim(0, 115)

# 标注 100% 关键拐点
# 【修改点2】将 xytext 移动到 (1.35, 103) 空白区域，并增加水平/垂直居中对齐
ax2.annotate('极限无损精度\n100.00%', xy=(2, 100), xytext=(1.35, 103),
            arrowprops=dict(facecolor='black', shrink=0.05, width=1.5, headwidth=7),
            fontsize=11, fontweight='bold', color='black', ha='center', va='center')

# 4. 合并图例
lines_1, ax1_labels = ax1.get_legend_handles_labels()
lines_2, ax2_labels = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, ax1_labels + ax2_labels, loc='upper center', 
           bbox_to_anchor=(0.5, 1.18), ncol=2, fontsize=10, frameon=False)

# 5. 最终布局调整
ax1.grid(axis='y', linestyle=':', alpha=0.5)
plt.subplots_adjust(top=0.85, bottom=0.18, left=0.12, right=0.88)

# 6. 保存高清图
plt.savefig('chapter5_final_plot.png', bbox_inches='tight')
print("符合学校规范的高清图表已生成：chapter5_final_plot.png")