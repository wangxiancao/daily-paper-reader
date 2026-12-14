---
title: "JanusPipe: Efficient Pipeline Parallel Training for Machine Learning Interatomic Potentials"
title_zh: JanusPipe：面向机器学习原子间势的高效流水线并行训练
authors: "Hongyu Wang, Weijian Liu, Hongtao Xu, Yan Wang, Mingzhen Li, Weile Jia, Guangming Tan"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/e5832bebcc47a022ca105ff11fa2155526ae7ddd.pdf"
tags: ["query:ml-potential"]
score: 8.0
evidence: 面向保守型机器学习原子间势的高效流水线并行训练系统
tldr: 机器学习原子间势可实现近第一性原理精度的分子动力学，但保守型MLIP在前向传播中需计算梯度形成双重反向模式，与现有分布式流水线并行不兼容，导致难以扩展。作者提出JanusPipe，一种支持流水线、数据与图并行的三维并行训练系统。实验表明其能有效提升保守MLIP训练的扩展性与效率。该工作为大规模原子间势模型的训练提供了系统级支撑。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 保守型机器学习原子间势的双重反向执行模式与现有分布式训练系统不匹配。
method: 设计支持流水线、数据与图并行的三维并行训练系统JanusPipe。
result: 实验显示该系统提升了保守MLIP训练的扩展性与训练效率。
conclusion: 为大规模机器学习原子间势模型训练提供可扩展的系统方案。
---

## Abstract
Discovering atom-level phenomena requires molecular dynamics (MD) simulations with ab initio accuracy. 
Machine learning interatomic potentials (MLIPs) enable stable, high-accuracy MD simulations, and their models exhibit scaling-law trends similar to large language models. 
However, the lack of scalable and efficient distributed training systems for conservative MLIPs makes them difficult to scale. 
This is because conservative MLIPs inherently follow a double-backward execution pattern, which involves computing gradients during the forward pass.
This pattern creates a mismatch with existing distributed training systems, especially for pipeline parallelism.
Therefore, we present JanusPipe, an efficient 3D-parallel (PP/DP/GP) training system tailored for conservative MLIPs. 
It integrates SymFold to enable memory-efficient pipeline parallelism for conservative MLIPs, and WaveK to reduce pipeline bubbles by balancing the four-phase compute time.
Experimental results on 32 GPUs show that JanusPipe improves throughput by $1.51\times$ and $1.45\times$ on average over 1F1B and Hanayo, respectively.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向保守型机器学习原子间势的高效流水线并行训练系统。

### 2. 核心内容
机器学习原子间势可实现近第一性原理精度的分子动力学，但保守型MLIP在前向传播中需计算梯度形成双重反向模式，与现有分布式流水线并行不兼容，导致难以扩展。作者提出JanusPipe，一种支持流水线、数据与图并行的三维并行训练系统。实验表明其能有效提升保守MLIP训练的扩展性与效率。该工作为大规模原子间势模型的训练提供了系统级支撑。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=TxWbgnFYCr](https://openreview.net/forum?id=TxWbgnFYCr)
