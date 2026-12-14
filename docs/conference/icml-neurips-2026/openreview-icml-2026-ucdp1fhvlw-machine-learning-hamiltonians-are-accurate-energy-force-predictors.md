---
title: Machine Learning Hamiltonians are Accurate Energy-Force Predictors
title_zh: 机器学习哈密顿量是精确的能量-力预测器
authors: "Seongsu Kim, Chanhui Lee, Yoonho Kim, Seongjun Yun, Honghui Kim, Nayoung Kim, Changyoung Park, Sehui Han, Sungbin Lim, Sungsoo Ahn"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/debe6d45876c2671a2260cc6d6594206e795458d.pdf"
tags: ["query:ml-potential"]
score: 7.0
evidence: 采用SO(2)等变骨干与两阶段边更新的能量-力预测模型
tldr: "机器学习哈密顿量模型虽能快速近似电子结构并据此计算能量与力，但以往仅用重构指标评估，其作为能量-力预测器的表现并不清楚。作者构建了直接从预测哈密顿量计算能量与力的基准，并提出QHFlow2，采用SO(2)等变骨干与两阶段边更新。结果显示其哈密顿量误差较此前最佳模型降低约40%。该工作为等变原子间能量-力模型的设计与评估提供了新思路。"
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 已有机器学习哈密顿量模型多以重构指标评估，缺乏能量-力预测能力评估。
method: 构建由预测哈密顿量直接计算能量与力的基准，并提出SO(2)等变模型QHFlow2。
result: "QHFlow2的哈密顿量误差较此前最佳模型降低约40%。"
conclusion: 说明机器学习哈密顿量可作为高精度能量-力预测器并推动等变架构设计。
---

## Abstract
Recently, machine learning Hamiltonian (MLH) models have gained traction as fast approximations of electronic structures such as orbitals and electron densities, while also enabling direct evaluation of energies and forces from their predictions. However, despite their physical grounding, existing Hamiltonian models are evaluated mainly by reconstruction metrics, leaving it unclear how well they perform as energy–force predictors. We address this gap with a benchmark that computes energies and forces directly from predicted Hamiltonians. Within this framework, we propose QHFlow2, a state-of-the-art Hamiltonian model with an SO(2)-equivariant backbone and a two-stage edge update. QHFlow2 achieves $40\%$ lower Hamiltonian error than the previous best model with fewer parameters. Under direct evaluation on MD17/rMD17, it is the first Hamiltonian model to reach NequIP-level force accuracy while achieving up to $20\times$ lower energy MAE. On QH9, QHFlow2 reduces energy error by up to $20\times$ compared to MACE. Finally, we demonstrate that QHFlow2 exhibits consistent scaling behavior with respect to model capacity and data, and that improvements in Hamiltonian accuracy effectively translate into more accurate energy and force computations.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
采用SO(2)等变骨干与两阶段边更新的能量-力预测模型。

### 2. 核心内容
机器学习哈密顿量模型虽能快速近似电子结构并据此计算能量与力，但以往仅用重构指标评估，其作为能量-力预测器的表现并不清楚。作者构建了直接从预测哈密顿量计算能量与力的基准，并提出QHFlow2，采用SO(2)等变骨干与两阶段边更新。结果显示其哈密顿量误差较此前最佳模型降低约40%。该工作为等变原子间能量-力模型的设计与评估提供了新思路。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=UcDP1FhVLW](https://openreview.net/forum?id=UcDP1FhVLW)
