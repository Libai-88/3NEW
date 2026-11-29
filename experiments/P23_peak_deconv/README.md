# P23 — 红外分峰拟合与官能团归属

<!-- STATUS-BLOCK -->
> **判定**：❌ B0 即证伪（正式实验未跑）　|　**是否改变主基线**：否
>
> **一句话**：分峰在信息上不可能带来增益：样本级谱是原料谱按固含质量加权算出来的，不是测出来的；四个目标官能团带也全部无法用类间对比验证。
>
> **关键数字**：14 个峰特征从 191 维 base 重建 **R² ≥ 0.98978**（0/14 < 0.90）；1012 / 1085 / 1260 / 915 四带**0 通过**；960–1300 窗口重复率 **18.8%**。
>
> **远程**：已归档
>
> **关键证据**：
> - `results/P23_B0_FEASIBILITY.md` — B0 侦察报告：五条先决事实 + 全部数字
> - `results/p23_band_verdict.csv` — 19 个候选谱带的三重门判定
> - `results/p23_feature_redundancy.csv` — 14 个峰特征被 base 重建的 R²
> - `results/p23_b0_overview.png` — 窗口重复计数与四带对照图（仅本地）
<!-- /STATUS-BLOCK -->

**方向**：把 960–1300 cm⁻¹ 区间被五个矩形窗口重复覆盖的重叠峰，用文献锚定的受约束分解拆成有明确官能团归属的子峰，再用分峰结果重建 FTIR 特征。

**状态**：`B0 侦察完成`，正式实验未运行。结论是**否定式**的，详见 [`results/P23_B0_FEASIBILITY.md`](results/P23_B0_FEASIBILITY.md)。

**预注册计划**：[`refine-logs/P23_EXPERIMENT_PLAN.md`](../../refine-logs/P23_EXPERIMENT_PLAN.md)
**执行 tracker**：[`refine-logs/P23_EXPERIMENT_TRACKER.md`](../../refine-logs/P23_EXPERIMENT_TRACKER.md)

---

## 一句话结论

分峰拟合在这批数据上**不可能**带来预测增益：样本级 FTIR 是 10 条纯原料谱按投料固含质量加权聚合出来的，不是测出来的；任何峰特征都只是配方分数的函数（14 个新特征从 191 维 base 重建，R² 最低 0.98978，0/14 低于 0.90）。而"按官能团分清峰"这件事，四个目标带（羟甲基 1012、Si–O–Si 1085、Si–CH₃ 1260、环氧 915）全部未通过类间对比。

---

## 方法

自由拟合不可辨识（条件数最差 1e19，峰高与峰宽可互换）。改用**归属先行**：

1. 每个带固定文献峰位与文献 FWHM，并写明归属与置信层级（A 诊断性 / B 重叠待辨 / N 未归属）；
2. 固定峰位峰宽后模型对振幅线性 → 非负最小二乘，凸且唯一；
3. 可辨识性由模板间相关与条件数直接报告；
4. 稳定性由 300 次 wild bootstrap 的相对置信区间报告；
5. 化学有效性由「应存在类 vs 不应存在类」的类间对比报告。

三重门同时通过才算 RESOLVED。

---

## 目录

```
P23_peak_deconv/
├── README.md
├── scripts/
│   ├── p23_deconv.py     # spectra / features / audit 三个模式
│   └── p23_figures.py    # 图 1
├── results/
│   ├── P23_B0_FEASIBILITY.md        # B0 侦察报告（先读这个）
│   ├── p23_peak_library.csv         # 峰库：峰位/FWHM/归属/层级/预期类别
│   ├── p23_peak_table.csv           # 10 材料 × 21 峰的拟合结果 + bootstrap CI
│   ├── p23_fit_qc.csv               # 100 个「材料×区间」拟合的 RMSE/R²
│   ├── p23_band_verdict.csv         # 三重门判定表
│   ├── p23_frac_area_by_material.csv
│   ├── p23_sample_features.csv      # 454 样本 × 14 特征
│   ├── p23_feature_redundancy.csv   # 14 特征 ← 191 维 base 的重建 R²
│   └── p23_b0_overview.png
├── data/      # 预留，本轮未产生新数据
└── logs/      # 预留
```

---

## 运行

```bash
cd /home/user/3new-refactor
python3 experiments/P23_peak_deconv/scripts/p23_deconv.py --mode spectra
python3 experiments/P23_peak_deconv/scripts/p23_deconv.py --mode features
python3 experiments/P23_peak_deconv/scripts/p23_deconv.py --mode audit
python3 experiments/P23_peak_deconv/scripts/p23_figures.py
```

依赖：`numpy 1.26.4`、`pandas 2.2.3`、`scipy 1.17.1`、`scikit-learn 1.4.0`、`matplotlib`。CPU-only，全程约 3 分钟。随机性全部固定种子（bootstrap 用 `20261129 + crc32(material|region)`），可逐位复现。

---

## 关键数字

| 项 | 值 |
|---|---|
| 参考谱 | 10 条纯原料，无样本级实测谱 |
| 采样网格 | 2 条 7469 点 @0.4822 cm⁻¹，8 条 3736 点 @0.9643 cm⁻¹ |
| 纵轴 | %T，已被 OMNIC 归一化到 10–100（只能做相对量） |
| 960–1300 窗口重复率 | 405 / 341 cm⁻¹ = **18.8%** |
| 候选谱带判定 | 7 RESOLVED / 2 WEAK / 10 DROP / 2 NUISANCE |
| 四个目标带 | **0 通过** |
| 拟合质量 | 28/100 个区间 RMSE > 0.05 A |
| 8 个 `ftir_*` ← 52 个 `frac_*` | R² 0.848–0.9998 |
| 14 个峰特征 ← 191 维 base | R² 0.98978–0.99981，**0/14 < 0.90** |

---

## 未做的事

- 未运行 B2–B5 的建模臂（等价替换 / 删除 / 归属无关对照 / 置换安慰剂）——需先决定是否接受"等价检验"这一受限主张；
- 未做分材料 FWHM 校准（正式 B1 的必要步骤，见报告第 4 节）；
- 未提交外部 reviewer，审计状态 `PROVISIONAL_LOCAL_AUDIT`；
- 大文件 `p23_sample_features.csv`（127 KB）与 `p23_b0_overview.png`（320 KB）留在本地，可由脚本重新生成。
