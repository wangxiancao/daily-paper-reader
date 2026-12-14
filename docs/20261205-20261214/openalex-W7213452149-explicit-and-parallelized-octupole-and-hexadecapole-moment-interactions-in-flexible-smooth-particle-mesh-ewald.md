---
title: Explicit and Parallelized Octupole and Hexadecapole Moment Interactions in Flexible Smooth Particle Mesh Ewald
title_zh: 柔性平滑粒子网格Ewald方法中显式化与并行化的八极矩和十六极矩相互作用
authors: "Matthew L. Brown, Michael Bane, Paul L. A. Popelier"
date: 2026-12-07
pdf: "https://doi.org/10.1021/acs.jctc.6c01790"
tags: ["query:ml-potential"]
score: 7.0
evidence: FFLUX机器学习力场引入显式长程多极静电相互作用
tldr: 许多机器学习力场忽略了长程静电相互作用，导致与实验结果的显著偏差。本文在FFLUX机器学习力场中引入显式的八极与十六极矩相互作用，并基于柔性平滑粒子网格Ewald方法实现并行化计算。该方法使预测的多极矩能够高效参与分子动力学模拟中的长程静电求解。工作为提升机器学习力场的物理完备性与精度提供了可行框架。
source: openalex
selection_source: fresh_fetch
id: openalex-W7213452149
motivation: 机器学习力场常缺失长程静电，导致与实验不一致，长程静电的引入仍是开放挑战。
method: 在FFLUX机器学习力场中实现显式八极与十六极矩相互作用，并用柔性平滑粒子网格Ewald并行化求解。
result: 预测的多极矩可高效馈入分子动力学，实现长程静电的准确计算。
conclusion: 该框架为机器学习力场补全长程静电、提升物理完备性提供了可行途径。
---

## 摘要
长期以来，人们已知长程静电相互作用对于生物分子体系和分子晶体的精确模拟非常重要。尽管如此，许多旨在改进经典势的机器学习力场仍缺失这些相互作用。在最坏情况下，这种缺失会导致与实验结果严重不符。因此，在机器学习力场的发展中，纳入长程静电相互作用仍然是一个开放挑战。FFLUX是一种机器学习力场，可在分子动力学模拟过程中即时预测原子能量以及最高至十六极矩的多极矩。预测的多极矩被输入到一种改进的平滑粒子网格Ewald算法中，从而可以计算长程静电相互作用。在此，我们提出一种方法学进展，使高秩多极静电在FFLUX框架内更加实用。通过将处理涉及八极矩和十六极矩相互作用的、原本使用递推关系的例程重新实现为显式代码，提高了Ewald例程的效率。与之前实现相比，新的显式实现在串行情况下最高加速10.5倍。此外，针对这些高静电秩计算，提供了一种结合消息传递接口和OpenMP的混合并行方案。这种并行化最高可带来2个数量级的加速，提高了使用FFLUX力场进行具有高秩静电相互作用的体相模拟的可行性。

## Abstract
Long-range electrostatic interactions have long been known to be important in the accurate simulation of biomolecular systems and molecular crystals. Despite this fact, these interactions are absent in many machine-learning force fields aiming to improve upon classical potentials. In the worst case, this omission can lead to serious discrepancies with experimental results. The inclusion of long-range electrostatics therefore remains an open challenge in the development of machine learning force fields. FFLUX is a machine-learning force field that predicts atomic energies and multipole moments up to the hexadecapole moment on-the-fly during molecular dynamics simulations. The predicted multipole moments are fed into an adapted smooth particle mesh Ewald algorithm, allowing long-range electrostatic interactions to be calculated. Here, we present a methodological advance that makes high-rank multipolar electrostatics more practical within the FFLUX framework. The efficiency of Ewald routines was improved by reimplementing routines handling interactions involving octupole and hexadecapole moments that used recurrence relations as the explicit code. The new explicit implementation leads to a speed-up of up to 10.5 times in serial compared to our previous implementation. Additionally, a hybrid parallelization scheme using a combination of Message Passing Interface and OpenMP is made available to these high-electrostatic-rank calculations. This parallelization offers speed-ups of up to 2 orders of magnitude, improving the feasibility of bulk simulations with high-rank electrostatic interactions using FFLUX force fields.