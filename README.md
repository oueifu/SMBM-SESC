[![DOI](https://zenodo.org/badge/1128022629.svg)](https://doi.org/10.5281/zenodo.18149364)



# SESC-SMBM (method-only demo)

本仓库提供 SESC-SMBM 框架的“方法导向（method-oriented）”参考实现，用于理解算法结构与工作流程。
该版本刻意不包含论文复现所需的真实数据、参数标定（calibration）流程与批量实验配置，因此**无法复现论文结果**。

This repository provides a method-oriented reference implementation of the SESC-SMBM framework.
It intentionally excludes real datasets, calibration workflows, and thesis experiment configurations;
therefore it **cannot reproduce thesis results**.

## Quick start

```bash
python examples/make_synthetic_data.py
python examples/run_demo.py
