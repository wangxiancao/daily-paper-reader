---
title: Magnetic-Moment-Conditioned Machine Learning Potentials for Electronic-State-Dependent Surfaces in Catalytic Systems
title_zh: 面向催化体系中电子态依赖表面的磁矩条件化机器学习势
authors: "Zhihong Wu, Jincheng Liu"
date: 2026-12-10
pdf: "https://doi.org/10.1021/acs.jctc.6c01679"
tags: ["query:ml-potential"]
score: 9.0
evidence: 带磁矩条件化的E(3)等变原子间势
tldr: 该文针对仅依赖几何的机器学习势无法区分相同结构下多个自洽电子态的问题，提出MagPES-MACE这一E(3)等变原子间势。模型通过特征级线性调制将原子磁初始化作为连续条件变量引入，联合预测总能、原子力与收敛局域磁矩。工作为磁性催化与可还原氧化物体系的电子态相关势能面建模提供了架构创新。
source: openalex
selection_source: fresh_fetch
id: openalex-W7250224519
motivation: 针对几何型机器学习势无法区分相同结构下多个电子态的问题。
method: 提出E(3)等变势MagPES-MACE，用特征级线性调制引入磁矩作为连续条件变量。
result: 模型联合预测总能、原子力与收敛局域磁矩，区分不同电子态表面。
conclusion: 为电子态相关势能面提供了带磁矩条件化的等变势架构。
---

## 摘要
仅基于几何结构的机器学习势不能提供显式标签，用于区分与相同或密切相关的原子结构相关联的多个自洽电子解。这一局限在磁性催化体系和可还原氧化物体系中尤为重要，因为不同的自旋极化态或局域电子态可能表现出不同的能量、力和局域磁矩。在此，我们提出 MagPES-MACE，一种 E(3) 等变原子间势，其中原子磁初始化通过特征级线性调制被作为连续条件变量纳入。该模型联合预测总能量、原子力和收敛的局域磁矩。基于这些输出，我们引入磁历史条件化分子动力学（MHC-MD），其中预测的磁矩被递归地复用为下一时间步的条件输入，从而使与分支相关的磁信息沿轨迹演化。我们在三个具有不同电子态特征的代表性体系中展示了该框架。我们在 O2/Fe-N-C 单原子催化剂上验证该框架用于静态分支分辨和有限温度磁传播；在 O2/Mn1Au(111) 单原子合金体系上，评估同一架构在体系特定训练后对化学上不同的吸附物环境的适用性；并在 Au/CeO2 上用于 Ce 中心局域态的短时跟踪。在这些体系中，MagPES-MACE 复现了分支依赖的能量、力和磁矩关系，同时保留了底层等变模型的对称性质。所提出的框架为构建电子分支条件化原子间势提供了一条实用途径，同时表示的是选定的自洽自旋极化 DFT 态，而非显式的非绝热自旋动力学。

## Abstract
Geometry-only machine learning potentials do not provide an explicit label for distinguishing multiple self-consistent electronic solutions associated with identical or closely related atomic structures. This limitation is particularly relevant for magnetic catalytic and reducible oxide systems, where different spin-polarized or localized-electron states may exhibit distinct energies, forces, and local magnetic moments. Here, we introduce MagPES-MACE, an E(3)-equivariant interatomic potential in which atomic magnetic initialization is incorporated as a continuous conditioning variable through feature-wise linear modulation. The model jointly predicts total energy, atomic forces, and converged local magnetic moments. Building on these outputs, we introduce magnetic-history-conditioned molecular dynamics (MHC-MD), in which the predicted moments are recursively reused as the conditioning inputs for the subsequent time step, allowing branch-associated magnetic information to evolve along the trajectory. We demonstrate the framework across three representative systems with different electronic-state characteristics. We validate the framework on O2/Fe-N-C single-atom catalysts for static branch resolution and finite-temperature magnetic propagation, on the O2/Mn1Au(111) single-atom alloy system to assess the applicability of the same architecture to a chemically distinct adsorbate environment after system-specific training, and on Au/CeO2 for short-time tracking of Ce-centered localization states. Across these systems, MagPES-MACE reproduces branch-dependent energy, force, and magnetic-moment relationships while retaining the symmetry properties of the underlying equivariant model. The proposed framework provides a practical route for constructing electronic-branch-conditioned interatomic potentials, while representing selected self-consistent spin-polarized DFT states rather than explicit nonadiabatic spin dynamics.