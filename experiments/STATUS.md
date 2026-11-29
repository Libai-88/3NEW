# 全部实验批注（状态卡汇总）

每个实验目录的 `README.md` 顶部都有同样内容的批注块。这里把 15 张状态卡集中一页，方便快速浏览；逐目录版本在 `experiments/<编号>/README.md`。

## AUDIT_2026-11-25

**判定**：✅ 审计通过　|　**是否改变主基线**：不适用

**一句话**：对 P0–P14 的系统审计：GT 溯源、切分泄漏、指标归一化、死代码、范围，27/27 项通过，未发现口径漂移。

**关键数字**：27/27 检查项 pass；不产生新结论，只证明前面各轮的数字可信。

**远程**：已归档

**关键证据**：
- `EXPERIMENT_AUDIT.md` — 审计清单与逐项证据
- `CLAIMS_FROM_RESULTS.md` — 审计结论
- `results/audit_checks.json` — 机器可读的检查结果

---

## P10_ftir_v3

**判定**：❌ 未采纳　|　**是否改变主基线**：不变（v2-fix 183 维）

**一句话**：FTIR8 对 T 的增量 +0.0283，差 0.0017 到预注册门槛；更关键的是 8 个谱带分数可被 base 线性重建（CV R² 0.9405–0.9997），原料谱线性加权这条路到顶。

**关键数字**：T ΔQWK **+0.0283**（门槛 +0.03）；MEK / 水煮无增量；`ftir_epox_epox`、`ftir_silox_add` 在主体系恒定。

**远程**：仅本地完整归档（远程分支只保留 P14 兼容脚本 `p10c_bench.py`）

**关键证据**：
- `results/p10c_bench_delta_vs_fix.csv` — 增量基准：FTIR8 相对 v2-fix 的逐目标 Δ
- `results/ftir_linear_redundancy_v3.csv` — 谱带分数被 base 线性重建的 R²（本实验最重要的负证据）
- `data/spectra/` — 10 条纯原料谱原始 CSV（P23 复用）
- `data/ftir_material_features_v3.csv` — 10 条原料谱的带面积/峰位/总谱深

---

## P11_feature_search

**判定**：❌ 未采纳　|　**是否改变主基线**：不变（v2-fix 183 维）

**一句话**：219 个公式组块 + 语义池，没有任何一组过门槛；手工赋权与公式穷举都不产生新信息。

**关键数字**：最佳 `target3` T **+0.0172**，同时 MEK −0.0050、水煮 −0.0003；0 组块采纳，仅保留 5 维 `C5` 诊断面板。

**远程**：仅本地完整归档

**关键证据**：
- `data/formula_library.csv` — 219 个候选公式的定义
- `data/feature_matrix_p11_c5.csv` — 5 维诊断面板（不入主模型）
- `logs/p11_search_top5.log` — 嵌套搜索的 top5 选择过程

---

## P12_optimization

**判定**：✅ 采纳　|　**是否改变主基线**：决策层配置（T 后由 P14 改为 C=2）

**一句话**：三目标 QWK 全升，是全部实验里唯一一次三项同时通过；改的是模型与决策规则，不是特征。

**关键数字**：T 0.5336（**+0.0093**）、MEK 0.6424（**+0.0130**）、水煮 0.4695（**+0.0251**）；三目标均值 0.5327→**0.5485**，高档 recall 0.6950→0.7427。

**远程**：仅本地完整归档

**关键证据**：
- `results/p12a_cost_anchor_summary.csv` — MEK cost-anchor 偏置（采纳）
- `results/p12b_ensemble_summary.csv` — 模型集成对照
- `results/p12c_prune_summary.csv` — 相关性剪枝 183→113/99，T 掉 0.058（反例）
- `results/P12_优化结论.md` — 最终结论与三目标对照表

---

## P13_feature_opt

**判定**：⚠️ 仅初筛，已被 P14 修订　|　**是否改变主基线**：否

**一句话**：3-seed 初筛给出 T=191、C=1，看着比 base 好；P14 用 10 seeds 复核后 base183 均值更高，最终改为 190 维 + C=2。

**关键数字**：T 0.5685 ± 0.0397（3 seeds，C=1）；**此数字不可再引用**，以 P14 的 0.5707 为准。

**远程**：字典 `feature_dictionary_p13_ftir7.csv` 已在远程；大矩阵仅本地

**关键证据**：
- `results/p13_final_summary.csv` — 初筛三目标最终表（历史值，勿引用）
- `data/feature_matrix_p13_t_ftir8.csv` — 345×192 的 T 特征矩阵——P19–P23 一直沿用这张表作为基座

---

## P14_evidence_chain

**判定**：✅ 当前 T 主基线　|　**是否改变主基线**：**是**（190 维 + nested C）

**一句话**：当前最优 T 证据链：190 维（183 + FTIR7，去掉 `ftir_oh_epox`）、nested C、模型族 / drop-one / 置换 / bootstrap 全套。

**关键数字**：T **0.5707 ± 0.0252**（nested）/ 0.5797（固定 C=2）；三目标均值 **0.5609**（MEK 0.6424、水煮 0.4695）。

**远程**：已归档（`experiment/p14-best` 分支主体）

**关键证据**：
- `results/p14_final_summary.csv` — 三目标最终表（引用这一张）
- `results/p14_t7_nested_summary.csv` — base183 vs FTIR7 的 nested 对照
- `results/p14_t_drop_one_summary.csv` — 逐特征剔除
- `results/p14_t_bootstrap_summary.csv` — bootstrap 置信区间
- `REMOTE_DATA.md` — 远程缺失数据的 SHA256 与补齐路径

---

## P15_feature_robustness

**判定**：⚠️ 有信息但未采纳　|　**是否改变主基线**：否

**一句话**：把 FTIR 子集选择放进外层训练折后不掉点，但 P14 的 190 维只有 14% 的折被选中——说明它不是稳定最优，只是众多等价解之一。

**关键数字**：10-seed nested **0.5717 ± 0.0231**；190 维外层折选中率 **14%**；P15-A 残差化仅 1 seed 探索。

**远程**：汇总表已归档，见 `../P15_P16_REMOTE_ARCHIVE.md`

**关键证据**：
- `results/p15b_full_summary.csv` — 嵌套选择的 10-seed 汇总
- `results/p15b_full_candidate_frequency.csv` — 各候选子集被选中的频次（14% 的出处）

---

## P16_ftir_block_weight

**判定**：⚠️ C1 PASS / C2 FAIL　|　**是否改变主基线**：否

**一句话**：安慰剂对照证明 FTIR8 确实带真实样品信号；但用一个连续块权重替代硬子集选择反而更差，说明信号是真的、调法不对。

**关键数字**：`full8` **0.5668** vs `placebo8` **0.5311**（+0.0357，Holm p=0.0072，C1 PASS）；`core4_w` 0.5715 仅探索；C2 块权重 p=0.1035 FAIL。

**远程**：汇总表已归档，见 `../P15_P16_REMOTE_ARCHIVE.md`

**关键证据**：
- `results/p16_full_summary.csv` — 五臂汇总（base183 / core4_w / ftir8_w / full8 / placebo8）
- `results/p16_full_weight_frequency.csv` — 块权重的折内分布

---

## P17_decision_metrics

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：风险闸门能把 false release 从 21.41% 压到 3.66%，但作业代价几乎不降、高档召回掉 7.9 pp；选择性预测的 QWK 提升是覆盖率换来的。没有免费提升。

**关键数字**：`three_way`：FR 21.41%→**3.66%**，cost 仅 **−0.0372**，C1 FAIL；`selective`：coverage 81.16%、QWK 0.6297，但 high recall **−7.89 pp**，C2 FAIL。

**远程**：已归档（见 `REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/p17_claim_check_full.json` — 两种策略的完整 gate 判定
- `results/P17_实验报告.md` — 中文报告与失败解释

---

## P18_nested_decision_policy

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：把温度校准和阈值选择都放进内层后，指标依然好看，但 10 个种子里只有 3 个过可行性闸门——301 条样本撑不起可部署策略。

**关键数字**：FR **4.65%**、cost **−0.0927**、QWK +0.0331，但 `seed_gate_count` **3/10** → C1 FAIL；50 折中 39 折无可行阈值。

**远程**：已归档（见 `REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/p18_claim_check_full.json` — 嵌套策略的 gate 判定与 seed gate 计数
- `results/p18_calibration_full.csv` — 温度校准曲线

---

## P19_data_layer

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：jitter / SMOTE / 边界加权都在训练折内做，结果全部不到门槛。合成样本替代不了新的 T 测量。

**关键数字**：基线 0.57397；最佳 `jitter25` **+0.0070**、`boundary_w50` **+0.0098**（门槛 +0.020）；63.1% 样本落在 ±1.8 mm 边界带。

**远程**：已归档（见 `REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/p19_claim_check_full.json` — C1/C2 全部臂的判定
- `results/P19_LITERATURE_NOTES.md` — 文献检索与增强方法取舍

---

## P20_aux_target_transfer

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：用 MEK 和水煮标签做训练期辅助目标，三个真实辅助臂全部低于基线；辅助概率与 shuffle 的差异只有 +0.0093，不显著。

**关键数字**：`aux_mek4` **−0.0038**、`aux_water3` **−0.0067**、`aux_both` **−0.0146**；`aux_both` vs shuffle **+0.0093**（6/10，p=0.156）。

**远程**：已归档（见 `REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/p20_claim_check_full.json` — C1–C4 的完整判定与 specificity 对照

---

## P21_role_feature_prior

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：角色先验看似赢过质量剂量先验（+0.0228），但那是分组归一化放大小组的假象——去掉归一化后直接对照只差 +0.0012（p=0.812）；两者都比主基线低约 0.06。log / 两段 / 交互构造同样没救回来。

**关键数字**：`full8` 0.570181；`role_prior` **0.510304**（**−0.059878**，0/20 胜）；`mass_prior` 0.487546；`full8_gn_base` 0.507677；直接对照 `role−mass` **+0.001243**（p=0.812）。C1–C4 全 FAIL，审计 27/27。

**远程**：已归档（见 `P21_REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/P21_CLAIMS_FROM_RESULTS.md` — claim 判定与结论
- `results/p21_full_summary.csv` — 各臂 10-seed 汇总
- `results/p21_map_audit.json` — 角色映射审计（原料 → 角色的对应是否可信）

---

## P22_cure_state

**判定**：❌ 证伪　|　**是否改变主基线**：否

**一句话**：2 维固化状态（`cure_drive + cure_margin_eff`）没通过分布内门槛，跨配方直接崩；一个烘烤身份二元指示反而比它高。

**关键数字**：`cure_state − full8_base` **+0.009007**（门槛 +0.010，12/20，Holm p=0.203）；`cure_state_plus_bake − bake_control` **−0.0036**；LOCO **0.4631→0.3279**（−0.1352）；仅 C3 placebo 通过。

**远程**：已归档（7 个 commit，见 `P22_REMOTE_ARCHIVE.md`）

**关键证据**：
- `results/P22_实验报告.md` — 中文报告与失败解释
- `results/P22_CLAIMS_FROM_RESULTS.md` — claim 判定（`claim_supported=false`）
- `results/p22_main_summary.csv` — 六臂 20-seed 汇总
- `results/p22_claim_check.json` — 机器 gate

---

## P23_peak_deconv

**判定**：❌ B0 即证伪（正式实验未跑）　|　**是否改变主基线**：否

**一句话**：分峰在信息上不可能带来增益：样本级谱是原料谱按固含质量加权算出来的，不是测出来的；四个目标官能团带也全部无法用类间对比验证。

**关键数字**：14 个峰特征从 191 维 base 重建 **R² ≥ 0.98978**（0/14 < 0.90）；1012 / 1085 / 1260 / 915 四带**0 通过**；960–1300 窗口重复率 **18.8%**。

**远程**：已归档（目录 + 预注册计划 + tracker + 脚本 + 关键证据）

**关键证据**：
- `results/P23_B0_FEASIBILITY.md` — B0 侦察报告：五条先决事实 + 全部数字
- `results/p23_band_verdict.csv` — 19 个候选谱带的三重门判定
- `results/p23_feature_redundancy.csv` — 14 个峰特征被 base 重建的 R²
- `results/p23_b0_overview.png` — 窗口重复计数与四带对照图（仅本地）

---
