---
title: "GFFMERGE: Efficient Merging of Graph Neural Force Fields and Beyond"
title_zh: GFFMERGE：图神经力场的高效合并方法及其他
authors: "Parth Verma, Parv Pratap Singh, Vipul Garg, Ishita Thakre, N M Anoop Krishnan, Sayan Ranu"
date: 2026
publication_date: 2026
publication_date_precision: year
publication_date_source: conference year only; exact release date unverified
publication_date_kind: unknown
pdf: "https://openreview.net/pdf/f7ea3dea5bbe2248258b244d0dcbabf2d057b14f.pdf"
tags: ["query:ml-potential"]
score: 8.0
evidence: 图神经力场的闭式模型合并框架
tldr: 图神经力场在原子模拟中已接近量子精度，但迁移到新化学体系通常需要昂贵的重训练。作者借鉴视觉与语言领域的模型合并思想，提出GFFMERGE，利用消息传递层的线性结构把合并转化为凸嵌入对齐问题并求得解析解。系统的基准测试表明，原有视觉语言合并方法在力场回归上严重失效，而GFFMERGE能恢复性能。该工作为力场模型的高效复用提供了首个闭式合并框架。
source: ICML-2026-Accepted
selection_source: conference_retrieval
motivation: 图神经力场虽接近量子精度，但适配新化学体系需对基础模型进行昂贵的重新训练。
method: 利用消息传递层的线性结构，将模型合并形式化为凸的嵌入对齐问题并给出解析解。
result: 首次系统基准测试显示，视觉与语言领域的合并方法在力场回归上严重失效，而GFFMERGE能恢复性能。
conclusion: 为原子模拟中的图神经力场提供了一种免重训练的闭式模型合并框架。
---

## Abstract
Graph Neural Networks (GNNs) have revolutionized Neural Force Fields for atomistic simulations, achieving near-quantum accuracy at reduced cost, yet adapting these models to new chemical systems requires expensive retraining of foundation models. Inspired by model merging in vision and language processing, we introduce GFFMERGE, the first principled framework for closed-form model merging in GNNs. We exploit the linear structure of message-passing layers and formulate merging as a convex embedding-alignment problem with an analytical solution. Through the first systematic benchmarking of model merging for GNNs, we show that existing methods designed for vision and language catastrophically fail on force field regression, while GFFMERGE recovers performance approaching gold standard joint training. Across molecular (MD17, MD22), solid-state (LiPS20), and large-scale graph benchmarks, GFFMERGE and GNNMERGE (its generic GNN counterpart) achieve 5-27$\times$ speedups while enabling modular composition of specialized models. Remarkably, our closed-form solution alone outperforms all baseline methods before fine-tuning and provides superior initialization for faster, data-efficient convergence.

---

## 论文详细总结（自动生成）

### 1. 检索相关性
图神经力场的闭式模型合并框架。

### 2. 核心内容
图神经力场在原子模拟中已接近量子精度，但迁移到新化学体系通常需要昂贵的重训练。作者借鉴视觉与语言领域的模型合并思想，提出GFFMERGE，利用消息传递层的线性结构把合并转化为凸嵌入对齐问题并求得解析解。系统的基准测试表明，原有视觉语言合并方法在力场回归上严重失效，而GFFMERGE能恢复性能。该工作为力场模型的高效复用提供了首个闭式合并框架。

### 3. 对应检索需求
Identify publications describing machine learning potential frameworks with improved accuracy efficiency or transferability.

### 4. 来源与原文
- Source：ICML-2026-Accepted
- OpenReview：[https://openreview.net/forum?id=4L8bHiw2Jm](https://openreview.net/forum?id=4L8bHiw2Jm)
