---
title: "Bayesian Active Crystal Hopping: Machine-Learned Potentials and Surrogate-Guided Sampling for Crystal Structure Prediction of π -Extended Organic Molecules"
title_zh: 贝叶斯主动晶体跳跃：用于π-扩展有机分子晶体结构预测的机器学习势与代理引导采样
authors: "Raúl Flores, Mara Ibeth Campos Almazán, Nora-Aydeé Sánchez-Bojorge, Luis Alberto Moya Martínez, Juan Pedro Palomares Báez, Luz María Rodríguez Valdez"
date: 2026-12-09
pdf: "https://doi.org/10.1021/acs.jctc.6c01715"
tags: ["query:ml-potential"]
score: 7.0
evidence: 机器学习原子间势作为晶体结构预测的能量模型
tldr: 针对大而柔性有机分子晶体结构预测中弱相互作用导致候选堆积近乎等能、随机搜索代价高的问题，作者将MACE-OFF机器学习原子间势作为能量模型嵌入USPEX进化算法，并与半经验方法对比。结果表明机器学习势能提供准确且高效的能量评估，结合代理引导采样可加速候选结构筛选，说明机器学习原子间势可作为晶体结构预测的可靠能量模型。
source: openalex
selection_source: fresh_fetch
id: openalex-W7249988849
motivation: π扩展有机分子晶格能由众多弱非共价作用决定，候选堆积近乎等能，随机进化搜索代价过高。
method: 在USPEX进化算法中采用MACE-OFF机器学习原子间势作为能量模型，并与半经验方法进行对比评估。
result: 机器学习原子间势可提供准确高效的能量评估，配合代理引导采样加速了晶体结构候选筛选。
conclusion: 机器学习原子间势可作为有机分子晶体结构预测中准确高效的能量模型。
---

## 摘要
分子有机固体的晶体结构预测（CSP）是一个要求很高的全局优化问题：晶格能是许多弱非共价相互作用之和，这些相互作用的平衡使大量候选堆积近乎等能。在所研究的π-扩展芳香分子中，这种平衡主要由CH-π和π-π接触主导。对于大而灵活的分子，随机进化搜索可能不切实际。在此，我们评估机器学习原子间势作为CSP的准确高效能量模型。使用进化算法USPEX，我们针对苯、萘和菲，将MACE-OFF机器学习原子间势与带多体色散修正的半经验密度泛函紧束缚方法（DFTB3-3ob-MBD）进行比较。晶胞优化在LAMMPS和DFTB+中进行，并使用非局域rVV10泛函作为共同参考对结构进行再优化。在三个参考体系中，与紧束缚方法相比，MACE-OFF24更接近地再现rVV10相对晶格能，且系统偏差更小。对于空穴传输材料N,N,N',N'-四(4-甲氧基苯基)蒽-2,6-二胺（TMPA-An），USPEX未能找到实验结构。为克服这一局限，我们提出贝叶斯主动晶体跳跃（BACH），这是一种盲搜索方法，将MACE-OFF23势与高斯过程代理模型耦合，该代理模型实时学习搜索空间中哪些区域有利；BACH预测出实验TMPA-An结构，其分子堆积的偏差在亚埃范围内。在针对另外21个分子的22次盲搜索中，用MACE-OFF23和MACE-OFF24评分，BACH在22次搜索中的21次用两个模型中的至少一个定位到实验结构（19次用两个模型均定位到），并且对于9,10-二苯基蒽和吩嗪，它在单次搜索中定位到两种多晶型。这些结果表明，机器学习原子间势与贝叶斯代理引导采样相结合，可作为大型、柔性π-扩展分子晶体结构预测的一种高效替代方案。

## Abstract
Crystal structure prediction (CSP) of molecular organic solids is a demanding global-optimization problem: the lattice energy is the sum of many weak noncovalent interactions, and their balance leaves numerous candidate packings nearly isoenergetic. In the π-extended aromatic molecules studied here, that balance is dominated by CH-π and π-π contacts. Stochastic evolutionary searches might be impractical for large and flexible molecules. Here we evaluate machine-learning interatomic potentials as an accurate and efficient energy model for CSP. Using the evolutionary algorithm USPEX, we compared the MACE-OFF machine-learning interatomic potential against the semiempirical density-functional tight-binding method with many-body dispersion corrections (DFTB3-3ob-MBD) for benzene, naphthalene, and phenanthrene. Cell optimizations were performed in LAMMPS and DFTB+, and the structures were reoptimized with the nonlocal rVV10 functional as a common reference. Across the three reference systems, MACE-OFF24 reproduces the rVV10 relative lattice energies more closely and with less systematic bias than the tight-binding approach. For the hole-transporting material N,N,N',N'-tetrakis(4-methoxyphenyl)anthracene-2,6-diamine (TMPA-An), USPEX fails to locate the experimental structure. To overcome this limitation, we introduce Bayesian Active Crystal Hopping (BACH), a blind search that couples the MACE-OFF23 potential with a Gaussian-process surrogate model that learns in real time which regions of the search space are favorable; BACH predicts the experimental TMPA-An structure, reproducing its molecular packing to within a subångström deviation. In 22 blind searches on 21 further molecules, scored with MACE-OFF23 and MACE-OFF24, BACH located the experimental structure in 21 of 22 searches with at least one of the two models (19 with both), and for 9,10-diphenylanthracene and phenazine it located two polymorphs in a single search. These results demonstrate the potential of machine-learning interatomic potentials combined with Bayesian surrogate-guided sampling as an efficient alternative for the crystal structure prediction of large, flexible π-extended molecular crystals.