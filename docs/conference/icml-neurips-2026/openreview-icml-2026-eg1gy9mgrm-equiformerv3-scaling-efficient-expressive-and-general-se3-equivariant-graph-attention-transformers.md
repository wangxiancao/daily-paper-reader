---
title: "EquiformerV3: Scaling Efficient, Expressive and General SE(3)-Equivariant Graph Attention Transformers"
title_zh: EquiformerV3：扩展高效、高表达力且通用的SE(3)等变图注意力Transformer
authors: "Yi-Lun Liao, Alexander J. Hoffman, Sabrina C. Shen, Alexandre Duval, Sam Walton Norwood, Tess Smidt"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/b60ff34046eecb0cf9c9362fd67e2eeb5c17e479.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 面向三维原子建模的第三代SE(3)等变图注意力Transformer
tldr: SE(3)等变图神经网络已成为三维原子建模的核心工具，但大规模应用仍受效率、表达力和泛化性制约。作者提出第三代EquiformerV3等变图注意力Transformer，通过软件优化实现约1.75倍加速，并引入等变合并层归一化与改进的前馈网络设计。实验显示其在效率、表达力与通用性三方面同步提升。该架构为大规模机器学习势与原子模拟提供了更强的骨干模型。
source: ICML-2026-Rejected-Public
selection_source: conference_retrieval
motivation: SE(3)等变图神经网络是三维原子建模核心工具，但效率、表达力与泛化性仍制约大规模应用。
method: 提出第三代等变图注意力Transformer，优化软件实现并引入等变合并层归一化与改进前馈网络。
result: 实现约1.75倍加速，同时在效率、表达力与通用性三个维度取得提升。
conclusion: 为大规模原子建模与机器学习势提供了更高效、更具表达力的等变架构。
---

## Abstract
As SE(3)-equivariant graph neural networks mature as a core tool for 3D atomistic modeling, improving their efficiency, expressivity, and physical consistency has become a central challenge for large-scale applications. In this work, we introduce EquiformerV3, the third generation of the SE(3)-equivariant graph attention Transformer, designed to advance all three dimensions: efficiency, expressivity, and generality. Building on EquiformerV2, we have the following three key advances. First, we optimize the software implementation, achieving 1.75× speedup. Second, we introduce simple and effective modifications to EquiformerV2, including equivariant merged layer normalization, improved feedforward network hyper-parameters, and attention with smooth radius cutoff. Third, we propose SwiGLU-$S^2$ activations to incorporate many-body interactions for better theoretical expressivity and to preserve strict equivariance while reducing the complexity of sampling $S^2$ grids. Together, SwiGLU-$S^2$ activations and smooth-cutoff attention enable accurate modeling of smoothly varying potential energy surfaces (PES), generalizing EquiformerV3 to tasks requiring energy-conserving simulations and higher-order derivatives of PES. With these improvements, EquiformerV3 achieves state-of-the-art results on OC20, OMat24, and Matbench Discovery.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向三维原子建模的第三代SE(3)等变图注意力Transformer。

### 2. 核心内容
SE(3)等变图神经网络已成为三维原子建模的核心工具，但大规模应用仍受效率、表达力和泛化性制约。作者提出第三代EquiformerV3等变图注意力Transformer，通过软件优化实现约1.75倍加速，并引入等变合并层归一化与改进的前馈网络设计。实验显示其在效率、表达力与通用性三方面同步提升。该架构为大规模机器学习势与原子模拟提供了更强的骨干模型。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：ICML-2026-Rejected-Public
- OpenReview：[https://openreview.net/forum?id=eg1Gy9mgRM](https://openreview.net/forum?id=eg1Gy9mgRM)
