---
title: Generalizable Physics Simulation through Compositional Energy Minimization
title_zh: 通过组合式能量最小化实现可泛化的物理模拟
authors: "Alexandru Oarga, Yilun Du"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=JjtvTbTp56"
tags: ["query:ml-potential"]
score: 6.0
evidence: 用图神经网络学习能量并以能量最小化驱动模拟，与机器学习势概念相近
tldr: 论文指出主流图神经网络与前馈模型直接拟合聚合状态转移，未显式刻画物理定律的组合性，导致在实体数目变化或新构型下泛化较差。作者提出组合式势能最小化框架CPM，将模拟表述为在学习到的组合势能上做能量最小化。实验表明该方法在分布外体系上泛化更好，为以能量为中心的可泛化物理模拟提供了新范式。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 现有模型直接拟合状态转移，缺乏对物理相互作用的因果理解，分布外泛化差。
method: 提出CPM框架，学习组合式势能并将模拟转化为该势能上的能量最小化过程。
result: 在实体数量变化与新构型等分布外设置下，模拟泛化能力明显优于基线。
conclusion: 说明以组合能量为核心建模范式可提升物理系统模拟的可泛化性。
---

## Abstract
Learning the dynamics of interacting physical systems is a central challenge in machine learning for the physical sciences. Prevailing architectures such as Graph Neural Networks (GNNs) and feedforward models often fail to explicitly capture the compositional nature of physical laws. Instead of modeling the forces that govern a system, these networks learn to approximate aggregate state transitions. As a result, they lack a causal understanding of the underlying physics interactions, leading to poor generalization in out-of-distribution systems with varying numbers of entities or novel configurations. In this work, we introduce Compositional Potential Minimization (CPM), a framework that casts simulation as an energy minimization procedure over a composition of learned force potentials. Each force component is represented as a separate, interpretable energy landscape, and interaction dynamics emerge from their addition. Inference in CPM is framed as a global energy minimization problem over an arbitrary number of composed functions. Because CPM learns to disentangle separate forces during training, it enables seamless generalization during test time to larger-scale systems and unseen configurations through straightforward compositions of the learned energy components. Our experiments show that CPM significantly outperforms previous state-of-the-art GNN-based solutions in 2D, 3D, and particle-based simulations.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
用图神经网络学习能量并以能量最小化驱动模拟，与机器学习势概念相近。

### 2. 核心内容
论文指出主流图神经网络与前馈模型直接拟合聚合状态转移，未显式刻画物理定律的组合性，导致在实体数目变化或新构型下泛化较差。作者提出组合式势能最小化框架CPM，将模拟表述为在学习到的组合势能上做能量最小化。实验表明该方法在分布外体系上泛化更好，为以能量为中心的可泛化物理模拟提供了新范式。

### 3. 对应检索需求
machine learning models for representing potential energy surfaces。

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=JjtvTbTp56](https://openreview.net/forum?id=JjtvTbTp56)
