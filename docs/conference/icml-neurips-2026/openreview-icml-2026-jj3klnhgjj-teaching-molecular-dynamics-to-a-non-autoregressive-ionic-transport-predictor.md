---
title: Teaching Molecular Dynamics to a Non-Autoregressive Ionic Transport Predictor
title_zh: 教非自回归离子输运预测器理解分子动力学
authors: "Jiyeon Kim, Byungju Lee, Won-Yong Shin"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/05d0318f2f279d6975c6f3d6e5d84da859bb6b0f.pdf"
tags: ["query:ml-namd"]
score: 5.0
evidence: 非自回归机器学习预测器，加速分子动力学以预测离子输运性质
tldr: 离子输运性质本质上是动态的，直接由静态原子结构预测困难，而分子动力学模拟代价过高、自回归加速方法又推理缓慢且误差累积。作者提出让非自回归离子输运预测器学习分子动力学信息，使其可同时利用有轨迹与无轨迹数据。实验表明该模型在保持速度优势的同时提升了输运性质预测精度。该工作属于分子动力学的机器学习代理，而非原子间势模型本身。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 离子输运性质依赖动力学过程，分子动力学模拟昂贵，自回归加速方法慢且误差累积。
method: 提出让非自回归材料性质预测器学习分子动力学轨迹信息，兼顾两类数据。
result: 在保持快速推理的同时提升离子输运性质的预测精度。
conclusion: 该工作为动态材料性质的机器学习预测提供了无需序列推理的新路径。
---

## Abstract
Unlike most static material properties widely studied in the machine learning literature, ionic transport properties are inherently dynamic, making their fast and accurate prediction from static atomic structures challenging. The current standard approach, molecular dynamics (MD) simulations, suffers from prohibitively high computational cost. Recent autoregressive learning-based MD acceleration methods requiring sequential inference remain slow and prone to error accumulation; in contrast, existing non-autoregressive material property prediction models are less accurate because they fail to exploit dynamics. Moreover, existing methods typically benefit from datasets either with or without atomic trajectories, but not both. To overcome these limitations, we propose a non-autoregressive learning framework based on auxiliary modality learning, which treats atomic trajectories as an auxiliary modality during training but does not require them at inference. This enables the predictor to learn dynamics without sequential inference while benefiting from both types of datasets. As a result, our framework achieves over 200 times speedup compared to autoregressive models on the dataset with atomic trajectories while substantially reducing prediction error relative to non-autoregressive benchmarks across both types of datasets. Our code is available at https://github.com/jykim-git/MD.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
非自回归机器学习预测器，加速分子动力学以预测离子输运性质。

### 2. 核心内容
离子输运性质本质上是动态的，直接由静态原子结构预测困难，而分子动力学模拟代价过高、自回归加速方法又推理缓慢且误差累积。作者提出让非自回归离子输运预测器学习分子动力学信息，使其可同时利用有轨迹与无轨迹数据。实验表明该模型在保持速度优势的同时提升了输运性质预测精度。该工作属于分子动力学的机器学习代理，而非原子间势模型本身。

### 3. 对应检索需求
neural network potentials for accelerated molecular dynamics simulations。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=JJ3KlnhGJJ](https://openreview.net/forum?id=JJ3KlnhGJJ)
