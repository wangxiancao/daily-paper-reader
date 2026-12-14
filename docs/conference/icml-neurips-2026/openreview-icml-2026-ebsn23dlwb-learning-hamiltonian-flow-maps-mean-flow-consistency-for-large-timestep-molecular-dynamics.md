---
title: "Learning Hamiltonian Flow Maps: Mean Flow Consistency for Large-Timestep Molecular Dynamics"
title_zh: 学习哈密顿流映射：面向大时间步分子动力学的平均流一致性
authors: "Winfried Ripken, Michael Plainer, Gregor Lied, Thorben Frank, Oliver T. Unke, Stefan Chmiela, Frank Noe, Klaus Robert Muller"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/8e988cf8eadf0a1a7ecb17d79e8d332df2fe7459.pdf"
tags: ["query:ml-namd"]
score: 6.0
evidence: 学习哈密顿流映射实现大时间步分子动力学
tldr: 分子动力学的长时间模拟受限于稳定数值积分所需的小时间步长。作者提出学习哈密顿流映射，用平均流一致性条件直接预测选定时间跨度内的平均相空间演化，从而无需生成昂贵轨迹即可完成训练。在多种哈密顿系统上的实验表明，该方法可使用远超经典积分器稳定极限的大时间步并保持精度。这为长时分子动力学提供了高效且可扩展的新范式。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 哈密顿系统长时间演化受限于稳定数值积分所需的小时间步长，且轨迹生成代价高昂。
method: 提出哈密顿流映射框架，以平均流一致性条件预测选定时间跨度内的平均相空间演化。
result: 在多种哈密顿系统上验证，可稳定采用远超经典积分器极限的大时间步。
conclusion: 为长时分子动力学提供无需未来状态监督的高效大时间步学习方案。
---

## Abstract
Simulating the long-time evolution of Hamiltonian systems is limited by the small timesteps required for stable numerical integration. To overcome this constraint, we introduce a framework to learn *Hamiltonian Flow Maps* by predicting the *mean* phase-space evolution over a chosen time span $\Delta t$, enabling stable large-timestep updates far beyond the stability limits of classical integrators. To this end, we impose a *Mean Flow* consistency condition for time-averaged Hamiltonian dynamics. Unlike prior approaches, this allows training on independent phase-space samples without access to future states, avoiding expensive trajectory generation. Validated across diverse Hamiltonian systems, our method in particular improves upon molecular dynamics simulations using machine-learned force fields (MLFF). Our models maintain comparable training and inference cost, but support significantly larger integration timesteps while trained directly on widely-available *trajectory-free* MLFF datasets.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
学习哈密顿流映射实现大时间步分子动力学。

### 2. 核心内容
分子动力学的长时间模拟受限于稳定数值积分所需的小时间步长。作者提出学习哈密顿流映射，用平均流一致性条件直接预测选定时间跨度内的平均相空间演化，从而无需生成昂贵轨迹即可完成训练。在多种哈密顿系统上的实验表明，该方法可使用远超经典积分器稳定极限的大时间步并保持精度。这为长时分子动力学提供了高效且可扩展的新范式。

### 3. 对应检索需求
neural network potentials for accelerated molecular dynamics simulations。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=EBSn23DLwB](https://openreview.net/forum?id=EBSn23DLwB)
