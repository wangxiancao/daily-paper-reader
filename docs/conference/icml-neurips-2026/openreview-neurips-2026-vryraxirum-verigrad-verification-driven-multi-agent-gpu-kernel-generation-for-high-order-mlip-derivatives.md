---
title: "Verigrad: Verification-Driven Multi-Agent GPU Kernel Generation for High-Order MLIP Derivatives"
title_zh: Verigrad：面向机器学习原子间势高阶导数的验证驱动多智能体GPU核生成
authors: "yao liu, Yuanchang Zhou, Hongtao Xu, Mingzhen Li"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf?id=VRYRAXIrum"
tags: ["query:ml-potential"]
score: 7.0
evidence: 面向机器学习原子间势高阶导数的高效GPU核生成
tldr: 论文指出现有自动GPU核生成代理难以可靠处理机器学习原子间势的高阶导数负载，因为这类负载跨越前向、反向与高阶自动微分阶段并涉及跨阶段保存张量。为此提出Verigrad，用导数感知中间表示与验证驱动的多智能体流程把高阶导数核生成作为一等任务。结果显著提升了生成核的正确性与效率，可降低MLIP训练与模拟中的计算瓶颈。
source: NeurIPS-2026-Accepted
selection_source: conference_retrieval
motivation: MLIP高阶导数核是科学机器学习的计算瓶颈，现有自动核生成方法难以可靠覆盖。
method: 提出Verigrad多智能体验证框架，引入导数任务抽象与导数感知中间表示并分解负载。
result: 该方法能稳定生成正确的高阶导数GPU核，提升MLIP相关计算效率。
conclusion: 把高阶导数生成变为可验证的一等任务，为MLIP高效计算提供基础设施支持。
---

## Abstract
High-order derivative kernels in machine learning interatomic potentials (MLIPs) are a dominant cost in scientific ML, yet current autonomous GPU-kernel agents do not reliably target this workload. They generate kernels against local tensor-level references, whereas MLIP derivative workloads span forward, backward, and higher-order automatic differentiation (AD) phases with cross-phase saved tensors and reconstruction rules. We introduce \textsc{Verigrad}, a verification-driven multi-agent harness that makes high-order derivative generation a first-class kernel-generation workload. \textsc{Verigrad} first exposes derivative semantics through \texttt{DerivativeTask} and a derivative-aware IR, and then decomposes the workload into verifiable kernel contracts. An execution-based derivative verifier validates the generated artifacts; the same verifier then gates hardware-guided refinement, so optimized kernels replace earlier candidates only when the derivative checks continue to pass. We integrate the generated kernels into MatRIS training and inference, where \textsc{Verigrad} attains 1.33--1.55$\times$ end-to-end speedup over PyTorch eager across energy-only, energy--force, and full-derivative inference and training workloads.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向机器学习原子间势高阶导数的高效GPU核生成。

### 2. 核心内容
论文指出现有自动GPU核生成代理难以可靠处理机器学习原子间势的高阶导数负载，因为这类负载跨越前向、反向与高阶自动微分阶段并涉及跨阶段保存张量。为此提出Verigrad，用导数感知中间表示与验证驱动的多智能体流程把高阶导数核生成作为一等任务。结果显著提升了生成核的正确性与效率，可降低MLIP训练与模拟中的计算瓶颈。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：NeurIPS-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=VRYRAXIrum](https://openreview.net/forum?id=VRYRAXIrum)
