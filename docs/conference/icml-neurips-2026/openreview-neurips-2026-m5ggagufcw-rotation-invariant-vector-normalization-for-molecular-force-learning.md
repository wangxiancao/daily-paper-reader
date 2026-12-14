---
title: Rotation-Invariant Vector Normalization for Molecular Force Learning
title_zh: 面向分子力学习的旋转不变向量归一化
authors: "Bum Jun Kim, Hyeyun Jeong"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=m5GgaGufcw"
tags: ["query:ml-potential"]
score: 7.0
evidence: 面向分子力学习的等变网络归一化模块
tldr: 等变分子网络在力监督下需要保持SO(3)对称性，但传统归一化层针对标量设计，直接用于矢量通道会破坏旋转等变性。作者系统研究了标量不变量通道与协变矢量通道的几何处理差异，提出以旋转不变的平方范数统计矢量尺度并统一重缩放的归一化方案。该模块可作为等变分子力场网络的通用组件，在不牺牲对称性的前提下稳定训练，为机器学习势模型的架构改进提供了可复用构件。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 等变分子网络中的归一化层若按分量处理矢量通道，会破坏能量与力的旋转等变性。
method: 提出利用旋转不变平方范数计算矢量尺度统计，并对所有笛卡尔分量施加一致重缩放的归一化配方。
result: 该归一化在力监督的等变分子网络上保持了SO(3)等变性，并稳定了训练过程。
conclusion: 为等变分子力场与机器学习势提供了一种几何一致的归一化组件。
---

## Abstract
Rotating a molecule should leave its energy unchanged while rotating each force vector by the same rotation, as required in $SO(3)$-equivariant molecular learning. However, conventional normalization layers in neural networks are designed for scalar activations; when applied to vector channels through component-wise centering or scaling, they can break this symmetry. We study normalization modules for equivariant molecular networks under force supervision, where invariant scalar channels and covariant vector channels require different geometric treatment. We formalize an $SO(3)$-equivariance-preserving recipe that computes vector scale statistics from rotation-invariant squared norms and applies the resulting rescaling identically across Cartesian coordinates, which preserves $SO(3)$-equivariance without vector shifts. Building on this recipe, we introduce grouped vector RMS (GroupRMS), which shares vector RMS estimates across channel groups to reduce estimator variance and stabilize vector scaling in small-batch training. The proposed variant is lightweight and compatible with standard scalar normalization branches. We instantiate these ideas in practical scalar-vector normalization blocks for PaiNN-style backbones and evaluate them across several molecular benchmarks. On the paired three-trajectory subset, the strongest GroupRMS-family variant, GroupNorm-GroupRMS, improves average force MAE from 0.1190 to 0.0383 and average energy MAE from 0.0675 to 0.0424 relative to BatchNorm. These results support the proposed rotation-compatible vector scaling and grouped scale estimation as effective tools for robust molecular force learning.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向分子力学习的等变网络归一化模块。

### 2. 核心内容
等变分子网络在力监督下需要保持SO(3)对称性，但传统归一化层针对标量设计，直接用于矢量通道会破坏旋转等变性。作者系统研究了标量不变量通道与协变矢量通道的几何处理差异，提出以旋转不变的平方范数统计矢量尺度并统一重缩放的归一化方案。该模块可作为等变分子力场网络的通用组件，在不牺牲对称性的前提下稳定训练，为机器学习势模型的架构改进提供了可复用构件。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=m5GgaGufcw](https://openreview.net/forum?id=m5GgaGufcw)
