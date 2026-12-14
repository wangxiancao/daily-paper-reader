---
title: "BLIPs: Bayesian Learned Interatomic Potentials"
title_zh: BLIPs：贝叶斯学习型原子间势
authors: "Dario Coscia, Pim De Haan, Max Welling"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/18a67b6647ba959af732fc6de29b21eaf1e380eb.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 面向机器学习原子间势的架构无关贝叶斯训练与微调框架
tldr: 论文指出机器学习原子间势在分布外数据与数据稀缺场景下预测不准，且本身不提供不确定度，难以支撑主动学习与精度校验。作者提出BLIPs，一种基于自适应变分Dropout的可扩展、架构无关贝叶斯训练与微调框架，可直接作用于已有势模型。结果表明其能给出可靠不确定度并改善少数据与分布外表现，为势模型的可靠训练与主动学习流程提供通用方案。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: MLIP在分布外与少数据情形下精度不足，且缺乏可用于主动学习的不确定度。
method: 提出基于自适应变分Dropout的架构无关变分贝叶斯训练与微调框架BLIPs。
result: 该框架提供可靠不确定度估计，并提升少数据与分布外条件下的预测表现。
conclusion: 为各类MLIP提供通用贝叶斯训练方案，支撑主动学习与模拟可靠性评估。
---

## Abstract
Machine Learning Interatomic Potentials (MLIPs) are becoming a central tool in simulation-based chemistry. However, like most deep learning models, MLIPs struggle to make accurate predictions on out-of-distribution data or when trained in a data-scarce regime, both common scenarios in simulation-based chemistry. Moreover, MLIPs do not provide uncertainty estimates by construction, which are fundamental to guide active learning pipelines and to ensure the accuracy of simulation results compared to quantum calculations. To address this shortcoming, we propose BLIPs: Bayesian Learned Interatomic Potentials. BLIP is a scalable, architecture-agnostic variational Bayesian framework for training or fine-tuning MLIPs, built on an adaptive version of Variational Dropout. BLIP delivers well-calibrated uncertainty estimates and minimal computational overhead for energy and forces prediction at inference time, while integrating seamlessly with (equivariant) message-passing architectures. Empirical results on simulation-based computational chemistry tasks demonstrate improved predictive accuracy with respect to standard MLIPs, and trustworthy uncertainty estimates, especially in data-scarse or heavy out-of-distribution regimes. Moreover, fine-tuning pretrained MLIPs with BLIP yields consistent performance gains and calibrated uncertainties.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向机器学习原子间势的架构无关贝叶斯训练与微调框架。

### 2. 核心内容
论文指出机器学习原子间势在分布外数据与数据稀缺场景下预测不准，且本身不提供不确定度，难以支撑主动学习与精度校验。作者提出BLIPs，一种基于自适应变分Dropout的可扩展、架构无关贝叶斯训练与微调框架，可直接作用于已有势模型。结果表明其能给出可靠不确定度并改善少数据与分布外表现，为势模型的可靠训练与主动学习流程提供通用方案。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=ZSZW2diTs5](https://openreview.net/forum?id=ZSZW2diTs5)
