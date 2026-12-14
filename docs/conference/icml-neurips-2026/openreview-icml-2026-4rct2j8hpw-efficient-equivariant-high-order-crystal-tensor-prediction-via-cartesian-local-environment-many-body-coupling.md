---
title: Efficient Equivariant High-Order Crystal Tensor Prediction via Cartesian Local-Environment Many-Body Coupling
title_zh: 基于笛卡尔局域环境多体耦合的高效等变高阶晶体张量预测
authors: "Dian Jin, Yancheng Yuan, Xiaoming Tao"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/38d0db89b3fcf3bcf15a0b73213ab8335462bb1a.pdf"
tags: ["query:ml-potential"]
score: 6.0
evidence: 面向原子结构的等变局域环境多体耦合架构
tldr: 球谐等变模型在高阶张量目标上因Clebsch-Gordan张量积而计算与显存开销巨大。作者提出笛卡尔环境交互张量网络CEITNet，为每个原子构建多通道笛卡尔局域环境张量，并在通道空间进行可学习的多体混合以组装等变输出。基准测试表明该架构能高效构建高阶张量并保持精度。其等变局域环境设计对等变原子间势架构创新具有借鉴意义。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 球谐等变模型在高阶晶体张量预测中计算与内存开销过大。
method: 构建多通道笛卡尔局域环境张量，并在通道空间进行可学习多体混合。
result: 在多个基准数据集上高效构建高阶张量并保持有竞争力的精度。
conclusion: 为等变原子结构建模提供了一种低开销的笛卡尔张量架构。
---

## Abstract
End-to-end prediction of high-order crystal tensor properties from atomic structures remains challenging: while spherical-harmonic equivariant models are expressive, their Clebsch-Gordan tensor products incur substantial compute and memory costs for higher-order targets. We propose the Cartesian Environment Interaction Tensor Network (CEITNet), an approach that constructs a multi-channel Cartesian local environment tensor for each atom and performs flexible many-body mixing via learnable channel-space interactions. By performing learning in channel space and using Cartesian tensor bases to assemble equivariant outputs, CEITNet enables efficient construction of high-order tensor.
Across benchmark datasets for order-2 dielectric, order-3 piezoelectric, and order-4 elastic tensor prediction, CEITNet surpasses prior high-order prediction methods on key accuracy criteria while offering high computational efficiency.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向原子结构的等变局域环境多体耦合架构。

### 2. 核心内容
球谐等变模型在高阶张量目标上因Clebsch-Gordan张量积而计算与显存开销巨大。作者提出笛卡尔环境交互张量网络CEITNet，为每个原子构建多通道笛卡尔局域环境张量，并在通道空间进行可学习的多体混合以组装等变输出。基准测试表明该架构能高效构建高阶张量并保持精度。其等变局域环境设计对等变原子间势架构创新具有借鉴意义。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=4RCt2j8HpW](https://openreview.net/forum?id=4RCt2j8HpW)
