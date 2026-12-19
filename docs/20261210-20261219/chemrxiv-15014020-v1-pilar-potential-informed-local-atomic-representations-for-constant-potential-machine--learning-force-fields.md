---
title: "PILAR: Potential-Informed Local Atomic Representations for Constant-Potential Machine- Learning Force Fields"
title_zh: PILAR：面向恒电势机器学习力场的电势信息局部原子表示
authors: "Zhenyu Ren, Yun-Ze Qiu, Hai Xiao"
date: 2026-12-14
pdf: "https://doi.org/10.26434/chemrxiv.15014020/v1"
tags: ["query:ml-building"]
score: 9.0
evidence: 显式引入电极电势的恒电势机器学习力场架构
tldr: 恒电势 DFT 能刻画电极电势对界面结构与反应路径的影响，但在多个电势下采样构型代价高昂。本文提出 PILAR，一种恒电势机器学习力场，通过全局节点注意力机制把电极电势显式嵌入局域原子表示，并用两个耦合神经网络分别编码费米能级与预测巨势及其导数。该架构使跨电势界面模拟可在机器学习势上高效开展，为电化学界面建模提供新的框架设计。
source: chemrxiv
selection_source: fresh_fetch
id: chemrxiv-15014020-v1
motivation: 恒电势 DFT 跨多个电极电势采样构型代价高昂，亟需高效替代模型。
method: 提出 PILAR 恒电势机器学习力场，用全局节点注意力将费米能级编码进局域原子表示并预测巨势与力。
result: 双网络耦合结构可在不同电极电势下同时输出巨势及其导数，实现电势相关界面建模。
conclusion: 该架构把电极电势作为显式输入，为恒电势机器学习力场提供可扩展的框架设计。
---

## 摘要
恒电势密度泛函理论（CP-DFT）为理解电极电势如何塑造界面结构、反应路径和能量学提供了严格框架，但在多个电势下采样构型仍然计算需求很高。在此，我们开发了PILAR（电势信息局部原子表示），一种恒电势机器学习力场（MLFF），通过全局节点注意力机制将电极电势显式纳入局部原子表示。该模型使用两个耦合神经网络：第一个将费米能级编码为依赖电势的局部原子特征，第二个预测巨势并推导原子力。为解释学习到的表示，我们使用DFT推导的原子位置局部静电势作为具有物理依据的参考，而不是依赖划分相关的原子电荷。学习到的特征定性追踪该局部电势的变化，为全局电极电势如何转化为空间非均匀的局部响应提供洞见。我们在涵盖CO2在……上活化的DFT数据集上评估PILAR。

## Abstract
Constant-potential density functional theory (CP-DFT) provides a rigorous framework for understanding how electrode potential shapes interfacial structures, reaction pathways, and energetics, but sampling configurations across multiple potentials remains computationally demanding. Here, we develop PILAR (potential-informed local atomic representations), a constant-potential machine-learning force field (MLFF) that explicitly incorporates the electrode potential into local atomic representations through a global-node attention mechanism. The model uses two coupled neural networks: the first encodes the Fermi level into potential-dependent local atomic features, while the second predicts the grand potential and derives atomic forces. To interpret the learned representations, we use the DFT-derived local electrostatic potential at atomic positions as a physically grounded reference, rather than relying on partition-dependent atomic charges. The learned features qualitatively track variations in this local potential, providing insight into how the global electrode potential is translated into spatially heterogeneous local responses. We evaluate PILAR on a DFT dataset covering CO2 activation on