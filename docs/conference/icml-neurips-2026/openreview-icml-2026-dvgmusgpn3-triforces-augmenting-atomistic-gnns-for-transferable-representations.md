---
title: "TriForces: Augmenting Atomistic GNNs for Transferable Representations"
title_zh: TriForces：增强原子图神经网络以获得可迁移表示
authors: "Ali Ramlaoui, Alexandre Duval, Hannah Bull, Victor Schmidt, Hugues Talbot, Fragkiskos D. Malliaros, Joseph Musielewicz"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/c7cfd447d81c1fc842f735035bd9fe98fe5fb05d.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 提升原子间势可迁移性的模型无关框架
tldr: 机器学习原子间势虽在DFT数据上精度很高，但迁移到新化学体系时往往不稳定，表示中会丢失组成与结构信息。作者提出TriForces，一种模型无关的三流框架，显式分离组成与结构信息，并结合自监督学习以保持可迁移表示。在MatBench与QM9上，该方法无需DFT标签即超过基线，并能高效检索相似结构。该工作为提升原子间势的跨域泛化提供了通用思路。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 机器学习原子间势依赖大规模DFT数据训练，迁移到新化学体系时表现不稳定，表示中常丢失组成与结构信息。
method: 提出模型无关的三流框架，将组成信息与结构信息分离建模，并结合自监督学习保持可迁移表示。
result: 在MatBench与QM9上无需DFT标签即优于基线，并支持高效相似结构检索。
conclusion: 表明分离组成与结构的自监督策略可显著提升原子间势的跨域迁移能力。
---

## Abstract
Machine learning interatomic potentials (MLIPs) achieve excellent accuracy when trained on large Density Functional Theory (DFT) data. To be useful in practice, they must often be adapted to target chemistries using small and expensive task-specific datasets. However, MLIPs transfer inconsistently across domains, with representations that often loose accessible composition and structure information. To address this, we present TriForces, a model-agnostic three-stream framework that separates composition and structure information, combined with self-supervised learning to preserve transferable representations.
TriForces improves performance on MatBench and QM9 over baselines without needing DFT labels and enables efficient similar structure retrieval through its learned latent space. On OMat24, in limited-data training regime, TriForces reduces energy MAE by 57\% at 20K samples only and improves force MAE across sample sizes. We release pretrained TriForces variants across multiple MLIP architectures with code at https:/github.com/Ramlaoui/triforces.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
提升原子间势可迁移性的模型无关框架。

### 2. 核心内容
机器学习原子间势虽在DFT数据上精度很高，但迁移到新化学体系时往往不稳定，表示中会丢失组成与结构信息。作者提出TriForces，一种模型无关的三流框架，显式分离组成与结构信息，并结合自监督学习以保持可迁移表示。在MatBench与QM9上，该方法无需DFT标签即超过基线，并能高效检索相似结构。该工作为提升原子间势的跨域泛化提供了通用思路。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=dVgMUSGPN3](https://openreview.net/forum?id=dVgMUSGPN3)
