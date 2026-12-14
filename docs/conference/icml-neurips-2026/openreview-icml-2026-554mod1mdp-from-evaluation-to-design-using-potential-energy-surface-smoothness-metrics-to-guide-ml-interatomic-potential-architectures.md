---
title: "From Evaluation to Design: Using Potential Energy Surface Smoothness Metrics to Guide ML Interatomic Potential Architectures"
title_zh: 从评估到设计：用势能面平滑性指标指导机器学习原子间势架构
authors: "Ryan Liu, Eric Qu, Tobias Kreiman, Samuel M Blau, Aditi S. Krishnapriyan"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/362bd43872cd2ff549cbded8dbf252e49ca6320c.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 用势能面平滑性指标指导机器学习原子间势架构设计
tldr: 机器学习原子间势有时无法复现量子势能面的物理平滑性，而标准能量与力回归评估难以察觉此类缺陷。作者提出键平滑性表征测试BSCT，通过受控键形变高效探测势能面中的不连续、虚假极小与伪力。基于该指标，研究进一步将其用于指导原子间势的架构设计。该工作把评估指标与模型设计相衔接，为构建更可靠的机器学习势提供了新思路。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 现有能量与力回归评估难以发现原子间势在势能面平滑性上的缺陷，导致下游模拟出现异常行为。
method: 提出键平滑性表征测试BSCT，通过受控键形变高效探测不连续、虚假极小与伪力，并据此指导架构设计。
result: 该测试能有效识别远离与接近平衡态的非平滑问题，并揭示不同架构在平滑性上的差异。
conclusion: 将平滑性评估纳入设计流程，有助于构建物理上更可信的机器学习原子间势模型。
---

## Abstract
Machine Learning Interatomic Potentials (MLIPs) sometimes fail to reproduce the physical smoothness of the quantum potential energy surface (PES), leading to erroneous behavior in downstream simulations that standard energy and force regression evaluations can miss. Existing evaluations, such as microcanonical molecular dynamics (MD), are computationally expensive and primarily probe near-equilibrium states. To improve evaluation metrics for MLIPs, we introduce the Bond Smoothness Characterization Test (BSCT). This efficient benchmark probes the PES via controlled bond deformations and detects non-smoothness, including discontinuities, artificial minima, and spurious forces, both near and far from equilibrium. We show that BSCT correlates strongly with MD stability while requiring a fraction of the cost of MD. To demonstrate how BSCT can guide iterative model design, we utilize an unconstrained Transformer backbone as a testbed, illustrating how refinements such as a new differentiable $k$-nearest neighbors algorithm and temperature-controlled attention reduce artifacts identified by our metric. By optimizing model design systematically based on BSCT, the resulting MLIP simultaneously achieves a low conventional E/F regression error, stable MD simulations, and robust atomistic property predictions. Our results establish BSCT as both a validation metric for practitioners to assess MLIP utility and as an "in-the-loop" model design proxy that alerts MLIP developers to physical challenges that cannot be efficiently evaluated by current MLIP benchmarks.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
用势能面平滑性指标指导机器学习原子间势架构设计。

### 2. 核心内容
机器学习原子间势有时无法复现量子势能面的物理平滑性，而标准能量与力回归评估难以察觉此类缺陷。作者提出键平滑性表征测试BSCT，通过受控键形变高效探测势能面中的不连续、虚假极小与伪力。基于该指标，研究进一步将其用于指导原子间势的架构设计。该工作把评估指标与模型设计相衔接，为构建更可靠的机器学习势提供了新思路。

### 3. 对应检索需求
machine learning models for representing potential energy surfaces。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=554mOD1mDp](https://openreview.net/forum?id=554mOD1mDp)
