---
title: "Flux: Online, Fine-Grained Data Scheduling for Training Machine Learning Interatomic Potentials"
title_zh: Flux：面向机器学习原子间势训练的在线细粒度数据调度
authors: "Yuanchang Zhou, Chen Wang, Hongtao Xu, Mingzhen Li, Guangming Tan, Weile Jia"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=cTBlOIoXV7"
tags: ["query:ml-potential"]
score: 8.0
evidence: 面向大规模机器学习原子间势训练的在线负载感知数据调度策略
tldr: 大规模训练机器学习原子间势依赖异构原子数据的分布式并行，而传统按原子数分批无法反映图结构带来的实际负载差异。作者提出Flux，一种在线、细粒度的负载感知调度器，动态估计结构相关的工作量信号并自适应分配任务。实验显示其在不同模型架构、截断半径和数据混合下均能提升训练效率。该工作为机器学习势的高效大规模训练提供了实用的系统级支持。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 传统按原子数分批的MLIP分布式训练无法反映图结构带来的实际负载差异，调度效率低下。
method: 提出在线负载感知调度器Flux，动态估计结构相关的图工作量信号并自适应分配训练任务。
result: 在模型架构、截断半径或数据混合变化时，Flux均能提升分布式训练效率。
conclusion: 该工作为机器学习势的大规模高效训练提供了细粒度数据调度方案。
---

## Abstract
Large-scale training of machine learning interatomic potentials (MLIPs) increasingly relies on data parallelism over heterogeneous atomistic data. In this setting, atom count captures an important part of the per-rank workload, but structures with similar atom counts can still induce different graph workloads through variations in graph count, cutoff edges, higher-order geometric features, and graph-collation overhead. This makes conventional atom-count batching and offline load tables both incomplete and inflexible, especially when the model architecture, cutoff radius, or data mixture changes.  We present Flux, an online workload-aware scheduler for distributed MLIP training. Flux estimates structure-dependent workload signals from lightweight physical and geometric priors during data loading, calibrates them against runtime and memory costs, and forms balanced, memory-feasible local mini-batches across data-parallel ranks. Without requiring precomputed graph metadata, Flux can be used as a drop-in replacement for the standard distributed sampler, making it flexible and portable across training setups. Across large-scale atomistic datasets and three representative MLIP architectures, eSEN, MatRIS, and AllScAIP, Flux improves training throughput by up to 2.23--4.76$\times$ without degrading convergence.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向大规模机器学习原子间势训练的在线负载感知数据调度策略。

### 2. 核心内容
大规模训练机器学习原子间势依赖异构原子数据的分布式并行，而传统按原子数分批无法反映图结构带来的实际负载差异。作者提出Flux，一种在线、细粒度的负载感知调度器，动态估计结构相关的工作量信号并自适应分配任务。实验显示其在不同模型架构、截断半径和数据混合下均能提升训练效率。该工作为机器学习势的高效大规模训练提供了实用的系统级支持。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=cTBlOIoXV7](https://openreview.net/forum?id=cTBlOIoXV7)
