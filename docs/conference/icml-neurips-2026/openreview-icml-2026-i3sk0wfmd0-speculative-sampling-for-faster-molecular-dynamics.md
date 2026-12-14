---
title: Speculative Sampling For Faster Molecular Dynamics
title_zh: 面向更快分子动力学的推测采样
authors: "Arthur Kosmala, Stephan Günnemann, Meng Gao, Brandon M. Wood"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/6f52393261bfe8909f72e654ef6ac184428cbd19.pdf"
tags: ["query:ml-namd"]
score: 5.0
evidence: 加速分子动力学的模型无关推测采样器
tldr: 分子动力学模拟本质串行，难以靠并行计算提高单个体系的吞吐量。作者提出Langevin推测动力学LSD，一种模型无关的分布式推测采样器，用草稿模型快速提议演化步，再由目标模型并行验证，并把推测采样推广到二阶Langevin动力学。理论推导给出了加速比随物理参数的变化，且不引入相对误差。该方案为分子动力学提供了无偏的可并行加速途径。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 分子动力学本质上是串行过程，难以通过并行计算提升单体系吞吐量。
method: 提出LSD，一种模型无关的分布式推测采样器，用快速草稿模型提议步骤并由慢速目标模型并行验证。
result: 将推测采样推广到二阶Langevin动力学，并推导出加速比与物理参数的关系，且不引入相对误差。
conclusion: 为分子动力学模拟提供了一种无偏且可并行的加速方案。
---

## Abstract
Molecular dynamics (MD) is a key tool for simulating the dynamical behavior of atomic systems. However, MD is inherently serial, which makes it difficult to increase single-system throughput with concurrent compute. To address this, we introduce **L**angevin **S**peculative **D**ynamics (**LSD**), a distributed and model-agnostic speculative sampler for accelerating MD *without adding relative error*. Inspired by speculative methods in language and diffusion modeling, LSD uses a draft model to propose fast simulation steps and verifies them in parallel with a slower target model, applying a transport map from the draft to the target distribution. We extend speculative sampling to second-order Langevin dynamics, derive the achievable speedup as a function of physical parameters, show that LSD generalizes across different systems and draft-target combinations with a 3-9x speedup, and confirm theoretically and empirically that LSD samples trajectories from the same distribution as its target model.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
加速分子动力学的模型无关推测采样器。

### 2. 核心内容
分子动力学模拟本质串行，难以靠并行计算提高单个体系的吞吐量。作者提出Langevin推测动力学LSD，一种模型无关的分布式推测采样器，用草稿模型快速提议演化步，再由目标模型并行验证，并把推测采样推广到二阶Langevin动力学。理论推导给出了加速比随物理参数的变化，且不引入相对误差。该方案为分子动力学提供了无偏的可并行加速途径。

### 3. 对应检索需求
neural network potentials for accelerated molecular dynamics simulations。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=I3SK0WFmD0](https://openreview.net/forum?id=I3SK0WFmD0)
