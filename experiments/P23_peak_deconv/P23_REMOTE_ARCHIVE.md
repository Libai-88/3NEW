# P23 远程归档记录

**分支**：`experiment/p14-best`　**仓库**：`Libai-88/3NEW`
**归档日期**：2026-11-30
**通道**：GitHub connector（本地 `git push` 不可用：`could not read Username`；`GITHUB_TOKEN` 与 `gh` 均未授权）

---

## 1. 本次推送的 commit

| # | Commit | 内容 |
|---|---|---|
| 1 | `9a3e81d5051a07e71a9d6e3ff4dee3aabb196461` | `P23_peak_deconv/README.md` + `results/P23_B0_FEASIBILITY.md` |
| 2 | `bcd78a06c01046798f7b2fad9542cf18862ca990` | `refine-logs/P23_EXPERIMENT_PLAN.md` + `P23_EXPERIMENT_TRACKER.md` |
| 3 | `80e2a611afd875ac988f509d2edf94672edc9617` | `scripts/p23_deconv.py` + `scripts/p23_figures.py` |
| 4 | `4bf9fe151f12241835e3d751f9e3c159c1826bd9` | `experiments/README.md`（战绩总表）+ `experiments/MANIFEST.csv` + `experiments/STATUS.md` |
| 5 | `bc4d97e142d19595892855066c046923595e1bdf` | 根 `README.md`（置顶战绩节） |
| 6 | `cf88c640abdd4a9fd409ecac18e21e3672470fc4` | `AUDIT_2026-11-25/README.md` + `p23_band_verdict.csv` + `p23_feature_redundancy.csv` |

> 远程历史与本地 git 历史**不是同一条**：每次 connector 推送产生一个独立远程 commit，本地 commit SHA 不出现在远程。核对内容以文件为准，不要用 SHA 对账。

---

## 2. 已推送文件清单

**文档（仓库门面）**

- `README.md` — 顶部「实验战绩（P10–P23，一眼看完）」
- `experiments/README.md` — 14 行判定总表、三条不可比赛道、主基线演化、六类已关闭失败模式
- `experiments/STATUS.md` — 15 张状态卡汇总（与各目录 README 顶部批注同源）
- `experiments/MANIFEST.csv` — 44 条关键证据的机器可读索引

**P23 本体**

- `experiments/P23_peak_deconv/README.md`
- `experiments/P23_peak_deconv/results/P23_B0_FEASIBILITY.md`
- `experiments/P23_peak_deconv/results/p23_band_verdict.csv`
- `experiments/P23_peak_deconv/results/p23_feature_redundancy.csv`
- `experiments/P23_peak_deconv/scripts/p23_deconv.py`
- `experiments/P23_peak_deconv/scripts/p23_figures.py`
- `refine-logs/P23_EXPERIMENT_PLAN.md`
- `refine-logs/P23_EXPERIMENT_TRACKER.md`

**审计**

- `experiments/AUDIT_2026-11-25/README.md`（此前缺失）

---

## 3. 仅本地（可脚本重生成）

| 文件 | 体积 | 不推原因 | 重生成 |
|---|---|---|---|
| `results/p23_sample_features.csv` | 127 KB | 454 样本 × 14 特征，均由峰面积确定性聚合 | `p23_deconv.py --mode features` |
| `results/p23_peak_table.csv` | 31 KB | 10 材料 × 21 峰 × bootstrap 明细 | `p23_deconv.py --mode spectra` |
| `results/p23_peak_library.csv` | 1.6 KB | 峰库定义，与脚本内 `PEAKS` 同源 | 同上 |
| `results/p23_fit_qc.csv` | 3.8 KB | 100 个「材料×区间」RMSE/R² | 同上 |
| `results/p23_frac_area_by_material.csv` | 2.0 KB | 材料 × 峰的相对面积宽表 | 同上 |
| `results/p23_b0_overview.png` | 320 KB | 二进制图，需按脚本重绘 | `p23_figures.py` |
| `logs/p23_run_20261129.log` | 9.4 KB | 运行日志 | 重跑即得 |

三模式 + 制图全程约 7 秒（CPU-only，无 GPU）。

---

## 4. 仍然只在本地的一批

各实验目录 README 顶部新增的 `<!-- STATUS-BLOCK -->` 批注块（P10–P23 共 15 处）本轮**未逐目录覆盖远程**——总体积约 82 KB，且不改变实验内容。远程读者可用 `experiments/STATUS.md` 看到同样 15 条判定与关键数字；逐目录覆盖留待涉及对应目录的下一次提交顺带带上。
