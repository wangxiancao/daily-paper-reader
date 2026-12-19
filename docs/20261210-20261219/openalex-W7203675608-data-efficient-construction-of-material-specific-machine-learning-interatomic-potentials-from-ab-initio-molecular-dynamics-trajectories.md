---
title: Data-Efficient Construction of Material-Specific Machine-Learning Interatomic Potentials from Ab Initio Molecular Dynamics Trajectories
title_zh: 基于从头算分子动力学轨迹的数据高效构建材料特异性机器学习原子间势
authors: "Jonas Hänseroth, Christian Dreßler"
date: 2026-12-14
pdf: "https://doi.org/10.1021/acs.jcim.6c02807"
tags: ["query:ml-building"]
score: 9.0
evidence: 量化通用机器学习势微调所需数据并与从头训练策略比较
tldr: 大规模预训练通用机器学习原子间势虽有吸引力，但对具体材料的观测精度往往不足，需要额外参考数据。作者系统量化把通用模型转化为第一性原理精度材料专用势所需的数据量，并比较微调与从头训练两种策略，在七种化学多样体系上评测MACE-MP-0、SevenNet-0、GRACE-1L-OAM、MatterSim与ORB-v2五个框架。结果给出数据效率的定量指引，为实际原子尺度模拟中训练策略与数据预算的选择提供依据。
source: openalex
selection_source: fresh_fetch
id: openalex-W7203675608
motivation: 通用机器学习原子间势对具体材料精度有限，尚不清楚需要多少第一性原理数据来微调。
method: 在七种化学多样体系上系统比较五个通用机器学习势框架的微调数据效率，并与从头训练对比。
result: 量化了达到第一性原理精度所需的数据量，并给出微调是否必然优于从头训练的定量结论。
conclusion: 为材料专用机器学习势的数据预算与训练策略选择提供了可操作的定量指南。
---

## 摘要
大规模预训练的机器学习原子间势（即所谓的通用模型或基础模型）为原子尺度模拟提供了有吸引力的起点，但若没有额外参考数据（微调），其对材料特异性可观测量的精度往往仍然有限。在此，我们系统量化了将通用模型转化为具有从头算精度的材料特异性势所需的第一性原理数据量，并探讨微调是否必然优于从头训练模型。我们比较了五种通用 MLIP 框架——MACE-MP-0（small）、SevenNet-0、GRACE-1L-OAM、MatterSim-v1.0.0-5M 和 ORB-v2——在七个化学多样性体系中的表现，这些体系包含稀有事件和反应性事件。仅用 10 个由 AIMD 衍生的构型进行微调对所研究体系而言是不够的；200 个构型在有利情况下可以成功，但结果仍强烈依赖于体系。相比之下，2000 个 AIMD 构型构成稳健的默认设置，可产生较低的力和能量误差，并在大多数情况下重现所研究的材料特异性可观测量。对 AIMD 轨迹进行适度密集的子采样可将所需轨迹长度减少 10 倍，而不会显著降低模型质量。在相同数据集上从头训练对 MACE 和 SevenNet 而言与朴素微调相比具有竞争力，且通常略更准确，而 GRACE 在此设置下需要更多数据。MoS2 中硫空位跃迁的能量曲线表明，较低的轨迹级误差并不必然保证正确的反应能量曲线，凸显了可观测量级验证的必要性。最后，我们表明，在数据稀缺情形下，对独立训练的模型进行平均可改善预测，且不增加额外的第一性原理计算成本。总之，这些结果为将有限的 AIMD 参考数据转化为可靠的、材料特异性的 MLIP 提供了实用指南，以便在接近 DFT 精度下进行纳秒时间尺度的模拟。

## Abstract
Large-scale pretrained machine-learning interatomic potentials, so-called universal or foundation models, provide an appealing starting point for atomistic simulations, but their accuracy for material-specific observables often remains limited without additional reference data (fine-tuning). Here, we systematically quantify how much first-principles data are required to convert universal models into ab initio-accurate material-specific potentials, and we ask whether fine-tuning is necessarily preferable to training models from scratch. We compare five universal MLIP frameworks, MACE-MP-0 (small), SevenNet-0, GRACE-1L-OAM, MatterSim-v1.0.0-5M, and ORB-v2, across seven chemically diverse systems incorporating rare and reactive events. Fine-tuning on only 10 AIMD-derived configurations is for the investigated systems insufficient; 200 configurations succeed in favorable cases, but the outcome remains strongly system-dependent. By contrast, 2000 AIMD configurations constitute a robust default, yielding low force and energy errors and reproducing the investigated material-specific observables in most cases. Moderately dense subsampling of the AIMD trajectory reduces the required trajectory length 10-fold without substantially degrading model quality. Training from scratch on the same data sets is competitive with, and often slightly more accurate than, naive fine-tuning for MACE and SevenNet, whereas GRACE requires more data in this setting. The energy profile for a sulfur-vacancy jump in MoS2 demonstrates that low trajectory-level errors do not necessarily guarantee a correct reaction energy profile, highlighting the need for observable-level validation. Finally, we show that averaging independently trained models improves predictions in scarce-data regimes at no additional first-principles cost. Together, these results provide practical guidelines for converting limited AIMD reference data into reliable material-specific MLIPs for nanosecond-time-scale simulations at near-DFT accuracy.