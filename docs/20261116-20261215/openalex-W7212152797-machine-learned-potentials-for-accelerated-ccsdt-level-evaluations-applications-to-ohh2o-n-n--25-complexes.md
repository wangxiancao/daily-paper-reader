---
title: "Machine-Learned Potentials for Accelerated CCSD(T)-Level Evaluations: Applications to OH–(H2O) n (n = 2–5) Complexes"
title_zh: 用于加速CCSD(T)级别评估的机器学习势：在OH–(H2O)n（n = 2–5）复合物中的应用
authors: "Greta M. Jacobson, Chenrui Shao, Tanya I. Bakalov, Lixue Cheng, Anne B. McCoy"
date: 2026-12-08
pdf: "https://doi.org/10.1021/acs.jctc.6c01907"
tags: ["query:ml-building"]
score: 9.0
evidence: 结合MOB-ML与等变图神经网络的机器学习势构建流程及主动采样策略
tldr: 高精度CCSD(T)级势能面采样成本高昂，难以直接用于氢氧根-水团簇等体系的动力学模拟。作者构建端到端机器学习流程，将分子轨道机器学习模型与GPU加速的等变图神经网络模型两级串联，并以各优化结构处启动的扩散蒙特卡洛模拟结合最远点采样生成训练数据。在OH-(H2O)n（n=2-5）复合物上实现了接近DLPNO-CCSD(T)精度的能量与力预测。该工作为高精度势能面的高效构建提供了可推广的双层机器学习势框架。
source: openalex
selection_source: fresh_fetch
id: openalex-W7212152797
motivation: CCSD(T)级势能面计算昂贵，难以支撑水团簇等体系的构型采样与动力学模拟。
method: 构建分子轨道机器学习与GPU加速等变图神经网络两级模型，并用扩散蒙特卡洛配合最远点采样生成训练集。
result: 在OH-(H2O)n（n=2–5）体系上以较低成本达到接近DLPNO-CCSD(T)/aug-cc-pVTZ的精度。
conclusion: 该端到端工作流为高精度势能面的自动构建与加速评估提供了可复用的机器学习势方案。
paper_media_checked: true
reading_section: quick
---

## 摘要
描述了一套用于构建DLPNO-CCSD(T)/aug-cc-pVTZ级别势能面的端到端机器学习工作流程，并将其应用于含2至5个水分子的氢氧根-水复合物。该工作流程采用两部分机器学习过程，通过将基于分子轨道的机器学习（MOB-ML）模型与GPU加速的等变图神经网络（EGNN）模型相结合，兼具准确性与效率。对于该工作流程中训练的两个机器学习模型，训练数据通过结合在给定体系尺寸下每个感兴趣优化结构处启动的小型扩散蒙特卡洛（DMC）模拟获得。采用基于主成分分析的最远点采样算法生成多样化的几何构型集合，覆盖包括过渡态在内的构型空间。通过将笛卡尔坐标转换为基于图的表示，EGNN模型免除了对分子构型的额外预处理，能够无偏地处理多个异构体，并允许异构体之间的异构化过程。对最终EGNN模型进行了误差分析，将预测的优化结构、过渡态以及由大规模DMC模拟采样得到的基态波函数快照所对应结构的势能，与在DLPNO-CCSD(T)/aug-cc-pVTZ理论水平和基组下评估的结果进行比较。最后，使用经验证的势函数对OH-(H2O)2-5和OD-(D2O)2-5体系进行生产性DMC模拟，并对相对非谐零点能进行分析。研究发现，氘代不会改变OH-(H2O)3-5复合物异构体的相对能量排序。在OH-(H2O)5的棱柱异构体中发现了质子离域的证据，其中一个溶剂化水分子中的氢原子平均而言与氢氧根离子中的氧原子及氢键结合水分子中的氧原子等距。发现这种离域在该复合物完全氘代后仍然保留。

## Abstract
An end-to-end machine learning workflow for the development of potential energy surfaces at the DLPNO-CCSD(T)/aug-cc-pVTZ level is described and applied to hydroxide-water complexes with two to five water molecules. This workflow utilizes a two-part machine learning process, achieving both accuracy and efficiency by combining a molecular orbital-based machine learning (MOB-ML) model with a GPU-accelerated equivariant graph neural network (EGNN) model. For both machine learning models trained in this workflow, the training data is obtained through the combination of small diffusion Monte Carlo (DMC) simulations initiated at each of the optimized structures of interest for a given system size. A farthest point sampling algorithm based on principal component analysis is employed to generate a diverse set of geometries that spans configuration space, including transition states. By transforming Cartesian coordinates into a graph-based representation, the EGNN model eliminates additional preprocessing of molecular configurations, provides an unbiased treatment of multiple isomers, and allows for isomerization processes among the isomers. An error analysis is performed on the final EGNN models, comparing the potential energies predicted for optimized structures, transition states, and structures that are obtained from snapshots of the ground state wave function sampled by large-scale DMC simulations to those evaluated at the DLPNO-CCSD(T)/aug-cc-pVTZ level of theory and basis. Finally, production-run DMC simulations are performed using the validated potentials for both the OH-(H2O)2-5 and OD-(D2O)2-5 systems, and an analysis of the relative anharmonic zero-point energies is performed. It is found that deuteration does not change the relative energy ordering of the isomers of the OH-(H2O)3-5 complexes. Evidence of proton delocalization is identified in the prism isomer of OH-(H2O)5 in which a hydrogen atom in one of the solvating water molecules is found to be, on average, equidistant from the oxygen atoms in the hydroxide ion and the hydrogen-bonded water molecule. This delocalization is found to be retained with full deuteration of this complex.