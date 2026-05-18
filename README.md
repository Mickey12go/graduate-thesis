# Privacy-Preserving-KNN-Query-System

本项目为《基于乘积量化与标量积加密的隐私保护KNN查询研究》（Research on Privacy-Preserving KNN Query Based on Product Quantization and Scalar Product Encryption）毕业论文的官方实验代码库。项目创新性地实现了基于 PQ 拓扑压缩与 ASPE 矩阵同态变换的两阶段密态检索协议，并深度集成了 OPQ 空间重构与 JIT 编译加速技术。

本开源代码主要用于复现论文中的核心实验过程与结果。它提供了一个结合 PQ 压缩与 ASPE 加密的概念验证（PoC）实现，研究人员可以通过运行本代码，验证系统在 Sift1M 数据集下的延迟与召回率表现。

## 项目目录结构

项目采用了直观的扁平化结构，核心文件功能如下：

```text
├── core_pq.py                 # PQ 空间切分、K-Means聚类与量化核心算法
├── core_aspe.py               # ASPE 矩阵生成与码本/陷门加密引擎
├── main_pipeline.py           # 本地消融实验与系统主流程运行脚本
├── cloud_sift1m.py            # 云端基准压测脚本（Sift1M 原生PQ测试）
├── cloud_sift1m_utf.py        # 云端基准压测脚本（UTF-8编码版）
├── cloud_extreme.py           # 性能极限探索脚本（OPQ流形旋转 + JIT编译优化）
├── draw_plot.py               # 实验数据可视化绘图脚本
├── plot_result_v2.py          # 实验数据可视化绘图脚本 (v2)
├── test_env.py                # 运行环境依赖测试脚本
├── .gitignore                 # Git 忽略文件配置
└── README.md                  # 项目说明文档

```

*(注：仓库中附带的部分 `.png` 等文件为论文第五章的实验结果图表原件)*

## 快速运行指南

1. **环境测试**：
在开始运行前，可先执行环境测试脚本确保基础依赖已安装（需提前准备好 Sift1M 数据集）：
```bash
python test_env.py

```


2. **执行极限性能压测**：
运行以下脚本可复现论文中 314.64ms 延迟与 100% 召回率的极限优化结果：
```bash
python cloud_extreme.py

```



---

## 项目声明

* **项目名称**：基于乘积量化与标量积加密的隐私保护KNN查询系统
* **项目作者**：Chen Manqi
* **作者单位**：暨南大学网络空间安全学院
* **开发语言**：Python
* **核心技术**：乘积量化 (PQ)、标量积加密 (ASPE)、OPQ 空间重构、JIT 编译加速、密态查表盲算

```

```