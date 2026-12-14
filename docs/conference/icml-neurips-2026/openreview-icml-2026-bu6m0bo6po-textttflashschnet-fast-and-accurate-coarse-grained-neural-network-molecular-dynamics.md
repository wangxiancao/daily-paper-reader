---
title: "$\\texttt{FlashSchNet}$: Fast and Accurate Coarse-Grained Neural Network Molecular Dynamics"
title_zh: FlashSchNet：快速准确的粗粒化神经网络分子动力学
authors: "Pingzhi Li, Hongxuan Li, Zirui Liu, Xingcheng Lin, Tianlong Chen"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/83e9e88ee99ffbf3375b9319c908fe037690d433.pdf"
tags: ["query:ml-potential"]
score: 9.0
evidence: 面向IO优化的SchNet型图神经网络势框架，提升分子动力学速度与精度
tldr: 现有SchNet等图神经网络势虽精度高、可迁移性强，但因内核碎片化与显存瓶颈而比经典力场慢。作者提出FlashSchNet，以IO感知为核心，融合径向基计算、高斯展开与余弦包络等四种技术重构SchNet式GNN-MD流程。实验表明该框架在保持精度的同时显著加速粗粒化分子动力学模拟。该工作为高效可用的机器学习势框架提供了工程与架构层面的改进思路。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 图神经网络势精度高但受内存瓶颈拖累，速度不及经典力场，限制了分子动力学模拟的规模与效率。
method: 提出IO感知的SchNet式GNN-MD框架，融合径向基计算、高斯展开与余弦包络，并采用分块与显存优化技术。
result: 在粗粒化分子动力学任务中实现显著加速，同时保持与原始SchNet相当的精度。
conclusion: 表明以IO感知原则重构GNN势推理管线，可在不牺牲精度的前提下大幅提升模拟效率。
---

## Abstract
Graph neural network (GNN) potentials such as SchNet improve the accuracy and transferability of molecular dynamics (MD) simulation by learning many-body interactions, but remain slower than classical force fields due to fragmented kernels and memory-bound pipelines that underutilize GPUs.
    We show that a missing principle is making GNN-MD $\textit{IO-aware}$, carefully accounting for reads and writes between GPU high-bandwidth memory (HBM) and on-chip SRAM.
    We present $\texttt{FlashSchNet}$, an efficient and accurate IO-aware SchNet-style GNN-MD framework built on four techniques:
    (1) $\textit{flash radial basis}$, which fuses pairwise distance computation, Gaussian basis expansion, and cosine envelope into a single tiled pass, computing each distance once and reusing it across all basis functions;
    (2) $\textit{flash message passing}$, which fuses cutoff, neighbor gather, filter multiplication, and reduction to avoid materializing edge tensors in HBM;
    (3) $\textit{flash aggregation}$, which reformulates scatter-add via CSR segment reduce, reducing atomic writes by a factor of feature dimension and enabling contention-free accumulation in both forward and backward passes;
    (4) channel-wise 16-bit quantization that exploits the low per-channel dynamic range in SchNet MLP weights to further improve throughput with negligible accuracy loss.
    On a single NVIDIA RTX PRO 6000, $\texttt{FlashSchNet}$ achieves $\textbf{1000 ns/day}$ aggregate simulation throughput over 64 parallel replicas on coarse-grained (CG) protein containing 269 beads ($\textbf{6.5}$ $\mathbf{\times}$ faster than CGSchNet baseline with $\textbf{80\\% less}$ peak memory), surpassing widely used classical force fields ($\textit{e.g.}$, MARTINI) while retaining SchNet-level accuracy and transferability.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
面向IO优化的SchNet型图神经网络势框架，提升分子动力学速度与精度。

### 2. 核心内容
现有SchNet等图神经网络势虽精度高、可迁移性强，但因内核碎片化与显存瓶颈而比经典力场慢。作者提出FlashSchNet，以IO感知为核心，融合径向基计算、高斯展开与余弦包络等四种技术重构SchNet式GNN-MD流程。实验表明该框架在保持精度的同时显著加速粗粒化分子动力学模拟。该工作为高效可用的机器学习势框架提供了工程与架构层面的改进思路。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=bu6M0Bo6PO](https://openreview.net/forum?id=bu6M0Bo6PO)
