---
title: Electronic Structure from Machine-Learned Energy Functionals
title_zh: 基于机器学习能量泛函的电子结构
authors: "Daniel S. King, Christian Venturella, Christopher Hillenbrand, Tianyu Zhu"
date: 2026-12-14
pdf: "https://doi.org/10.26434/chemrxiv.15014024/v1"
tags: ["query:ml-excited"]
score: 9.0
evidence: 机器学习能量泛函预测激发能与激发态受力
tldr: 传统电子结构计算代价高昂，难以高效获得电离态与激发态信息。作者提出JXCNet框架，通过对几何与密度矩阵的机器学习能量泛函做自动微分来导出所有昂贵算符，无需双电子积分，且仅用闭壳层基态算符与力训练。该方法能以比积分直接GPU代码快一到两个数量级的速度给出激发能、电离能、电子亲和能与单三重态能隙，误差普遍小于0.05 eV。这表明机器学习泛函可成为加速激发态电子结构计算的通用工具。
source: chemrxiv
selection_source: fresh_fetch
id: chemrxiv-15014024-v1
motivation: 常规电子结构方法计算昂贵，难以高效获得电离态与激发态性质。
method: 提出JXCNet，以机器学习能量泛函的自动微分导出全部昂贵算符，无需双电子积分且仅用基态数据训练。
result: 激发能、电离能、电子亲和能与单三重态能隙误差多小于0.05 eV，速度比积分直接GPU代码快1至2个数量级。
conclusion: 展示了机器学习能量泛函在加速激发态电子结构计算方面的通用潜力。
---

## 摘要
我们提出 JXCNet，这是一种用于加速电子结构理论的机器学习框架；在该框架中，所有昂贵的算符都通过对几何构型和密度矩阵的机器学习能量泛函进行自动微分得到，而无需双电子积分。该框架仅使用闭壳层基态算符和力进行训练，却能为杂化密度泛函理论提供准确的电离态和激发态，速度比标准的积分直接 GPU 代码快约一到两个数量级。我们在激发能、电离能、电子亲和能以及单重态-三重态能隙上展示了该方法，通常可获得小于 0.05 eV 的误差，而这些状态的力误差为 20–40 meV/Å（RMSE）。我们还使用 JXCNet 仅基于基态训练来计算激发态动力学，包括光激发液态水中水合电子的动力学，结果与参考第一性原理模拟一致。因此，JXCNet 将标准电子结构代码中昂贵算符计算的研究拓展到了机器学习时代。

## Abstract
We present JXCNet, a machine-learning framework for accelerated electronic structure theory in which all expensive operators are derived by autodifferentiation of machine-learned energy functionals of the geometry and density matrix, without two-electron integrals. Trained only on closed-shell ground-state operators and forces, the framework provides accurate ionized and excited states for hybrid density functional theory roughly one to two orders of magnitude faster than standard integral-direct GPU codes. We demonstrate the approach on excitation energies, ionization energies, electron affinities and singlet–triplet gaps, for which it generally obtains errors less than 0.05 eV, and force errors for these states of 20–40 meV/Å RMSE. We also use JXCNet to compute excited-state dynamics from only ground-state training, including the hydrated-electron dynamics of photoexcited liquid water, in agreement with reference first-principles simulations. JXCNet thus extends research on the computation of expensive operators within standard electronic structure codes into the machine-learning era.