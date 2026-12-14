---
title: Spectrally Decomposed Equivariant Graph Neural Networks for Interatomic Potentials
title_zh: 面向原子间势的谱分解等变图神经网络
authors: "Junfu Tan, Mengfan Wu, Yu Zhu, Yu Shi, Yifang Qin, Chang Liu, Bonan Zhu, Ziheng Lu"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=sP37ySEbfu"
tags: ["query:ml-potential"]
score: 9.0
evidence: 带多截断谱分解模块的等变图神经网络原子间势
tldr: 基于等变图神经网络的机器学习原子间势已显著推进原子体系模拟，但准确分辨精细几何结构仍是难题。作者通过谱分析指出，现代等变网络依赖单一宏观截断半径，等效于空间低通滤波，引发径向谱混淆并抑制细粒度建模能力。为此提出多截断谱分解MCSD机制，将原子相互作用按多个尺度显式分解，作为通用即插即用模块。实验表明其缓解谱混淆、提升几何分辨率与势的精度，可无缝集成现有等变势框架。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 等变图神经网络原子间势依赖单一截断半径，等效低通滤波导致径向谱混淆与几何分辨率不足。
method: 提出多截断谱分解MCSD机制，按多个截断尺度显式分解原子相互作用，作为即插即用模块。
result: 实验显示该模块缓解径向谱混淆，提升细粒度几何建模能力与势函数精度。
conclusion: 该工作为等变机器学习原子间势提供通用架构改进，可无缝集成现有框架。
---

## Abstract
Machine Learning Interatomic Potentials (MLIPs) based on Equivariant Graph Neural Networks (EGNNs) have greatly advanced the quantitative simulation of atomic systems. However, accurately resolving fine-grained structural geometry remains a critical challenge. In this work, we demonstrate through spectral analysis that the reliance of modern EGNNs on a single macroscopic cutoff radius inherently acts as a spatial low-pass filter. This structural bottleneck induces radial spectral confusion, suppressing the network's capability for fine-grained geometric modeling. To overcome this limitation, we propose the Multi-Cutoff Spectral Decomposition (MCSD) mechanism. As a universal, plug-and-play module, MCSD explicitly decomposes atomic interactions across multiple spatial scales. By leveraging envelope associativity to unify the neighborhood graph, this method decouples scale parameters from tensor product complexity, enabling multi-resolution representations with minimal overhead. Extensive evaluations across representative EGNN backbones demonstrate that MCSD not only consistently reduces prediction errors for energy, forces, and macroscopic stress tensors, but also significantly enhances the prediction fidelity of higher-order properties (such as lattice thermal conductivity), all while maintaining the smoothness of the potential energy surface and the energy conservation of long-term molecular dynamics simulations. The code is available at the anonymous repository:  https://anonymous.4open.science/r/MCSD-C854.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
带多截断谱分解模块的等变图神经网络原子间势。

### 2. 核心内容
基于等变图神经网络的机器学习原子间势已显著推进原子体系模拟，但准确分辨精细几何结构仍是难题。作者通过谱分析指出，现代等变网络依赖单一宏观截断半径，等效于空间低通滤波，引发径向谱混淆并抑制细粒度建模能力。为此提出多截断谱分解MCSD机制，将原子相互作用按多个尺度显式分解，作为通用即插即用模块。实验表明其缓解谱混淆、提升几何分辨率与势的精度，可无缝集成现有等变势框架。

### 3. 对应检索需求
Search for research on graph neural network and equivariant machine learning interatomic potentials with architectural innovations.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=sP37ySEbfu](https://openreview.net/forum?id=sP37ySEbfu)
