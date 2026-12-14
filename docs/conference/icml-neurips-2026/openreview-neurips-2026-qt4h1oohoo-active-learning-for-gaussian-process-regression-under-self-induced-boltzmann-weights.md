---
title: Active Learning for Gaussian Process Regression Under Self-Induced Boltzmann Weights
title_zh: 自诱导玻尔兹曼权重下高斯过程回归的主动学习
authors: "Jixiang Qing, Henry Moss, Matthias Sachs"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=Qt4h1OOhOo"
tags: ["query:ml-potential"]
score: 6.0
evidence: 面向分子能量建模的玻尔兹曼权重主动学习
tldr: 在分子能量建模与自由能估计中，采样分布由未知函数自身诱导的玻尔兹曼权重决定，导致目标分布未知且配分函数不可解。作者提出基于高斯过程代理的采集函数AB-SID-iVAR，以闭式近似难解的贝叶斯目标分布并规避配分函数估计，同时分析汤普森采样变体。该策略可推广到机器学习势的训练数据主动采集，但未涉及具体的势函数架构设计。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 自诱导玻尔兹曼权重使目标分布未知、配分函数不可解，给主动学习带来困难。
method: 提出基于高斯过程代理的采集函数AB-SID-iVAR及其汤普森采样变体。
result: 方法以闭式近似贝叶斯目标分布，避免配分函数估计并适用于离散与连续输入。
conclusion: 为分子能量建模中的主动学习提供数据采集策略，可作为势函数训练的辅助手段。
---

## Abstract
We consider the active learning problem where the goal is to learn an unknown function with low error under a Boltzmann distribution induced by the function itself. This self-induced weighting arises naturally in problems such as molecular energy modeling and free energy estimation, yet poses unique challenges as the target distribution is unknown and its partition function is intractable. We propose an acquisition function, AB-SID-iVAR, based on Gaussian Process surrogates that approximates the intractable Bayesian target distribution in closed form while avoiding partition function estimation, applicable to both discrete and continuous input domains. We also analyze a Thompson sampling alternative (TS-SID-iVAR) as a higher variance Monte Carlo variant. Despite the unknown target, under mild conditions, we establish that the terminal prediction error vanishes with high probability, and provide a tighter average-case guarantee. We demonstrate superior performance over existing active learning approaches on synthetic benchmarks and real-world modeling tasks.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向分子能量建模的玻尔兹曼权重主动学习。

### 2. 核心内容
在分子能量建模与自由能估计中，采样分布由未知函数自身诱导的玻尔兹曼权重决定，导致目标分布未知且配分函数不可解。作者提出基于高斯过程代理的采集函数AB-SID-iVAR，以闭式近似难解的贝叶斯目标分布并规避配分函数估计，同时分析汤普森采样变体。该策略可推广到机器学习势的训练数据主动采集，但未涉及具体的势函数架构设计。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=Qt4h1OOhOo](https://openreview.net/forum?id=Qt4h1OOhOo)
