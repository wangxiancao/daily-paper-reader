---
title: Discovering Reaction Mechanisms with Transition Path Sampling-Based Active Learning of Machine-Learned Potentials
title_zh: 利用基于过渡路径采样的机器学习势主动学习发现反应机理
authors: "Ashique Lal, Rik S. Breebaart, Peter G. Bolhuis, Evert Jan Meijer"
date: 2026-12-08
pdf: "https://doi.org/10.1021/acs.jctc.6c01618"
tags: ["query:ml-potential"]
score: 8.0
evidence: 机器学习势的主动学习训练策略
tldr: 机器学习势虽接近DFT精度，但在过渡态等稀有事件区域常因训练数据不足而失效。作者提出以过渡路径采样作为靶向数据生成引擎，结合委员会不确定性估计挑选构型进行DFT标注与再训练。迭代循环系统精炼势能面在动力学相关区域的表现，提升机器学习势在反应机理研究中的可靠性。
source: openalex
selection_source: fresh_fetch
id: openalex-W7160384047
motivation: 机器学习势在过渡态等稀有事件区域可靠性不足，受限于训练数据的代表性。
method: 以过渡路径采样生成反应轨迹，用委员会不确定性筛选构型进行DFT标注与再训练。
result: 迭代循环系统精炼了动力学相关区域的势能面，提升机器学习势的可靠性。
conclusion: 为构建在势垒区域准确的机器学习势提供了主动学习框架。
---

## 摘要
机器学习原子间势（MLP）以较低的计算成本提供接近密度泛函理论（DFT）的精度，但其可靠性依赖于具有代表性的训练数据，并且在决定稀有事件的过渡态区域往往会退化。我们提出了一种主动学习框架，其中过渡路径采样（TPS）作为有针对性的数据生成引擎，用于构建在势垒区域准确的 MLP。TPS 生成无偏反应轨迹的系综，基于委员会的不确定性估计识别用于选择性 DFT 标注和再训练的构型。迭代这一循环可系统性地细化动力学相关区域的势能面，而无需关于机理的先验知识。将该方法应用于显式水环境中铜上电化学 CO2 还原为 CO 的过程，该方法消除了早期模型中存在的非物理假象，实现了接近 DFT 的能量和力精度，并能够对反应路径进行稳定的长时间采样。扩展的 TPS 模拟揭示了多种动力学上可及的质子化机理。这项工作确立了 TPS 作为一种高效且有原理依据的主动学习策略，用于电化学界面处的反应性分子模拟。

## Abstract
Machine-learned interatomic potentials (MLPs) provide near density functional theory (DFT) accuracy at reduced computational cost, but their reliability depends on representative training data and often deteriorates in transition-state regions governing rare events. We introduce an active-learning framework in which Transition Path Sampling (TPS) serves as a targeted data-generation engine for constructing MLPs accurate in barrier regions. TPS generates ensembles of unbiased reactive trajectories, and a committee-based uncertainty estimate identifies configurations for selective DFT labeling and retraining. Iterating this cycle systematically refines the potential energy surface in dynamically relevant regions, without the need for prior knowledge of the mechanism. Applied to electrochemical CO2 reduction to CO on copper in explicit water, the approach removes nonphysical artifacts present in early models, achieves near-DFT energy and force accuracy, and enables stable long-time sampling of reactive pathways. Extended TPS simulations reveal multiple dynamically accessible protonation mechanisms. This work establishes TPS as an efficient and principled active-learning strategy for reactive molecular simulations at electrochemical interfaces.