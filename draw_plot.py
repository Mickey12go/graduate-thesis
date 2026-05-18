import matplotlib.pyplot as plt

subspaces_m=[4,8,16]
latency=[50.50,94.92,137.12]
recall=[20.0,20.0,80.0]

# 2. 彻底解决中文乱码：改用“微软雅黑”
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei'] 
plt.rcParams['axes.unicode_minus'] = False

fig, ax1=plt.subplots(figsize=(8,5))
color1='tab:red'
ax1.set_xlabel('子空间切分数量 (m)', fontsize=12)
ax1.set_ylabel('检索延迟 (毫秒)', color=color1, fontsize=12)
line1 = ax1.plot(subspaces_m, latency, marker='o', color=color1, linewidth=2, label='检索延迟')
ax1.tick_params(axis='y', labelcolor=color1)
ax1.set_xticks(subspaces_m) # 确保 X 轴只显示 4, 8, 16
ax1.grid(True, linestyle='--', alpha=0.6)

# 绘制右侧 Y 轴：召回率 (Recall@5)
ax2 = ax1.twinx()  
color2 = 'tab:blue'
ax2.set_ylabel('Recall@5 召回率 (%)', color=color2, fontsize=12)
line2 = ax2.plot(subspaces_m, recall, marker='s', color=color2, linewidth=2, label='召回率')
ax2.tick_params(axis='y', labelcolor=color2)
ax2.set_ylim(0, 100) # 召回率的范围固定在 0 到 100

# 4. 合并图例
lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left')

plt.title('密态系统性能权衡：子空间数量对精度与延迟的影响', fontsize=14, pad=15)
plt.tight_layout()

# 5. 保存并显示高清图片
plt.savefig('performance_tradeoff.png', dpi=300)
print("图表已保存为 performance_tradeoff.png")
plt.show()