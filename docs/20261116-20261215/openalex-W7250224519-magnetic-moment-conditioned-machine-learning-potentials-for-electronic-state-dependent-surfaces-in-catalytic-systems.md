---
title: Magnetic-Moment-Conditioned Machine Learning Potentials for Electronic-State-Dependent Surfaces in Catalytic Systems
title_zh: 面向催化体系中电子态依赖表面的磁矩条件化机器学习势函数
authors: "Zhihong Wu, Jincheng Liu"
date: 2026-12-10
pdf: "https://doi.org/10.1021/acs.jctc.6c01679"
tags: ["query:ml-building"]
score: 9.0
evidence: 引入磁矩条件化的E(3)等变原子间势新架构
tldr: 仅依赖几何结构的机器学习势无法区分同一原子构型对应的多个自洽电子解，这在磁性催化与可还原氧化物体系中尤为突出。本文提出MagPES-MACE，将原子磁初始化作连续条件变量，通过特征级线性调制注入E(3)等变原子间势中，联合预测总能量、原子力与收敛的局域磁矩。模型能够在相同或相近结构下区分不同自旋极化态的能量与力。该工作为电子态依赖的势能面建模提供了新的等变势架构。
source: openalex
selection_source: fresh_fetch
id: openalex-W7250224519
motivation: 仅依赖几何的机器学习势无法区分同一结构对应的多个自洽电子解，难以描述磁性催化与可还原氧化物中的不同自旋极化态。
method: 提出MagPES-MACE等变原子间势，将原子磁初始化作连续条件变量并通过特征级线性调制注入模型，联合预测能量、力与局域磁矩。
result: 该模型可在相同或相近原子结构下区分不同电子态对应的能量、力与收敛磁矩，实现对电子态依赖势能面的描述。
conclusion: 为磁性催化体系提供了可区分电子态的等变机器学习势新架构。
paper_media_checked: true
reading_section: quick
---

## 摘要
仅依赖几何结构的机器学习势函数无法提供显式标签，以区分与相同或密切相关原子结构对应的多个自洽电子解。这一局限性对于磁性催化体系和可还原氧化物体系尤为突出，因为不同的自旋极化态或局域电子态可能表现出不同的能量、力和局域磁矩。在此，我们提出 MagPES-MACE，一种 E(3) 等变原子间势函数，其中原子磁初始化通过特征级线性调制作为连续条件变量引入。该模型联合预测总能量、原子力和收敛后的局域磁矩。基于这些输出，我们提出磁历史条件化分子动力学（MHC-MD），其中预测的磁矩被递归地复用为下一时间步的条件输入，使与分支相关的磁信息能够沿轨迹演化。我们在三个具有不同电子态特征的代表性体系上展示了该框架。我们在 O2/Fe-N-C 单原子催化剂上验证该框架用于静态分支分辨与有限温度磁传播；在 O2/Mn1Au(111) 单原子合金体系上评估同一架构在经过体系特异性训练后对化学性质不同的吸附物环境的适用性；并在 Au/CeO2 上对以 Ce 为中心的局域化态进行短时间追踪。在这些体系中，MagPES-MACE 复现了分支依赖的能量、力和磁矩关系，同时保留了底层等变模型的对称性质。所提出的框架为构建电子分支条件化原子间势函数提供了一条实用途径，同时它表示的是选定的自洽自旋极化 DFT 态，而非显式的非绝热自旋动力学。

## Abstract
Geometry-only machine learning potentials do not provide an explicit label for distinguishing multiple self-consistent electronic solutions associated with identical or closely related atomic structures. This limitation is particularly relevant for magnetic catalytic and reducible oxide systems, where different spin-polarized or localized-electron states may exhibit distinct energies, forces, and local magnetic moments. Here, we introduce MagPES-MACE, an E(3)-equivariant interatomic potential in which atomic magnetic initialization is incorporated as a continuous conditioning variable through feature-wise linear modulation. The model jointly predicts total energy, atomic forces, and converged local magnetic moments. Building on these outputs, we introduce magnetic-history-conditioned molecular dynamics (MHC-MD), in which the predicted moments are recursively reused as the conditioning inputs for the subsequent time step, allowing branch-associated magnetic information to evolve along the trajectory. We demonstrate the framework across three representative systems with different electronic-state characteristics. We validate the framework on O2/Fe-N-C single-atom catalysts for static branch resolution and finite-temperature magnetic propagation, on the O2/Mn1Au(111) single-atom alloy system to assess the applicability of the same architecture to a chemically distinct adsorbate environment after system-specific training, and on Au/CeO2 for short-time tracking of Ce-centered localization states. Across these systems, MagPES-MACE reproduces branch-dependent energy, force, and magnetic-moment relationships while retaining the symmetry properties of the underlying equivariant model. The proposed framework provides a practical route for constructing electronic-branch-conditioned interatomic potentials, while representing selected self-consistent spin-polarized DFT states rather than explicit nonadiabatic spin dynamics.