# Stage 0 成果盘点表（Evidence Inventory Template, v2.0）

> **用途**：在让任何智能体动笔撰写 SCI 论文之前，**先填完本表**。
> 凡是本表中标注为 `UNKNOWN / UNRECORDED / MISSING` 的项，撰写代理**严禁编造、估算或含糊宣称**，必须明确留空或作为 Limitations / Future Work 记录。
>
> **v2.0 新增强制字段**（每个进入摘要/正文/表/图/结论的数字都必须可追溯）：
> - `source_type`：`REAL_LOG` = 来自本研究真实训练/评估日志或实测记录；`SYNTHETIC_DEMO` = 仅用于演示/管线测试的合成或占位数据（**不得**作为实证结果写入稿件）；未记录写 `UNRECORDED`。
> - `numbers.json` 规范 ID：所有数字的唯一台账键（如 `main_methods_success_rate_pct`），正文/图表只引用 ID，不另行重算或重舍入。
> - `sample_unit`：统计单元是**训练种子（training seed）**还是**评估回合（eval episode）**——跨方法比较的重复单位必须是训练种子，回合级数据只能共享同一策略，不能当作独立重复。
> - `denominator`：每个比率的**分母**（如 8 seeds、200 episodes/seed、timed calls、control ticks）。
> - `metric_definition`：可执行的指标定义（特别是**回合二元成功（episode binary success）的判定粒度**：全回合逐 tick 达标 vs 末端时刻达标 vs 阈值持续时长）。
> - 缺失项统一登记到 `EXPERIMENT_DATA_REQUESTS.md` 的 `REQ-XX`，本表只引用编号，不写“大概/待补”。

---

## 1. 任务与核心定位

- **目标期刊与文章类型**：`[如 AST Regular / TAC Full / JGCD Full / EAAI / TNNLS]`
- **是否由会议论文扩展**：`[否 / 是：会议名、年份、引文、实质新增比例（须引用目标期刊 Guide for Authors 的扩展规则）]`
- **盲审模式**：`[单盲 / 双盲（需核对目标刊当次官网）]`
- **研究对象与工程痛点（1–2 句）**：`[用具体工程指标描述，不用形容词口号]`
- **核心研究问题（1 句）**：`[...]`
- **核心方法名称与简称**：`[Full Name (ACRONYM)]`
- **方法贡献 vs. 应用贡献**（EAAI 必需区分）：
  - 方法贡献：`[...]`
  - 工程/领域应用贡献：`[...]`
- **本文明确不主张的事项（Anti-Overclaim 边界）**：
  - `[例：不主张计算耗时/机载算力节省（未做延迟与 FLOP 测量）]`
  - `[例：不主张端到端神经网络收敛或 Lyapunov 稳定性]`
  - `[例：不主张跨对手/连续动作泛化]`

---

## 2. 仿真 / 实验环境与可复现资产

| 字段 | 填写内容（未知填 `UNRECORDED`） |
|---|---|
| **数据来源类型 `source_type`** | `[REAL_LOG / SYNTHETIC_DEMO / MIXED（逐项说明）/ UNRECORDED]` |
| 仿真器 / 物理模型与版本 | `[如 JSBSim 1.1.6 / 6-DOF missile / Gazebo / FlightGear]` |
| 编程语言与关键库版本 | `[如 Python 3.7, PyTorch 1.12.1, Gym 0.21.0]` |
| 硬件环境（GPU/CPU/RAM） | `[如 NVIDIA RTX 4090 训练；Intel Core i7-13700K 单线程评估]` |
| 决策间隔 `Δt` / 最大步长 `T` | `[如 0.2 s (5 Hz), T = 3500 (700 s)]` |
| 观测空间 / 动作空间维数 | `[如 dim(o)=43, discrete \|A\|=10]` |
| 传感器噪声与刷新率 | `[如 AESA 5 Hz, AWACS 0.033 Hz, 15% range err]` |
| 对手 / 扰动模型与随机化分布 | `[固定规则对手 / 初始航向 ±25° / 独立评估集是否同分布]` |
| **训练种子数 `n_seeds`** | `[如 n=5，列出种子 ID 范围，如 101–105]` |
| **每种子评估回合数 `n_episodes`** | `[如 200 episodes/seed]` |
| **统计单元 `sample_unit`** | `[training_seed（跨方法推断的独立重复单位） / eval_episode（仅限同策略内诊断）]` |
| 总步数预算（训练/评估） | `[如 [TRAINING_BUDGET] env steps; [TRAINING_BUDGET] / 5 seeds]` |
| 评估协议（频率、聚合窗口） | `[如每 2 iter 评估，取末 50 checkpoint 均值]` |
| 统计置信区间口径与裁剪说明 | `[如 95% Student-t CI（df = n_seeds - 1）/ 1000-resample seed bootstrap；原始越界值保留在表注，图内裁剪到 [0, 100]%]` |
| 开源仓库 URL（双盲需匿名化） | `[https://...]` |
| 训练 / 部署预算差异 | `[如匹配部署查询率 0.052；总训练查询量未匹配，含冷启动与审计]` |
| 缺失项登记入口 | `EXPERIMENT_DATA_REQUESTS.md`（见第 6 节） |

---

## 3. 指标口径登记表（Metric Definitions — 写任何数字之前先填这张表）

> **为什么必须单独登记**：同一“成功率”在全回合逐 tick 判定、末端判定、或“连续 N 步达标”下数值完全不同；同一“触发率”在不同分母（全部控制 tick vs 可触发 tick）下也不同。**定义不清的数字一律不得进入稿件。**

| 指标名（稿件用名） | `numbers.json` 规范 ID | `metric_definition`（可执行定义，含粒度/阈值/边界） | `sample_unit` | `denominator`（分母） | `source_type` | 聚合与区间方法 | 缺失/待澄清 |
|---|---|---|---|---|---|---|---|
| 回合成功率 Success rate (%) | `[如 main_methods_success_rate_pct]` | `[例：episode binary success = 1 当且仅当回合内每个控制 tick 均满足 \|\|e_k\|\| ≤ r 且未发生饱和重置；seed score = 200 个回合成功的均值；Success rate = 各 seed score 的均值]` | `[training_seed]` | `[8 training seeds × 200 eval episodes/seed；先按回合平均得 seed score，再对 seed 等权平均]` | `[REAL_LOG / SYNTHETIC_DEMO]` | `[mean ± sample SD；95% Student-t CI；IQM；seed bootstrap 10,000 次]` | `[无 / REQ-XX]` |
| 触发率 Trigger rate (%) | `[如 main_methods_trigger_rate_pct]` | `[例：被触发更新（gate 输出 1）的控制 tick 数 ÷ 该回合全部控制 tick 数；周期基线按调度器实际请求次数计]` | `[training_seed]` | `[全部控制 tick（明确是否含预热/重置步）]` | `[REAL_LOG / SYNTHETIC_DEMO]` | `[同上]` | `[无 / REQ-XX]` |
| 指向误差 RMSE (deg) | `[如 main_methods_pointing_rmse_deg]` | `[例：先对一个回合内所有 tick 求 \|\|e_k\|\|_2 的 RMS，再按回合平均得 seed score]` | `[training_seed]` | `[每 seed 200 回合；每回合 T 个 tick]` | `[REAL_LOG / SYNTHETIC_DEMO]` | `[同上]` | `[无 / REQ-XX]` |
| 饱和事件数 (events/ep) | `[如 main_methods_rw_saturation_events_per_ep]` | `[例：单回合内任一执行器触发饱和/重置的离散事件计数；同一 tick 多执行器同时饱和计 1 次还是多次须写明]` | `[training_seed]` | `[每 seed 200 回合]` | `[REAL_LOG / SYNTHETIC_DEMO]` | `[同上]` | `[无 / REQ-XX]` |
| 单步耗时 (ms) | `[如 latency_desktop_step_p50_ms]` | `[例：完整控制 tick 耗时（含 gate + 推理 + 求解器）；p50/p95/p99 为 5000 次计时调用的分位数]` | `[timed_call（单机 profile，不构成跨 seed 重复）]` | `[5000 timed calls；200 次预热丢弃；batch=1]` | `[REAL_LOG / SYNTHETIC_DEMO]` | `[分位数；不给 seed CI 或明确标注为单机 profile]` | `[机载硬件未测 → REQ-XX]` |
| `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |

**口径铁律**：
- 回合二元成功必须写清“全回合逐 tick 达标 / 末端时刻达标 / 连续 N tick 达标”中的哪一种；未记录判定规则时 `metric_definition = UNRECORDED`，并登记 `REQ-XX`（**不得**在正文里猜测“大概按平均奖励阈值判定”）。
- **跨方法比较的 `sample_unit` 必须是 `training_seed`**；把 `eval_episode` 当独立样本会人为缩小 CI。
- 训练预算、评估回合数或查询率不匹配时，必须在 `denominator` 和备注中写明，并在表中用 `†` 标注截断/不匹配。

---

## 4. 实验结果唯一数据源（Single Source of Truth：`numbers.json` 台账）

> 所有摘要、引言头条、正文、表格、图注和结论里的数字必须回溯至 `numbers.json` 的规范 ID，**严禁跨节使用不同舍入精度**，也严禁在正文里用未登记 ID 的中间计算值。

| `numbers.json` ID | 方法 / 条件 | `source_type` | 训练完成步数 | 均值 | ±95% CI（原始） | 裁剪后 CI（仅图用） | `sample_unit` / `n` | `denominator` | 备注（截断 † / 公平性差异 / 区间重叠） |
|---|---|---|---:|---:|---:|---:|---|---|---|
| `[main_methods_success_rate_pct]` | `[Proposed]` | `[REAL_LOG]` | `[TRAINING_BUDGET]` | `[MEAN_VALUE]` | `[RAW_95CI]` | `[CLIPPED_95CI]` | `[training_seed, n=5]` | `[SEED_AND_EPISODE_DENOMINATOR]` | `[完整运行]` |
| `[...]` | `[Random/Matched Control]` | `[REAL_LOG]` | `[TRAINING_BUDGET]` | `[CONTROL_MEAN]` | `[CONTROL_RAW_95CI]` | `[CONTROL_CLIPPED_95CI]` | `[training_seed, n=5]` | `[SEED_AND_EPISODE_DENOMINATOR]` | `[仅匹配部署率]` |
| `[...]` | `[Baseline A]` | `[REAL_LOG]` | `[TRUNCATED_BUDGET]*` | `[BASELINE_MEAN]` | `[BASELINE_RAW_95CI]` | `[...]` | `[training_seed, n=5]` | `[SEED_AND_EPISODE_DENOMINATOR]` | `[提前截断，须标 †]` |
| `[...]` | `[Demo/Placeholder]` | `[SYNTHETIC_DEMO]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[仅管线演示，禁止写入稿件]` |

- **`numbers.json` 路径**：`[如 draft_workspace/numbers.json / submission/numbers.json]`；每个 ID 必须含 `source`（原始日志/CSV 路径）、`unit`、`n`、`status`。
- **已验证的关键差值（精确减法）**：`[如 PROPOSED_MEAN - CONTROL_MEAN = DELTA_PP]`
- **存在 95% CI 重叠的对比组（禁止写“显著优于”）**：`[列出所有重叠对]`
- **消融实验清单**：`[变体名、唯一改动项、预算是否重校准、结果与 CI、numbers.json ID]`
- **机制/可靠性诊断数据**：`[留出集回合数、总转移步数、平均步长 = total/episodes、bootstrap 层级、MAE/RMSE/ρ、numbers.json ID]`
- **定性案例研究素材**：`[是否来自独立回合、时长、禁止做因果/统计宣称]`
- **允许进入 Introduction 的头条数字（最多 1–2 组）**：`[例如：在登记的查询率下，PROPOSED_MEAN 与 MATCHED_CONTROL_MEAN 的差值；并给出 numbers.json ID]`

---

## 5. 理论与证明盘点

| 编号 | 类型 | 一句话结论 | 依赖假设 | 证明位置 | 理论—实现差距（必写） |
|---|---|---|---|---|---|
| `Lemma 1` | Lemma | `[...]` | `[A1]` | `[Appendix A.1]` | `[...]` |
| `Theorem 1` | Theorem | `[...]` | `[A1, A2]` | `[Appendix A.2]` | `[如：有限步近似 vs. 无穷维精确算子]` |

- **是否证明了 Lyapunov 稳定性 / 闭环收敛 / 神经网络端到端收敛？**：`[否 / 是（列出具体定理号）]`

---

## 6. 图表、缺失数据请求与文献盘点

### 6.1 图表台账

| 编号 | 文件名 | `numbers.json` ID / 数据来源 | `source_type` | 类型（line/combo/halftone） | 物理宽度（MediaBox 核对） | 分辨率/矢量 | 说明是否与正文严格对应 |
|---|---|---|---|---|---|---|---|
| `Fig. 1` | `[...]` | `[...]` | `[REAL_LOG]` | `[line/vector]` | `[90 / 140 / 190 mm]` | `[PDF / 1000 dpi]` | `[ ]` |
| `Table 1` | `[...]` | `[...]` | `[...]` | — | `[table*]` | — | `[ ]` |

### 6.2 缺失数据/实验请求（跨引用 `EXPERIMENT_DATA_REQUESTS.md`）

> 任何 `UNRECORDED / MISSING` 的指标或对照组都必须在此登记需求编号；详细卡片（审稿人攻击点、建议设置、目标落点、`\datareq` 片段、工作量估计、退路措辞）写入 `examples/experiment_data_requests_template.md`（项目内通常为 `EXPERIMENT_DATA_REQUESTS.md`）。

| 需求编号 | 缺失项 | 影响的数字 ID / 声称 | 优先级（P0/P1/P2） | 退路措辞（若无法补做） |
|---|---|---|---|---|
| `[REQ-01]` | `[如 episode binary success 判定规则 / 机载硬件耗时 / 显存峰值]` | `[numbers.json ID 或 Section/Table]` | `[P0 / P1 / P2]` | `[限定为未测项并写入 Limitations；不得估算]` |

### 6.3 核心必引参考文献分组

（确认每一篇都经 `verify_citations.py` + 人工核验真实存在且支持句意！）

- 领域背景（3–6 篇）：`[...]`
- 目标期刊近 2–3 年相关文献（2–4 篇）：`[...]`
- 直接对比基线（每基线 1 篇原始出处）：`[...]`
- 理论工具原始文献（如 Bellman / Robbins-Monro / PDL / rliable）：`[...]`
