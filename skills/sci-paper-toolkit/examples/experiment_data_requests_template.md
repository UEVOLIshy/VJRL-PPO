# 实验数据与补充实验请求清单（Experiment Data Requests Template, v2.0）

> **配套文件**：`examples/evidence_inventory_template.md`（缺失项登记在此处的 `REQ-XX` 并被其交叉引用）；`examples/latex_blocks.tex`（`\datareq{REQ-XX}{...}` 宏）。
> **用途**：把“审稿人一定会问但我们现在没有的数据/实验”变成**可排序、可执行、可引用**的请求清单，而不是在稿件里含糊带过或编造数字。
>
> **铁律**：
> 1. 任何 `UNRECORDED / MISSING` 的指标、对照组或硬件测量，都必须有一个 `REQ-XX` 编号。
> 2. 请求未完成前，稿件相应位置用 `\datareq{REQ-XX}{...}` 占位（draft 模式可见框；提交前改 `\draftmodefalse` 并确保已替换为真实数据或退路措辞）。
> 3. 优先级为 `P0` 的请求未关闭前，**不得定稿**包含该数据的标题/摘要/引言头条/主表结论；若决定不做，必须把状态改为 `ACCEPTED_FALLBACK` 并把退路措辞落实为 Limitations / 范围限定句。
> 4. 每个已完成请求必须回填 `numbers.json` 规范 ID（或日志/报告路径）与 `source_type`（`REAL_LOG` vs `SYNTHETIC_DEMO`）；`SYNTHETIC_DEMO` 数据不得作为实证结果。

---

## 1. 优先级定义

| 优先级 | 定义 | 典型触发条件 | 不做的后果 |
|---|---|---|---|
| **P0 — Must-Add** | 支撑核心声称（标题/摘要/引言头条/主表）或封堵致命审稿攻击所必需 | 核心指标定义缺失；主结论缺关键基线/消融；统计单元或分母错误；公平性预算未匹配 | 审稿人可据此拒稿/大修；主结论不成立或不可信 |
| **P1 — Strongly Recommended** | 封堵高概率 major-revision 意见、显著增强可信度，但不改变主结论成立与否 | 次要指标缺失；OOD/鲁棒性只测了一个水平；未报告方差/区间细节；机载/边缘硬件未测 | 大概率被要求补实验（大修） |
| **P2 — Nice-to-Have** | 锦上添花、回复 minor revision 或 Future Work 的加分项 | 额外数据集、更多种子、可视化案例、额外消融组合 | 影响有限，可作为 Limitations / Future Work 坦诚列出 |

---

## 2. 请求总表（Master Table）

> 状态取值：`OPEN` → `IN_PROGRESS` → `CLOSED`（已回填 `numbers.json`）/ `ACCEPTED_FALLBACK`（决定不做，退路措辞已写入正文）。  
> `\datareq` 列只写编号与一句话；完整片段见下方卡片。

| ID | 优先级 | 缺失项 / Gap | 封堵的审稿人攻击 | 目标位置（Section / Table / Figure） | 稿件内 `\datareq` | 预计工作量 | 无法完成时的退路 | 状态 |
|---|---|---|---|---|---|---|---|---|
| `REQ-01` | `P0` | `[如：回合二元成功的判定规则/判定粒度未记录]` | `[如："你的 success 到底按什么判定？全回合逐 tick 还是末端？不可复现。"]` | `[§4.1 / Table 1 / numbers.json: <ID>]` | `\datareq{REQ-01}{...}` | `[如：0.5 人日查日志+0.5 人日重算]` | `[如：改为报告连续指标 RMSE，并将 success 移出标题/摘要]` | `OPEN` |
| `REQ-02` | `P0` | `[如：主对比缺少同查询率基线 / 预算匹配说明]` | `[如："收益只是查询更多带来的，不是时机决策带来的。"]` | `[§4.2 / Table 1 / Fig. 1]` | `\datareq{REQ-02}{...}` | `[如：5 seeds × 90M steps，约 X GPU-h]` | `[如：删除因果措辞，明确"仅在某查询率下比较"]` | `OPEN` |
| `REQ-03` | `P1` | `[如：目标硬件（机载/边缘）耗时未测]` | `[如："桌面 CPU 结果不能说明机载可部署性。"]` | `[§4.5 / Table 3 / Limitations]` | `\datareq{REQ-03}{...}` | `[如：2 人日移植 + 1 周硬件测试]` | `[如："Timing covers desktop hardware only; flight-microcontroller latency remains unmeasured."]` | `OPEN` |
| `REQ-04` | `P1` | `[如：仅测单一扰动幅度，缺 OOD 多水平]` | `[如："OOD 只测一个点，无法说明鲁棒性趋势。"]` | `[§4.4 / Table 2 / Fig. 3]` | `\datareq{REQ-04}{...}` | `[如：2 水平 × 8 seeds，约 Y GPU-h]` | `[如：明确"只评估了单一幅度的分布偏移，不主张趋势"]` | `OPEN` |
| `REQ-05` | `P2` | `[如：额外 3 个随机种子以收窄 CI]` | `[如："8 个种子置信区间太宽，结论不稳。"]` | `[Table 1 / Fig. 1]` | `\datareq{REQ-05}{...}` | `[如：3 seeds × 90M steps，约 Z GPU-h]` | `[如：保持 8 seeds 并如实报告 CI 宽度与功效限制]` | `OPEN` |

---

## 3. 请求详情卡片（Detail Cards）

> 每个 `REQ-XX` 一张卡片。卡片信息必须足以让一个**未参与讨论的执行者**独立完成实验并把结果回填 `numbers.json`。

### 卡片模板（复制使用）

```markdown
### REQ-XX — [简短标题]

- **优先级**：P0 Must-Add / P1 Strongly Recommended / P2 Nice-to-Have
- **状态**：OPEN / IN_PROGRESS / CLOSED / ACCEPTED_FALLBACK
- **负责人 / 请求日期**：[name / YYYY-MM-DD]

**1. Gap（当前缺什么）**
- 现状：[已有数据/文件/日志路径；为什么不够]
- 关联 `numbers.json` ID：[现有 ID 或 "无（待新建：<拟用 ID>）"]
- 关联 `evidence_inventory` 字段：[如 `metric_definition` / `denominator` / `sample_unit`]

**2. 封堵的审稿人攻击（Reviewer Attack Closed）**
- 攻击（模拟审稿人原话）："[...]"
- 受威胁的声称：[标题 / 摘要句 / 主表结论 / 定理适用性]
- 关闭判据：[做到什么程度这条攻击就不成立]

**3. 拟议设置与指标（Proposed Setup & Metrics）**
- 实验/数据来源：[仿真器或数据版本；REAL_LOG 原始日志路径]
- 对比对象 / 对照组：[...]
- **种子数（seeds）**：`[n = ?；种子 ID 范围]`；每 seed 评估回合数：`[?]`
- **预算匹配**：`[训练步数 / 查询率 / wall-clock / 是否与主方法匹配；不匹配时如何标注 †]`
- **硬件**：`[GPU/CPU 型号、线程数、batch、精度、预热与计时次数]`
- 指标与口径：`[指标名；metric_definition（含粒度）；sample_unit（training_seed / eval_episode）；denominator]`
- 统计方法：`[mean ± SD；95% Student-t CI（df = seeds-1）；bootstrap；图形裁剪规则]`
- 产出：`[写入 numbers.json 的 ID；表/图 label；日志与脚本路径]`
- 验收标准：`[如：8 seeds 完成；0 失败运行；CI 与原始数据可复算]`

**4. 目标落点（Target Slot）**
- 章节：`[§4.x]`；表：`[Table N / label]`；图：`[Fig. N / label]`；摘要/引言是否引用：`[是/否；若引用必须来自 numbers.json]`

**5. 稿件内 `\datareq` 片段（In-Paper Snippet）**

```latex
\datareq{REQ-XX}{One-sentence description of the missing data/experiment and
which table/figure/claim depends on it.}
```

**6. 工作量估计（Effort Estimate）**
- 工程/数据整理：`[人日]`；计算资源：`[GPU-h / CPU-h / 存储]`；墙钟周期：`[天/周]`；风险与依赖：`[...]`

**7. 无法完成时的退路措辞（Fallback Wording if Unavailable）**
- 正文 / Limitations 精确措辞（不夸大、不虚构）：
  > "[Exact sentence, e.g., 'Latency on the flight microcontroller was not measured; all timing results apply to the desktop profile described in Section 4.5.']"
- 需要同步删除/弱化的声称：`[如：摘要中删除 "real-time onboard"；标题删除 "onboard"]`
- 状态改为 `ACCEPTED_FALLBACK` 的批准人/日期：`[...]`

**8. 关闭记录（Closing Evidence）**
- 完成日期：`[YYYY-MM-DD]`；`numbers.json` ID：`[...]`；`source_type`：`REAL_LOG / SYNTHETIC_DEMO`
- 日志/脚本/报告：[路径]；复核人：`[...]`
```

---

### 示例卡片 1（P0）：REQ-01 — 补全回合二元成功（episode binary success）的判定规则与重算

- **优先级**：P0 Must-Add
- **状态**：OPEN
- **负责人 / 请求日期**：`[实验负责人 / 2026-01-10]`

**1. Gap（当前缺什么）**
- 现状：评估脚本保存了每回合的成功标志与分数，但代码/配置中未写明判定规则（全回合逐 tick 达标 vs 末端时刻达标 vs 连续 N tick 达标），也无 `metric_definition` 文件；`numbers.json` 中 `main_methods_success_rate_pct` 的 `source` 只指向聚合后的 `seed_results.json`。
- 关联 `numbers.json` ID：`main_methods_success_rate_pct`（定义待补）
- 关联 `evidence_inventory` 字段：`metric_definition`、`sample_unit`、`denominator`

**2. 封堵的审稿人攻击（Reviewer Attack Closed）**
- 攻击：`"Success rate is reported without an operational definition; a single late-episode spike could flip success, so the numbers are not reproducible."`
- 受威胁的声称：摘要与 Table 1 的 headline success；以及与基线“显著优于”的任何隐含解读。
- 关闭判据：在原始评估日志上重新实现并核对判定规则，给出可执行定义；确认所有方法使用同一判定规则；在 `numbers.json` 记录定义与分母。

**3. 拟议设置与指标（Proposed Setup & Metrics）**
- 实验/数据来源：现有 `REAL_LOG` 评估日志回放（无需重新训练）；确认日志包含逐 tick 误差与重置标志。
- 对比对象 / 对照组：不新增训练；只重算已报告的 5 个配置 × 8 seeds × 200 episodes。
- **种子数（seeds）**：`n = 8`（`101–108`）；每 seed 评估回合数：`200`
- **预算匹配**：不适用（复用现有评估日志）；若个别 seed 缺逐 tick 日志，该项升级为需重跑评估并标 `†`。
- **硬件**：不适用（离线重算，CPU 即可）
- 指标与口径：`episode binary success = 1 iff [EXACT RULE e.g., every control tick satisfies ||e_k|| ≤ r and no saturation reset]; seed score = mean over 200 episodes; success rate = mean over 8 seeds`；`sample_unit = training_seed`；`denominator = 8 seeds × 200 episodes/seed`
- 统计方法：沿用 `mean ± SD`、95% Student-t CI（df=7）、IQM、seed bootstrap 10,000 次；表格保留 raw CI，图内裁剪到 [0,100]%。
- 产出：更新 `numbers.json:main_methods_success_rate_pct`（含 `definition` 字段与新 `source` 路径）；如数值变化，同步更新 Table 1 与 Abstract。
- 验收标准：重算结果与原表一致（或记录差异原因）；`metric_definition` 写入 `evidence_inventory` 与 `numbers.json`；`REQ-01` 关闭。

**4. 目标落点（Target Slot）**
- 章节：`§4.1 Evaluation protocol`；表：`Table 1 (tab:main_results)`；图：`Fig. 1`；摘要/引言：若数值变化必须同步。

**5. 稿件内 `\datareq` 片段（In-Paper Snippet）**

```latex
\datareq{REQ-01}{Episode binary success definition must be confirmed from the
raw evaluation logs and recorded in numbers.json (ID: main_methods_success_rate_pct).}
```

**6. 工作量估计（Effort Estimate）**
- 工程/数据整理：`1 人日`；计算资源：`可忽略`；墙钟周期：`1 天`；风险与依赖：依赖原始逐 tick 日志仍在归档目录中。

**7. 无法完成时的退路措辞（Fallback Wording if Unavailable）**
- 正文 / Limitations 精确措辞：
  > "The episode-level acceptance rule could not be recovered from the archived logs; we therefore report continuous tracking metrics and seed-level scores as recorded, and do not interpret success as a certified binary criterion."
- 需要同步删除/弱化的声称：摘要与标题中的 `success` 相关因果/最优措辞；Table 1 该列标注为 recorded score。
- 状态改为 `ACCEPTED_FALLBACK` 的批准人/日期：`[通讯作者 / YYYY-MM-DD]`

**8. 关闭记录（Closing Evidence）**
- 完成日期：`[待填]`；`numbers.json` ID：`main_methods_success_rate_pct`；`source_type`：`REAL_LOG`
- 日志/脚本/报告：`[待填]`；复核人：`[待填]`

---

### 示例卡片 2（P1）：REQ-03 — 边缘/机载硬件耗时测量

- **优先级**：P1 Strongly Recommended
- **状态**：OPEN
- **负责人 / 请求日期**：`[系统负责人 / 2026-01-10]`

**1. Gap（当前缺什么）**
- 现状：仅有桌面 CPU 单线程 profile（p50/p95/p99），无目标嵌入式板卡的耗时与内存数据；`evidence_inventory` 中 `source_type` 该行记为 `REAL_LOG`（桌面），硬件字段缺目标平台。
- 关联 `numbers.json` ID：`latency_desktop_step_p50_ms`（新增：`latency_edge_step_p50_ms` 等）
- 关联 `evidence_inventory` 字段：硬件环境、`sample_unit`、`denominator`

**2. 封堵的审稿人攻击（Reviewer Attack Closed）**
- 攻击：`"Desktop timing says nothing about deployability on an embedded flight processor."`
- 受威胁的声称：摘要/结论中的计算收益表述（如 "reduces computational load"）；不涉及定理部分。
- 关闭判据：在与目标平台同级的板卡上给出完整决策+跟踪更新的耗时分布，或明确声明未测并限制表述范围。

**3. 拟议设置与指标（Proposed Setup & Metrics）**
- 实验/数据来源：`REAL_LOG`（新采集）；固定已训练策略 checkpoint，与桌面 profile 同一测试轨迹集合。
- 对比对象 / 对照组：Always-Query 基线、Proposed、Random-Matched 基线（同 checkpoint 与同批输入）。
- **种子数（seeds）**：不适用（单机 profile，非跨 seed 推断）；使用 `n = 5` 个已训练 seed 的 checkpoint 各测一次以覆盖策略差异。
- **预算匹配**：与桌面 profile 使用相同输入序列与相同预热/计时次数（如 200 warmup + 5000 timed calls），batch=1，FP32 / INT8 需分别注明。
- **硬件**：`[目标板卡型号 / CPU 核数 / 内存 / 频率 / 编译器与 flags / 是否使用加速器]`
- 指标与口径：完整控制 tick 耗时 p50/p95/p99（ms，含 gate 推理 + 求解器 + 接口开销）；`sample_unit = timed_call`；`denominator = 5000 timed calls × 5 checkpoints`；同时记录峰值内存。
- 统计方法：分位数（p50/p95/p99）；报 checkpoint 间范围，不伪装成 seed 置信区间。
- 产出：`numbers.json` 新 ID；`Table 3 Panel C`；Limitations 删除"未测硬件"句。
- 验收标准：计时脚本、输入轨迹与硬件配置入库；数值可由原始计时日志复算。

**4. 目标落点（Target Slot）**
- 章节：`§4.5 Computational accounting`、`Limitations`；表：`Table 3 (tab:computational)`；图：`Fig. 2(b)`；摘要：仅在完成后才可提及硬件平台。

**5. 稿件内 `\datareq` 片段（In-Paper Snippet）**

```latex
\datareq{REQ-03}{Edge-hardware timing is unmeasured; Table 3 currently reports
desktop CPU percentiles only. Plug in p50/p95/p99 and peak memory from the target
board once REQ-03 is closed, or keep the desktop-only scope statement.}
```

**6. 工作量估计（Effort Estimate）**
- 工程/数据整理：`2 人日`（模型导出+板卡部署）；计算资源：目标板卡 1 块；墙钟周期：`5–7 天`；风险与依赖：需要板卡可用与模型算子兼容（求解器需支持目标架构）。

**7. 无法完成时的退路措辞（Fallback Wording if Unavailable）**
- 正文 / Limitations 精确措辞：
  > "All timing measurements were collected on the desktop profile described in Section 4.5; elapsed-time behavior on the embedded flight processor was not measured, and the reported computational savings should not be extrapolated to that platform."
- 需要同步删除/弱化的声称：摘要与结论中任何 "onboard / real-time / flight-ready" 表述；`\datareq{REQ-03}` 替换为上述范围限定句。
- 状态改为 `ACCEPTED_FALLBACK` 的批准人/日期：`[通讯作者 / YYYY-MM-DD]`

**8. 关闭记录（Closing Evidence）**
- 完成日期：`[待填]`；`numbers.json` ID：`[待填]`；`source_type`：`REAL_LOG`
- 日志/脚本/报告：`[待填]`；复核人：`[待填]`

---

### 示例卡片 3（P2）：REQ-05 — 追加 3 个训练种子（n = 8 → 11）

- **优先级**：P2 Nice-to-Have
- **状态**：OPEN
- **负责人 / 请求日期**：`[实验负责人 / 2026-01-10]`

**1. Gap（当前缺什么）**
- 现状：主表与图基于 8 个训练种子；关键对比的 95% CI 仍较宽，部分消融对比区间重叠，无法区分小效应。
- 关联 `numbers.json` ID：`main_methods_success_rate_pct`、`ablations_success_rate_pct`
- 关联 `evidence_inventory` 字段：`sample_unit`（保持 `training_seed`）、`n_seeds`

**2. 封堵的审稿人攻击（Reviewer Attack Closed）**
- 攻击：`"With only eight seeds, the confidence intervals are too wide to support the ablation conclusions."`
- 受威胁的声称：消融排序（如 "removing projection hurts more than removing hysteresis"）；不影响主方法 vs 基线的明确差距。
- 关闭判据：按同一训练配置与预算追加 seeds，重新计算全部均值/CI/IQM/bootstrap；或如实保留 8 seeds 并说明统计功效限制。

**3. 拟议设置与指标（Proposed Setup & Metrics）**
- 实验/数据来源：`REAL_LOG`（新训练）。
- 对比对象 / 对照组：Full 方法与所有 retrained 消融（保持各自重新校准流程一致）。
- **种子数（seeds）**：新增 `n = 3`（`109–111`），合计 `n = 11`；每 seed 评估回合数：`200`
- **预算匹配**：与现有 runs 相同训练步数（如 90M）与相同评估协议；不得让新种子使用不同预算。
- **硬件**：与现有训练相同 GPU 型号与软件版本；记录总 GPU-h。
- 指标与口径：同主表；`sample_unit = training_seed`；`denominator = 11 seeds × 200 episodes/seed`
- 统计方法：合并 11 seeds 后重算 mean ± SD、95% Student-t CI（df=10）、IQM、bootstrap；所有表/图同步更新。
- 产出：更新 `numbers.json` 所有相关 ID 的 `n` 与区间；更新 Table 1/2 与 Fig. 1。
- 验收标准：新增 3 seeds 完成且无失败运行；新旧 seed 的评估脚本版本一致并有记录。

**4. 目标落点（Target Slot）**
- 章节：`§4.2–4.3`；表：`Table 1 (tab:main_results)`、`Table 2 (tab:ablations)`；图：`Fig. 1`、`Fig. 2(a)`。

**5. 稿件内 `\datareq` 片段（In-Paper Snippet）**

```latex
\datareq{REQ-05}{Three additional training seeds (n = 8 -> 11) are pending to
narrow the seed-level confidence intervals for the ablation comparisons.}
```

**6. 工作量估计（Effort Estimate）**
- 工程/数据整理：`1 人日`；计算资源：`3 seeds × 预算，约 [X] GPU-h`；墙钟周期：`[约 3–5 天]`；风险与依赖：GPU 队列可用性。

**7. 无法完成时的退路措辞（Fallback Wording if Unavailable）**
- 正文 / Limitations 精确措辞：
  > "All comparisons use eight independently trained policies; with this sample size the confidence intervals for some ablation pairs overlap, and we therefore report those differences as unresolved rather than claiming an ordering."
- 需要同步删除/弱化的声称：任何基于消融排序的强断言；保留 "overlap / unresolved" 的如实表述。
- 状态改为 `ACCEPTED_FALLBACK` 的批准人/日期：`[通讯作者 / YYYY-MM-DD]`

**8. 关闭记录（Closing Evidence）**
- 完成日期：`[待填]`；`numbers.json` ID：`[待填]`；`source_type`：`REAL_LOG`
- 日志/脚本/报告：`[待填]`；复核人：`[待填]`

---

## 4. 请求关闭与门禁流程

1. **登记**：发现缺口 → 分配 `REQ-XX` → 在 `evidence_inventory_template.md` 6.2 节引用编号 → 填总表。
2. **排期**：所有 `P0` 必须在定稿标题/摘要/主表前关闭或转为 `ACCEPTED_FALLBACK`。
3. **占位**：稿件中在受影响的段落/表前放置 `\datareq{REQ-XX}{...}`（见 `latex_blocks.tex`）；draft 构建可见，不阻塞编译。
4. **关闭**：实验完成后回填 `numbers.json`（含 `source_type`、`metric_definition`、`sample_unit`、`denominator`、`source` 路径），把状态改为 `CLOSED`，删除对应 `\datareq`。
5. **退路**：若决定不做，状态改为 `ACCEPTED_FALLBACK`，把卡片第 7 节退路措辞写入正文/Limitations，同步删除/弱化受影响的声称；**不得**用估算数字替代。
6. **提交门禁**：`\draftmodefalse` 的干净构建中，稿件内不应再出现任何 `\datareq` 或 `\figplaceholder` 产出；所有 `P0` 状态为 `CLOSED` 或 `ACCEPTED_FALLBACK`。
