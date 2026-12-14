---
title: "PFT: Phonon Fine-tuning for Machine Learned Interatomic Potentials"
title_zh: PFT：面向机器学习原子间势的声子微调
authors: "Teddy Koker, Abhijeet Sadashiv Gangan, Mit Kotak, Jaime Marian, Tess Smidt"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/d04193af1803efac0f685c5e52550a3c22554d75.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 声子微调作为机器学习原子间势的改进训练策略
tldr: 许多材料性质依赖势能面的高阶导数，但仅用能量、力与应力损失训练的原子间势存在曲率误差，影响振动性质预测。作者提出声子微调PFT，通过将原子间势的能量海森矩阵匹配DFT有限位移声子计算的二阶力常数实现直接监督，并用随机采样海森列与单次海森向量积扩展到超胞。实验显示该方法能有效降低曲率误差并改善振动性质，为原子间势训练提供了新的监督策略。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 标准损失训练的原子间势存在曲率误差，导致振动性质预测不佳，限制了其在声子相关性质上的应用。
method: 提出声子微调，将原子间势的能量海森矩阵匹配DFT力常数，并用随机海森列采样与协同训练缓解遗忘。
result: 在相关材料数据集上有效降低曲率误差，改善振动性质预测并保持原有精度。
conclusion: 表明引入二阶导数监督可显著提升原子间势对势能面曲率的刻画能力。
---

## Abstract
Many materials properties depend on higher-order derivatives of the potential energy surface, yet machine learned interatomic potentials (MLIPs) trained with a standard loss on energy, force, and stress errors can exhibit error in curvature, degrading the prediction of vibrational properties. We introduce phonon fine-tuning (PFT), which directly supervises second-order force constants of materials by matching MLIP energy Hessians to DFT-computed force constants from finite displacement phonon calculations. To scale to large supercells, PFT stochastically samples Hessian columns and computes the loss with a single Hessian-vector product. We also use a simple co-training scheme to incorporate upstream data to mitigate catastrophic forgetting. On the MDR Phonon benchmark, PFT improves Nequix MP by 55% on average across phonon thermodynamic properties and achieves state-of-the-art accuracy among models trained on Materials Project trajectories. PFT also generalizes to improve properties beyond second-derivatives, improving thermal conductivity predictions that rely on third-order derivatives of the potential energy.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
声子微调作为机器学习原子间势的改进训练策略。

### 2. 核心内容
许多材料性质依赖势能面的高阶导数，但仅用能量、力与应力损失训练的原子间势存在曲率误差，影响振动性质预测。作者提出声子微调PFT，通过将原子间势的能量海森矩阵匹配DFT有限位移声子计算的二阶力常数实现直接监督，并用随机采样海森列与单次海森向量积扩展到超胞。实验显示该方法能有效降低曲率误差并改善振动性质，为原子间势训练提供了新的监督策略。

### 3. 对应检索需求
improved training strategies for machine learning interatomic potentials。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=QC9S8gUOYc](https://openreview.net/forum?id=QC9S8gUOYc)
