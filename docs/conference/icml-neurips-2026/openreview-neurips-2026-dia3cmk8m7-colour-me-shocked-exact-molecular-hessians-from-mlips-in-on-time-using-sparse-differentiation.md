---
title: "Colour me shocked: Exact Molecular Hessians from MLIPs in O(N) time using sparse differentiation!"
title_zh: 让我震惊：利用稀疏微分在O(N)时间内从机器学习原子间势获得精确分子Hessian
authors: "Luca Thiede, Andreas Burger, Alan Aspuru-Guzik"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=dIA3cMk8m7"
tags: ["query:ml-potential"]
score: 8.0
evidence: 借助稀疏微分以近线性成本从机器学习原子间势获得精确Hessian
tldr: 机器学习原子间势能以线性成本给出能量与力，但其Hessian矩阵的二次方开销使大体系的高精度振动分析难以开展。作者发现局部MLIP的Hessian稀疏模式可闭式推导，并借助稀疏自动微分把精确Hessian的计算成本降到近线性。实验表明可在O(N)时间内获得精确分子Hessian。该工作显著提升了MLIP在声子与振动分析等下游任务中的实用性。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 机器学习原子间势能以线性成本给出能量与力，但Hessian的二次方开销限制了大体系高精度计算。
method: 闭式推导局部MLIP的Hessian稀疏模式，并采用稀疏自动微分降低Hessian构造成本。
result: 将局部MLIP的Hessian计算成本降至随体系规模近线性增长。
conclusion: 使大体系的精确分子Hessian与振动分析在MLIP框架下变得实用高效。
---

## Abstract
The Hessian of the energy with respect to the nuclear positions is indispensable in atomistic modelling. However, constructing this matrix requires $O(N)$ Hessian vector products, traditionally limiting high-accuracy Hessians to small systems. Machine learning interatomic potentials (MLIPs) have accelerated atomistic modelling by providing highly accurate energies and forces at $O(N)$ cost, yet the resulting $O(N^2)$ cost of Hessians remains a practical bottleneck for large systems.  Based on the insight that we can derive the sparsity pattern for an MLIP's Hessians in closed form, we show in this paper how to use techniques from sparse automatic differentiation to reduce the cost of a local MLIP's Hessians to a system-size-independent number of Hessian-vector products, yielding overall $O(N)$ total cost without any approximations. We benchmark our approach on a variety of systems ranging from alkane chains to water clusters to A$\beta$40 conformers. Depending on the MLIP configuration, we achieve the linear scaling regime already on relatively small systems, resulting in large runtime reductions between $2\times-15\times$ for these systems. This opens up the possibility of scaling high-accuracy MLIP Hessians to very large systems, such as proteins that were previously inaccessible.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
借助稀疏微分以近线性成本从机器学习原子间势获得精确Hessian。

### 2. 核心内容
机器学习原子间势能以线性成本给出能量与力，但其Hessian矩阵的二次方开销使大体系的高精度振动分析难以开展。作者发现局部MLIP的Hessian稀疏模式可闭式推导，并借助稀疏自动微分把精确Hessian的计算成本降到近线性。实验表明可在O(N)时间内获得精确分子Hessian。该工作显著提升了MLIP在声子与振动分析等下游任务中的实用性。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=dIA3cMk8m7](https://openreview.net/forum?id=dIA3cMk8m7)
