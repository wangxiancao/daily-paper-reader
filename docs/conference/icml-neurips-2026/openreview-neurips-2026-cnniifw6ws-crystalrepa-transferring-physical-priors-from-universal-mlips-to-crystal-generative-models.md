---
title: "CrystalREPA: Transferring Physical Priors from Universal MLIPs to Crystal Generative Models"
title_zh: CrystalREPA：将通用机器学习原子间势的物理先验迁移至晶体生成模型
authors: "Chengqian Zhang, Yucheng Jin, Duo Zhang, Tiejun Li, Han Wang"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=CNnIIFw6WS"
tags: ["query:ml-potential"]
score: 5.0
evidence: 将生成编码器与冻结的通用机器学习势表征对齐以迁移物理先验
tldr: 晶体生成模型只学习稳定晶体的外观，缺乏对稳定性的显式监督，与预训练通用机器学习原子间势之间存在表征鸿沟。作者通过能量探针揭示该差距，并提出CrystalREPA，一种即插即用框架，用元素感知对比目标将生成编码器的原子隐状态与冻结的MLIP表征对齐。实验表明该方法以极小训练开销迁移稳定性先验，且不增加推理成本。该工作展示了MLIP表征作为物理先验来源的价值。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: 晶体生成模型只关注稳定晶体外观，缺乏对稳定性的显式监督，与通用机器学习原子间势存在表征鸿沟。
method: 提出即插即用的CrystalREPA框架，用元素感知对比目标将生成编码器的原子隐状态与冻结MLIP表征对齐。
result: 实验显示该对齐以极小训练开销迁移稳定性先验，且不增加额外推理成本。
conclusion: 该工作证明通用机器学习势可作为晶体生成模型的有效物理先验来源。
---

## Abstract
Crystal generative models mainly learn what stable crystals look like, with little explicit supervision for what makes them stable. We reveal a substantial representation gap between state-of-the-art crystal generative models and pretrained universal machine learning interatomic potentials (MLIPs) via energy probing, and show this gap can be closed by a simple training-time alignment. We propose Crystal REPresentation Alignment (CrystalREPA), a plug-and-play framework that aligns the atom-wise hidden states of generative encoders with frozen MLIP representations through an element-aware contrastive objective, transferring stability-aware atomistic priors with marginal training overhead and no additional inference cost. Across three generative frameworks, ten MLIP teachers, and two benchmark datasets, CrystalREPA consistently improves the thermodynamic stability, structural validity, and structural fidelity of generated crystals. Equally important, we find that an MLIP's transfer effectiveness is poorly predicted by its accuracy on standard leaderboards (e.g., Matbench Discovery) but strongly predicted by the distinguishability of its atom-wise representation space, yielding a practical, accuracy-independent criterion for selecting MLIP teachers for generative transfer.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
将生成编码器与冻结的通用机器学习势表征对齐以迁移物理先验。

### 2. 核心内容
晶体生成模型只学习稳定晶体的外观，缺乏对稳定性的显式监督，与预训练通用机器学习原子间势之间存在表征鸿沟。作者通过能量探针揭示该差距，并提出CrystalREPA，一种即插即用框架，用元素感知对比目标将生成编码器的原子隐状态与冻结的MLIP表征对齐。实验表明该方法以极小训练开销迁移稳定性先验，且不增加推理成本。该工作展示了MLIP表征作为物理先验来源的价值。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=CNnIIFw6WS](https://openreview.net/forum?id=CNnIIFw6WS)
