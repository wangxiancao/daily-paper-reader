---
title: Smooth Dynamic Cutoffs for Machine Learning Interatomic Potentials
title_zh: 面向机器学习原子间势的平滑动态截断
authors: "Kevin Han, Haolin Cong, Bowen Deng, Amir Barati Farimani"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/2fdbbd6b2a4b418bbead8fae1931b219fcf3f9de.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 动态截断半径公式提升机器学习原子间势效率
tldr: 机器学习原子间势在分子动力学中受限于推理时间与内存开销，而其截断半径长期被固定为常数。作者提出首个动态截断公式，按每个原子的目标邻居数对原子图施加稀疏化，并保证长时程分子动力学稳定。该架构层面的改进在降低计算与内存成本的同时保持精度，为机器学习势的规模化模拟提供了新的框架设计思路。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 机器学习原子间势的推理时间与内存开销限制了其可模拟的体系规模。
method: 提出平滑的动态截断半径公式，通过设定每个原子的目标邻居数使原子图稀疏化。
result: 动态截断在保持长时程分子动力学稳定的同时降低了推理与内存开销。
conclusion: 说明截断半径不必固定，为机器学习势的架构与效率改进提供了新方向。
---

## Abstract
Machine learning interatomic potentials (MLIPs) have proven to be wildly useful for molecular dynamics simulations, powering countless drug and materials discovery applications. However, MLIPs face two primary bottlenecks preventing them from reaching realistic simulation scales: inference time and memory consumption. In this work, we address both issues by challenging the long-held belief that the cutoff radius for the MLIP must be held to a fixed, constant value. For the first time, we introduce a **dynamic** cutoff formulation that still leads to stable, long timescale molecular dynamics simulation. In introducing the dynamic cutoff, we are able to induce sparsity onto the underlying atom graph by targeting a specific number of neighbors per atom, significantly reducing both memory consumption and inference time. We show the effectiveness of a dynamic cutoff by implementing it onto 4 state of the art MLIPs: MACE, Nequip, Orbv3, and TensorNet, leading to **2.26x** less memory consumption and **2.04x** faster inference time, depending on the model and atomic system. We also perform an extensive error analysis and find that the dynamic cutoff models exhibit minimal accuracy dropoff compared to their fixed cutoff counterparts on both materials and molecular datasets. All model implementations and training code will be fully open sourced.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
动态截断半径公式提升机器学习原子间势效率。

### 2. 核心内容
机器学习原子间势在分子动力学中受限于推理时间与内存开销，而其截断半径长期被固定为常数。作者提出首个动态截断公式，按每个原子的目标邻居数对原子图施加稀疏化，并保证长时程分子动力学稳定。该架构层面的改进在降低计算与内存成本的同时保持精度，为机器学习势的规模化模拟提供了新的框架设计思路。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=BCVB3TFpk5](https://openreview.net/forum?id=BCVB3TFpk5)
