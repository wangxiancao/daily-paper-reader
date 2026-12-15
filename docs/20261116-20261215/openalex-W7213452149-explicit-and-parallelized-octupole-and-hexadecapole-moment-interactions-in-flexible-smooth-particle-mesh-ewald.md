---
title: Explicit and Parallelized Octupole and Hexadecapole Moment Interactions in Flexible Smooth Particle Mesh Ewald
title_zh: 柔性平滑粒子网格Ewald方法中八极矩和十六极矩相互作用的显式化与并行化
authors: "Matthew L. Brown, Michael Bane, Paul L. A. Popelier"
date: 2026-12-07
pdf: "https://doi.org/10.1021/acs.jctc.6c01790"
tags: ["query:ml-building"]
score: 8.0
evidence: 在机器学习力场框架中实现长程多极静电相互作用
tldr: 多数机器学习力场忽略长程静电相互作用，容易与实验结果产生严重偏差，如何在MLFF中高效纳入长程静电仍是难题。作者在FFLUX机器学习力场框架中显式并行化实现八极与十六极矩相互作用，并结合柔性光滑粒子网格Ewald算法。该实现可在分子动力学中在线预测高阶多极矩并完成并行计算，弥补了长程静电缺失，为更准确的机器学习力场设计提供了可行方案。
source: openalex
selection_source: fresh_fetch
id: openalex-W7213452149
motivation: 机器学习力场普遍缺失长程静电作用，易与实验产生明显偏差，其高效引入仍是开放挑战。
method: 在FFLUX机器学习力场中显式并行实现八极与十六极矩相互作用，并接入柔性光滑粒子网格Ewald长程静电方案。
result: 实现了分子动力学中高阶多极矩的在线预测与并行求和，补齐了MLFF缺失的长程静电项。
conclusion: 为包含长程静电的机器学习力场框架提供了具体可用的算法实现路径。
paper_media_checked: true
reading_section: quick
---

## 摘要
长期以来，长程静电相互作用被认为对生物分子系统和分子晶体的精确模拟非常重要。尽管如此，许多旨在改进经典势的机器学习力场中仍缺少这些相互作用。在最坏情况下，这种遗漏可能导致与实验结果严重不符。因此，在机器学习力场的发展中，纳入长程静电相互作用仍是一个未解决的挑战。FFLUX是一种机器学习力场，可在分子动力学模拟过程中实时预测原子能量以及直至十六极矩的多极矩。预测的多极矩被输入到经改造的平滑粒子网格Ewald算法中，从而能够计算长程静电相互作用。在此，我们提出一项方法学进展，使高阶多极静电在FFLUX框架中更具实用性。通过将处理涉及八极矩和十六极矩相互作用的例程从使用递推关系的实现重新实现为显式代码，提高了Ewald例程的效率。与我们先前的实现相比，新的显式实现串行速度提升最高可达10.5倍。此外，这些高静电阶数计算还可采用结合消息传递接口和OpenMP的混合并行化方案。该并行化可带来最高两个数量级的加速，提高了使用FFLUX力场进行含高阶静电相互作用的体相模拟的可行性。

## Abstract
Long-range electrostatic interactions have long been known to be important in the accurate simulation of biomolecular systems and molecular crystals. Despite this fact, these interactions are absent in many machine-learning force fields aiming to improve upon classical potentials. In the worst case, this omission can lead to serious discrepancies with experimental results. The inclusion of long-range electrostatics therefore remains an open challenge in the development of machine learning force fields. FFLUX is a machine-learning force field that predicts atomic energies and multipole moments up to the hexadecapole moment on-the-fly during molecular dynamics simulations. The predicted multipole moments are fed into an adapted smooth particle mesh Ewald algorithm, allowing long-range electrostatic interactions to be calculated. Here, we present a methodological advance that makes high-rank multipolar electrostatics more practical within the FFLUX framework. The efficiency of Ewald routines was improved by reimplementing routines handling interactions involving octupole and hexadecapole moments that used recurrence relations as the explicit code. The new explicit implementation leads to a speed-up of up to 10.5 times in serial compared to our previous implementation. Additionally, a hybrid parallelization scheme using a combination of Message Passing Interface and OpenMP is made available to these high-electrostatic-rank calculations. This parallelization offers speed-ups of up to 2 orders of magnitude, improving the feasibility of bulk simulations with high-rank electrostatic interactions using FFLUX force fields.