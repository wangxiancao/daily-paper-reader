---
title: "A recipe for scalable attention-based ML potentials: unlocking long-range accuracy with all-to-all node attention"
title_zh: 面向可扩展注意力机器学习势的配方：用全连接节点注意力解锁长程精度
authors: "Eric Qu, Brandon M. Wood, Aditi S. Krishnapriyan, Zachary Ward Ulissi"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/c13ce27b7da4e0be65e55200c362d17399a22f56.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 基于全连接节点注意力的能量守恒机器学习势新架构，提升长程精度
tldr: 现有机器学习原子间势依赖强物理归纳偏置，在生物分子、电解质等大体系中难以准确刻画长程相互作用。作者提出AllScAIP，一种能量守恒的纯注意力势模型，通过全连接节点注意力以数据驱动方式捕捉长程效应，并可扩展至上亿训练样本。消融实验表明在低数据小模型情形下归纳偏置有益，而大规模下该架构优势明显。该工作为可扩展、长程精确的机器学习势提供了简洁的架构方案。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 现有机器学习势依赖强物理归纳偏置，扩展到生物分子等大体系时难以准确刻画长程相互作用。
method: 提出能量守恒的注意力势模型AllScAIP，用全连接节点注意力以数据驱动方式建模长程相互作用。
result: 模型可扩展至上亿训练样本，消融显示大规模下纯数据驱动注意力优于依赖显式物理项的做法。
conclusion: 该工作给出了可扩展且长程精确的机器学习势简洁架构配方。
---

## Abstract
Machine-learning interatomic potentials (MLIPs) have advanced rapidly, with many top models relying on strong physics-based inductive bias. However, as models scale to larger systems like biomolecules and electrolytes, they struggle to accurately capture long-range (LR) interactions, leading current approaches to rely on explicit physics-based terms or components.
In this work, we propose AllScAIP, a straightforward, attention-based, and energy-conserving MLIP model that scales to O(100 million) training samples. It addresses the long-range challenge using an all-to-all node attention component that is purely data-driven. Extensive ablations reveal that in low-data/small-model regimes, inductive biases improve sample efficiency. However, as data and model size scale, these benefits diminish or even reverse, while all-to-all attention remains critical for capturing LR interactions. Our model achieves state-of-the-art energy/force accuracy on molecular systems (OMol25), while being competitive on materials (OMat24) and catalysts (OC20). 
Furthermore, it enables stable, long-timescale MD simulations that accurately recover experimental observables, including density and heat of vaporization predictions.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
基于全连接节点注意力的能量守恒机器学习势新架构，提升长程精度。

### 2. 核心内容
现有机器学习原子间势依赖强物理归纳偏置，在生物分子、电解质等大体系中难以准确刻画长程相互作用。作者提出AllScAIP，一种能量守恒的纯注意力势模型，通过全连接节点注意力以数据驱动方式捕捉长程效应，并可扩展至上亿训练样本。消融实验表明在低数据小模型情形下归纳偏置有益，而大规模下该架构优势明显。该工作为可扩展、长程精确的机器学习势提供了简洁的架构方案。

### 3. 对应检索需求
improvements to model architectures for machine learning potentials。

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=oZg9YF9dkz](https://openreview.net/forum?id=oZg9YF9dkz)
