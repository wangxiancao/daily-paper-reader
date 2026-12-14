---
title: "Foundations of Equivariant Deep Learning: Unifying Graph and Sheaf Neural Networks"
title_zh: 等变深度学习的基础：统一图神经网络与层束神经网络
authors: Yoshihiro Maruyama
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/6ebab1b6fc5d76f6a21939b2f5eac5795f6b34ff.pdf"
tags: ["query:ml-potential"]
score: 5.0
evidence: 以阶等变丛理论推广图消息传递与层束神经网络
tldr: 现有几何深度学习仅利用较简单的对称结构，图消息传递与层束网络的等变理论尚不完备。作者提出阶等变神经网络OENN，借助面子偏序集上的等变丛理论统一并推广图与层束神经网络，刻画了全部线性阶等变映射并构造相应网络层，同时证明了通用逼近定理。该理论成果为等变图神经网络的设计提供了基础性框架，可迁移到等变原子间势建模。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 现有几何深度学习对更丰富的对称结构利用不足，层束网络缺乏通用逼近理论。
method: 基于面子偏序集上的等变丛理论构造阶等变神经网络层并刻画线性等变映射。
result: 证明了连续阶等变映射的通用逼近定理，此前对层束网络尚属未知。
conclusion: 为等变图与层束神经网络提供统一的理论基础与网络构造方法。
---

## Abstract
Symmetry is everywhere in nature and society. Geometric deep learning exploits symmetries in data to improve the performance and efficiency of deep learning systems. In this paper, we extend geometric deep learning to utilize richer symmetry structures. Specifically, we develop order-equivariant neural networks (OENN), which generalize standard graph message passing and sheaf neural networks via the theory of equivariant bundles over face posets (face categories). We (i) characterize all linear order-equivariant maps, (ii) build OENN layers, and (iii) prove universal approximation theorems (UATs) for continuous order-equivariant maps, which are new results even when restricted to sheaf neural networks (for which no UAT was known before). We illustrate the framework on graph and sheaf models. Our results can also be seen as extending the known UAT for graph neural networks to a more general setting that subsumes sheaf neural networks as well. In addition, we show that OENN can be extended further to CENN, Category-Equivariant Neural Network, which gives the general form of equivariant neural networks as well as of equivariant universal approximation theorems, allowing us to leverage categorical symmetry in data (e.g., non-invertible symmetries on multiple objects with compositional relations on those symmetries).

---

## 论文详细总结（自动生成）

### 1. 检索相关性
以阶等变丛理论推广图消息传递与层束神经网络。

### 2. 核心内容
现有几何深度学习仅利用较简单的对称结构，图消息传递与层束网络的等变理论尚不完备。作者提出阶等变神经网络OENN，借助面子偏序集上的等变丛理论统一并推广图与层束神经网络，刻画了全部线性阶等变映射并构造相应网络层，同时证明了通用逼近定理。该理论成果为等变图神经网络的设计提供了基础性框架，可迁移到等变原子间势建模。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=aIH1jyU37z](https://openreview.net/forum?id=aIH1jyU37z)
