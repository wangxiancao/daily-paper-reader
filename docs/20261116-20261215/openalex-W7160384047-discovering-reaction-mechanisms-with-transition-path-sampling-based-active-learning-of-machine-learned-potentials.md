---
title: Discovering Reaction Mechanisms with Transition Path Sampling-Based Active Learning of Machine-Learned Potentials
title_zh: 基于过渡路径采样的机器学习势主动学习发现反应机理
authors: "Ashique Lal, Rik S. Breebaart, Peter G. Bolhuis, Evert Jan Meijer"
date: 2026-12-08
pdf: "https://doi.org/10.1021/acs.jctc.6c01618"
tags: ["query:ml-building"]
score: 9.0
evidence: 以主动学习策略提升机器学习势在过渡态区域的精度
tldr: 机器学习原子间势虽具备近DFT精度，但训练数据不具代表性时在过渡态区域易失效，难以刻画稀有事件势垒。作者提出以过渡路径采样为定向数据生成引擎的主动学习框架，利用委员会不确定性估计筛选构型进行DFT标注与重训练。迭代循环系统精修动态相关区域的势能面，显著提升反应势垒描述精度，为机器学习势可靠发现反应机理提供了高效训练策略。
source: openalex
selection_source: fresh_fetch
id: openalex-W7160384047
motivation: 机器学习势依赖代表性训练数据，在决定稀有事件的过渡态区域可靠性常显著下降。
method: 用过渡路径采样生成无偏反应轨迹，并以委员会不确定性挑选构型做DFT标注后迭代重训练势函数。
result: 迭代主动学习循环系统精修了动力学相关区域的势能面，改善了过渡态与势垒的描述精度。
conclusion: 该框架为数据高效的机器学习势训练与反应机理发现提供了可推广的主动学习方案。
paper_media_checked: true
reading_section: quick
---

## 摘要
机器学习原子间势（MLP）以较低的计算成本提供接近密度泛函理论（DFT）的精度，但其可靠性取决于具有代表性的训练数据，并且在控制稀有事件的过渡态区域往往性能下降。我们提出了一种主动学习框架，其中过渡路径采样（TPS）作为有针对性的数据生成引擎，用于构建在势垒区域具有准确性的 MLP。TPS 生成无偏反应轨迹的系综，基于委员会的不确定性估计识别用于选择性 DFT 标记和再训练的构型。迭代这一循环可在动态相关区域系统地改进势能面，而无需事先了解反应机理。将该方法应用于显式水环境中铜上电化学 CO2 还原为 CO，该方法消除了早期模型中存在的非物理假象，达到接近 DFT 的能量和力精度，并能够对反应路径进行稳定的长时间采样。扩展的 TPS 模拟揭示了多种动态可及的质子化机理。这项工作确立了 TPS 作为一种高效且有原则的主动学习策略，用于电化学界面处的反应性分子模拟。

## Abstract
Machine-learned interatomic potentials (MLPs) provide near density functional theory (DFT) accuracy at reduced computational cost, but their reliability depends on representative training data and often deteriorates in transition-state regions governing rare events. We introduce an active-learning framework in which Transition Path Sampling (TPS) serves as a targeted data-generation engine for constructing MLPs accurate in barrier regions. TPS generates ensembles of unbiased reactive trajectories, and a committee-based uncertainty estimate identifies configurations for selective DFT labeling and retraining. Iterating this cycle systematically refines the potential energy surface in dynamically relevant regions, without the need for prior knowledge of the mechanism. Applied to electrochemical CO2 reduction to CO on copper in explicit water, the approach removes nonphysical artifacts present in early models, achieves near-DFT energy and force accuracy, and enables stable long-time sampling of reactive pathways. Extended TPS simulations reveal multiple dynamically accessible protonation mechanisms. This work establishes TPS as an efficient and principled active-learning strategy for reactive molecular simulations at electrochemical interfaces.