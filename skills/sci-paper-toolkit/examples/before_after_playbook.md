# Before → After 改写手册：11 组工程论文实例

> **用途**：把 [00_MASTER_CHARTER.md](../00_MASTER_CHARTER.md) 的铁律与 [01](../01_JOURNAL_STANDARDS_MATRIX.md)–[05](../05_ANTI_AI_STYLE_GUIDE.md) 的规范落到具体句子上。每组实例给出“问题诊断 → Before → After → 改动说明 → 规则归属”，可直接作为改写训练与审稿前自查材料。
>
> **数值与引用边界**：为保持可读性，所有数值、种子数、置信区间、引用 key 与定理编号均为**示例占位**，仅用于展示格式与措辞，不得当作真实结果引用。写入论文时必须替换为 `EVIDENCE_INVENTORY` 与 `numbers.json` 中的真实值；参考文献 key 必须以 `verify_citations.py` 核验后的真实条目替换。
>
> **读法**：先看“问题诊断”，再对照 Before 与 After，最后看“规则归属”回到对应模块。`[待替换]` 表示需要按实际论文填写的内容。

---

## 0. 总览

| # | 位置 | Before 的主要病灶 | After 的关键动作 | 主要规则 |
|---:|---|---|---|---|
| 1 | Abstract | 空泛背景、AI 词堆叠、否定平行、无机制、无数字、无边界 | 五句公式：瓶颈、缺口、方法、理论边界、定量结果 + CI 重叠说明 | 02 §2；05 §2 家族 2/5；铁律 3/9/12 |
| 2 | Introduction | 结果表与行间公式前置、头条数字倾倒、引用墙、“first”声明、超参数 | 七段 CARS；删除公式与结果表；贡献 3–4 条带差异与节号；0–2 头条数字 | 02 §5；audit 引言门禁；铁律 3 |
| 3 | Related Work | 单句 12 个引用、作者-方法流水账、空泛开头 | 主题综合：主题句、代表机制、未解问题、落点句；概念表无数值 | 02 §6；05 家族 5/6/7；铁律 1 |
| 4 | Problem Formulation / Nomenclature | 一符多义、缩写混入 Nomenclature、单位斜体、公式无标点、假设散落 | 符号台账、JGCD Nomenclature、句子化公式、编号假设 A1–A3 | 01 §3；02 §7；03 §1–§3 |
| 5 | Theorem | 定理内塞入“不是启发式”、成对破折号、嵌套反驳括号、缺前提 | 前提外置为 Assumption；定理只留形式结论；解释移入 Remark | 03 §0/§4；05 家族 1/2/4；铁律 5 |
| 6 | Algorithm | 单个 `\State` 写 150 词、训练/部署混杂、无输入输出、注释写论证 | Require/Ensure；原子步骤；循环结构；审计开关显式；部署差异写正文 | 02 §8.4；03 §6.6 |
| 7 | Experiments | “显著优于”“等价”无检验；无 n、无区间方法；忽略 CI 重叠 | 报告 n、方法、差值 CI、检验与效应量；重叠时明确不声称差异 | 04 §2.2–§2.8；铁律 6 |
| 8 | Ablation | “凸显关键作用”“明显退化”无数字；未匹配预算；未重校准阈值 | 单因素、匹配预算、独立校准集、全部变体、CI 与诊断指标、冻结与重训区分 | 04 §3.1；05 §4F |
| 9 | Case Study | 一句四层免责声明、拟人化隐喻、“tactically salient moment” | 一句事实 + 一句边界；种子/回合/选择规则进正文与图注 | 04 §3.3；02 §9.6；05 家族 4/5 |
| 10 | Conclusions | 827 词、7 段、14 个统计量、8 条未来工作、新引文、口号结尾 | 恰好两段、约 210–250 词、1 个带 CI 数字、局限与未来工作对应 | 02 §11；audit 结论门禁；铁律 8 |
| 11 | Appendix Remark | 审稿回复原文贴入附录、嵌套括号、重复段落、记号不一致 | 回复留在回复信；附录只留干净 Remark + 交叉引用 + Gap 编号 | 03 §5；05 家族 4/8；铁律 5/10 |

---

## 1. Abstract：从空话到五句公式

**问题诊断**

- 开头 “In recent years, deep reinforcement learning has achieved remarkable success” 是无信息的领域套话，违反 02 §2.2 的 S1 要求（可验证瓶颈）。
- `delve`、`intricate`、`landscape`、`showcase`、`comprehensive`、`seamlessly`、`revolutionize`、`pivotal` 是已核验的超额风格词（05 §1.1、§15.1）；`sheds light on`、`paving the way` 是推销措辞。
- `not merely a heuristic; rather, it is a principled paradigm shift` 是典型否定平行 + 晋升式口号（05 §2 家族 2）。
- 没有任何数值、种子数、区间、对照基线或成本口径；`superior performance`、`robustness and generalization capability` 不可核验（02 §2.5）。
- 没有说明“没有证明什么”，容易被审稿人把理想化定理误读为实现保证（02 §2.2 S4）。

**Before**

```latex
In recent years, deep reinforcement learning has achieved remarkable success in many
fields. In this paper, we delve into the intricate decision-timing landscape of
a safety-critical control task, showcasing a comprehensive and seamlessly integrated
framework that revolutionizes policy querying. It is important to note that our method
is not merely a heuristic; rather, it is a principled paradigm shift that sheds light on
the pivotal role of ensemble disagreement. Extensive experiments demonstrate that the
proposed method achieves superior performance across a wide range of scenarios,
underscoring its robustness and generalization capability and paving the way for
practical applications.
```

**After**

```latex
In sparse-reward beyond-visual-range (the target task) air combat, querying the policy at every
simulation step repeats the same maneuver across thousands of decisions per engagement.
Existing query-reduction methods rely on fixed holding intervals, state-triggered
interruption, or random gates, none of which compares the value of a fresh query with
the value of holding the current action. We formulate re-decision as this value
comparison and propose a query--hold gate that uses an action-conditioned Q ensemble to
estimate the query--hold gap and holds the previous action when the persistence value,
after a disagreement penalty, exceeds the query value. Under stated assumptions, we bound
the value error induced by the gate and the bias of gate-triggered policy gradients;
these results do not establish convergence of the neural implementation or closed-loop
stability. In a physics-based 1-vs-1 simulation with five seeds, the gate reaches a
[query rate] deployment query rate (95% CI [29.2, 34.1]) and a win rate that differs from
full-query proximal policy optimization (PPO) by -1.4 percentage points (95% CI
[-3.9, 1.1]); because the intervals overlap, we do not claim a win-rate gain. Code is
available at [URL].
```

**改动说明**

1. 五句逐句对应 02 §2.2：S1 给可核验瓶颈（每步查询把一次终端反馈摊到数千次决策）；S2 给出现有路线的机制与缺口；S3 给形式化视角、方法机制与 `query--hold`；S4 说明已证结论与未证边界；S5 给点估计 + CI + 种子数 + 对照 + 重叠时的不声称 + 代码链接。
2. 删除全部超额风格词、否定平行、推销措辞与“Extensive experiments”。
3. 缩写 `the target task`、`PPO` 在摘要内首次出现定义；正文首次出现时还需再定义一次。
4. 无引文、无编号公式、无图表引用；所有数字来自示例 `numbers.json`，实际写作时必须替换为真实值并与主表一致。
5. 字数约 170 words，位于 150–260 的审计区间；`\pm` 与 `---` 均为 0。

**规则归属**：00 铁律 3、9、12；02 §2.2–§2.6；05 §2 家族 2、5、6，§4A；`audit_paper.py` 摘要指标（150–260 words、`max_emdash=0`、`max_emph_per_1k=0`、`max_cites_per_sentence=0.5`）。

---

## 2. Introduction：CARS 重构，移除结果表、行间公式与数字倾倒

**问题诊断**

- 开头是通用领域套话，没有进入具体任务与时间尺度（02 §[QUERY_RATE] P1）。
- 第一段单句 `\cite` 10 个 key，构成引用墙（05 §2 家族 7；`audit_paper.py` 阈值：≥8 warn、≥15 fail；`max_cites_per_sentence=1.5`）。
- 引言出现行间公式 `V^\pi(s)=...`：违反 02 §5.5 禁入项 #3，`audit_paper.py` 的 `intro_display_equations` 检测到任一行间公式即 fail。
- 引言放入含胜率与置信区间的结果表：违反禁入项 #1/#2，`intro_tables` 对含 `%` 或 `\pm` 的表判 fail。
- 正文倾倒 `[proposed metric]`、`[matched-control metric]`、`K_Q=[ensemble size]`、`\beta=[penalty weight]` 等结果与超参数：违反禁入项 #4/#7。
- `To the best of our knowledge, this is the first framework ...`：禁入项 #8，且不可核查。
- 贡献条目只是重复摘要句子，没有“与哪类工作不同”。

**Before**

```latex
\section{Introduction}
Deep reinforcement learning (DRL) has recently attracted considerable attention in many
domains \cite{ref_a,ref_b,ref_c,ref_d,ref_e,ref_f,ref_g,ref_h,ref_i,ref_j}. However,
applying it to air combat still faces many challenges. The problem can be written as
\begin{equation}
V^{\pi}(s) = \mathbb{E}_{\pi}\Bigl[\sum_{t=0}^{T}\gamma^t r(s_t,a_t)\Bigr].
\end{equation}
Table~\ref{tab:main} compares the methods. Our gate reaches [PROPOSED_METRIC]\% win rate at a
[QUERY_RATE]\% query rate, compared with [BASELINE_METRIC]\% for full-query PPO and [CONTROL_METRIC]\% for the random
gate; the ensemble size is $K_Q=[ensemble size]$ and the penalty weight is $\beta=[penalty weight]$.

\begin{table}[t]
\caption{Win rates (\%).}
\begin{tabular}{lcc}
\toprule
Method & Win rate & Query rate \\
\midrule
Proposed gate & [PROPOSED_METRIC] & [QUERY_RATE] \\
Full-query PPO & [BASELINE_METRIC] & 100.0 \\
Random gate & [CONTROL_METRIC] & [QUERY_RATE] \\
\bottomrule
\end{tabular}
\end{table}

To the best of our knowledge, this is the first framework that removes handcrafted
critical-state rules. Our contributions are as follows: we propose a novel gate, we
prove several theoretical results, and we conduct extensive experiments that
demonstrate superior performance.
```

**After**

```latex
\section{Introduction}
Beyond-visual-range (the target task) air combat is decided by a sequence of tactical maneuvers
executed over tens of seconds, while the inner-loop flight controllers operate at rates
two to three orders of magnitude faster. A typical engagement lasts 300~s; at a
0.2~s decision interval, a tactical policy is evaluated up to 1500 times per sortie.
The tactical layer selects maneuvers such as climb, crank, or missile support, and the
inner-loop controller tracks the resulting commands \cite{ref_bvr_1,ref_bvr_2}.
Because the outcome depends on geometry, energy, and sensor coverage accumulated over
many decisions, the timing of tactical decisions is part of the problem rather than an
implementation detail \cite{ref_bvr_3,ref_bvr_4}. A query at a fixed interval spends
computation on decisions for which the previous action remains adequate, while an
untimely hold reuses an action chosen for a stale geometry.

At a fixed decision interval, a single terminal win or loss must be credited to all
decisions in the engagement, and many consecutive decisions repeat the previous
maneuver because the tactical situation changes slowly relative to the decision rate.
A policy query runs the policy network and produces a new action; holding reuses the
previous action. The quantity that governs whether holding is safe is the difference
between the value of a fresh query and the value of persisting with the current action.
Under partial observability this difference cannot be read from the current state alone,
and it changes as the policy and the opponent evolve \cite{ref_gap_1,ref_gap_2}.
Because the reward is terminal, this difference cannot be measured from the immediate
reward; it must be inferred from the return that follows the decision.

One line of work reduces the number of decisions by repeating an action for a fixed
number of steps \cite{ref_fixed_1,ref_fixed_2}, and learned repetition durations adapt
the hold length from data \cite{ref_learned_1,ref_learned_2}. State-triggered
interruption ends a hold when a designed condition on the state is met
\cite{ref_state_1,ref_state_2}. A second line modifies what the policy learns: dense
reinforcement learning reweights transitions at critical states identified by expert
rules, knowledge, or data \cite{ref_dense_1,ref_dense_2}. A third line changes when
the policy is updated or queried through event-triggered or gated schedules
\cite{ref_event_1,ref_event_2}. Event triggers bound the deviation between the current
state and the last transmitted state, which is weaker than bounding the value lost by
not re-querying the policy. These methods change the reward, the data
distribution, or a timer; they do not compare the decision to query with the decision
to hold under the policy that actually executes. The distinction matters after training:
a policy that re-decides less often induces a different state distribution, so a
trigger evaluated under the full-query policy need not preserve the behavior of the
composite policy.

The common assumption behind these triggers is that the need for a fresh decision can
be predicted from duration, state geometry, or a heuristic label. In sparse-reward the target task
combat, the value of a fresh decision depends on the remaining horizon, the opponent's
future behavior, and the coverage of actions in the training data; none of these is
captured by a fixed timer. In particular, a timer cannot distinguish a quiet interval
in which the geometry is essentially unchanged from one in which a short launch
opportunity appears and disappears between queries. A trigger tuned on one opponent or
engagement geometry may therefore query at states where the current maneuver remains
preferable, or hold at states where the stored action is stale. Without such a criterion, the choice of hold
length or trigger threshold remains a tuning decision whose effect on mission outcome
is absorbed into the reported averages. What is missing is a criterion that compares
the value of querying with the value of holding online, under the composite policy
induced by the gate itself.

We formulate re-decision as this value comparison and propose a query--hold gate. An
action-conditioned Q ensemble estimates the value of querying and the value of holding
at the previous action under the composite policy. The gate holds when the persistence
value, adjusted by an ensemble disagreement penalty, exceeds the estimated query value
by a margin; otherwise it queries the policy. The comparison is evaluated online at each
step and depends on the current history, the previous action, and the ensemble estimate.
Training-time audit queries keep actions
other than the held action represented in the value targets.

\begin{enumerate}[label=(\arabic*)]
  \item \textbf{Formulation.} We formulate query--hold re-decision as a value comparison
  under the composite policy and define the query--hold gap (Section~2).
  \item \textbf{Gate.} We propose a query--hold gate that combines an action-conditioned
  Q ensemble, a disagreement penalty, and a quantile threshold, and we describe its
  training with gate-triggered policy updates and audit queries (Section~3).
  \item \textbf{Theory.} Under Assumptions~A1--A5, we bound the value error induced by
  the gate, the gating loss relative to full-query policy improvement, and the bias of
  gate-triggered policy gradients; we also state which properties are not established
  for the neural implementation (Section~4).
  \item \textbf{Evidence.} On a physics-based 1-vs-1 simulation, we compare the gate
  with full-query proximal policy optimization (PPO), fixed repetition, a rate-matched
  random gate, and an expert-designed gate, and we report five-seed intervals,
  ablations, reliability diagnostics, and one qualitative case study (Section~5).
\end{enumerate}

The results are limited to a 1-vs-1 discrete-action simulation with one rule-based
opponent and a single sensor model; extensions to multi-aircraft and continuous-action
control are outside the scope of this article. Section~2 formulates the partially
observable decision process and the composite policy. Section~3 presents the value
estimator, the gate, and the training procedure. Section~4 states the assumptions and
bounds, and Section~5 reports the experimental results. Section~6 discusses
limitations, and Section~7 concludes. Appendix~A contains the proof details, and the
supplementary material lists seed-level results and additional diagnostics.
```

**改动说明**

1. **删除行间公式**：`V^\pi` 的定义移到 §2（问题形式化），到那里按 03 §3.1 写成句子成分并加标点；引言中不再出现任何行间公式。
2. **删除胜率表**：移到 §5，作为主结果表，补充种子数、CI 方法、裁剪说明与差值检验；引言只保留 0 个结果数字（P1 的 1500 是场景规模，不是结果）。
3. **删除超参数**：`K_Q=[ensemble size]`、`\beta=[penalty weight]` 移入 §5 实验设置或附录参数表。
4. **拆引用墙**：原 10 key 单句拆为多个主题句，每句 2–4 篇；引用按主题组织而非按字母顺序铺开。
5. **去掉“first”**：用可核查的差异句替代（P4 末句与 P6 贡献条目）。
6. **贡献 4 条**：每条含“做什么、怎么做、与哪类不同、节号”；不含数值、超参数与定理条件复述。
7. **结构**：七段对应 02 §[QUERY_RATE] 的 P1–P7；P7 先 1 句范围，再 4 句路线图。全节约 950 words，位于 900–1,400 预算内。
8. 语气与词组符合 05：无 `---`、无否定平行、无防御声明、无隐喻、无推销措辞。

**规则归属**：00 铁律 1、3、9；02 §0.2、§[QUERY_RATE]–§5.5、§13；05 §2 家族 1/2/4/6/9，§4B；`audit_paper.py` Introduction Compliance Gate（`intro_words_min=900`、`intro_display_equations`、`intro_tables`、`intro_citation_walls`、`intro_percent`、`intro_pm`）；[examples/latex_blocks.tex](latex_blocks.tex) 的环境模板。

---

## 3. Related Work：拆掉引用墙与作者-方法流水账

**问题诊断**

- 单句 12 个 `\cite`，超过 8 key 的警告阈线与 1.5 cites/sentence 建议值（04 与 05 §6.1；`audit_paper.py` `intro_citation_walls` / `max_cites_per_sentence`）。
- `A plethora of pioneering studies ... vibrant research landscape` 是推销词 + 隐喻组合（05 §1.1、§2 家族 5）。
- “Smith et al. proposed X. Jones et al. proposed Y. Lee et al. improved...” 是逐篇流水账，没有主题句、机制解释与落点句（02 §6.2 反例）。
- 没有说明这些工作与本文场景的差别；缺口论证被写成“它们都有局限”式的空泛总结（05 §4C #15）。

**Before**

```latex
\section{Related Work}
A plethora of pioneering studies have explored temporal abstraction, shedding light on a
vibrant research landscape \cite{r1,r2,r3,r4,r5,r6,r7,r8,r9,r10,r11,r12}. Smith et al.
proposed fixed repetition. Jones et al. proposed learned hold lengths. Lee et al.
improved it with a boundary trigger. Wang et al. used attention. Chen et al. applied
dense reinforcement learning. While existing approaches have achieved commendable
results, they suffer from inherent limitations that remain unresolved in the current
landscape.
```

**After**

```latex
\section{Related Work}
\paragraph{Fixed and learned action repetition.}
Fixed action repetition executes the selected action for a preset number of steps
\cite{r_fixed_1,r_fixed_2}. Learned repetition determines the hold length from data,
either per state or per action \cite{r_learned_1,r_learned_2}. These methods reduce
the number of policy calls, but they decide when to hold from duration alone; they do
not test whether the stored action remains better than a fresh action.

\paragraph{State- and event-triggered interruption.}
State-triggered schemes end a hold when the state leaves a designed safe region
\cite{r_state_1,r_state_2}, and event-triggered control updates the input only when a
measurement error crosses a threshold \cite{r_event_1,r_event_2}. The triggering
condition is geometric or error-based. In the target task combat the relevant condition is the
value of re-deciding under partial observability and delayed terminal reward, which
neither condition measures directly.

\paragraph{Reward and data reweighting.}
Dense reinforcement learning reweights transitions at critical states identified by
expert rules, expert knowledge, or expert data, and reports an unbiased gradient
estimator for the reweighted objective \cite{r_dense_1,r_dense_2}. These methods
change what the policy learns or which states are sampled. Their critical-state
discriminator is derived from external labels, and they do not change the frequency
of policy queries at deployment.

\paragraph{Scope of the present work.}
The methods above change the reward, the data distribution, or the trigger signal. The
present work instead compares the value of querying with the value of holding under
the composite policy induced by the gate, so that no critical-state labels are
required (Section~2).
```

可选的纯概念分类表（放 Related Work 末尾；**不出现胜率、排名或实验数值**）：

| 方法族 | 触发/决策依据 | 所需监督 | 是否改动奖励 | 保证类型 |
|---|---|---|---|---|
| Fixed repetition | 预设步数 | 无 | 否 | 无 |
| Learned repetition | 学到的保持时长 | 任务数据 | 否 | 无 |
| State/event trigger | 几何集合或误差阈值 | 设计条件 | 否 | 事件间隔下界（视设计） |
| Dense RL | 关键状态重加权 | 规则/知识/专家数据 | 是 | 梯度无偏（视假设） |
| This work | 查询与保持的价值比较 | 交互数据 | 否 | 固定策略下的误差界（见 §4） |

**改动说明**

1. 按 3–5 个主题组织；每段遵循 02 §6.2 的四步骨架：主题句 → 代表工作机制 → 对本文场景的不足 → 落点句。
2. 每句引用 2–4 篇；引用不再是“作者名字列表”，而是支持“该族方法的机制判断”的证据。
3. 概念表只写机制与所需监督，不含任何数值、胜率或排名；每行在正文有对应段落；表注说明分类维度（如 “Rows group methods by their trigger signal.”）。
4. 最后一段只写“本文差异”，不重复引言 P4 的缺口论证；缺口只在 L3 指定的唯一位置展开。
5. 删除 `plethora`、`pioneering`、`vibrant`、`landscape`、`commendable`、`unresolved in the current landscape` 等词。

**规则归属**：00 铁律 1、9；02 §6.2–§6.4、§13.3；05 §2 家族 5/6、§4C #12–15；`audit_paper.py`：`max_cites_per_sentence`、`intro_citation_walls`（若并入引言）、`em_dash`、`emph`。

---

## 4. Problem Formulation 与 Nomenclature：符号重载、缩写混入、公式标点、假设散落

**问题诊断**

- `$T$` 同时表示时域与矩阵转置 `Q^T`（应为 `Q^{\top}`）；`$\tau$` 同时表示门控阈值与目标网络时间常数；`$N$` 同时表示环境总步数与批大小。
- JGCD 的 Nomenclature 混入 `MDP`、`PPO`、`RL` 等缩写：违反“Nomenclature 只列符号与 SI 单位，不含缩写，按大写 → 小写 → 数字/特殊符号排序”（01 §3；`exemplar_papers_anatomy.md` §2）。
- 单位 `0.2s` 用斜体且无不换行空格：应为 `0.2~\mathrm{s}`（03 §1.4、05 §3.4）。
- 行间公式后没有标点，正文也没有 `where` 从句解释新符号；符号未定义先使用（03 §0 铁律 1、4）。
- 假设散落在方法描述中，没有编号，定理无法引用；`s_t`、`h_t`、`\pi`、`Q` 的关系没有定义清楚（02 §7.5、03 §2.3）。

**Before**

```latex
\section*{Nomenclature}
\begin{tabular}{ll}
$t$ & time step (s) \\
$T$ & horizon; also transpose $Q^T$ \\
$\tau$ & gate threshold; also target-network time constant \\
$K$ & ensemble size; also number of ... \\
$N$ & total environment steps; also batch size \\
MDP & Markov decision process \\
PPO & Proximal policy optimization \\
RL & Reinforcement learning
\end{tabular}

At each step $t$, we query $\pi$ every $0.2s$. The horizon is $T=1500$ steps, and the
batch size is $N=64$ while total environment steps are also written $N$. The gate holds
when $\Delta Q > \tau$, and the target network uses time constant $\tau$. We define
\begin{equation}
\Delta Q = Q^{H}(s_t, a_{t-1}) - Q^{Q}(s_t, a_t)
\end{equation}
The state $s_t$ is the sensor observation. The history $h_t$ is built by the encoder,
and the policy is trained by PPO.
```

**After**

```latex
\section*{Nomenclature}
\begin{tabular}{@{}ll@{}}
$B$ & minibatch size \\
$K_Q$ & number of Q networks in the ensemble \\
$N$ & total environment steps \\
$Q^{\pi}(s,a)$ & action-value function under policy $\pi$ \\
$T$ & engagement horizon (steps) \\
$\Delta t$ & decision interval (s) \\
$a_t$ & tactical action at step $t$ \\
$h_t$ & observation history at step $t$ \\
$s_t$ & information state at step $t$ \\
$\tau_g$ & gate margin \\
$\tau_{\mathrm{em}}$ & target-network exponential moving average time constant (s) \\
$\top$ & transpose
\end{tabular}
% JGCD: symbols and SI units only, no acronyms; order: capital roman, capital Greek,
% lowercase roman, lowercase Greek, numerals and special symbols.
```

```latex
\section{Problem Formulation}
The decision process is a partially observable Markov decision process
$(\mathcal{S}, \mathcal{A}, \mathcal{O}, P, Z, R, \gamma)$, where
$\mathcal{S}$ is the state space, $\mathcal{A}$ is the discrete action set,
$\mathcal{O}$ is the observation space, $P$ is the transition kernel,
$Z$ is the observation model, $R$ is the reward function, and
$\gamma \in (0,1]$ is the discount factor \cite{ref_pomdp}.
At step $t$, the agent observes $o_t \in \mathcal{O}$ and forms the history
$h_t = (o_{0:t}, a_{0:t-1})$.
The decision interval is $\Delta t = 0.2~\mathrm{s}$ and the engagement horizon is
$T = 1500$ steps, which corresponds to $300~\mathrm{s}$.
The policy $\pi_\theta$ maps $h_t$ to a distribution over $\mathcal{A}$, and the
transpose of a matrix $A$ is written $A^{\top}$.

Let $\pi_\theta$ denote the policy with parameters $\theta$, and let $Q^{\pi}(s,a)$
denote the action-value function under policy $\pi$. The ensemble estimates for holding
and querying are $Q_{\phi}^{H}(s_t,a_{t-1})$ and $Q_{\phi}^{Q}(s_t,a_t)$, where
$\phi$ collects the ensemble parameters. The query--hold gap is
\begin{equation}
  \Delta Q_t = Q_{\phi}^{H}(s_t,a_{t-1}) - Q_{\phi}^{Q}(s_t,a_t),
  \label{eq:gap}
\end{equation}
where $Q_{\phi}^{H}$ is the ensemble estimate for holding the previous action,
$Q_{\phi}^{Q}$ is the ensemble estimate for querying the policy, and $\Delta Q_t$
is the estimated value difference at step $t$. The gate holds $a_{t-1}$ when
$\Delta Q_t > \tau_g$ and queries the policy otherwise.
The target networks are updated with an exponential moving average of time constant
$\tau_{\mathrm{em}} = 1.0~\mathrm{s}$, and the minibatch size is $B = 64$.
The total number of environment steps in each run is $N$.

\begin{assumption}\label{ass:markov}
For every step $t$, the history $h_t$ is a sufficient statistic for the expected return
given the current action: $\mathbb{E}[G_t \mid s_t, a_t, h_t] = \mathbb{E}[G_t \mid s_t, a_t]$.
\end{assumption}

\begin{assumption}\label{ass:coverage}
During training, audit queries give every action in $\mathcal{A}$ positive probability
in the states where the gate holds.
\end{assumption}

\begin{assumption}\label{ass:bounded-error}
The ensemble error satisfies $\|Q_{\phi}^{Q} - Q^{\pi_g}\|_\infty \le \epsilon_Q$ and
$\|Q_{\phi}^{H} - Q^{\pi_g}\|_\infty \le \epsilon_Q$ for all visited information states.
\end{assumption}
```

假设台账（放进 §2 末尾或附录；每条给依据与失效后果）：

| 编号 | 假设 | 依据 | 若不成立 | 使用于 |
|---|---|---|---|---|
| A1 | 历史 $h_t$ 对价值充分 | 有限记忆编码器的近似 | 价值估计有偏，门控误判 | Thm 1、Thm 3 |
| A2 | 训练期审计覆盖所有动作 | 孤儿轨迹风险 | 被保持动作的价值陈旧 | Thm 4 |
| A3 | 集成误差有界 $\epsilon_Q$ | 函数近似假设 | 误差界变为空命题 | Thm 2、Thm 3 |

**改动说明**

1. **一符一义**：`T` 只表示时域；转置改为 `^{\top}`；阈值改为 `\tau_g`；目标网络时间常数改为 `\tau_{\mathrm{em}}`；总步数 `N` 与批大小 `B` 分开；集成规模 `K_Q`。
2. **JGCD Nomenclature**：只列符号与单位，不含 `MDP`、`PPO`、`RL`；按 JGCD 顺序排列（大写正体 → 大写希腊 → 小写正体 → 小写希腊 → 特殊符号）；缩写只在正文首次出现处定义。
3. **单位**：`0.2~\mathrm{s}`、`300~\mathrm{s}`、`1.0~\mathrm{s}` 正体并加不换行空格。
4. **公式**：`\eqref` 与 `\label` 可引用；公式是句子成分，以逗号收尾并接 `where` 从句；公式前不加冒号。
5. **假设**：从散落的正文中抽出，集中编号为 A1–A3；每条可检验、有依据、有失效后果、被定理引用；符合 02 §7.5“3–6 条、编号、不临时追加”。
6. 缩写 `MDP` 不用时直接写全称；若使用，在正文首次出现处写 “partially observable Markov decision process (POMDP)”。

**规则归属**：00 铁律 4；01 §3（JGCD Nomenclature、公式编号）、§3.1（TAC 数学要求）；02 §7.2–§7.5；03 §0 规则 1/4/5/10、§1.3–§1.5、§2.3；05 §3.4；`check_tex_hygiene.py` 标签与引用检查。

---

## 5. Theorem + 嵌套反驳括号 → Theorem + 干净的 Remark

**问题诊断**

- 定理陈述里写了 “is not a heuristic rule”，并用成对 `---` 插入 “it is conservative by construction and is not tied to any specific opponent”：这是辩护性语句，不是数学前提或结论（03 §0 规则 2；05 §2 家族 1/2/4）。
- `(which, as noted in Section 3 (and verified in Appendix A.4), ...)` 是嵌套括号反驳，审稿人会认为作者在定理里藏补丁（05 家族 4）。
- `we do not claim that the bound is tight, and no tightness metric is claimed here, since the result is not a universal law` 是堆叠免责声明，应移入 Remark 或删除。
- 真正的前提（例如门控对核的影响有界）没有以编号 Assumption 出现；定理没有量词，也没有证明指针，无法核验（03 §4.1）。
- “conservative by construction” 没有定义，无法反驳。

**Before**

```latex
\begin{theorem}[Main result]
The query--hold gate is not a heuristic rule --- it is conservative by construction and
is not tied to any specific opponent. The induced operator $\mathcal{T}^{\pi_g}$
(which, as noted in Section~3 (and verified in Appendix~A.4), depends on the gate only
through the value comparison) is a $\gamma$-contraction (we do not claim that the bound
is tight, and no tightness metric is claimed here, since the result is not a universal
law).
\end{theorem}
```

**After**

```latex
\begin{assumption}\label{ass:bounded-gate}
For every opponent policy $\pi_{\mathrm{opp}} \in \Pi_{\mathrm{opp}}$, the gated
transition kernel $P_g$ satisfies
$\|P_g(\cdot \mid s,a) - P^{\pi}(\cdot \mid s,a)\|_1 \le \delta_g$
for all $(s,a) \in \mathcal{S} \times \mathcal{A}$, where $\delta_g \ge 0$ depends
only on the gate margin $\tau_g$.
\end{assumption}

\begin{theorem}\label{thm:contraction}
Under Assumption~\ref{ass:bounded-gate}, for every opponent policy
$\pi_{\mathrm{opp}} \in \Pi_{\mathrm{opp}}$, the operator
$\mathcal{T}^{\pi_g}$ is a $\gamma$-contraction on
$\mathbb{R}^{|\mathcal{S}||\mathcal{A}|}$: for all
$Q_1, Q_2 \in \mathbb{R}^{|\mathcal{S}||\mathcal{A}|}$,
\begin{equation}
  \|\mathcal{T}^{\pi_g} Q_1 - \mathcal{T}^{\pi_g} Q_2\|_\infty
  \le \gamma \, \|Q_1 - Q_2\|_\infty .
  \label{eq:contraction}
\end{equation}
\end{theorem}

\begin{proof}
The proof is given in Appendix~A.2. Step~1 applies Assumption~\ref{ass:bounded-gate}
to bound the one-step kernel mismatch; Step~2 uses the nonexpansiveness of the
Bellman operator in the $\ell_\infty$ norm.
\end{proof}

\begin{remark}\label{rem:contraction}
Theorem~\ref{thm:contraction} uses only the contraction property of the induced
operator. The gate enters through Assumption~\ref{ass:bounded-gate}; the derivation
does not require the constant $\delta_g$ to be tight, and only its existence is used
in the subsequent error bound. Appendix~A.2 gives the complete derivation.
\end{remark}
```

**改动说明**

1. **定理只留数学内容**：前提（Assumption 引用）、对象（`\mathcal{T}^{\pi_g}`）、量化范围（`\forall \pi_{\mathrm{opp}}`、`\forall Q_1,Q_2`）、结论（contraction inequality）。等式带编号与标点。
2. **前提外置**：原来混在括号里的“ignores opponent specifics”变成可检验的 Assumption `ass:bounded-gate`，并给出量词与依赖关系。
3. **解释移入 Remark**：关于“不要求紧性”“只用到 contraction”“附录位置”的内容全部放进 `Remark`，不在定理内。
4. **删除辩护**：“not a heuristic”“conservative by construction”“not a universal law”“no tightness metric is claimed” 全部删除；这些不是可核验的数学陈述。
5. **证明可追溯**：给出正文短证明思路与附录完整证明指针；每个 `Assumption` 被定理/证明引用。

**规则归属**：00 铁律 5、9；03 §0 规则 2/3/7/10，§4.1–§4.3；05 §2 家族 1/2/4/5，§4E #22–26；`audit_paper.py`：`em_dash_pair`、`negative_parallelism_*`、`not_a_heuristic`、`without_claiming`、`no_metric_claimed`、`double_paren_defensive`、`remark_defensive_opener`。

---

## 6. Algorithm 伪代码：从 150 词长句到原子步骤

**问题诊断**

- 单个 `\State` 塞入初始化、循环、观测、价值计算、门控、采样/保持、存储、更新、审计查询与调度说明，读者无法定位步骤（02 §8.4 硬规则 2）。
- 没有 `\Require` / `\Ensure`，输入输出不完整（规则 1）。
- 没有 `\For` / `\If` 结构，训练与部署路径混在一起；审计开关在部署时关闭，但算法里看不出（规则 5）。
- 注释 `\Comment` 写的是论证（“which is important because...”），不是该行目的（规则 3）。
- 调度参数只在句子中写“see Section 3.4”，读者无法从算法复现（规则 4）。
- 方法名与正文不一致（算法标题 “Training” 未写方法名；规则 6）。

**Before**

```latex
\begin{algorithm}
\caption{Training}
\begin{algorithmic}
\State Initialize policy, ensemble, buffer. For each episode, reset the environment and
for each step observe, compute value and gate, and if the gate decides to query then
sample a fresh action from the policy (which is the one that has been trained for a long
time using PPO with clipping and entropy bonus) otherwise hold the previous action,
then store the transition in the buffer and when the buffer is full update the policy
on gate-triggered query states only, and also update the ensemble and the target
networks, and during training we also execute audit queries with probability
$\epsilon_{\mathrm{audit}}$ which is annealed and disabled at deployment (see
Section~3.4 for the schedule, which is important because without it held actions become
stale).
\end{algorithmic}
\end{algorithm}
```

**After**

```latex
\begin{algorithm}[tbp]
\caption{Training with the query--hold gate}\label{alg:training}
\begin{algorithmic}[1]
\Require policy $\pi_\theta$, value ensemble $\{Q_{\phi_k}\}_{k=1}^{K_Q}$, target
ensemble $\{\bar{Q}_{\phi_k}\}_{k=1}^{K_Q}$, replay buffer $\mathcal{D}$, horizon $T$,
episode budget $B_{\mathrm{ep}}$, audit schedule $\{\epsilon^{\mathrm{audit}}_m\}_{m=1}^{M}$
\Ensure policy parameters $\theta$
\State Initialize $\theta$, $\{\phi_k\}_{k=1}^{K_Q}$, $\{\bar{\phi}_k\}_{k=1}^{K_Q}$,
$\bar{\phi}_k \gets \phi_k$, and $\mathcal{D} \gets \emptyset$
\For{iteration $m = 1,\dots,M$}
  \For{episode $e = 1,\dots,B_{\mathrm{ep}}$}
    \State Reset environment; initialize history $h_0$
    \For{$t = 0,\dots,T-1$}
      \State Observe $o_t$; update $h_t$; construct $s_t$
      \State Compute $\Delta Q_t$ by Eq.~\eqref{eq:gap}
      \State $g_t \gets \mathbb{1}[\Delta Q_t \le \tau_g]$
        \Comment{$g_t = 1$: query; $g_t = 0$: hold}
      \State $b_t \gets \mathbb{1}[u_t < \epsilon^{\mathrm{audit}}_m]$
        \Comment{training-time audit; $u_t \sim \mathcal{U}(0,1)$}
      \If{$g_t = 1$ \textbf{or} $b_t = 1$}
        \State $a_t \sim \pi_\theta(\cdot \mid h_t)$
      \Else
        \State $a_t \gets a_{t-1}$
      \EndIf
      \State Execute $a_t$; observe $r_t$, $o_{t+1}$; store
        $(s_t,a_t,r_t,s_{t+1},g_t)$ in $\mathcal{D}$
    \EndFor
  \EndFor
  \State Update $\theta$ by PPO on query states $\{s_t : g_t = 1\}$
  \State Update $\{\phi_k\}_{k=1}^{K_Q}$ by the TD loss in Eq.~\eqref{eq:gap};
    update $\bar{\phi}_k \gets (1-\alpha)\bar{\phi}_k + \alpha\phi_k$
\EndFor
\end{algorithmic}
\end{algorithm}
```

图注或紧随其后的正文写清部署差异：**Deployment uses $\epsilon^{\mathrm{audit}}_m = 0$ and updates no parameters.** 审计调度的单调性、初值与退火公式放 §3.4，正文已给出并回指 Algorithm 1。

**改动说明**

1. **输入输出完整**：`\Require` 列出策略、集成、目标集成、回放池、时域、回合预算、审计调度；`\Ensure` 给出训练后的参数。
2. **每行一件事**：观测与构状态、算 gap、定查询、定审计、采样/保持、执行与存盘、策略更新、价值更新分行；每行可对应一行代码。
3. **控制结构**：`\For` / `\If` / `\Else` 显式；循环上界 `M`、`B_{\mathrm{ep}}`、`T` 全部定义。
4. **训练与部署差异**：审计指示变量 `b_t` 在算法中出现；部署时置 `\epsilon^{\mathrm{audit}}_m=0`，写在正文；不把“部署时不会更新”隐藏在文字里。
5. **注释短且解释本行**：`\Comment` 只说明 `g_t` 与 `b_t` 的取值含义，不写论证。
6. **方法名一致**：标题写 “Training with the query--hold gate”，与正文方法名一致；调度参数回指 §3.4，不在算法中藏参数。

**规则归属**：00 铁律 5、10；02 §8.4 硬规则 1–8；03 §6.6；[examples/latex_blocks.tex](latex_blocks.tex) 的 Algorithm 模板；`check_tex_hygiene.py` 的标签/引用检查。

---

## 7. Experiments：置信区间重叠时的诚实解读

**问题诊断**

- `achieves superior performance across all metrics` 无数据、无检验，且“all metrics”没有列出（05 §4F #27–28；00 铁律 6）。
- `significantly outperforming both baselines` 没有检验名称、统计量、p 值与多重比较校正；且与 random gate 的区间不重叠不等于“显著”自动成立（04 §2.6）。
- `confirming equivalent performance to full-query PPO` 把“区间重叠”误读为“等效”。95% CI 重叠既不能证明差异，也不能证明等效；等效性需要预定义边界与 TOST（04 §2.6 补充规则）。
- `The overlapping confidence intervals confirm that the gate preserves performance` 是同一个错误的两遍表述。
- 没有 `n`、没有区间方法（Student `t` 还是 bootstrap）、没有裁剪说明、没有原始上界、没有差值 CI、没有种子级数据（04 §2.7、§2.8）。

**Before**

```latex
Table~II shows that our method achieves superior performance across all metrics. The
proposed gate reaches [PROPOSED_METRIC]\% win rate compared with [BASELINE_METRIC]\% for full-query PPO and
[CONTROL_METRIC]\% for the random gate, significantly outperforming both baselines and confirming
equivalent performance to full-query PPO. The overlapping confidence intervals confirm
that the gate preserves performance.
```

**After**

```latex
Table~II reports the mean win rate over $n = 5$ training seeds with 95\% confidence
intervals computed from the Student $t$ distribution ($t_{0.975,4} = 2.776$). The gate
reaches $[PROPOSED_METRIC]\%$ (95\% CI $[[CI_LOWER], [CI_UPPER]]$) at a $[QUERY_RATE]\%$ deployment query rate,
compared with $[BASELINE_METRIC]\%$ $[[CI_LOWER], [CI_UPPER]]$ for full-query PPO and $[CONTROL_METRIC]\%$
$[[CI_LOWER], [CI_UPPER]]$ for a rate-matched random gate. The paired difference between the gate
and full-query PPO is $3.40$ percentage points (95\% CI $[-6.16, 12.96]$, Welch
$t = 0.82$, $\mathrm{df} \approx 7.9$, Holm-adjusted $p = 0.44$); the marginal intervals
overlap and the difference interval includes zero, so we do not claim a win-rate
difference at this sample size. The difference relative to the random gate is $[DELTA_PP]$
percentage points (95\% CI $[[DELTA_CI_LOWER], [DELTA_CI_UPPER]]$, Welch $t = 9.32$, Holm-adjusted
$p < 0.002$). Intervals are computed on the unclipped scale; for display, bounds are
clipped to $[0,100]\%$. Unclipped upper bounds are $100.63$ for the gate and $[CI_UPPER]$
for full-query PPO. Table~S1 lists seed-level values; with five seeds, the intervals
are wide and the comparison with full-query PPO is exploratory.
```

**改动说明**

1. **补齐统计元数据**：`n=5`、训练种子、Student `t` 方法、临界值 `t_{0.975,4}=2.776`；明确 `±` 是 95% CI 半宽，不是标准差。
2. **报告差值 CI 与检验**：给出差值、95% CI、Welch `t`、自由度、Holm 校正后的 `p`；两个比较分别报告（预设比较）。
3. **正确处理重叠**：差值 CI 包含 0 时写“在当前样本量下不声称差异”；不写“等价”“无差异”“保留性能”；不写“接近显著”。与 random gate 的区间分离时也仍报告检验与效应量，不用“区间不重叠证明差异很大”。
4. **裁剪透明**：说明区间在未裁剪尺度计算；显示裁剪至 `[0,100]%`；给出未裁剪上界（`100.63`）；表注模板见 04 §2.7。
5. **小样本功效**：写明 5 个种子的区间较宽，与 full-query PPO 的比较是探索性的；表 S1 给每个种子的散点/原始值。
6. 若论文测试了多个基线，说明 Holm 校正覆盖的比较家族；若只预设一个主要比较，写明“pre-specified primary comparison”。

**规则归属**：00 铁律 6、9；04 §0 规则 1/5/13，§2.2–§2.8，§6 第 4–8 项；02 §9.5；05 §4F #27–29；`stats_check.py --scores-json ... --clip 0,100` 可复核均值、SD、Student `t` CI、bootstrap CI 与 Welch `t`。

---

## 8. Ablation：从“凸显关键作用”到匹配预算的单因素表

**问题诊断**

- `Extensive ablation studies demonstrate the pivotal role ...` 是空泛强调，没有列出变体、改动项、预算或结果（05 §4F #27）。
- `noticeable degradation across a wide range of metrics` 没有指标名、数值或离散度。
- `confirming that the audit mechanism is indispensable` 是过度断言：“indispensable” 无定义，也无统计检验支撑（04 §3.4）。
- 没有说明各变体是否匹配交互步数、查询比例、网络规模与评估协议；阈值类变体未在独立校准集重校准（04 §3.1.2）。
- 没有区分“重新训练的消融”与“冻结策略/冻结 Q 的诊断”。

**Before**

```latex
Extensive ablation studies demonstrate the pivotal role of each component, underscoring
that removing the disagreement term leads to a noticeable degradation across a wide
range of metrics, and confirming that the audit mechanism is indispensable.
```

**After**

```latex
Table~IV reports four variants trained from scratch with $n = 5$ seeds each. All variants
use the same interaction budget ([TRAINING_BUDGET] environment steps), the same network sizes, and the
same evaluation episodes. The variant without the disagreement penalty and the variant
without audit queries recalibrate their gate margins on a separate calibration set
(20 held-out episodes) so that their deployment query rates are within 0.2 percentage
points of the full gate ($31.7\%$). Removing the disagreement penalty increases the
unsafe-hold rate, defined as the fraction of held steps at which the estimated query
value exceeds the persistence value by more than $\tau_g$, from $2.1\%$ to $6.8\%$, and
changes the mean win rate from $[PROPOSED_METRIC]\%$ (95\% CI $[[CI_LOWER], [CI_UPPER]]$) to $[ABLATION_METRIC]\%$
($[[CI_LOWER], [CI_UPPER]]$). The five-seed intervals overlap, so the win-rate difference is not
resolved at this sample size; the unsafe-hold rate is the diagnostic that separates the
two variants. Removing audit queries changes the mean win rate to $[ABLATION_METRIC]\%$
($[64.20, 96.60]$) at a $31.6\%$ query rate and reduces the number of distinct actions
observed in held regions. A frozen-Q diagnostic, which re-evaluates a fixed gate without
retraining, is reported separately in Table~S2 and is not treated as an ablation.
```

**改动说明**

1. **单因素与完整清单**：每个变体只改一个因素（去掉 disagreement penalty；去掉 audit queries），并说明是重新训练。
2. **预算匹配**：交互步数相同、网络规模相同、评估回合相同；阈值类变体在独立校准集（20 个留出回合）重校准，使部署查询比例与完整门控差距 ≤0.2 个百分点；校准集与评估集不重合。
3. **数值 + 区间 + 诊断**：给出均值、CI、不安全保持比例等可解释诊断；当 CI 重叠时，明确“当前样本量不能分辨胜率差异”，不写“显著”“明显退化”。
4. **冻结与重训区分**：冻结 Q 的结果单独列出，不冒充消融。
5. **删除** “Extensive”“pivotal”“underscore”“indispensable”“noticeable degradation across a wide range of metrics”。
6. 表 IV 应包含：变体、唯一改动、查询比例、训练步数、win rate `mean ± 95% CI`、不安全保持比例；并注明 CI 方法与种子数。

**规则归属**：00 铁律 6、9；04 §3.1.1–§3.1.4、§2.6、§3.4、§6 第 10 项；02 §9.2.5；05 §2 家族 2/5/6，§4F #27。

---

## 9. Qualitative Case Study：四层堆叠免责声明 → 两句事实与边界

**问题诊断**

- 一句话内堆叠四层免责：`we make no claim that ... resembles human reasoning`、`not statistically representative`、`does not prove causality`、`no simulator truth state is used or claimed`、`should not be read as evidence of generalization`、`do not claim that this behavior occurs in all engagements`（05 §2 家族 4；04 §3.3）。
- 使用隐喻与拟人化措辞：`tactically salient moment`、`echoing the behavior of a human pilot`（05 §2 家族 5，`salient`、`echoing` 都在规则库中）。
- 没有给出种子、回合、选择规则或时间长度；读者无法核对（04 §3.3.3）。
- 没有图注来承接“仅示例”的边界，正文承担了本应放在一次 Limitation 或图注里的声明。

**Before**

```latex
Fig.~6 shows a tactically salient moment in which the gate refrains from querying the
policy during a sustained missile-support phase, echoing the behavior of a human pilot
(though we make no claim that the gate resembles human reasoning; this single episode is
not statistically representative, and it does not prove causality; in addition, no
simulator truth state is used or claimed, and the example should not be read as evidence
of generalization to other seeds or opponents, and we do not claim that this behavior
occurs in all engagements).
```

**After**

```latex
Fig.~6 shows a 41~s segment of one engagement (seed 3, episode 12; selection rule in
Section~5.1) in which the target remains inside the missile launch zone and the gate
holds the missile-support action for 37 consecutive steps before re-querying when the
target changes heading. This episode is illustrative and is not used as statistical
evidence.
```

图注：

```latex
\caption{Illustrative single engagement (seed 3, episode 12), not a statistical claim.
Shaded intervals: holds; markers: policy queries. The episode was selected by the rule
in Section~5.1 (median-performance seed, third evaluation episode).}
```

**改动说明**

1. **事实句**只写可核对的信息：时长 41 s、种子 3、回合 12、目标在发射区内、保持 37 步、目标改航向时重新查询、选择规则位置。
2. **边界句**一句足够：“This episode is illustrative and is not used as statistical evidence.” 其余声明集中到 02 §10 的 Limitations 段或 03 §5 的 Gap Table，各出现一次。
3. **删除** `tactically salient moment`、`echoing the behavior of a human pilot`；不把人类行为类比作为机制证据。
4. **图注**写明种子、回合、面板来源与选择规则；正文与图注不重复整句。
5. 若同时展示失败案例，另用一段或附录说明；不得只挑最好看的回合（04 §3.3.3）。

**规则归属**：00 铁律 9；02 §9.6、§10；04 §3.3.1–§3.3.4；05 §2 家族 4/5/6，§4G #33–36；`audit_paper.py`：`without_claiming`、`we_make_no_claim`、`should_not_be_read_as`、`double_paren_defensive`、`salient`、`echoing` 等。

---

## 10. Conclusions：827 词数据倾倒 → 两段约 210–250 词

**问题诊断（原文：827 词、7 段、14 个统计量、8 条未来工作、2 条新引文）**

- 段落数 7、词数 827：`audit_paper.py` 结论门禁 `concl_word_count` 在 >550 词时直接 fail，`concl_paragraphs` 在 2–3 段之外 warn（05 §6.1；06 总门禁第 18 项）。
- 逐条复述主表数字、定理假设与贡献清单：违反 02 §11.2（不重复结果、不复述定理、不重列贡献）。
- 出现 14 个 `%`/`\pm` 统计量：`concl_numeric` 在 >12 时 fail、>6 时 warn。
- 8 条未来工作像基金申请，且与局限没有一一对应；出现新引文（结论不引入新文献）；`transformative`、`holistic`、`delve`、`shed light`、`pave the way` 等 AI 词与空洞结尾。
- 三组排比 `effectiveness, efficiency, and robustness`（05 家族 3/6）。

**Before（节选；原文 827 词，此处仅保留代表性病灶）**

```latex
\section{Conclusions}
This paper has proposed a transformative and holistic framework that integrates value
estimation, uncertainty-aware gating, and coverage-preserving audit queries; experiments
demonstrate its effectiveness, efficiency, and robustness. ... [Paragraphs 2-5 repeat
all main-table numbers, confidence intervals, ablation percentages, and the assumptions
of Theorems 1-4; e.g., "[proposed metric] vs [matched-control metric] vs [baseline metric]", "K_Q=[ensemble size]", "beta=1.0", "Theorem 3
assumes ..."]. ... Future work will delve into a myriad of directions: (1) better
encoders; (2) ...; (8) ... . ... These findings shed light on the pivotal role of
ensemble disagreement and pave the way for future research in intelligent air combat.
```

**After（两段，约 215 词）**

```latex
\section{Conclusions}
This article examined when a reinforcement-learning policy in sparse-reward
a safety-critical control task should be re-queried rather than reuse its previous
action. We compared the value of a fresh query with that of holding the previous action
under the composite policy induced by the gate, and proposed a query--hold gate that
estimates the query--hold gap with an action-conditioned Q ensemble and holds the
previous action when the persistence value, after a disagreement penalty, exceeds the
query value. In a physics-based 1-vs-1 simulation, the gate reduced the deployment-time
policy-query rate relative to full-query proximal policy optimization and achieved a
higher mean win rate than a rate-matched random gate, while five-seed win-rate intervals
overlapped with full-query PPO, so no win-rate gain is claimed.

These findings are limited by value-based timing in non-stationary, partially observable
settings: the ensemble must track a policy that changes during training, and action
coverage in held regions depends on training-time audit queries. The bounds assume a
fixed target policy and exact action values, and therefore do not extend to the neural
implementation. Wall-clock time, embedded-hardware latency, and memory were not
measured, and evaluation used one rule-based opponent and a discrete action set. Future
work will pursue faster online value estimation, coverage guarantees for held actions,
and evaluation with multiple opponents and continuous-action control.
```

**改动说明**

1. **恰好两段，约 215 词**：处于 180–350 最佳区间，低于 400 警告线与 550 失败线。
2. **第 1 段**：本文做什么（问题）+ 方法名与机制一句 + 定性主结论（0 个数字，避免新数字；若保留数字，至多 1 个且带 CI）。时态：本文做过的事用过去时（02 §11.3；05 §3.3）。
3. **第 2 段**：根本局限两条（非平稳/覆盖；定理假设与实现的边界）+ 未测项与场景边界 + 3 条与局限一一对应的未来工作；不写参数清单，不写 8 条方向。
4. **删除**：主表数字复述（14 → 0 个 `%`/`\pm`）、定理假设复述、贡献清单、新引文、三连排比、`transformative`/`holistic`/`delve`/`pivotal`/`shed light`/`pave the way`。
5. 与摘要不出现 >8 词连续重复；与 Discussion 的局限不照抄同一句（Discussion 给完整失效模式，结论只留 1–2 条根本局限）。

**规则归属**：00 铁律 8、9、10；02 §11.1–§11.4、§13.3；05 §2 家族 3/5/6，§3.3、§4H #37–40；`audit_paper.py` Conclusions Compliance Gate（`concl_word_count`、`concl_paragraphs`、`concl_numeric`、`concl_em_dash`）。

---

## 11. Appendix 补丁 Remark：把审稿回复留在回复信里

**问题诊断**

- 附录出现 `Remark A.4 (Response to Reviewer 2, Comment 3)` 与 `We thank the reviewer ... we would like to emphasize ...`：审稿回复原文被贴进正文，形成语域断层（05 §2 家族 8；[rebuttal_letter_template.md](rebuttal_letter_template.md) 核心纪律）。
- 括号内自辩与嵌套括号：`the bound (which, strictly speaking, holds only when ... (see Section 4-C) and, as we clarify here, is meant to be qualitative) remains informative`。
- `should not be read as a universal law`、`We make no claim about its tightness` 是防御性免责（05 家族 4）。
- 同一段被粘贴两次，记号不一致：`\gamma_Q`、`\gamma_{Q}=\gamma_{target}`、`Thm. 3`、`Theorem 3`、`G2` 与表号混用（05 家族 7；03 铁律 10）。
- 没有指向 Gap Table 与证明位置；读者无法判断该条件影响哪一步。

**Before**

```latex
\paragraph{Remark A.4 (Response to Reviewer 2, Comment 3).}
We thank the reviewer for pointing out that the proof of Theorem~3 does not cover the
case $\gamma_Q \ne \gamma$. We would like to emphasize that this does not affect the
main claims of the paper, and the bound should not be read as a universal law; rather,
the bound (which, strictly speaking, holds only when $\gamma_Q = \gamma$ (see
Section~4-C) and, as we clarify here, is meant to be qualitative) remains informative.
We make no claim about its tightness.

[Duplicate paragraph pasted again; notation mixes $\gamma_{Q}=\gamma_{target}$,
"Thm.~3", "Theorem 3", and "G2" without a table reference.]
```

**After（附录正文）**

```latex
\begin{remark}\label{rem:discount-gap}
The bound in Theorem~\ref{thm:gating-bound} assumes $\gamma_Q = \gamma$. In the
implementation, $\gamma_Q = 0.999$ and $\gamma = 0.99$; the resulting mismatch is
recorded as gap G2 in Table~\ref{tab:gap}, and the bound does not cover this case. The
proof uses $\gamma_Q = \gamma$ only in Step~2 of Appendix~B.3, where the target in
Eq.~\eqref{eq:td-target} is evaluated with the same discount as the performance
objective.
\end{remark}
```

**After（审稿回复信，留在 response letter 中）**

```latex
Response to R2.3: We thank the reviewer for pointing out that the proof of Theorem 3
does not cover the case $\gamma_Q \ne \gamma$. The manuscript now states the condition
explicitly in Remark~A.4, records the mismatch $\gamma_Q = 0.999$, $\gamma = 0.99$ as
gap G2 in Table~5, and notes that the bound does not cover this case. The revised proof
identifies Step~2 of Appendix~B.3 as the only place where $\gamma_Q = \gamma$ is used.
```

**改动说明**

1. **回复与正文分离**：“We thank the reviewer”“We would like to emphasize” 留在回复信；论文只写事实、条件与交叉引用。
2. **删除防御性语言**：“should not be read as a universal law”“We make no claim about its tightness”“meant to be qualitative” 全部删除；条件已经由 Remark 与 Gap Table 明确，无需再自我审查。
3. **统一记号与编号**：所有 `\gamma_Q`、`\gamma` 使用 LaTeX 符号；`Theorem~\ref{thm:gating-bound}`、`Table~\ref{tab:gap}`、`Appendix~B.3` 用 `\ref` 自动编号；不再混用 `Thm. 3` 与 `Theorem 3`。
4. **删除重复段**：只保留一处；重复段属于跨节/跨位置复制（05 家族 7）。
5. **指向 Gap Table 与证明步骤**：给出 G2、具体数值与使用条件的位置，读者可核验；符合 03 §5 的缺口表与 03 §4.2 的证明可追溯要求。
6. 回改后重跑 `audit_paper.py --strict`（检查 `em_dash`、`double_paren_defensive`、假设一致性与 AI 分）与 `check_tex_hygiene.py --strict`（检查重复标签/引用）。

**规则归属**：00 铁律 5、9、10；03 §0 规则 2/10、§4.2、§5；05 §2 家族 4/7/8，§5.1 第 6–8 步；[rebuttal_letter_template.md](rebuttal_letter_template.md) §1；`audit_paper.py`：`remark_defensive_opener`、`we_make_no_claim`、`should_not_be_read_as`、`double_paren_defensive`、`duplicate_phrases`。

---

## 12. 改写动作速查表

| 看到什么 | 改成什么 | 先查 |
|---|---|---|
| `not X, but Y` / `What matters is ...` | 直接写 Y 的定义、公式或机制；差异用可核查句子 | 05 家族 2；铁律 9 |
| 成对 `---...---` 插入语 | 拆成独立句、逗号从句或移入 Remark/脚注 | 05 家族 1；铁律 9 |
| 定理/案例里的嵌套括号辩护 | 一条限制只留一处（Assumption / Gap Table / Limitations / Remark）；删除其余 | 05 家族 4；03 §4/§5 |
| “不是启发式”“不声称紧”“不是普适规律” | 删除；把适用范围写进 Assumption 或 Scope 段 | 03 §5.5；05 家族 4 |
| 文学隐喻（ladder、blind spots、brake、ribbon、echoing） | 对象 + 操作 + 数值或公式 | 05 家族 5 |
| “superior performance / significantly outperforms” | 指标 + 均值 + CI + 种子数 + 基线 + 检验 + 效应量；CI 重叠时明确不声称差异 | 04 §2.6；铁律 6 |
| 把“区间重叠”说成“等效/保留性能” | 改“当前样本量不足以分辨差异”；等效性需 TOST 与预设边界 | 04 §2.6 |
| 一行伪代码写三件事 | 每行一个原子步骤；补 Require/Ensure 与循环；训练/部署差异显式 | 02 §8.4；03 §6.6 |
| 引言里的结果表 / 行间公式 / 超参数 | 分别移到 §5、§2 或 §3、实验设置或附录 | 02 §5.5；`audit_paper.py` |
| 单句 ≥8 个 `\cite` | 按主题拆段，每句 1–3 篇；概念表无数值 | 02 §6；`audit_paper.py` |
| 800 词结论 | 两段 200–300 词；第 1 段方法 + 定性结论，第 2 段局限 + 对应未来工作 | 02 §11；铁律 8 |
| 案例研究四层免责 | 一句事实 + 一句“illustrative, not statistical evidence”，选择规则进正文/图注 | 04 §3.3 |
| 附录中的审稿回复原文 | 移入回复信；正文只留干净的 Remark + 交叉引用 | [rebuttal_letter_template.md](rebuttal_letter_template.md) |
| 同一数字在不同节舍入不同 | 回到 `numbers.json` 唯一值；各节同一精度 | 04 §0 规则 13；铁律 6 |
| 跨节同一长句出现两次 | 按 02 §13.2 的主位重写其中一处为指针或不同功能 | 02 §13；铁律 10 |

---

## 13. 改写后必跑命令

```bash
python tools/audit_paper.py <tex> --strict --format both --out reports/audit
python tools/check_tex_hygiene.py <tex> --strict --format both --out reports/hygiene
python tools/verify_citations.py <tex> --strict --check-crossref --format both --out reports/citations
python tools/check_highlights.py submission/highlights.txt --strict   # Elsevier
python tools/estimate_length.py <tex> --journal all
```

- `audit_paper.py --strict`：退出码 0 才通过；重点看 Introduction/Conclusions 门禁、AI 指纹总分（默认阈值 45）、Seam Discontinuity、Cross-Section Duplicate Phrases、Comment Hygiene 与 Prioritized Hit List。
- `check_tex_hygiene.py --strict`：退出码 0 才通过；重点看未定义引用/标签、缺图、图注标点、overfull、空白浮动页与孤儿图。
- `verify_citations.py --strict --check-crossref`：退出码 0 才通过；未定义引用、重复 key、high issues 为 0；在线 DOI 结果仍须人工复核，并完成第三层“是否支持该句主张”的核验。
- 改写只改表达，不改数字、公式、定理条件、引用与结论；任何科学内容变更必须回到 `EVIDENCE_INVENTORY` 与锁定件更新后再全量重跑。
