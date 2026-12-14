---
title: "MICA: Activation Checkpointing for Double-Backward Training of Machine Learning Interatomic Potentials"
title_zh: MICA：面向机器学习原子间势双反向训练的激活检查点方法
authors: "Hongyu Wang, Mingzhen Li, Hongtao Xu, Yuanchang Zhou, Weijian Liu, Weile Jia, Guangming Tan"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=l01VgKyaZx"
tags: ["query:ml-potential"]
score: 9.0
evidence: 面向机器学习原子间势双反向训练的激活检查点
tldr: 保守型机器学习原子间势通过能量对原子位置求负梯度获得力，训练力损失需对反向过程再求导，形成双反向执行。该过程产生前向激活与首次反向激活两类生命周期不同的激活，且异质原子图批次使显存占用随输入变化，传统检查点只管理前向激活。作者提出MICA激活检查点方法，统一管理双反向训练中的两类激活。实验表明其在保证训练正确性的同时显著降低显存开销，使大规模原子图训练更可行。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 保守型机器学习原子间势训练需对力损失做双反向传播，激活显存占用大且随原子图批次变化。
method: 提出MICA激活检查点机制，统一管理前向激活与首次反向激活两类生命周期不同的中间结果。
result: 实验显示该方法在保持训练正确性的前提下有效降低显存峰值，支持更大规模原子图训练。
conclusion: 该工作为机器学习原子间势的高效训练提供了实用的显存优化方案。
---

## Abstract
Conservative machine learning interatomic potentials (MLIPs) predict potential energy and obtain atomic forces as the negative gradient of energy with respect to atomic positions. Computing forces requires a backward pass from energy to atomic positions, and backpropagating the force loss differentiates through this pass, creating double-backward execution. This execution creates two activation classes with different lifetimes: forward activations and first-backward activations. Heterogeneous atomic graph batches make their memory footprint input dependent, while standard checkpointing mainly targets forward activations and does not directly manage first-backward activations. Therefore, we present MICA, an activation checkpointing planner for double-backward execution in conservative MLIP training. MICA combines a checkpoint primitive for double-backward phases with an input-aware dynamic programming planner that selects checkpoint modes for dynamic atomic graph batches under a specified memory budget. Across EqV3, MatRIS, PET, and UMA, MICA's full-checkpoint mode reduces peak memory by 49\% to 86\%, compared with only 10\% to 24\% from standard PyTorch checkpointing. On an 80GB GPU, training EquiformerV3 without checkpointing peaks at 75.47GB and exceeds 50GB in 76.7\% of 1000 iterations, while MICA keeps all 1000 iterations within a 50GB memory budget with 16.25\% step time overhead. Under the same GPU memory capacity, MICA increases the maximum feasible atoms per batch by $4.2\times$ to $9.2\times$. In distributed training, the reduced peak memory allows MICA to reduce reliance on heavier memory saving techniques, such as Fully Sharded Data Parallel (FSDP) and graph parallelism (GP). On a single H100 node with NVLink, MICA trains a MatRIS-MoE model with 2B parameters, achieving a $1.88\times$ to $2.03\times$ speedup over FSDP and GP baselines.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向机器学习原子间势双反向训练的激活检查点。

### 2. 核心内容
保守型机器学习原子间势通过能量对原子位置求负梯度获得力，训练力损失需对反向过程再求导，形成双反向执行。该过程产生前向激活与首次反向激活两类生命周期不同的激活，且异质原子图批次使显存占用随输入变化，传统检查点只管理前向激活。作者提出MICA激活检查点方法，统一管理双反向训练中的两类激活。实验表明其在保证训练正确性的同时显著降低显存开销，使大规模原子图训练更可行。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=l01VgKyaZx](https://openreview.net/forum?id=l01VgKyaZx)
