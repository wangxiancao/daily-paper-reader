---
title: "Machine-Learned Potentials for Accelerated CCSD(T)-Level Evaluations: Applications to OH–(H2O) n (n = 2–5) Complexes"
title_zh: 用于加速CCSD(T)级别评估的机器学习势：在OH–(H2O)n（n = 2–5）复合物中的应用
authors: "Greta M. Jacobson, Chenrui Shao, Tanya I. Bakalov, Lixue Cheng, Anne B. McCoy"
date: 2026-12-08
pdf: "https://doi.org/10.1021/acs.jctc.6c01907"
tags: ["query:ml-potential"]
score: 9.0
evidence: 端到端机器学习势能面构建流程
tldr: 针对高精度量子化学势能面计算成本高昂的问题，本文提出端到端的机器学习工作流，将分子轨道机器学习模型与GPU加速的等变图神经网络相结合，为氢氧化水复合物构建DLPNO-CCSD(T)/aug-cc-pVTZ级别势能面。训练数据由各优化结构出发的扩散蒙特卡洛模拟结合最远点采样生成。该流程兼顾精度与效率，展示了机器学习势在加速高精度能量评估方面的潜力。
source: openalex
selection_source: fresh_fetch
id: openalex-W7212152797
motivation: 高精度CCSD(T)级别势能面计算昂贵，亟需兼顾精度与效率的替代方案。
method: 采用MOB-ML与GPU加速等变图神经网络两部分模型，结合DMC采样构建训练集。
result: 端到端流程成功为氢氧化水复合物构建了DLPNO-CCSD(T)级别势能面。
conclusion: 该工作流表明组合式机器学习势可高效实现高精度能量评估。
---

## 摘要
本文描述了一种端到端机器学习工作流程，用于构建DLPNO-CCSD(T)/aug-cc-pVTZ级别的势能面，并将其应用于含2至5个水分子的氢氧根–水复合物。该流程采用两部分机器学习过程，通过结合基于分子轨道的机器学习（MOB-ML）模型与GPU加速的等变图神经网络（EGNN）模型，同时实现准确性和效率。对于该流程中训练的两种机器学习模型，训练数据均通过以下方式获得：从给定体系尺寸的每个感兴趣优化结构出发，结合小型扩散蒙特卡洛（DMC）模拟。采用基于主成分分析的最远点采样算法生成覆盖构型空间（包括过渡态）的多样化几何结构集合。通过将笛卡尔坐标转换为基于图的表示，EGNN模型无需对分子构型进行额外预处理，可无偏处理多个异构体，并允许异构体之间的异构化过程。对最终EGNN模型进行了误差分析，将针对优化结构、过渡态以及由大规模DMC模拟采样的基态波函数快照所得结构预测的势能，与在DLPNO-CCSD(T)/aug-cc-pVTZ理论水平和基组下评估的势能进行比较。最后，使用经验证的势对OH-(H2O)2-5和OD-(D2O)2-5体系进行生产运行DMC模拟，并对相对非谐零点能进行分析。研究发现，氘代不改变OH-(H2O)3-5复合物异构体的相对能量顺序。在OH-(H2O)5的棱柱异构体中发现了质子离域的证据，其中一个溶剂水分子的氢原子平均而言与氢氧根离子中的氧原子和形成氢键的水分子中的氧原子等距。发现该离域在复合物完全氘代后仍保留。

## Abstract
An end-to-end machine learning workflow for the development of potential energy surfaces at the DLPNO-CCSD(T)/aug-cc-pVTZ level is described and applied to hydroxide-water complexes with two to five water molecules. This workflow utilizes a two-part machine learning process, achieving both accuracy and efficiency by combining a molecular orbital-based machine learning (MOB-ML) model with a GPU-accelerated equivariant graph neural network (EGNN) model. For both machine learning models trained in this workflow, the training data is obtained through the combination of small diffusion Monte Carlo (DMC) simulations initiated at each of the optimized structures of interest for a given system size. A farthest point sampling algorithm based on principal component analysis is employed to generate a diverse set of geometries that spans configuration space, including transition states. By transforming Cartesian coordinates into a graph-based representation, the EGNN model eliminates additional preprocessing of molecular configurations, provides an unbiased treatment of multiple isomers, and allows for isomerization processes among the isomers. An error analysis is performed on the final EGNN models, comparing the potential energies predicted for optimized structures, transition states, and structures that are obtained from snapshots of the ground state wave function sampled by large-scale DMC simulations to those evaluated at the DLPNO-CCSD(T)/aug-cc-pVTZ level of theory and basis. Finally, production-run DMC simulations are performed using the validated potentials for both the OH-(H2O)2-5 and OD-(D2O)2-5 systems, and an analysis of the relative anharmonic zero-point energies is performed. It is found that deuteration does not change the relative energy ordering of the isomers of the OH-(H2O)3-5 complexes. Evidence of proton delocalization is identified in the prism isomer of OH-(H2O)5 in which a hydrogen atom in one of the solvating water molecules is found to be, on average, equidistant from the oxygen atoms in the hydroxide ion and the hydrogen-bonded water molecule. This delocalization is found to be retained with full deuteration of this complex.