# P23 Experiment Tracker

口径：20 seeds（P19–P22 固定列表）、5 折 `StratifiedGroupKFold` by `formula_id`、ordinal cumulative logistic `C=2.0` / balanced / L2 / `max_iter=3000`。指标以 QWK 为主，配对 Δ 用同 seed 相减。

| Run ID | Milestone | Purpose | System / Variant | Split | Metrics | Priority | Status | Notes |
|--------|-----------|---------|------------------|-------|---------|----------|--------|-------|
| R001 | M0 | 管线自检 | `full8_base` seed 42 | 5 折 | QWK | MUST | TODO | 必须复现 P22 sanity `0.5761275403`，差 < 1e-6 |
| R002 | M0 | 特征对齐 | 191 维列名逐位比对 | — | 列名 diff = 0 | MUST | TODO | 与 P22 `p22_config.json` 的 feature list 对照 |
| R003 | M1 | 正式 B0 谱带判定 | 10 谱 × 19 带，三重门 | 无标签 | \|corr\|、bootstrap rel-CI、类间 margin、RMSE | MUST | DONE（pilot） | 侦察版已跑通：7 RESOLVED / 2 WEAK / 10 DROP / 2 NUISANCE；正式版需补「FWHM 分材料校准」与「类内极差」两项 |
| R004 | M2 | 基线复现 | `full8_base` | 20 seeds × 5 折 | QWK, MAE, HR, FR | MUST | TODO | 目标 `0.5701811605 ± 0.02452260762` |
| R005 | M3 | 主替换臂 | `peak9_base`（192 维） | 同上 | 同上 + 配对 ΔQWK | MUST | TODO | G1：Δ ≥ −0.005，90% CI 下界 ≥ −0.010 |
| R006 | M3 | 比值臂 | `peak9_ratio_base`（192 维） | 同上 | 同上 | MUST | TODO | 8 峰面积 + `pkr_ohfree_ohhb` |
| R007 | M3 | 双计窗口删除 | `drop2_base`（189 维） | 同上 | 同上 | MUST | TODO | 去掉 `ftir_meoh_phen` + `ftir_coc_all` |
| R008 | M3 | 归属无关对照 | `bin9_base`（192 维） | 同上 | ΔQWK(peak9 − bin9) | MUST | TODO | 双侧判定：\|Δ\| < 0.005 → 归属无预测价值 |
| R009 | M4 | 置换安慰剂 | `peak9_shuffle` | 同上 | QWK | MUST | TODO | 期望落到 0.30–0.38 |
| R010 | M4 | 确定性审计 | 24 项清单 | — | pass/fail | MUST | TODO | GT 溯源、切分泄漏、指标归一化、死代码、范围 |
| R011 | M4 | claim + 报告 | `P23_CLAIMS_FROM_RESULTS.md` | — | — | MUST | TODO | reviewer 不可用 → `REVIEW_UNAVAILABLE`，不自判 acquit |
| R012 | M4 | 冗余界归档 | 8 `ftir_*` ← 52 `frac_*` 重建 R² | 5 折 | R² 表 | MUST | DONE（pilot） | 0.848–0.9998，见 `results/P23_B0_FEASIBILITY.md` |
| R013 | M4 | 远程归档 | GitHub `experiments/P23_peak_deconv/` | — | — | NICE | DONE | 已走 connector 归档；本地 git push 不可用 |

## Stop / Go 决策记录

| Gate | 条件 | 状态 | 结论 |
|---|---|---|---|
| G0 | R003 中 ≥ 6/19 带通过，且 4 个目标带中 ≥1 个通过 | **FAIL（pilot）** | 4 个目标带 0 通过 → 按预注册，P23 主结论转为否定式；B2–B5 仅在"通用带替换"意义上仍值得跑 |
| G1 | `peak9_base − full8_base` ΔQWK ≥ −0.005 且 CI 下界 ≥ −0.010 | 未测 | — |
| G2 | \|peak9 − bin9\| ≥ 0.005 才算归属有价值 | 未测 | — |
