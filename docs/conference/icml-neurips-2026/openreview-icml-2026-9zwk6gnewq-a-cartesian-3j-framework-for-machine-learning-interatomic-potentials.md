---
title: A Cartesian-3j Framework for Machine Learning Interatomic Potentials
title_zh: 面向机器学习原子间势的笛卡尔3j框架
authors: "Zemin Xu, Chenyu Wu, Wenbo Xie, Peijun Hu"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/295715497ebdd1880eee81301245a381ba2fecc5.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 面向等变机器学习原子间势的笛卡尔张量与笛卡尔3j符号新框架
tldr: 等变机器学习原子间势多基于球张量构建，与原子坐标天然对齐的笛卡尔张量表述却发展不足。作者为不可约笛卡尔张量引入笛卡尔3j符号与笛卡尔广义Clebsch-Gordan系数，作为球张量耦合中Wigner-3j符号的对应物，并扩展e3nn库以支持张量积。基于该框架构建的笛卡尔等变模型表现良好。该工作为原子间势的等变架构设计提供了新表述。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 等变原子间势多采用球张量，笛卡尔张量表述虽与坐标天然对齐却发展不足。
method: 引入笛卡尔3j符号与广义Clebsch-Gordan系数，并扩展e3nn支持不可约笛卡尔张量积。
result: 基于该框架构建的笛卡尔等变模型在精度与效率上取得有竞争力的表现。
conclusion: 该工作为机器学习原子间势提供了新的笛卡尔等变建模范式。
---

## Abstract
Machine learning interatomic potentials (MLIPs) have brought substantial gains in the extrapolation capability in computational chemistry. However, most equivariant models are typically built with spherical tensors (STs), while Cartesian tensor formulations remain less developed despite their natural alignment with atomic coordinates and tensorial targets. In this work, we develop a Cartesian framework for irreducible Cartesian tensors (ICTs) by introduce the Cartesian-3j symbol and Cartesian Generalized Clebsch-Gordan Coefficients, which serve as direct analogues of the Wigner-3j symbol and Generalized Clebsch-Gordan coefficients defined for ST coupling. We extend the e3nn library to support ICT product, and use this framework to build Cartesian counterparts of MACE, NequIP, and Allegro, allowing the first controlled comparison where architectures are held fixed and only the tensor basis is changed. Our experiments show that irreducible Cartesian models can achieve accuracy comparable to spherical counterparts, but direct Cartesianization incurs unfavorable compute and memory scaling, motivating dedicated Cartesian architectural choices. Leveraging ICTs and our framework, we introduce TACE-v1-OAM-M and demonstrate that it achieves competitive performance on Matbench Discovery compared to state-of-the-art ST models.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向等变机器学习原子间势的笛卡尔张量与笛卡尔3j符号新框架。

### 2. 核心内容
等变机器学习原子间势多基于球张量构建，与原子坐标天然对齐的笛卡尔张量表述却发展不足。作者为不可约笛卡尔张量引入笛卡尔3j符号与笛卡尔广义Clebsch-Gordan系数，作为球张量耦合中Wigner-3j符号的对应物，并扩展e3nn库以支持张量积。基于该框架构建的笛卡尔等变模型表现良好。该工作为原子间势的等变架构设计提供了新表述。

### 3. 对应检索需求
papers on machine learning potential models and their architectures。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=9ZWK6gneWq](https://openreview.net/forum?id=9ZWK6gneWq)
