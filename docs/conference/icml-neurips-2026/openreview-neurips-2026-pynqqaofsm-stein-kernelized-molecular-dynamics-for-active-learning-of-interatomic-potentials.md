---
title: Stein Kernelized Molecular Dynamics for Active Learning of Interatomic Potentials
title_zh: 面向原子间势主动学习的Stein核化分子动力学
authors: "Joanna Zou, Fraser Birks, Dallas Foster, Youssef Marzouk"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=PyNQqAofSM"
tags: ["query:ml-potential"]
score: 8.0
evidence: 面向机器学习原子间势主动学习的增强采样
tldr: 机器学习原子间势的精度高度依赖训练数据的质量与多样性，而高效获取信息量大的构型仍是瓶颈。作者提出Stein核化分子动力学，将Stein变分梯度下降随机化并适配分子动力学，结合异步粒子更新与全局原子描述符核函数度量构型相似性。该方法在主动学习与微调中显著提升采样效率且保持正确的系综分布，为势函数模型的训练策略改进提供了通用工具。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 机器学习原子间势的训练数据质量与多样性决定其精度，需要更高效的构型采样。
method: 提出Stein核化分子动力学，用交互粒子动力学与对称感知描述符核进行增强采样。
result: 该方法在保持系综分布的同时为势函数主动学习提供信息量更高的训练构型。
conclusion: 为机器学习势的主动学习与微调提供了一种可推广的训练数据获取策略。
---

## Abstract
Machine learning interatomic potentials (MLIPs) enable efficient and accurate atomistic simulations but depend critically on the quality and diversity of the training data. We introduce Stein kernelized molecular dynamics (SKMD), an enhanced sampling method that uses interacting particle dynamics to acquire informative training configurations for the active learning and fine-tuning of MLIPs. SKMD corresponds to a stochastic variant of Stein variational gradient descent that is adapted for molecular dynamics by incorporating asynchronous particle updates and a kernel of global atomic descriptors, which provides a symmetry-aware measure of configurational similarity. Unlike other enhanced samplers used in molecular dynamics, SKMD preserves the Boltzmann distribution as the asymptotic distribution of the dynamics. This property enforces a balance between the exploration of diverse configurations and attraction toward high-probability regions of the energy landscape. We further propose an approach to efficient online data acquisition using an adaptive stopping criterion that selects non-redundant training data over the course of simulation. We demonstrate SKMD for the active learning of a neural network model of the Muller-Brown potential and the fine-tuning of a MACE interatomic potential for alanine dipeptide. Compared to active learning baselines, our method achieves higher model accuracy in fewer training iterations, with the same number of acquired training samples.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向机器学习原子间势主动学习的增强采样。

### 2. 核心内容
机器学习原子间势的精度高度依赖训练数据的质量与多样性，而高效获取信息量大的构型仍是瓶颈。作者提出Stein核化分子动力学，将Stein变分梯度下降随机化并适配分子动力学，结合异步粒子更新与全局原子描述符核函数度量构型相似性。该方法在主动学习与微调中显著提升采样效率且保持正确的系综分布，为势函数模型的训练策略改进提供了通用工具。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=PyNQqAofSM](https://openreview.net/forum?id=PyNQqAofSM)
