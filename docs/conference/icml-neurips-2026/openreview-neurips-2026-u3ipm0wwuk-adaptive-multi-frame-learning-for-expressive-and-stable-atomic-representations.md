---
title: Adaptive Multi-Frame Learning for Expressive and Stable Atomic Representations
title_zh: 面向高表达与稳定原子表示的自适应多框架学习
authors: "Jun Wang, Yifan Zeng, Bo Han, Fengwang Li, Aoni Xu, Tongliang Liu"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=U3iPm0WWuK"
tags: ["query:ml-potential"]
score: 7.0
evidence: 多框架SE(3)等变原子表示架构
tldr: 基于坐标框架的等变方法虽高效，但单一框架类型难以刻画异构原子环境，且在高度对称或退化构型附近易失稳。作者提出多框架自适应网络，同时使用多种框架类型并引入局部自适应机制进行组合，从而获得更稳定且更具表达力的原子表示。该架构创新可直接迁移到等变机器学习原子间势的设计中。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 现有基于框架的等变方法单一框架类型不足，且在对称构型附近构建不稳定。
method: 提出多框架自适应网络，联合多种框架类型并用局部自适应机制组合。
result: 多框架组合提升了原子表示的稳定性与表达能力。
conclusion: 为等变原子建模与机器学习势提供了可复用的架构设计。
---

## Abstract
Reliable prediction of material properties from atomistic structures requires machine learning models that respect SE(3) symmetry. Frame-based methods address this challenge by constructing equivariant coordinate systems that align SE(3)-equivalent structures into unified representations. While attractive for their flexibility and efficiency, existing frame-based methods face two major limitations: a single frame type is often insufficient for heterogeneous atomic environments, and frame constructions can become unstable near highly symmetric or degenerate configurations. To address these issues, we propose the Multi-Frame Adaptive Network (MFAN), which leverages multiple frame types and introduces a local adaptive mechanism to combine them according to atomic environments, enabling different geometric references across atoms and complementary local-global information for each atom. Building on this multi-frame architecture, we further incorporate a frame-quality-aware weighting scheme that downweights unreliable frames before degeneration, thereby improving the continuity of the resulting representation. Experiments on crystal property prediction benchmarks demonstrate the leading performance of MFAN, with consistent gains from adaptive multi-frame learning. Additional force prediction experiments show improved robustness in continuity-sensitive settings.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
多框架SE(3)等变原子表示架构。

### 2. 核心内容
基于坐标框架的等变方法虽高效，但单一框架类型难以刻画异构原子环境，且在高度对称或退化构型附近易失稳。作者提出多框架自适应网络，同时使用多种框架类型并引入局部自适应机制进行组合，从而获得更稳定且更具表达力的原子表示。该架构创新可直接迁移到等变机器学习原子间势的设计中。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=U3iPm0WWuK](https://openreview.net/forum?id=U3iPm0WWuK)
