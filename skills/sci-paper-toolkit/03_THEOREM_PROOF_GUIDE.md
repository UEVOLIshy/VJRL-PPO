# SCI 论文定理、证明与数学表述规范指南

**文档编号**：SCI_Paper_Toolkit 03  
**文档性质**：可复用规范，适用于 Automatic Control、Aerospace Guidance/Dynamics、Theoretical/Applied AI 三类稿件  
**版本 / 日期**：v2.1 / 2026-12-28  
**依据来源**：`research_notes/web_sources_digest.md` 中已核验的 Halmos、Knuth、IEEE Editorial Style Manual、IEEE CSS Reviewer Guidelines、IEEE TAC / Automatica / AST 规范条目。本文不引入未核验的期刊规则、费用、影响因子或引文。

**v2.1 更新（2026-12-28，依据 the proposed configuration 试投稿外部评审事实核查）**：新增 §1.7 符号跨载体一致与 SI 单位统一、§4.7 定理非平凡性与 `Assumption → Lemma → Theorem` DAG 门禁、§4.8 通用 vs 发明公式判定规则；修订 §5.3、§5.6、§6.8——完整 Gap Table 移出 Method 正文，归入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md`（或经批准的紧凑附录），Method 末尾只留 2–3 句中性 `Scope of analysis` 指针；同步修订 §0 规则 3/8、§2.2、§4.1、§6.3、§7 清单。

**使用方式**：本文件按“规则、理由、检查方法”组织。文中的反例均标注 `WRONG`，正例均标注 `RIGHT`。LaTeX 片段按 `cas-dc.cls`、`IEEEtran.cls` 及 `amsmath` 兼容方式给出。

**配套文档**：`01_JOURNAL_STANDARDS_MATRIX.md`（期刊标准与模板）、`02_SECTION_BLUEPRINTS.md`（分节写作）、`04_EXPERIMENTS_STATS_FIGURES.md`（实验统计与图表）、`05_ANTI_AI_STYLE_GUIDE.md`（去 AI 风格与审稿风控）。

---

## 0. 十条硬性规则

1. 每个符号在首次出现处定义；同一符号在全文只表达一个含义。
2. 定理陈述只包含前提、结论与保证；辩护性括号、实现说明、文献比较全部移到紧随其后的 `Remark`。
3. 证明中使用的每个假设必须在定理之前以编号 `Assumption` 显式出现；不得把假设藏在证明步骤中。定理头列出的每个 `Assumption` 与 `Lemma` 必须在证明中被显式调用；假设重述结论的恒真/平凡命题不得称 `Theorem`，须降级为 `Remark` 或 `Design Guideline`（§4.7）。
4. 行间公式是句子的语法成分，按语法加逗号或句号；不得使用 `We have:` 引出公式。
5. 只对正文、附录或其他公式实际引用的公式编号；作为里程碑且后文引用的公式才编号。
6. 概念清楚、长度可控的证明放正文；多页推导、辅助引理和测度论细节放附录；正文在定理后先给证明思路。
7. 任何极限与期望交换、收敛性断言、算子正则性断言，必须写出所需条件；不得只写“由收敛性可知”。
8. 理论假设与代码实现之间的每一条差距，必须进入第 5 节的 Assumption-vs-Implementation Gap Table（默认写入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md`；主文 Method 正文不放完整缺口表，见 §5.6）。
9. 没有证明 Lyapunov 函数、闭环稳定性或收敛速率时，正文不得使用 `Lyapunov stable`、`closed-loop stability`、`guaranteed convergence` 等表述。
10. 定理、引理、命题、推论、假设、定义、注记使用统一的 LaTeX 环境；编号、引用和证明位置必须可追溯。

---

## 1. 符号体系与符号纪律

### 1.1 排版类别与字体约定

一条符号的字体承载类型信息。控制类与航空航天类期刊要求粗体向量和矩阵、花体集合、正体单位与算子名保持一致。以下约定应在全文和附录中统一执行，不得在某一节临时改变。

| 类别 | LaTeX 形式 | 示例 | 规则 |
|---|---|---|---|
| 标量、参数、索引 | 小写斜体 | `x`, `\gamma`, `\theta_\pi`, `t`, `k` | 参数和索引不得使用粗体 |
| 向量 | 粗体小写 | `\mathbf{x}`, `\mathbf{v}`, `\boldsymbol{\eta}` | 默认列向量；需显式给维数 |
| 矩阵、增益 | 粗体大写 | `\mathbf{A}`, `\mathbf{K}`, `\mathbf{I}_n` | 增益矩阵与标量增益分开命名 |
| 集合、空间、动作集 | 花体 | `\mathcal{S}`, `\mathcal{A}`, `\mathcal{X}`, `\mathcal{D}_Q` | 首次出现给出元素类型 |
| 数集、实数空间 | 黑板粗体 | `\mathbb{R}`, `\mathbb{R}^n`, `\mathbb{N}` | 不写 `R^n` 或 `IR^n` |
| 算子、映射 | 花体或正体算子名 | `\mathcal{T}^{\widetilde{\pi}}`, `\operatorname{Proj}`, `\operatorname{Std}` | 算子必须给出定义域和值域 |
| 随机变量 | 大写斜体或希腊字母 | `X_t`, `Z`, `\xi` | 与实现值 `x_t` 区分 |
| 期望、概率、方差 | 黑板粗体或正体算子 | `\mathbb{E}`, `\mathbb{P}`, `\operatorname{Var}`, `\operatorname{Cov}` | 不写 `E[...]`、`Var[...]` 混排 |
| 指示函数 | 统一一种写法 | `\mathbb{I}\{\cdot\}` 或 `\mathbf{1}\{\cdot\}` | 全文只选一种，不得混用 |
| 范数、内积、绝对值 | 范数用双竖线，内积用尖括号 | `\lVert\cdot\rVert_2`, `\lVert\cdot\rVert_\infty`, `\langle\cdot,\cdot\rangle` | 下标说明范数类型 |
| 函数空间 | 标准正体或花体 | `C^1`, `L^2`, `\mathcal{L}_2`, `H^\infty` | 首次出现给出定义域、范数 |
| 单位 | 正体，数字与单位间不断行空格 | `0.2~\mathrm{s}`, `5~\mathrm{m/s}`, `120~\mathrm{M}` | 单位不用斜体，不写 `0.2s` |
| 百分数、百分点 | 百分号正体；百分点写全或定义 | `57.83\%`, `2.41 percentage points` | 区分相对变化与百分点差 |

补充规则：

- 转置统一使用 `\top`，不使用 `'`。IEEE TAC 的稿件规范明确要求使用 `\top` 而非撇号。例如 `\mathbf{A}^\top\mathbf{x}`，不写 `\mathbf{A}'\mathbf{x}`。
- 单位矩阵使用 `\mathbf{I}_n`，不写裸 `I`。裸 `I` 容易与索引集合、区间、指示变量、电流或惯性矩混淆。
- 向量默认列向量。若采用行向量，必须写 `\mathbf{x}^\top`，并在首次出现时说明。
- 欧氏空间写 `\mathbb{R}^n`；函数空间写 `\mathcal{L}_2` 或 `L^2` 时，必须同时说明定义域、内积或范数。不得只在符号表中写 `L_2` 而不给范数定义。
- 微分符号在积分中写 `\mathrm{d}t`；偏微分写 `\partial_t`；差分写 `\Delta t`。时间步长与连续时间变量不得同名。
- 多字母算子名用 `\operatorname{}` 或 `\mathrm{}`，例如 `\operatorname{Std}_k`、`\operatorname{OOD}`、`\operatorname{clip}`、`\operatorname{supp}`。不得把 `Std`、`Var`、`MAE` 直接排成斜体变量乘积。
- 数学中的 `min`、`max`、`log`、`exp`、`arg` 使用标准算子：`\min`, `\max`, `\log`, `\exp`, `\arg\min`。不得写 `min_x`。
- 概率空间若出现测度论断言，写 `(\Omega,\mathcal{F},\mathbb{P})`；随机变量声明为 `\mathcal{F}`-可测；期望存在性条件写明可积或有界。
- 集合基数写 `\lvert\mathcal{A}\rvert`；条件概率写 `\mathbb{P}(A\mid B)`；条件期望写 `\mathbb{E}[X\mid \mathcal{F}_t]`。条件竖线用 `\mid`，集合分隔用 `\colon` 或 `\mid`，不得在同一个公式中混用两种含义。
- 算法、表格、图中的符号必须与正文一致；图轴标签、图例、表头不得另起一套记号。

### 1.2 单符号单含义规则与高风险冲突

**规则**：一个符号只能表达一个对象。若同一字母在不同语境下承担不同角色，必须加下标、上标或改用不同字母。局部作用域的求和索引可以复用，但不得与全局对象同名。

以下冲突在控制、强化学习与航空航天交叉稿件中高频出现，应在写作初期一次性消除。

| 冲突符号 | 常见含义 A | 常见含义 B | 常见含义 C | 处理方式 |
|---|---|---|---|---|
| `K` | 反馈增益（标量或矩阵） | Q 集合成员数 | 最大保持步长 | 反馈增益用 `K_p`、`K_d` 或 `\mathbf{K}`；集合规模用 `K_Q`；保持上限用 `K_{\max}`；固定保持间隔用 `K_{\mathrm{fix}}` |
| `N` | 时域长度 | 样本数 | 智能体数量 | 时域用 `T` 或 `N_T`；样本数用 `N_s`、`N_q`、`N_Q`；智能体数用 `N_{\mathrm{ac}}` |
| `T` | 终端时刻 | 转置 | 算子 | 转置永远用 `\top`；算子用 `\mathcal{T}`；终端时刻用 `T` 并在首次出现定义 |
| `\gamma` | 原始 MDP 折扣 | Q 学习折扣 | 风险或正则系数 | 原始折扣写 `\gamma`；Q 折扣写 `\gamma_Q`；若取相等，明确写 `\gamma_Q=\gamma`；其他用途改用 `\rho`、`\mu` |
| `\beta` | 保守系数 | 温度系数 | 折扣或权重 | 门控保守系数写 `\beta` 并在首次出现定义；其他用途改用 `\beta_{\mathrm{temp}}` 或不同字母 |
| `\epsilon` | PPO 裁剪参数 | 估计误差 | 审计概率 | 裁剪参数写 `\epsilon_{\mathrm{clip}}`；值估计误差写 `\epsilon_Q`；审计概率写 `\epsilon_{\mathrm{audit}}` |
| `\delta` | TD 残差 | 高概率置信参数 | Dirac 分布 | TD 残差写 `\delta_t` 或 `\delta_i`；置信参数写 `\delta_0`；Dirac 写 `\delta_{a}` 并定义 |
| `d` | episode 终止标志 | 维数 | 距离或度量 | 终止标志写 `d_t`；维数写 `n_x`、`n_a` 或 `\dim(\cdot)`；距离写 `d(\cdot,\cdot)` 或 `\operatorname{dist}` |
| `\lambda` | GAE 参数 | 特征值 | 拉格朗日乘子 | GAE 参数写 `\lambda`；特征值写 `\lambda_i(\cdot)`；乘子写 `\mu` 或 `\lambda_{\mathrm{Lag}}` |
| `p` | 概率 | 压力 | 位置 | 概率写 `p(\cdot)` 或 `\mathbb{P}`；位置写 `\mathbf{p}`；压力写 `p_{\mathrm{amb}}` |
| `M` | 大常数 | 样本批次 | 导弹数量 | 常数写 `M` 并在使用处给出存在性；导弹数写 `N_{\mathrm{ms}}`；批次写 `M_b` |
| `Q` | 动作价值函数 | 过程噪声协方差 | 流量 | 动作价值写 `Q_k`、`Q^{\widetilde{\pi}}`；协方差写 `\mathbf{Q}_w` 或 `\mathbf{W}`；其他用途换字母 |
| `V` | 状态价值函数 | 速度 | Lyapunov 函数 | 状态价值写 `V^{\pi}`、`V_\omega`；速度写 `\mathbf{v}`；Lyapunov 函数写 `V_{\mathrm{Lyap}}` 并说明未使用稳定性证明时不得混用 |

**检查方法**：

1. 建立符号总表，列出每个符号、类型、定义、首次出现位置、作用域。
2. 对 `K`、`N`、`T`、`\gamma`、`\beta`、`\epsilon`、`\delta`、`d`、`\lambda`、`p`、`M`、`Q`、`V` 做全文检索，逐处核对含义。
3. 检查每个下标是否在首次出现前定义；检查每个上标是否与定义一致。
4. 检查同一对象在摘要、正文、附录、图、表、算法中是否使用同一符号。
5. 检查是否存在只在图中出现、正文从未定义的符号。

### 1.3 类型、维数与定义域检查

数学表述的严谨性首先是类型正确。以下检查应逐式执行：

- 向量与矩阵维数匹配。若 `\mathbf{x}_t\in\mathbb{R}^{n_x}`、`\mathbf{A}\in\mathbb{R}^{n_x\times n_x}`，则 `\mathbf{A}\mathbf{x}_t` 合法；`\mathbf{A}^\top` 的维数必须明确。
- 集合与元素区分。写 `x_t\in\mathcal{X}`，不写 `x_t\in X`；写 `\mathcal{A}=\{1,\dots,10\}`，不写 `a\in 10`。
- 函数定义域与值域明确。价值函数写 `Q_k\colon\mathcal{X}\times\mathcal{A}\to\mathbb{R}`；策略写 `\pi_{\theta_\pi}\colon\mathcal{H}\to\Delta(\mathcal{A})`，其中 `\Delta(\mathcal{A})` 为概率单纯形；不得只写 `\pi(a\mid h)` 而不定义 `\mathcal{H}`。
- 随机变量与实现值区分。若 `x_t` 是随机状态，写 `X_t` 或明确声明“以下 `x_t` 表示随机信息状态”；期望写 `\mathbb{E}_{x_t\sim d^{\pi}}[\cdot]`，并定义分布 `d^{\pi}`。
- 条件分布、转移核与密度区分。离散动作写 `\sum_{a\in\mathcal{A}}`，连续动作写 `\int_{\mathcal{A}}`；不得混用求和与积分。
- 算子定义域写清。例如 `\mathcal{T}^{\widetilde{\pi}}` 作用于有界函数空间 `B(\mathcal{X}\times\mathcal{A})`，并写出范数 `\lVert\cdot\rVert_\infty`；收缩性结论必须说明是哪一个空间上的范数。
- 约束集合写清。如 `\mathcal{U}=\{\mathbf{u}\in\mathbb{R}^m:\lVert\mathbf{u}\rVert_\infty\le u_{\max}\}`；不得只写“控制受限”。
- 时间指标写清。离散时间 `t\in\mathbb{N}_0` 或 `t=0,\dots,T`；连续时间 `t\ge 0`；终止时刻 `T` 是否随机必须说明。
- 常数写清。`R_{\max}`、`L_Q`、`M`、`C` 等必须在定理陈述或定义中给出含义、量纲和依赖关系；不得出现“其中 `C` 为常数”而不说明依赖对象。

### 1.4 单位、数值与符号排版

- SI 单位使用正体，数字与单位之间用不断行空格 `~` 或 `\,`：`0.2~\mathrm{s}`、`5~\mathrm{m/s}`、`240~\mathrm{km}`、`8500~\mathrm{m}`、`5~\mathrm{Hz}`、`120~\mathrm{M}`。
- 力矩与角动量统一写 `[torque limit]`、`[momentum limit]`；同一物理量的 SI 单位全文只有一种写法，不得混用 `Nm`、`N m`、Unicode `N·m` 或斜体单位；图轴、图例与表头同样使用 `\mathrm{N\cdot m}`、`\mathrm{N\cdot m\cdot s}`。
- 范围使用 en dash：`240--300~\mathrm{km}`；负号使用数学负号：`-35^\circ`；角度使用 `^\circ`。
- 百分数写 `57.83\%`；百分点差写 `2.41~\mathrm{pp}` 或 `2.41 percentage points`。当基期不同，不得把百分点差写成百分比变化。
- 数量级写 `1.2\times 10^{8}` 或 `120~\mathrm{M}`；全文统一。
- 表格中的数值精度一致；正文引用表格时不得四舍五入成不同数值，除非明确标注“约”。
- 数学公式中的单位不得用斜体变量代替：不写 `0.2s`，写 `0.2~\mathrm{s}`；不写 `5m/s`，写 `5~\mathrm{m/s}`。
- 句首引用图写 `Figure~1`，句中写 `Fig.~1`；公式引用写 `Eq.~(\ref{eq:...})`；章节引用写 `Section~\ref{sec:...}`；附录引用写 `Appendix~A`。同一稿件中保持统一。

### 1.5 符号总表模板

符号总表放在问题表述之后或附录开头。表格不是定义的替代品；每个符号仍应在正文首次出现时给出定义。建议规模为 20 至 35 行；超过 40 行时拆分为“系统与状态”“策略与价值”“算法与统计”三张表。

Markdown 模板：

| 符号 | 类型 | 定义 | 定义域/取值 | 首次出现 | 备注 |
|---|---|---|---|---|---|
| `\mathcal{S}` | 集合 | 全局状态空间 | `\mathcal{S}\subseteq\mathbb{R}^{n_s}` | Sec. 2.2 | 智能体不可直接访问 |
| `\mathcal{A}` | 有限集 | 离散动作集 | `\{1,\dots,10\}` | Sec. 2.2 | `\lvert\mathcal{A}\rvert=10` |
| `x_t` | 向量（随机） | 在线信息状态 | `\mathcal{X}\subseteq\mathbb{R}^{n_x}` | Eq. (3) | 由局部观测历史构造 |
| `a_t` | 标量（离散） | 时刻 `t` 执行动作 | `\mathcal{A}` | Eq. (4) | 不表示动作分布 |
| `\pi_{\theta_\pi}` | 随机策略 | PPO 策略 | `\mathcal{H}\to\Delta(\mathcal{A})` | Eq. (5) | 参数 `\theta_\pi` |
| `g(x_t)` | 指示函数 | 名义门控决策 | `\{0,1\}` | Eq. (8) | 1 为查询，0 为保持 |
| `\widetilde{\pi}` | 复合策略 | PPO 与门控的复合行为 | `\mathcal{X}\to\Delta(\mathcal{A})` | Eq. (9) | 训练分布与部署分布须区分 |
| `Q_k` | 函数 | 第 `k` 个价值网络 | `\mathcal{X}\times\mathcal{A}\to\mathbb{R}` | Eq. (10) | `k=1,\dots,K_Q` |
| `K_Q` | 正整数 | Q 集合成员数 | `\mathbb{N}_+` | Sec. 3.2 | 不表示增益或保持上限 |
| `\gamma_Q` | 标量 | Q 学习折扣 | `(0,1)` | Eq. (10) | 与原始折扣 `\gamma` 区分 |
| `K_{\max}` | 正整数 | 最大保持步数 | `\mathbb{N}_+` | Eq. (18) | 不是集合规模 |
| `\epsilon_{\mathrm{audit}}` | 标量 | 审计查询概率 | `(0,1]` | Eq. (22) | 部署时置 0 须明示 |
| `N_q` | 随机整数 | 单回合查询次数 | `\{0,\dots,T\}` | Sec. 3.4 | 与总步数 `N` 区分 |

LaTeX 模板见第 6.8 节。

### 1.7 符号跨载体一致与 SI 单位统一

**符号跨载体一致（正文 ↔ 图轴/图例/表头/算法）**：正文公式、图轴标签、图例、表头与算法必须使用同一符号与同一下标。正文写 `\sigma_k`（第 `k` 拍），图轴就不得写 `\sigma_t`；若图轴改用 `t`，正文也统一为 `t`，或在图注明确 `t\equiv k`。这类不一致按 HARD FAIL 处理，逐项修复后才可投稿。

**SI 单位单一格式**：同一物理量、同一量纲在全文只有一种写法：
- 力矩：`[torque limit]`；
- 角动量：`[momentum limit]`；
- 速度 `5~\mathrm{m/s}`、时间 `0.05~\mathrm{s}`、频率 `20~\mathrm{Hz}`、角度 `1.2^\circ`。

禁止 `Nm`、`N m`、`N·m`、`Nms`、`m/s` 与 `\mathrm{m\,s^{-1}}` 混写；单位正体，数字与单位间用 `~`。图轴单位同样写在括号中并用同一格式，如 `(\mathrm{N\cdot m\cdot s})`。

**检查方法**：
1. 从每张图、每个表头、每个算法块提取符号与单位，与符号总表（§1.5）逐项比对；差异逐条记为 finding。
2. 全文检索单位写法：`grep -nE "(N\\\\cdot m|N m|Nm|N·m|N\\\\,m)" paper.tex` 与图件脚本中的轴标签，确认只出现一种。
3. 检查图轴下标与正文下标是否一致；若图中使用仿射变换后的量（如毫秒、度），图注写明换算关系。

---

## 2. 形式化环境的逻辑层级

### 2.1 环境选择表

| 环境 | 用途 | 典型内容 | 不应使用的情形 | 编号与引用 |
|---|---|---|---|---|
| `Assumption` | 外部条件、模型假设、数据条件、正则性条件 | 紧性、Lipschitz、有界奖励、正概率、Robbins-Monro 条件 | 需要证明的结论；可从其他假设推出的条件 | 独立编号 `A1`、`A2`；定理引用 `Assumptions A1--A3` |
| `Definition` | 引入新对象、新性质、新记号 | 复合策略、查询优势、可靠性指标 | 需要证明的命题；循环定义 | `Definition 1`；首次使用前出现 |
| `Lemma` | 辅助性已证结果 | 收缩性、代数不等式、覆盖数估计 | 论文核心贡献；独立成立的主结果 | `Lemma 1`；证明可在正文或附录 |
| `Proposition` | 独立但次要的命题 | 性质刻画、等价条件、局部结论 | 与主定理同等重要的核心结果 | `Proposition 1` |
| `Theorem` | 论文核心断言 | 性能界、收敛性、改进保证、误差传播 | 仅对特定数值算例成立的观察 | `Theorem 1`；必须自包含 |
| `Corollary` | 定理由来的直接推论 | 特例、参数选择下的简化界 | 需要额外独立假设的结果 | `Corollary 1`；明确引用来源定理 |
| `Remark` | 解释、适用范围、与文献关系、实现注意事项 | 假设讨论、界的经济含义、数值解释 | 提出未经证明的新断言；承载关键假设 | 可不编号或 `Remark 1` |
| `Algorithm` | 过程描述 | 训练流程、门控步骤、估计过程 | 替代定理陈述；隐含正确性证明 | `Algorithm 1`；正确性另设命题 |

使用规则：

- `Assumption` 只写条件，不写结论。不得写“假设策略是最优的”，除非论文的目标就是条件性刻画。
- `Definition` 必须可判定或可操作。写“称 `x` 为可靠”必须给出 `\mathcal{R}_t` 的数学定义或明确的操作定义。
- `Lemma` 不因名称“引理”而降低严谨性。引理的假设与证明必须与定理同等完整。
- `Theorem` 必须自包含：读者只读定理陈述即可知道前提、对象、量化范围和结论。不得要求读者先读证明才能理解定理在说什么。
- `Corollary` 必须写出由哪个定理推出；若需要额外条件，必须写在该推论中。
- `Remark` 不得引入证明所依赖的隐藏假设。若某个条件只在 `Remark` 中出现且证明使用，必须提升为 `Assumption` 或定理前提。

### 2.2 依赖 DAG 规则

形式化环境的组织是一个有向无环图。节点是 `Assumption`、`Definition`、`Lemma`、`Proposition`、`Theorem`、`Corollary`；边表示“在陈述或证明中使用”。

规则：

1. **无前向未定义符号**：任何节点中出现的符号，必须在该节点之前的 `Definition`、`Assumption` 或该节点自身的参数列表中定义。允许定理陈述中直接引入局部变量并用 `where` 说明。
2. **无前向未证依赖**：定理依赖的引理必须在定理之前陈述；若引理证明在附录，仍应在正文定理之前陈述引理。不得在证明中首次引入一个未在正文出现的引理。
3. **无隐藏假设**：证明中每一处使用紧性、有界性、Lipschitz 连续性、可测性、独立性、正概率、步长条件、遍历性、马尔可夫性、可积性，都必须在某个 `Assumption` 或定理前提中找到对应条目。
4. **无循环依赖**：不得用定理证明引理，再用引理证明定理；不得用推论证明来源定理。
5. **假设最小化**：若某假设在全文任何证明中都未使用，删除它；若只在 `Remark` 中使用，不得列入定理前提。定理头“under Assumptions A1--A3”中的每个编号都必须在证明中被实际调用；悬空引用按 §4.7 测试 1 判 HARD FAIL。
6. **共享假设集中声明**：多条定理共用同一组条件时，在第 2 节或方法论开头集中列出 `A1` 至 `A6`，各定理只引用所需子集，避免在每条定理中重复长句。
7. **变体假设分开编号**：如 `A4a`（紧性）与 `A4b`（Lipschitz）可以分别引用；不要把两个可分离条件塞进同一个编号。
8. **依赖关系可审计**：每条定理的证明首行或证明末尾写明使用的假设编号和引理编号；附录证明标题写“Proof of Theorem X”。审计时按 §4.7 逐条核对定理头声明与证明调用是否双向一致。

以 AST 类稿件常见的命题链为例，依赖关系可写成下表。该表用于说明结构，不代替具体稿件中的实际依赖。

| 节点 | 内容 | 直接依赖 | 证明位置 | 备注 |
|---|---|---|---|---|
| `A1` | 动作集有限，`\lvert\mathcal{A}\rvert<\infty` | 无 | Sec. 2 | 求和与最大值存在 |
| `A2` | `\gamma_Q\in(0,1)` | 无 | Sec. 2 | 收缩性 |
| `A3` | 奖励有界，`\lvert r\rvert\le R_{\max}` | 无 | Sec. 2 | 价值有界 |
| `A4` | `\mathcal{X}` 紧，`Q_k` 为 `L_Q`-Lipschitz | 无 | Sec. 3 | 覆盖数界 |
| `A5` | `\pi_{\theta_\pi}(a\mid h)\ge p_{\min}>0`，`\epsilon_{\mathrm{audit}}>0` | 无 | Sec. 3 | 覆盖与一致性 |
| `A6` | 步长满足 Robbins-Monro 条件 | 无 | Sec. 3 | 随机逼近收敛 |
| `Definition 1` | 复合策略 `\widetilde{\pi}` | 无 | Sec. 3.1 | 依赖门控 `g` |
| `Definition 2` | 复合 Bellman 算子 `\mathcal{T}^{\widetilde{\pi}}` | `Definition 1`, `A1` | Sec. 3.2 | 定义域 `B(\mathcal{X}\times\mathcal{A})` |
| `Lemma 1` | `\mathcal{T}^{\widetilde{\pi}}` 为 `\gamma_Q`-压缩 | `Definition 1--2`, `A1--A2` | Appendix A.1 | Banach 不动点 |
| `Theorem 1` | 拟合 Q 迭代误差上界 | `Lemma 1`, `A3` | Appendix A.2 | 依赖 `\epsilon_j` |
| `Theorem 2` | 精确 Q 下门控的策略改进 | `Definition 1`, `A1` | Appendix A.3 | 需 `Q_k=Q^{\widetilde{\pi}}` |
| `Theorem 3` | 近似 Q 下门控性能损失与高概率界 | `Theorem 1`, `A3--A4` | Appendix A.4 | 需 `N(\varepsilon)\delta_0<1` |
| `Theorem 4` | 审计查询的覆盖与一致性 | `A5--A6` | Appendix A.5 | 需访问无穷多次 |
| `Theorem 5` | 查询受限梯度估计的无偏性与方差 | `A1`, `A5` | Appendix A.6 | 需零均值条件 |
| `Theorem 6` | 性能分解 | `Theorem 1`, `Theorem 3` | Appendix A.7 | 组合界 |

**检查方法**：

- 画出依赖表或依赖图；对每条边确认目标节点在源节点之后陈述。
- 对每条证明，用荧光笔标出每个“by”“using”“since”“from”所引用的假设、引理或定理；未标出的步骤视为待补。
- 检查定理中是否出现“under standard conditions”“with usual regularity”等未编号措辞。

### 2.3 假设的写法

一条可审稿的假设应满足四个条件：可判定、可量化、与实现可对照、在证明中被实际使用。

**写法结构**：

```latex
\begin{assumption}\label{ass:bounded-reward}
For all $(x,a)\in\mathcal{X}\times\mathcal{A}$, the reward satisfies
$\lvert r(x,a)\rvert\le R_{\max}<\infty$.
\end{assumption}
```

**反例与修正**：

| 不合格写法 | 问题 | 合格写法 |
|---|---|---|
| “奖励是有界的。” | 无量化范围、无常数定义 | `\lvert r(x,a)\rvert\le R_{\max}` 对所有 `(x,a)` 成立，`R_{\max}<\infty` |
| “策略具有足够的探索。” | 不可判定、不可对照代码 | `\pi_{\theta_\pi}(a\mid h)\ge p_{\min}>0` 对所有 `(a,h)` 成立 |
| “信息状态空间近似紧。” | “近似”无数学含义 | `\mathcal{X}` 为 `\mathbb{R}^{n_x}` 中的紧集，`Q_k` 在 `\mathcal{X}` 上 `L_Q`-Lipschitz |
| “Q 网络训练得足够好。” | 把结论当假设 | `\lVert Q_k(x,\cdot)-Q^{\widetilde{\pi}}(x,\cdot)\rVert_\infty\le\epsilon_Q`，并说明概率与同时性 |
| “审计保证探索。” | 结论混入假设 | 假设 `\epsilon_{\mathrm{audit}}>0` 且每个候选保持状态被访问无穷多次；结论由定理给出 |

假设写作检查：

- 每条假设是否有编号，是否被至少一条证明引用。
- 是否明确“对所有”“存在”“几乎必然”“以概率至少”“同时对所有 `k`”。
- 是否说明概率空间、随机性来源、独立性或条件独立性。
- 是否说明常数依赖于哪些量；若依赖于维数、网络宽度或状态空间，必须写出。
- 是否与代码实现可对照；无法逐字对照时，必须在 Gap Table 中说明。

### 2.4 定理编号、标签与引用

- 标签前缀统一：`ass:`、`def:`、`lem:`、`prop:`、`thm:`、`cor:`、`rem:`、`eq:`、`sec:`、`app:`、`alg:`、`fig:`、`tab:`。
- 定理类环境共享编号或独立编号均可，但在全文保持一致。常见做法是 `\newtheorem{lemma}[theorem]{Lemma}`，使引理、命题、定理、推论共享一个序列；`Assumption` 与 `Definition` 独立编号。
- 所有 `\newtheorem` 声明放在导言区，不放在正文中间。正文中间声明会导致编号与交叉引用顺序依赖编译历史，且不同模板下行为不一致。
- 引用定理写 `Theorem~\ref{thm:...}`、`Lemma~\ref{lem:...}`、`Assumption~\ref{ass:...}`；不得只写“上述定理”“前面的引理”。
- 引用多个连续假设写 `Assumptions~\ref{ass:a}--\ref{ass:c}`；非连续写 `Assumptions~\ref{ass:a} and~\ref{ass:c}`。
- 定理名称可选。名称用于提示内容，不用于替代陈述；例如 `\begin{theorem}[Error propagation]`。名称不得夸张，例如 `[Optimal universal guarantee]` 不应出现在只证明有界误差的定理上。

**L4 假设/定理登记表（必填列：`\label` + `定义文件`）**：L4 锁定件中每个 Assumption、Definition、Lemma、Theorem 必须登记下表七列；缺少实际 `\label` 或定义文件的条目不得标记为“编号冻结”。分节起草时不得用显示编号（A1、Lemma 1）猜测标签；合并时由 Coordinator 按定义文件统一实际标签并回填。

| 对象 | 显示编号 | `\label`（必填） | 定义文件（必填） | 直接依赖 | 证明 / 论证位置 | 状态 |
|---|---|---|---|---|---|---|
| Assumption 1 | A1 | `ass:a1-action-set` | `sec_problem.tex` | — | — | 编号冻结 / 内容已核 |
| Assumption 2 | A2 | `ass:a2-discount` | `sec_problem.tex` | — | — | 编号冻结 / 内容已核 |
| Assumption 3 | A3 | `ass:a3-single-step-bound` | `sec_problem.tex` | — | — | 编号冻结 / 覆盖范围待核 |
| Lemma 1 | Lemma 1 | `lem:one-step-coverage` | `sec_method.tex` | A1–A3 | Appendix A.1 | 编号冻结 / 条件蕴含待补 |
| Theorem 1 | Theorem 1 | `thm:finite-horizon-composition` | `sec_method.tex` | Lemma 1 | Appendix A.2 | 编号冻结 / 条件蕴含通过；适用范围受限 |

使用规则：

1. **`\label` 与定义文件是身份字段**，不是可选备注；附录、Gap Table、Scope 声明与交接单引用同一对象时必须使用同一 `\label`。
2. 显示编号由 LaTeX 编译决定；登记表写显示编号只为沟通，不得用它替代 `\ref{}`。
3. 修改定义文件或标签时，Coordinator 更新 L4 版本并通知所有引用该对象的相关角色（Theory Auditor、Section Drafter）。
4. “状态”列与 §5.1 的三列定理状态（编号冻结 / 证明状态 / 可发布主张）对应；编号冻结不等于证明通过。

---

## 3. 公式语法、标点与编号

### 3.1 公式是句子成分

Halmos 与 Knuth 的基本原则是：行间公式不是插图，而是句子的语法成分。公式前后的标点由句子结构决定，不由排版美观决定。

| 场景 | `WRONG` | `RIGHT` |
|---|---|---|
| 引出公式 | `We have: $y=ax$.` | `We have $y=ax$.` |
| 公式后接 where 从句 | `... = f(x)$ where `f` is ...` | `... = f(x), where `f` is ...` |
| 公式结束句子 | `... = f(x)$` 无标点 | `... = f(x).` |
| 公式后继续句子 | `... = f(x)$ and hence ...` | `... = f(x)$, and hence ...` |
| 多个公式并列 | `... = a$, `... = b$` | 用 `align` 或分行，按句子加标点 |
| 定义式 | `Define $A:=B$` | `Define $A:=B$.` 或 `Let $A:=B$.` |
| 冒号引出列表 | `The parameters are: $\alpha$, `\beta$` | `The parameters are $\alpha$ and `\beta$.` |
| 冒号引出独立陈述 | `The following holds: $x>0$.` | 可保留冒号，但公式仍按句子加句号；避免 `We have:` |

**冒号规则**：

- 冒号可用于引出列表、解释或独立公式；不得把冒号当作公式前的固定装饰。
- `We have:`, `It holds:`, `We obtain:`, `The result is:` 这类写法应删除冒号，直接接公式或改写为完整句子。
- 若公式后接 `where`，公式末尾用逗号，`where` 前不再加冒号。例：`... = \sum_{a} \pi(a\mid x) Q(x,a), where ...`。
- 若公式结束整句，公式末尾用句号。句号放在 `\end{equation}` 之前，确保句号与公式同一段落。

### 3.2 多行公式、对齐与标点

- 多行推导使用 `align` 或 `aligned`；对齐点放在关系符 `=`、`\le`、`\ge`、`\Rightarrow` 前，写作 `&=`、`&\le`。
- 每行末尾按语法加标点：推导未结束用逗号，句子结束用句号，续行用 `\nonumber` 或 `\notag` 仅在需要共享编号时使用。
- 不得在关系符前断行后让标点悬空；不得在 `\\` 前加逗号或句号。
- `\begin{aligned}` 放在 `equation` 内时，整个块一个编号；`align` 每行可编号；若每行都被正文引用，保留编号，否则用 `align*` 或 `\notag`。
- 对齐的等号两侧不得插入多余空格；用 `={}&` 或 `&= ` 保持间距一致。
- 长公式若需跨行，优先在等号、加号、关系符处断行；避免在 `\sum` 的下标或括号内部断行。
- `\left` 和 `\right` 只在括号高度需要自适应时使用；它们可能引入过大间距。需要时用 `\bigl`, `\bigr`, `\Bigl`, `\Bigr` 精确控制。
- 分情况函数使用 `cases`；每行写条件并用逗号分隔；最后一行条件后不加多余逗号；整个 `cases` 作为句子成分加标点。
- 矩阵与向量用 `bmatrix`、`pmatrix` 或 `array`；列对齐明确；省略号使用 `\cdots`、`\vdots`、`\ddots`，语义正确。
- 公式中的文字说明用 `\text{...}`；变量名用 `\mathrm{...}`；算子名用 `\operatorname{...}`。不得用 `\text{if }` 代替 `\text{if }` 之外的结构性数学表达。
- 公式中避免 `\frac` 嵌套过深；必要时改写为 `a/b` 或分步定义中间变量。
- 使用 `\substack`、`\sum_{\substack{...}}` 时保持条件清晰；不得把多个条件挤成不可读的下标。

### 3.3 公式编号规则

- **只编号被引用的公式**。正文、附录、图表、算法中没有任何 `\ref` 指向的公式，使用 `equation*`、`align*` 或 `\[...\]`（推荐 `equation*`）。
- **编号里程碑公式**。即使当前节未引用，但后文、附录或定理证明会引用的公式必须编号。例如价值目标、门控定义、性能界、估计量定义。
- **避免为每行编号**。一个多行推导若只有整体被引用，用 `equation` + `aligned` 或 `align` + `\notag`。
- **公式编号连续且与引用一致**。不要手工写 `(1)`；使用 `\label` 与 `\ref`。删除公式后重新编译两次，检查引用是否更新。
- **不要给完全不引用的装饰性公式编号**。公式编号会占据版面并诱导读者认为该式重要。
- **不要在 Introduction 放置行间公式**。引言以问题、缺口、贡献和结果为主；必要的模型定义放在问题表述节。若引言必须给一个目标函数，使用行内公式或文字描述，并指向后文公式。
- **公式标签放在环境内部**，紧跟 `\label`；标签名描述内容，不使用 `eq1`、`eq2` 这类无语义名称。

### 3.4 行内公式与行间公式的选择

- 行内公式用于短对象、单个变量、简短关系、参数取值；行间公式用于需要强调的定义、目标函数、约束、推导步骤和最终界。
- 不得把长分式、多重求和、多行不等式塞进行内公式；这会破坏行距。
- 不得把单个符号 `x` 单独做成行间公式；这是排版浪费。
- 定理陈述中的核心等式可以行间；条件、量化范围通常行内。
- 表格中使用行内公式；不得在表格单元格中放 `equation` 环境。
- 图注中避免行间公式；必要符号用行内。

### 3.5 常用数学表达规范

| 对象 | 推荐写法 | 不推荐写法 | 说明 |
|---|---|---|---|
| 转置 | `\mathbf{A}^\top` | `\mathbf{A}'` | TAC 规范要求 `\top` |
| 逆 | `\mathbf{A}^{-1}` | `\mathbf{A}^-1` | 花括号完整 |
| 伪逆 | `\mathbf{A}^{\dagger}` | `\mathbf{A}^+` | `+` 易与正部混淆 |
| 期望 | `\mathbb{E}_{x\sim\mu}[f(x)]` | `E_{x\sim\mu}[f(x)]` | 明确分布 |
| 条件期望 | `\mathbb{E}[X\mid\mathcal{F}_t]` | `\mathbb{E}[X/\mathcal{F}_t]` | 使用 `\mid` |
| 范数 | `\lVert Q_1-Q_2\rVert_\infty` | `\Vert` 与直竖线混写 | 使用 `\lVert`, `\rVert` |
| 内积 | `\langle x,y\rangle` | `<x,y>` | 避免与小于号混淆 |
| 指示函数 | `\mathbb{I}\{a=b\}` | `I(a=b)` | 与单位矩阵 `I` 区分 |
| 最大值 | `\max_{a\in\mathcal{A}}` | `max_{a\in\mathcal{A}}` | 使用算子 |
| 最小值 | `\min_{a\in\mathcal{A}}` | `min_{a\in\mathcal{A}}` | 使用算子 |
| 取整 | `\lfloor x\rfloor`, `\lceil x\rceil` | `[x]` | 避免与区间混淆 |
| 正部 | `[x]_+` 或 `\max\{x,0\}` | `x^+` | 首次出现定义 |
| 梯度 | `\nabla_\theta J(\theta)` | `grad J` | 使用 `\nabla` |
| 偏导 | `\partial f/\partial x` | `df/dx` | 多元时用偏导 |
| 差分 | `\Delta t`, `x_{t+1}-x_t` | `dt` | 离散与连续区分 |
| 集合差 | `\mathcal{X}\setminus\mathcal{Y}` | `\mathcal{X}-\mathcal{Y}` | 避免与数值减法混淆 |
| 属于 | `\in` | `\epsilon` | 不与误差 `\epsilon` 混用 |
| 子集 | `\subseteq` | `\subset` | 明确是否允许相等 |
| 定义 | `:=` | `=` | 仅在首次定义时使用，且全文统一 |
| 近似 | `\approx` | `~` | `~` 非数学符号 |
| 乘以 | `\times` 或 `\cdot` | `*` | 视语境选择 |
| 概率收敛 | `\xrightarrow{\mathbb{P}}` | `->p` | 写明模式 |
| 几乎必然 | `\xrightarrow{\mathrm{a.s.}}` | `= a.s.` | 写明模式 |
| 依分布 | `\xrightarrow{d}` | `->d` | 写明模式 |

### 3.6 标点、大小写与缩写的细节

- `i.e.`、`e.g.` 在正式数学陈述中尽量避免；改用 `that is`、`for example` 或直接展开。
- `iff` 首次出现写 `if and only if`，后续可用 `iff` 或 `\Longleftrightarrow`。
- `w.r.t.` 少用；写 `with respect to` 或 `\partial/\partial x`。
- 定理陈述中的条件列表用 `enumerate` 环境，编号 `(i)`, `(ii)`；引用写 `Theorem 1(i)`。
- 数学陈述中不使用缩写 `s.t.`；写 `such that` 或 `\colon` 定义。
- `a.s.`、`w.p.1`、`in probability` 首次出现写明含义；全文统一。
- 定理名称、章节标题的实词首字母大写规则按期刊模板；`cas-dc.cls` 与 IEEE 模板对标题大小写要求不同，投稿前按目标期刊检查。
- 英文稿中避免中文标点；中文稿中数学公式内部仍使用英文逗号、句号与数学符号。中英文混排时，公式前后的中文标点按中文语法，公式内部按数学语法。

---
## 4. 定理与证明的写作规范

### 4.1 自包含定理陈述的结构

一条可审稿的定理按“前提、对象、结论、保证”四段组织。读者只读定理块，应能回答：在什么条件下，对哪些对象，断言什么，以何种意义成立。

**标准结构**：

```latex
\begin{theorem}[Error propagation]\label{thm:error-propagation}
Let Assumptions~\ref{ass:finite-action}--\ref{ass:bounded-reward} hold.
For a fixed ensemble member, let $Q^{(j)}$ be the iterate at iteration $j$,
and suppose
\begin{equation}
\lVert \mathcal{T}^{\widetilde{\pi}}Q^{(j)}-Q^{(j+1)}\rVert_\infty
\le \epsilon_j,
\qquad j=0,\dots,J-1.
\end{equation}
Then, for every $J\ge 1$,
\begin{equation}
\lVert Q^{(J)}-Q^{\widetilde{\pi}}\rVert_\infty
\le
\frac{\gamma_Q^J}{1-\gamma_Q}R_{\max}
+
\frac{1}{1-\gamma_Q}\max_{0\le j<J}\epsilon_j.
\end{equation}
\end{theorem}
```

**写作规则**：

1. 前提用 `Let`、`Suppose`、`Assume`、`For` 引出；每条前提对应一个已编号假设或显式数学条件。
2. 对象在前提中定义，例如 `Q^{(j)}`、`\epsilon_j`、`J`；不得在结论中首次出现未定义的量。
3. 结论使用 `Then`、`Consequently`、`It holds that` 引出；量化范围写在结论中，例如 `for all x`、`for every J\ge 1`、`with probability at least ...`。
4. 概率陈述写清“对每个固定 `x`”还是“对所有 `x` 同时”；写清概率取自哪个随机性来源。
5. 近似陈述写清误差是确定性的、期望意义、概率意义还是几乎必然；不得混用。
6. 常数在定理中定义或说明依赖关系。例如 `R_{\max}` 在假设中定义；`\gamma_Q` 在假设中定义；`N(\varepsilon,\mathcal{X},d)` 在定理中定义为覆盖数。
7. 退化情形写明。例如 `K_Q=1`、`\lvert\mathcal{A}\rvert=1`、`\gamma=0`、`\epsilon_{\mathrm{audit}}=0` 时结论是否仍成立；若不成立，写出适用条件。
8. 边界与严格不等号明确。`<` 与 `\le`、`\tau_{\mathrm{hold}}` 的符号、`0<\gamma_Q<1` 的端点都不得含糊。
9. 定理只陈述数学结论；应用解释、参数选择建议、与实验的关系放到 `Remark` 或正文后续段落。

**禁止写入定理陈述的内容**：

- 辩护性括号：`(although in practice the network is only an approximation)`、`(which may not hold exactly in the implementation)`。
- 文献比较：`(unlike the method in [12])`。
- 实现细节：`(we use three ensemble members in our experiments)`。
- 修辞性断言：`this is not merely a heuristic`、`this fully resolves the problem`。
- 未经证明的推论：`and therefore the method is stable`。
- 实验结论：`which explains the superior performance in Table 3`。

上述内容应分别移到 `Remark`、内部审计 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`）、Limitations 或实验节，或直接删除。定理陈述本身还须通过 §4.7 的依赖调用、恒真性与定义域匹配三项测试；若假设已重述结论，改写为 `Remark` 或 `Design Guideline`。

**反例与修正**：

```latex
% WRONG: 定理中夹带辩护性括号和实现旁注
\begin{theorem}\label{thm:bad}
Under the assumption that the Q ensemble is exact (which is only
approximately true in practice, since we use three neural networks),
the gate improves the policy (as observed in our experiments).
\end{theorem}

% RIGHT: 定理只写条件与结论，解释移到 Remark
\begin{theorem}\label{thm:policy-improvement}
Suppose $Q_k=Q^{\widetilde{\pi}}$ for all $k=1,\dots,K_Q$.
Let $g'$ be the gate that queries when the policy-expected value exceeds
the value of persisting $a_{t-1}$. Then the composite policy induced by
$g'$ satisfies
\begin{equation}
V^{\widetilde{\pi}'}(x)\ge V^{\widetilde{\pi}}(x),
\qquad \forall x.
\end{equation}
\end{theorem}

\begin{remark}\label{rem:policy-improvement-scope}
Theorem~\ref{thm:policy-improvement} is stated for exact action values.
The implementation uses learned estimators; Section~\ref{sec:limitations}
states the resulting scope of the claim.
\end{remark}
```

### 4.2 正文证明与附录证明的放置规则

| 情形 | 放置位置 | 正文必须包含 | 附录必须包含 |
|---|---|---|---|
| 短证明，约 15 行以内，概念清晰 | 定理后直接 `proof` 环境 | 完整证明 | 无 |
| 中等长度，含 1 至 2 个代数步骤 | 正文可放，若版面允许 | 完整证明或证明思路 | 若移至附录，正文保留 3 至 5 句思路 |
| 多页推导、长不等式链、分类讨论 | 附录 | 定理、证明思路、所依赖引理 | 完整推导，逐步引用假设 |
| 测度论、随机逼近、覆盖数细节 | 附录 | 定理、证明思路、关键条件 | 完整细节，不得省略关键可测性论证 |
| 辅助引理 | 正文或附录 | 引理陈述与用途 | 若在附录，正文仍需陈述引理 |
| 计算机辅助证明 | 正文说明 + 附录/补充材料 | 方法、证书、验证范围 | 代码、证书、验证脚本 |

**规则**：

1. 核心理论保证必须自包含。Automatica 的规范允许将繁琐的辅助引理放入附录或在线补充材料，但主结果的条件、陈述和证明思路必须在正文可读。
2. 正文不得写“proof omitted”“omitted for brevity”“standard”来替代关键步骤；若确实是标准结果，写出定理名称、适用条件和引用。
3. 证明移至附录时，正文在定理后立即写一段证明思路，说明关键工具、主要步骤和难点；不得让读者跳到附录才知道证明在做什么。
4. 附录证明标题使用“Proof of Theorem X”或 `\begin{proof}[Proof of Theorem~\ref{thm:...}]`；每条证明独立起段，不把多条证明混在同一段落。
5. 附录中的引理若在正文定理中使用，正文必须先陈述引理；附录可给证明。不得让读者在附录首次看到关键引理。
6. 证明中使用外部结果时，写出该结果的名称、适用条件和引用；不得只写“by a standard result”。
7. 若证明有边界情形（如 `t=0`、空集、零概率事件、`K_Q=1`），在附录中单独处理，不得省略。
8. 正文与附录的符号、假设编号、公式编号一致；附录不得重新定义正文符号。

### 4.3 证明写作风格

证明的任务是让审稿人逐行验证，而非展示作者熟悉术语。以下句式应成为默认结构。

**开头**：

- “We prove (i) first and then (ii).”
- “Fix `x\in\mathcal{X}` and `k\in\{1,\dots,K_Q\}`.”
- “Let `Q_1,Q_2` be two bounded functions on `\mathcal{X}\times\mathcal{A}`.”
- “By Assumption~\ref{ass:...}, ...”
- “By Lemma~\ref{lem:...}, ...”

**中间**：

- 每一步写出依据：“by the triangle inequality”“by Jensen's inequality”“by the tower property”“by the Banach fixed-point theorem”“by the performance difference lemma”。
- 不等式链逐步写；每行标明方向；不得把多个不等式压成一行让读者猜。
- 期望与条件期望写清对哪个分布、在哪个条件下取；“taking expectation over `x'\sim P(\cdot\mid x,a)`”。
- 随机变量写清可测性与可积性；“since `r` is bounded by `R_{\max}`, the expectation is finite”。
- 取极限写清模式；“pointwise for every `x`”“uniformly over `x\in\mathcal{X}`”“almost surely”“in probability”“in `L^2`”。
- 取上确界、下确界、最大值、最小值时写清集合与存在性；“taking the supremum over `(x,a)\in\mathcal{X}\times\mathcal{A}`”。
- 使用覆盖数、`\varepsilon`-网、紧性时写清维数依赖与概率条件；“for a fixed `\varepsilon>0`, let `\{x_i\}_{i=1}^{N(\varepsilon)}` be an `\varepsilon`-net”。
- 使用 Robbins-Monro 时逐条核对步长条件、噪声条件、稳定性条件；“`\sum_t \alpha_t=\infty`, `\sum_t \alpha_t^2<\infty`, and the noise is conditionally zero mean and bounded”。
- 证明结束使用 “This completes the proof.” 或 `proof` 环境的 QED 符号，二者只选一种，不得同时出现双 QED。

**禁止的措辞**：

- `clearly`, `obviously`, `trivially`, `it is easy to see`, `it follows immediately`，除非紧随其后给出理由或引用。
- `one can show`，除非给出引理或引用。
- `by standard arguments`，除非写明论证的两三个关键条件。
- `similarly` 跨越重要步骤；相似但不等价的步骤必须重写。
- `we omit details`，除非细节在可核验的补充材料中且正文给出位置。

### 4.4 审稿人高频指出的证明缺陷

下表列出 Automatic Control、Aerospace、AI 交叉稿件中审稿人最常质疑的证明缺陷。每条给出典型写法、质疑点与修正方式。

| 编号 | 缺陷 | 典型写法 | 审稿人质疑 | 修正方式 |
|---|---|---|---|---|
| D1 | 量词顺序错误 | `For all x, there exists \epsilon>0 such that ...`，但结论需要 `There exists \epsilon>0 such that for all x ...` | 常数依赖 `x`，无法给出统一界 | 明确写出 `\forall` 与 `\exists` 的顺序；区分逐点界与一致界；若常数依赖 `x`，在界中写出 `C(x)` |
| D2 | 逐点结论冒充一致结论 | 对每个 `x` 有高概率事件 `E_x`，直接写 `\mathbb{P}(\cap_x E_x)\ge 1-\delta` | 不可数交事件的概率不能直接由逐点概率得到 | 使用紧性、Lipschitz、`\varepsilon`-网与并合界；明确 `N(\varepsilon)\delta_0<1`；或只声明逐点结论 |
| D3 | 无条件下交换极限与期望 | `\lim_{n\to\infty}\mathbb{E}[f_n]=\mathbb{E}[\lim_{n\to\infty}f_n]` | 缺少一致可积、单调或有界控制 | 写出 Dominated Convergence Theorem 的控制函数，或 Monotone Convergence Theorem 的单调性；有界奖励时给出界 `R_{\max}` |
| D4 | 无条件下交换求和与期望或积分 | `\mathbb{E}[\sum_t ...]=\sum_t \mathbb{E}[...]`，无穷和且奖励无界 | 非负项可用 Tonelli；一般项需绝对可和 | 写清非负性或 `\sum_t \mathbb{E}\lvert f_t\rvert<\infty`；有限时域直接写有限和 |
| D5 | 收敛性断言缺少条件 | “由随机逼近定理，`Q_k\to Q^{\widetilde{\pi}}`” | 未验证步长、噪声、有界性、遍历性 | 逐条列出 Robbins-Monro 条件；说明 Markov 噪声或鞅差噪声；若使用两时间尺度，给出时间尺度分离条件 |
| D6 | 算子正则性缺口 | 假设 `Q_k` Lipschitz，就断言含指示函数 `g(x)=\mathbb{I}(S(x)<\tau)` 的复合算子 Lipschitz | `g` 在阈值处不连续；`\mathbb{I}` 破坏 Lipschitz 性 | 单独假设 `g` 的正则性、阈值边界间隔或分段结构；或把结论限制在 `g` 固定的区域；在 Gap Table 中披露 |
| D7 | 样本方差与总体方差混用 | 用 `\frac{1}{N}\sum (x_i-\bar x)^2` 估计总体方差，却在公式中称为无偏估计 | 分母 `N` 与 `N-1` 混用；样本量与随机变量混淆 | 明确样本方差定义；无偏估计使用 `N-1`；若使用 `1/N` 说明是总体二阶矩或最大似然估计 |
| D8 | 随机样本量与归一化不一致 | 估计量定义为 `\frac{1}{N_q}\sum_{q_t=1} g_t`，实现却用 `\frac{1}{N}\sum_t q_t g_t` | `N_q` 是随机变量；两个估计量期望不同；条件无偏不等于无条件无偏 | 写出精确估计量；说明 `N_q` 是否随机；使用 `1/N` 时给出条件零均值或逆概率加权；在正文与代码中统一 |
| D9 | 常数未定义或依赖关系不明 | “其中 `C` 为常数”“`M` 足够大” | `C` 依赖哪些参数？是否依赖维数、Q 集合大小、步长？ | 在使用前定义；写出 `C=C(\cdot)`；若依赖维数或网络宽度，明确说明 |
| D10 | 隐藏假设 | 证明中使用“策略对所有动作有正概率”，但正文未列为假设 | 定理条件不完备；结论只在强条件下成立 | 将正概率、有界性、独立性、紧性、可测性等逐条提升为编号假设；在依赖表中登记 |
| D11 | 循环论证 | 用定理 2 证明引理 1，再用引理 1 证明定理 2 | 结论预设 | 建立依赖 DAG；按拓扑顺序重排；把基础引理独立证明；自假设条件（前提已含结论）按 §4.7 测试 2 降级为 Remark/Design Guideline |
| D12 | 用近似 Q 声称精确策略改进 | 由 `\lVert Q_k-Q^{\widetilde{\pi}}\rVert_\infty\le\epsilon_Q` 直接写 `V^{\widetilde{\pi}'}\ge V^{\widetilde{\pi}}` | 策略改进定理要求精确 Q 或付出误差项 | 先陈述精确 Q 情形；再给近似情形的误差修正界；不得省略误差项 |
| D13 | 首次动作与边界未定义 | 在 `t=0` 使用 `a_{t-1}`；终止时刻使用 `V(h_{t_{N_q}})` 但未定义 | `a_{-1}` 不存在；`t_{N_q}` 与终止时刻关系不清 | 定义初始动作或规定 `q_0=1`；明确 `t_{N_q}=T` 与 `V(h_T)=0`；检查指数 `\gamma^{t_{i+1}-t_i}` 与终止标志 |
| D14 | 折扣因子混用 | 收缩性证明用 `\gamma_Q`，性能差引理用 `\gamma`，却写“同理” | 两个折扣不同；界的分母不同；`R_{\max}/(1-\gamma_Q)` 与 `1/(1-\gamma)` 不可互换 | 明确每个界使用的折扣；若假设 `\gamma_Q=\gamma`，单列为假设；否则保留双折扣并给组合界 |
| D15 | 固定策略算子与移动目标混用 | 引理对固定 `\widetilde{\pi}` 证明压缩，训练中 `\widetilde{\pi}`、目标网络、策略都在更新，却声称训练收敛 | 压缩性不适用于时变算子；目标是移动的 | 区分固定策略评估与在线训练；给出两时间尺度或冻结条件；把移动目标列为 Gap；不得由固定策略引理直接推训练收敛 |
| D16 | 数据分布与目标策略不一致 | 审计查询改变行为分布，目标策略按无审计门控定义，却直接调用在同分布下证明的结论 | 行为策略与目标策略存在分布偏移 | 明确行为策略与目标策略；使用离策略修正或覆盖条件；在 Gap 中说明审计概率训练与部署差异 |
| D17 | 可测性与期望存在性缺失 | 对不可测的 `g`、`\widetilde{\pi}` 直接写期望；对无界 Q 直接写条件期望 | 期望可能不存在；条件期望未定义 | 说明状态空间、动作空间的可测结构；假设 `Q` 有界或可积；说明 `g`、`\widetilde{\pi}` 可测 |
| D18 | 概率界退化仍宣称高概率 | `\mathbb{P}(\cdot)\ge 1-N(\varepsilon)\delta_0`，但 `N(\varepsilon)\delta_0\ge 1` | 右侧非正，结论空泛 | 在定理中写 `N(\varepsilon)\delta_0<1`；否则改为逐点界或增大 `\varepsilon`；说明 `\varepsilon` 选择依赖 |
| D19 | 终止符与折扣指数错误 | `\gamma^{t_{i+1}-t_i}` 与段内奖励 `\sum_{j=t_i}^{t_{i+1}-1}\gamma^{j-t_i}` 指数不一致 | 多乘或少乘一个 `\gamma` | 手工核对首项、末项、终止项；用 `T=3` 的小例子验证；在证明中写出索引范围 |
| D20 | 把实验观察当定理证据 | “实验表明算法收敛，因此定理成立” | 实验不能证明概率界或全称命题 | 实验节只写“与理论预测一致”；定理证明必须独立完成；Gap Table 说明未验证部分 |

### 4.5 常见证明结构的模板

#### 4.5.1 压缩性与不动点

适用前提：策略固定、动作集有限、折扣在 `(0,1)`、奖励有界、价值函数空间带 `\lVert\cdot\rVert_\infty`。

```latex
\begin{proof}[Proof of Lemma~\ref{lem:contraction}]
Fix $(x,a)\in\mathcal{X}\times\mathcal{A}$ and let $Q_1,Q_2$ be bounded
functions on $\mathcal{X}\times\mathcal{A}$. Then
\begin{align*}
\left\lvert
(\mathcal{T}^{\widetilde{\pi}}Q_1)(x,a)
-
(\mathcal{T}^{\widetilde{\pi}}Q_2)(x,a)
\right\rvert
&=
\left\lvert
\gamma_Q
\mathbb{E}_{x'\sim P(\cdot\mid x,a)}
\left[
\sum_{a'\in\mathcal{A}}
\widetilde{\pi}(a'\mid x')
\bigl(Q_1(x',a')-Q_2(x',a')\bigr)
\right]
\right\rvert \\
&\le
\gamma_Q
\mathbb{E}_{x'\sim P(\cdot\mid x,a)}
\left[
\sum_{a'\in\mathcal{A}}
\widetilde{\pi}(a'\mid x')
\bigl\lvert Q_1(x',a')-Q_2(x',a')\bigr\rvert
\right] \\
&\le
\gamma_Q
\lVert Q_1-Q_2\rVert_\infty
\mathbb{E}_{x'\sim P(\cdot\mid x,a)}
\left[
\sum_{a'\in\mathcal{A}}
\widetilde{\pi}(a'\mid x')
\right] \\
&=
\gamma_Q
\lVert Q_1-Q_2\rVert_\infty.
\end{align*}
Taking the supremum over $(x,a)$ yields
$\lVert\mathcal{T}^{\widetilde{\pi}}Q_1-
\mathcal{T}^{\widetilde{\pi}}Q_2\rVert_\infty
\le\gamma_Q\lVert Q_1-Q_2\rVert_\infty$.
Since $\gamma_Q<1$, the Banach fixed-point theorem gives a unique fixed
point $Q^{\widetilde{\pi}}$ in the space of bounded functions.
This completes the proof.
\end{proof}
```

核对点：策略归一化 `\sum_{a'}\widetilde{\pi}(a'\mid x')=1` 是否成立；`P` 是否为概率核；`Q_1,Q_2` 是否有界；`\gamma_Q<1` 是否在假设中；期望是否有限。

#### 4.5.2 拟合迭代误差传播

适用前提：压缩因子 `\gamma_Q`、每步残差 `\epsilon_j`、初值误差界。

```latex
\begin{proof}[Proof of Theorem~\ref{thm:error-propagation}]
Let $\epsilon^{(j)}=\mathcal{T}^{\widetilde{\pi}}Q^{(j)}-Q^{(j+1)}$.
Since $\mathcal{T}^{\widetilde{\pi}}Q^{\widetilde{\pi}}=Q^{\widetilde{\pi}}$,
\begin{equation*}
Q^{(j+1)}-Q^{\widetilde{\pi}}
=
\bigl(\mathcal{T}^{\widetilde{\pi}}Q^{(j)}
-
\mathcal{T}^{\widetilde{\pi}}Q^{\widetilde{\pi}}\bigr)
-
\epsilon^{(j)}.
\end{equation*}
By the contraction property and $\lVert\epsilon^{(j)}\rVert_\infty\le\epsilon_j$,
\[
\lVert Q^{(j+1)}-Q^{\widetilde{\pi}}\rVert_\infty
\le
\gamma_Q\lVert Q^{(j)}-Q^{\widetilde{\pi}}\rVert_\infty
+
\epsilon_j.
\]
Unrolling from $j=0$ to $J-1$ gives
\[
\lVert Q^{(J)}-Q^{\widetilde{\pi}}\rVert_\infty
\le
\gamma_Q^J\lVert Q^{(0)}-Q^{\widetilde{\pi}}\rVert_\infty
+
\sum_{j=0}^{J-1}\gamma_Q^{J-1-j}\epsilon_j.
\]
Using $\lVert Q^{(0)}-Q^{\widetilde{\pi}}\rVert_\infty
\le R_{\max}/(1-\gamma_Q)$ and
$\sum_{j=0}^{J-1}\gamma_Q^{J-1-j}\le 1/(1-\gamma_Q)$ yields
the stated bound. This completes the proof.
\end{proof}
```

核对点：`\epsilon_j` 是确定界还是随机界；`\max_j \epsilon_j` 是否存在；`J=0` 是否允许；`R_{\max}` 是否在假设中；`\gamma_Q` 与 `\gamma` 是否区分。

#### 4.5.3 精确 Q 下的策略改进

适用前提：`Q_k=Q^{\widetilde{\pi}}` 精确成立；候选策略为查询或保持的混合；比较的是策略期望价值而非最大动作价值。

```latex
\begin{proof}[Proof of Theorem~\ref{thm:policy-improvement}]
By the definition of $g'$,
\begin{align*}
\sum_{a\in\mathcal{A}}\widetilde{\pi}'(a\mid x)Q^{\widetilde{\pi}}(x,a)
&=
g'(x)\sum_{a\in\mathcal{A}}\pi_{\theta_\pi}(a\mid h)Q^{\widetilde{\pi}}(x,a)
+
[1-g'(x)]Q^{\widetilde{\pi}}(x,a_{t-1}) \\
&=
\max\{V_{\mathrm{query}}(x),V_{\mathrm{hold}}(x)\}.
\end{align*}
For the current gate $g$,
\[
\sum_{a\in\mathcal{A}}\widetilde{\pi}(a\mid x)Q^{\widetilde{\pi}}(x,a)
=
g(x)V_{\mathrm{query}}(x)+[1-g(x)]V_{\mathrm{hold}}(x)
\le
\max\{V_{\mathrm{query}}(x),V_{\mathrm{hold}}(x)\}.
\]
Hence $\widetilde{\pi}'$ attains at least the expected value of
$\widetilde{\pi}$ with respect to $Q^{\widetilde{\pi}}$ at every $x$.
The policy improvement theorem then gives
$V^{\widetilde{\pi}'}(x)\ge V^{\widetilde{\pi}}(x)$ for all $x$.
This completes the proof.
\end{proof}
```

核对点：`g'` 的定义是否覆盖平局（`C=0` 时查询还是保持）；`\pi_{\theta_\pi}(a\mid h)` 是否与 `x` 中的 `h` 一致；是否要求 `\widetilde{\pi}'` 与 `\widetilde{\pi}` 使用同一状态转移核；`a_{t-1}` 是否随 `x` 确定。

#### 4.5.4 性能差引理与门控损失

适用前提：两个策略在同一 MDP 中比较；折扣 `\gamma\in(0,1)`；访问分布 `d^{\pi'}` 良定义；优势函数有界。

模板：

1. 写出性能差引理：
   `V^{\pi'}(x)-V^{\pi}(x)=\frac{1}{1-\gamma}\mathbb{E}_{x'\sim d^{\pi'}}[A^{\pi}(x',\pi')]`。
2. 在查询状态，`\widetilde{\pi}=\pi_{\mathrm{full}}`，优势为 0。
3. 在保持状态，优势等于 `C^{\widetilde{\pi}}(x')`。
4. 在保持状态上使用假设 `C^{\widetilde{\pi}}(x')\le\delta`。
5. 取期望得到 `\delta/(1-\gamma)`。

核对点：访问分布是 `d^{\pi_{\mathrm{full}}}` 而非 `d^{\widetilde{\pi}}`；优势定义中的基线是 `V^{\widetilde{\pi}}`；`\delta` 的符号；保持状态集合是否可测。

#### 4.5.5 紧空间上的高概率一致界

适用前提：`\mathcal{X}` 紧；`Q_k` 一致 `L_Q`-Lipschitz；逐点估计误差以概率 `1-\delta_0` 成立；覆盖数有限。

模板：

1. 固定 `\varepsilon>0`，取 `\varepsilon`-网 `\{x_i\}_{i=1}^{N(\varepsilon,\mathcal{X},d)}`。
2. 对每个网点 `x_i`，定义好事件 `E_i`；并合界给出 `\mathbb{P}(\cap_i E_i)\ge 1-N(\varepsilon)\delta_0`。
3. 对任意 `x`，取最近网点 `x_i`，用 Lipschitz 性传播误差：
   `\lvert \bar C(x)-\bar C(x_i)\rvert\le L_C\varepsilon`，`\lvert \sigma_C(x)-\sigma_C(x_i)\rvert\le L_C\varepsilon`。
4. 合并得 `2\epsilon_Q+2L_C\varepsilon`。
5. 声明条件 `N(\varepsilon)\delta_0<1`；否则概率下界退化。

核对点：`N(\varepsilon,\mathcal{X},d)` 的定义与有限性；`L_C` 是否由 `Q_k` 的 Lipschitz 常数推出；`\sigma_C` 是否 Lipschitz；`\bar C` 中策略 `\pi` 是否依赖 `x`；`\varepsilon` 是否可自由选择；`x_i` 的选取是否需要可测选择。

#### 4.5.6 审计覆盖与随机逼近

适用前提：`\epsilon_{\mathrm{audit}}>0`；`\pi_{\theta_\pi}(a\mid h)\ge p_{\min}>0`；候选保持状态被访问无穷多次；步长满足 Robbins-Monro；目标网络更新足够慢。

模板：

1. 对候选保持状态 `x` 与动作 `a`，在每次访问 `x` 时，审计触发概率为 `\epsilon_{\mathrm{audit}}`，查询后采样到 `a` 的概率至少为 `p_{\min}`。
2. 因而单次访问覆盖 `(x,a)` 的概率至少为 `\epsilon_{\mathrm{audit}}p_{\min}>0`。
3. 由独立试验或条件 Borel-Cantelli 引理（需条件概率下界），`(x,a)` 被覆盖无穷多次，几乎必然。
4. 在覆盖与步长条件下，应用 Robbins-Monro 定理得到 `Q_k\to Q^{\widetilde{\pi}}` 几乎必然。
5. 说明目标网络慢更新对应两时间尺度；若未证明，列为假设。

核对点：状态访问无穷多次是假设还是结论；审计随机性是否与历史独立；`Q` 更新是否使用行为策略数据；目标策略是否无审计；探索与利用的分布差异是否在 Gap Table 中披露。

### 4.6 定理与证明的可追溯表

在稿件内部维护下表，放在附录开头或作为写作检查表。它不进入正式论文时，也应作为提交前的自检文件保留。

| 定理/引理 | `\label` | 定义文件 | 使用的假设 | 使用的引理/定理 | 证明位置 | 关键外部结果 | 实现验证 | 缺口编号 |
|---|---|---|---|---|---|---|---|---|
| `Lemma 1` | `lem:contraction` | `sec_method.tex` | `A1`, `A2` | 无 | Appendix A.1 | Banach 不动点 | 不适用（理想算子） | G3, G11 |
| `Theorem 1` | `thm:error-bound` | `sec_method.tex` | `A1`--`A3` | `Lemma 1` | Appendix A.2 | 几何级数 | 拟合误差诊断 | G1, G11 |
| `Theorem 2` | `thm:policy-improvement` | `sec_method.tex` | `A1` | 无 | Appendix A.3 | 策略改进定理 | 冻结 Q 消融 | G11 |
| `Theorem 3` | `thm:gating-performance` | `sec_method.tex` | `A3`, `A4` | `Theorem 1` | Appendix A.4 | 性能差引理、覆盖数 | 高概率界未数值验证 | G1, G9 |
| `Theorem 4` | `thm:audit-coverage` | `sec_method.tex` | `A5`, `A6` | 无 | Appendix A.5 | Robbins-Monro、Borel-Cantelli | 审计覆盖统计 | G4, G8 |
| `Theorem 5` | `thm:query-gradient` | `sec_method.tex` | `A1`, `A5` | 无 | Appendix A.6 | 条件期望、方差分解 | 梯度方差诊断 | G5, G7 |

`\label` 与“定义文件”为必填列：合并稿时由 Coordinator 以定义文件中的实际标签为准回填；不得用显示编号代替。定理的“编号冻结 / 证明状态 / 可发布主张”三列状态见 §5.1。

表中“缺口编号”对应第 5 节的 Gap Table（内部审计文件）。任何定理若没有对应的验证或显式披露，必须在 Gap Table 中给出说明。

### 4.7 定理非平凡性与 `Assumption → Lemma → Theorem` DAG 门禁（v2.1）

每条 `Theorem` / `Proposition` / `Lemma` 在编号冻结前必须通过以下三项测试；任一项失败即不得以 `Theorem` 出现，按结论降级为 `Remark` / `Design Guideline` 或删除。

**测试 1 · 依赖调用（DAG 双向一致）**

1. 定理头或前提句列出的每个 `Assumption`（如 “under Assumptions 1--3”）与每个 `Lemma`，必须在定理的证明正文中被显式引用（写出编号或 `\ref{}`）。只在证明之外的描述段出现、或只作为“可选替代路径”（optional alternative）出现的假设/引理视为悬空（dangling），必须从定理前提列表删除或真正接入证明主干。
2. 反过来，证明中实际使用的每个假设/引理必须在定理头列出，或作为定理内显式前提写出；不得藏在推导步骤或 `Remark` 中。
3. 判定：在证明环境中检索 `\ref{ass:...}`、`\ref{lem:...}` 与 `by Assumption`、`by Lemma`。定理头列出而证明零次调用 = HARD FAIL；证明调用而定理头未列出 = HARD FAIL。
4. 典型失败模式：定理头写 “under Assumptions 1--3”，但假设 1（`L_f`）与假设 2（`\bar w`）只出现在引理 1 的证明中，而引理 1 在定理主证明中从未被调用（只作可选替代）；此时应删除悬空的 A1/A2，或把引理 1 真正接入证明主干。

**测试 2 · 恒真/平凡性（Tautology / Triviality test）**

逐条回答：删去前提后，结论是否只是下列之一？

- **单个三角不等式**：前提已给 `\lVert e_{k+1}\rVert\le R` 或 `\lVert\widehat e_{k+1}\rVert+\beta\sigma_k+\epsilon_{\mathrm{model}}\le R`，结论再写 `\lVert e_{k+1}\rVert\le R`；
- **前提的直接重述**：结论已包含在前提中（自假设条件，self-assuming conditional）；
- **硬编码门限的算术换单位**：门控强制排除 `m` 拍，结论写“相邻重算间隔 `\ge m\Delta t`”（计数/单位换算，不是动力学导出）；
- **一行算术事实**：如初值 `\le -h`、每拍增量 `\le c>0`，则严格越过 0 需多于 `h/c` 拍。

命中任一条 → **降级为 `Remark` 或 `Design Guideline`（或删除）**，不得列入贡献清单，摘要/引言/结论不得称其为 bound / guarantee。

**测试 3 · 定义域匹配（Domain-matching test）**

- 假设的量化域必须与定理结论的量化域逐字一致：假设只覆盖“触发区间/触发拍（triggered intervals）”，定理却声称覆盖“保持拍（held ticks）”或“所有拍”，即域不匹配 = **HARD FAIL**。
- 处理二选一：(i) 把假设改写为定理真正需要的域（例如把 held-tick 公共事件作为显式前提写进定理头），并在定理头单独列出；(ii) 把结论限制到假设覆盖的域。不得用 “under Assumptions 1--3” 掩盖新增前提。
- 概率陈述同时检查逐点 vs 同时（§4.4 D2）：逐点 `1-\alpha` 不得直接当作跨拍公共事件概率；缺并合界/相依性论证时只能声明条件于该公共事件。

**反例（the proposed configuration 试投稿复盘，2026-12-28）**：定理头写 “under Assumptions 1--3”，但假设 1（`L_f`）与假设 2（`\bar w`）只出现在引理 1 的证明里、引理 1 在定理主证明中未被调用（仅作可选替代）；假设 3 定义在触发区间上，定理却需要保持拍的公共事件；保持分支的结论是一个三角不等式；`m\Delta t` 间距是门控规则的算术重述。四项缺陷分别由测试 1、测试 3 与测试 2 捕获。正确做法：降级为 `Remark` / `Design Guideline`，删除悬空假设，把新增 held-tick 前提显式写入定理头，或撤回定理。

**与 00 铁律 5 的衔接**：非平凡性测试未通过前，不进入 L4 编号冻结；§5.1 的“可发布主张”只对通过三项测试的定理填写。

### 4.8 通用公式 vs 凭空发明：Method 公式判定规则（v2.1）

**原则**：只为有输入依据的组件写“无参数符号方程”；没有记录的实现细节只留符号接口 + `\datareq{REQ-XX}{...}` / `[EVIDENCE NEEDED: ...]` 与用户警告，不得用“教科书惯例”补成具体公式。

| 组件情形 | 允许写什么（有输入依据） | 禁止写什么（无记录即编造） |
|---|---|---|
| 集成聚合（笔记只写 K 成员与离散度 `\sigma_k`） | 符号接口 `\hat e_{k+1}=A_K(f_1,\dots,f_K)`、`\sigma_k=S_K(f_1,\dots,f_K)`，并注明算子 `A_K`、`S_K` 与损失未记录 | 直接把 `A_K` 写成均值、把 `S_K` 写成样本标准差并当作实现事实 |
| 安全投影 QP（笔记给出结构 + 已知数值极限） | 通用骨架 `\min_v \lVert v-v_{\mathrm{des}}\rVert_W^2` s.t. `v\in\mathcal{V}_{\mathrm{tube}}`、`\lvert\tau(v)\rvert\le\tau_{\max}`、`\lvert h(v)\rvert\le h_{\max}`，权重 `W`、约束收紧与线性化留符号 | 指定权重矩阵、horizon、约束收紧公式或不可行回退；把 `\mathcal{V}_{\mathrm{tube}}` 写成盒约束 `\lVert v\rVert\le r`（除非实现确为该形式） |
| 自适应迟滞 `\delta_k` 的更新/复位 | 仅符号接口 `\delta_{k+1}=H_\delta(\cdot)`，并登记 `\datareq` | 编造更新律、初值 `\delta_0`、复位条件、最小保持拍 `m`、迟滞参数 `h,c` |
| QP 权重、线性化、限幅顺序、不可行回退 | 说明结构存在与缺失项 | 凭常识补任何具体参数或分支 |
| PPO 训练相（held-phase MDP / Semi-MDP） | 至多引用标准 PPO 裁剪代理目标作为背景，并注明它不是 held-phase 形式化 | 编造状态/动作参数化、奖励项与权重、折扣/终止、hold 时长处理（option 或 Semi-MDP 时长） |

**判定规则**：

1. 每个行间公式必须能回答“它来自哪条输入记录或哪个已给数值？”；答不出即改为符号接口、标 `[EVIDENCE NEEDED]` 或删除。
2. 不得用“通常”“一般取”“常见做法”替代缺失记录（与 02 §8.4 规则 9 一致）。
3. 缺失参数同步登记 `EXPERIMENT_DATA_REQUESTS.md`；Method 中只用一句中性指针指向 Limitations，不列缺失清单。
4. **用户警告**：凡按常识补写的具体公式，若未经作者核对实现一致，一律视为编造算法；写入内部风险日志与交接单，并在 `Scope of analysis` 中只保留中性边界。

---

## 5. 理论到实践的诚实缺口清单

### 5.1 为什么必须单独列出缺口

混合“神经网络 + 控制/强化学习”的稿件通常同时包含两类陈述：一类是定理在理想模型下的保证；另一类是实验在有限样本、神经网络近似和特定仿真器中的表现。审稿人（尤其是 IEEE CSS 与 Automatica 审稿人）会逐条核对定理假设是否覆盖实现。若论文用理想假设证明结论，再用实验语气暗示结论对实现成立，即构成 overclaim。

处理原则只有一条：**定理说什么，就只声称什么；实现与定理不一致处，逐条列出，并说明其对结论的影响。**

**定理状态三列登记（编号冻结 / 证明状态 / 可发布主张）**：每条 Lemma / Proposition / Theorem 除 Gap Table 外，还须按下表登记三列状态。**编号冻结是标识管理状态，不等于证明通过**；只有“证明状态”为条件蕴含已证、且相关 Gap 项已按 §5.4 处理时，才可在 Abstract、Introduction 与 Conclusions 重复其主张。

| 编号 | 定理 / 引理 | 编号冻结 | 证明状态 | 可发布主张 |
|---|---|---|---|---|
| `lem:one-step-coverage` | Lemma 1（单步覆盖） | 编号冻结（L4 v1.0） | 条件蕴含已证：在同一参考、共同定义域与 A3 额外单步界下成立 | 可写“在 A1–A3 下，单步触发区间的误差有界”；不得外推为多拍保持保证 |
| `thm:finite-horizon-composition` | Theorem 1（有限时域复合） | 编号冻结（L4 v1.0） | 条件蕴含已证；保持分支与间隔参数仍缺材料（Gap 表中为 V/U） | 只可写“在所列前提下的固定策略、有限时域结论”；不得写实现收敛或稳定性 |
| `thm:policy-improvement`（示例） | Theorem 2（示例） | 编号冻结 | 证明待补（缺保持拍联合覆盖与初始可行性） | **禁止发布**；摘要/引言/结论不得出现该主张，或先降级为 Remark / 删去定理 |
| — | 无定理的工程贡献 | — | 不适用（无理论主张） | 只写经验结论，按 00 铁律 5 不出现 stability / guarantee 词 |

登记要求：

1. “编号冻结”记录 L4 版本与 `\label`；“证明状态”只使用四类值：`条件蕴含已证` / `证明待补` / `证明不成立或已删除` / `N/A（无该命题）`，并写明前提与缺口编号。
2. “可发布主张”写一句可直接用于摘要/结论的英文或中文陈述，并列出禁止外推项；证明待补时只能写“禁止发布”。
3. 每轮理论审计后更新此表；`证明状态` 降级时，Coordinator 必须同步检查 Abstract、Introduction、Conclusions 与 Highlights 中的对应措辞。

### 5.2 缺口分级

| 级别 | 含义 | 论文处理 |
|---|---|---|
| E（Exact） | 假设在实现中精确成立 | 可在正文说明“由构造满足” |
| A（Approximation） | 假设在实现中近似成立，误差可量化或有界 | 给出误差量、诊断指标或敏感性分析；在 Gap Table 中写明 |
| V（Violation） | 假设在实现中不成立或未被验证 | 不得据该假设声称实现具有定理保证；必须弱化措辞、补充实验或列为局限 |
| U（Unverified） | 假设在实现中not measured或未测量 | 明确写“未验证”；不得写成“满足” |

### 5.3 Assumption-vs-Implementation Gap Table（内部审计文件；不进入 Method 正文）

**存放位置（v2.1）**：完整的 G1–G14 缺口表写入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md`（Mode A 与 Mode B 相同）；`[DATA_REQ]` 项同步登记到 `EXPERIMENT_DATA_REQUESTS.md`。**不得把完整 Gap Table 放进 §3 Method 正文**（这是 v2.0 试投稿中“Method 自我拆台”的根因）。主文正文用干净假设陈述方法；范围边界在 **Limitations** 一次性给出（每条限制配机制或证据位置）；Method 末尾只放 2–3 句中性 `Scope of analysis` 指针（模板见 §5.6）。仅在投稿方/审稿人明确要求时，才在 Limitations 之后放经 Coordinator 批准的**紧凑附录删节版**（不是 Method 正文）。

以下表格覆盖混合 AI + 控制稿件最常见的六类核心缺口，并补充扩展缺口。表中的“实现”列以 AST 类稿件中常见的实现方式为例，不代替具体稿件的代码核对。**非 RL / 非价值函数论文（控制、MPC、估计、滤波等）同样逐项填写 G1–G14**：不适用项写 `N/A` 并给出理由，示例见 §5.4.1；空白或未核查不得记为 `N/A`。

| 编号 | 理论假设或结论 | 数学表述 | 实际实现 | 差距与影响 | 论文必须写明 |
|---|---|---|---|---|---|
| G1 | 有限状态或表格价值函数 | `\mathcal{X}` 有限；`Q_k(x,a)` 为表格项；Bellman 算子精确作用 | 神经网络 `Q_k(\cdot;\theta_{Q_k})` 拟合高维连续信息状态 | 级别 A/V。收缩性对理想算子成立；拟合迭代每步有近似误差；神经网络无法保证全局 `L_Q`-Lipschitz；泛化误差与分布外误差不可控 | 说明 `Q_k` 为函数近似；给出 `\epsilon_{\mathrm{fit}}` 的定义与诊断；不得声称网络收敛到 `Q^{\widetilde{\pi}}` 除非证明对应随机逼近条件 |
| G2 | 单一折扣或双折扣 | 原始 MDP 折扣 `\gamma`；Q 学习折扣 `\gamma_Q`；性能差引理使用 `\gamma`；Q 误差界使用 `\gamma_Q` | 代码中可能设置 `\gamma_Q=\gamma`，也可能分别设置；不同模块可能读取不同配置 | 级别 E/A。若相等，必须在假设中写 `\gamma_Q=\gamma`；若不等，性能分解中的分母 `1-\gamma` 与 `1-\gamma_Q` 不可互换；组合界需重新推导 | 写出两个折扣的实际取值与关系；定理中分别标注；Gap Table 记录是否相等；不得用 `1/(1-\gamma)` 替代 `1/(1-\gamma_Q)` |
| G3 | 固定目标策略与固定算子 | 引理假设 `\widetilde{\pi}` 固定，算子 `\mathcal{T}^{\widetilde{\pi}}` 为平稳压缩映射 | 训练中 PPO 策略更新、门控参数变化、目标网络 Polyak 更新、回放缓冲区版本变化 | 级别 V/A。压缩性不适用于时变算子；目标网络和非平稳数据破坏单步压缩论证；两时间尺度条件未证明 | 明确引理只针对固定策略评估；区分固定策略分析与在线训练；列出目标网络更新率、策略更新频率、版本控制机制；不得由固定算子引理直接推出训练收敛 |
| G4 | 名义核、名义门控与重置扰动 | 定理中的转移核 `P(\cdot\mid x,a)` 与目标策略 `\widetilde{\pi}` 对应无审计的名义门控；回合重置与初始条件分布固定 | 训练时以概率 `\epsilon_{\mathrm{audit}}` 执行审计查询；部署时 `\epsilon_{\mathrm{audit}}=0`；回合重置、初始条件扰动、提前终止、边界处理与审计状态改变有效数据分布；目标网络可能用审计数据更新 | 级别 V/A。行为策略含审计与重置扰动，目标策略不含审计；数据分布与目标策略不一致；审计覆盖定理与无审计部署之间存在分布偏移；目标策略在训练中不断变化；重置机制可能改变状态访问频率 | 区分行为策略 `\pi_{\mathrm{beh}}` 与目标策略 `\widetilde{\pi}`；说明审计仅用于数据收集；单独说明回合重置、初始条件扰动与提前终止规则；报告训练与部署的查询比例；给出覆盖条件与离策略假设；不得把训练分布下的结论直接套到部署分布 |
| G5 | `1/N` 与 `1/N_q` 归一化 | 查询受限估计量写作 `\hat g_q=\frac{1}{N}\sum_{t=1}^{N}q_t g_t`，或以 `N_q=\sum_t q_t` 归一化为 `\frac{1}{N_q}\sum_{q_t=1}g_t` | 代码可能按查询次数平均，也可能按总步数平均；`N_q` 为随机变量；批次内可能补零或掩码 | 级别 V/A。`1/N` 估计量在 `\mathbb{E}[g_t\mid q_t=0]=0` 下无偏于目标梯度；该条件不成立时，`\mathbb{E}[(1/N)\sum_t q_t g_t]` 一般不等于目标梯度。`1/N_q` 是比值估计量，条件于 `N_q>0` 时对 `\mathbb{E}[g_t\mid q_t=1]` 无偏，但对目标梯度可能有偏；两种归一化方差不同；梯度裁剪与损失平均可能进一步改变权重 | 写出精确估计量与代码对应；说明 `N`、`N_q` 的定义；给出条件零均值或逆概率加权条件；同时报告激活样本数与总步数；不得混用“按查询平均”和“按步平均” |
| G6 | Lyapunov 稳定性或闭环稳定性 | 若声称稳定，需给出 Lyapunov 函数 `V_{\mathrm{Lyap}}`、正定性、径向无界性、`\dot V<0` 或离散差分 `\Delta V<0`、不变集或吸引域 | 学习型策略只在仿真中评估胜率、终端效用、约束违反率；无 Lyapunov 证书；网络控制律无连续性或 Lipschitz 保证 | 级别 V。RL 的高胜率不构成稳定性证明；策略可能在分布外失稳；仿真器离散时间、有限时域、终止条件与闭环稳定性定义不同 | 不写 `Lyapunov stable`、`closed-loop stability`、`asymptotically stable`、`guaranteed safety`；只写“在给定仿真与评估分布下的经验性能”；若需要稳定性结论，必须单独给出证书或引用带条件的稳定性定理并验证条件 |
| G7 | 独立同分布样本 | 定理假设样本独立；梯度估计量方差按独立样本推导 | 同一回合内相邻转移强相关；回合间共享初始分布；多个回合共享策略与环境随机种子 | 级别 V/A。独立同分布方差界不适用；有效样本量小于名义样本量；置信区间若按 transition 重采样会低估不确定性 | 说明样本相关性；方差分析使用回合级或种子级单元；置信区间使用回合级 bootstrap；不得把 transition 数当成独立样本数 |
| G8 | 策略正概率与覆盖 | `\pi_{\theta_\pi}(a\mid h)\ge p_{\min}>0` 对所有 `(a,h)` | Softmax 策略理论上有正概率，但数值上可能下溢；连续策略或确定性策略不满足；动作屏蔽可能置零 | 级别 A/V。审计覆盖定理依赖正概率；近零概率动作实际上不被覆盖；`p_{\min}` 未测量 | 报告最小动作概率或下界；说明数值下溢与动作屏蔽；若无法保证，弱化覆盖结论；在 Gap Table 中记录 |
| G9 | 紧状态空间与 Lipschitz 价值 | `\mathcal{X}` 紧；`Q_k` 为 `L_Q`-Lipschitz；覆盖数有限 | 归一化观测、截断、离散化；神经网络 Lipschitz 常数可估计但未保证；高维覆盖数巨大 | 级别 A/U。理论覆盖界可能极松；`N(\varepsilon)\delta_0<1` 在小 `\varepsilon` 下不成立；未验证 `L_Q` | 报告状态范围与归一化；不声称覆盖界在数值上紧；说明高维覆盖数的局限；若使用 Lipschitz 正则化，报告估计方法 |
| G10 | 门控与策略在回合内冻结 | 定理假设 `g` 在 rollout 内固定；`\pi` 在评估回合内固定 | 代码可能每个训练迭代冻结，但评估时门控阈值可能校准；审计开关在阶段切换时改变；Q 集合快照与在线 Q 可能不同 | 级别 E/A。若冻结则满足；若未冻结则数据生成分布变化；阶段切换使回合间分布不同 | 写明冻结对象与冻结时长；列出阶段切换条件；报告各阶段数据量与查询比例；在 Gap Table 中标注 |
| G11 | 精确 Q 与精确策略改进 | `Q_k=Q^{\widetilde{\pi}}` 精确；或 `\lVert Q_k-Q^{\widetilde{\pi}}\rVert_\infty\le\epsilon_Q` | 有限样本、有限更新、函数近似、目标网络、回放数据偏置 | 级别 V。精确 Q 的策略改进不能直接声称；近似 Q 只能给带 `\epsilon_Q` 的界；`\epsilon_Q` 通常未测量 | 明确定理的精确条件；近似情形写出误差项；实验只报告预测误差与经验表现；不得写“门控保证策略改进”而不带条件 |
| G12 | 有限时域与终止处理 | 定理中 `T` 固定或终止时刻 `d_t` 定义明确；`V(h_T)=0` | 终止时间随机；超时、坠毁、击毁、越界有不同终止；自举在终止时是否置零可能因实现而异 | 级别 A/V。折扣指数、目标计算、段回报在终止处易出错；不同终止类型可能影响价值尺度 | 写出终止条件与奖励映射；说明自举在终止时的处理；冻结 Q 可靠性分析使用同一折扣与终止规则；在代码与公式间逐项对照 |
| G13 | 离策略回放与版本控制 | 定理假设数据来自当前策略分布；或明确给出离策略条件 | 回放缓冲区存储历史回合；策略、门控、Q 版本更新；可能只用近期回合或全量回放 | 级别 V/A。历史数据分布偏移；TD 目标依赖旧版本网络；版本控制策略改变有效样本分布 | 说明回放容量、采样规则、版本过滤条件；报告旧数据比例；在 Gap Table 中标注；不得把同策略定理直接用于离策略数据 |
| G14 | 连续时间与离散时间 | 若引用连续时间 Lyapunov 或微分方程稳定性定理 | 仿真器以离散时间步 `\Delta t` 推进；控制保持零阶保持；传感器有延迟 | 级别 V/A。连续时间结论需离散化误差分析；采样可能导致失稳；延迟未建模 | 明确离散时间模型；若引用连续时间结果，给出采样周期与离散化误差条件；不得混用连续与离散稳定性表述 |

表中“论文必须写明”一列指在 **Limitations（或经批准的紧凑附录）或 Scope of analysis 指针**中一次性说明，不是要求把本表逐行复制进 Method；同一限制不跨节复读（05 §6.7）。

### 5.4 缺口闭合决策

对每个缺口，从以下四种处理中选择一种，并在 Gap Table 中记录选择结果。

| 处理 | 适用情形 | 具体动作 | 论文表述变化 |
|---|---|---|---|
| 强化理论 | 假设可在实现中满足或可证明 | 增加假设验证、给出误差界、把实现约束写入定理 | 可保留强结论，但条件必须与实现一致 |
| 弱化声明 | 假设在实现中不成立且无法修复 | 把“保证”改为“在理想模型下”；把“收敛”改为“固定策略评估”；把“稳定”改为“经验性能” | 删除 unconditional 词汇；写明适用范围 |
| 补充实验 | 缺口可测量 | 增加消融、敏感性分析、分布外测试、延迟/资源测量 | 用实验量化差距；实验只写“与理论一致”，不写“证明理论” |
| 披露局限 | 缺口无法在本文解决 | 在 Limitations（主文一次）或内部 Gap Table 中明确写出 | 不使用该假设支撑实现结论；给出后续工作方向 |

#### 5.4.1 N/A 登记与非价值函数示例：控制/MPC 论文照样跑 G1–G14

G1–G14 不是 RL 专属清单。非价值函数、非学习的控制/MPC 论文也必须逐项判定，**不适用项写 `N/A` 并给出理由**；空白、“未核查”或不写理由的 `N/A` 视为未通过审计。

**示例设定**：一篇离散时间非线性系统的 tube MPC / 事件触发求解论文，无价值函数、无策略采样、无回放缓冲区；理论主张为闭环约束满足与递归可行性，实验为多初值仿真统计。

| G 项 | 适用性 | 原因与处理 |
|---|---|---|
| G1 有限状态/表格价值函数 | `N/A` | 无价值函数与 Q 拟合；性能由 MPC 滚动优化给出，不涉及拟合误差 `\epsilon_{\mathrm{fit}}` |
| G2 单一/双折扣 | `N/A` | 有限时域阶段代价与控制 Lyapunov 分析，无折扣回报；写明权重矩阵与终端代价即可 |
| G3 固定目标策略与固定算子 | 适用（改写） | 滚动优化是时变问题；若定理只对固定 tube 参数成立，需写明“固定 tube 参数下的结论”，不得外推到在线调参 |
| G4 名义核、审计与重置扰动 | `N/A` | 无 RL 审计查询、ε-audit 与回合重置；扰动由 G14/鲁棒 tube 假设覆盖 |
| G5 `1/N` 与 `1/N_q` 归一化 | `N/A` | 无查询受限梯度估计量 |
| G6 Lyapunov 稳定性或闭环稳定性 | 适用 | 声称稳定或递归可行时，必须给出 Lyapunov/收缩证书、终端集不变性与约束收紧证明；无证书不得写 stable |
| G7 独立同分布样本 | 适用（若报告 Monte Carlo） | 多初值/扰动仿真样本相关时按运行级汇总与区间报告；单次确定性仿真则 `N/A` |
| G8 策略正概率与覆盖 | `N/A` | 确定性控制器，无随机策略与动作概率下界 |
| G9 紧状态空间与 Lipschitz 价值 | 适用（若使用 Lipschitz 界） | 用覆盖数或 Lipschitz 误差界时验证紧集与常数；否则不得声称对应定量界 |
| G10 门控与策略在回合内冻结 | 适用（改写） | 无学习型门控；事件触发条件或保持区间在采样周期内是否冻结需明确，与 G14 的零阶保持一并写 |
| G11 精确 Q 与精确策略改进 | 适用（改写为近似最优性） | 无 Q 函数；若声称近似最优性，必须给出相对最优解的次优性界（否则按 V 披露） |
| G12 有限时域与终止处理 | 适用 | 终端代价/终端集、时域长度与终止条件必须与实现逐项一致 |
| G13 离策略回放与版本控制 | `N/A` | 无回放缓冲区；若采用在线参数自适应，则改为版本时变系统并标 `A/V` |
| G14 连续时间与离散时间 | 适用 | 写明采样周期、离散化方法、零阶保持与延迟；引用连续时间结论时给出离散化误差条件 |

**写法示例（Gap Table 行）**：

> `G6 | Lyapunov stability / recursive feasibility | Terminal set invariant, tightened constraints, V(x) decreasing on the feasible set | Tube MPC with a finite-horizon QP solve at 20 Hz | Level V: the proof assumes exact QP solutions; the solver terminates at 1e-6 tolerance | Report the QP residual, terminal-set membership rate, and treat the stability guarantee as conditional on exact solves.`

**硬规则**：`N/A` 仅用于该假设/结论的对象在论文中不存在；若论文包含部分学习组件（如学习终端代价、学习扰动界），对应 G 项恢复为适用，并按 §5.3 分级，不得沿用 `N/A`。

### 5.5 表述规范：禁止句式与允许句式

| 场景 | 禁止句式（英文） | 允许句式（英文） | 中文说明 |
|---|---|---|---|
| 收敛性 | “The proposed method guarantees convergence.” | “Under Assumptions A1--A6, the idealized recursion converges almost surely to `Q^{\widetilde{\pi}}`; the fitted implementation is analyzed only through the residual bound in Theorem 1.” | 把收敛限定在定理条件和理想化对象上 |
| 稳定性 | “The closed-loop system is Lyapunov stable.” | “No closed-loop stability certificate is claimed; the reported performance is empirical and limited to the evaluated simulator and initial-condition distribution.” | 未证明稳定性时不得使用稳定性术语 |
| 策略改进 | “The gate is guaranteed to improve the policy.” | “When `Q_k=Q^{\widetilde{\pi}}` exactly, the gate satisfies the policy-improvement inequality of Theorem 2; with learned `Q_k`, the inequality holds only up to the estimation error quantified in Theorem 3.” | 区分精确 Q 与近似 Q |
| 理论验证 | “Experiments validate the theorem.” | “The experiments are consistent with the qualitative predictions of Theorem 3; they do not constitute a numerical verification of the high-probability bound.” | 实验不能验证全称概率命题 |
| 计算节省 | “The method reduces computation by a factor of `K`.” | “The method reduces the number of PPO policy queries by a factor of `K`; wall-clock and inference latency are reported separately in Table X.” | 决策采样减少不等于计算减少 |
| 普适性 | “The method works in general BVR combat.” | “The evaluation is limited to the 1-vs-1 scenario, action set, opponent policy, and sensor model specified in Section 2.” | 限定评估域 |
| 缺失验证 | “The assumption holds in practice.” | “The assumption is not verified in the implementation; the Limitations section records it.” | 不把未验证写成成立；在 Limitations 写一次，不在 Method 复读 |
| 因果 | “The gate improves performance because it queries at critical states.” | “The ablation in Table X shows that removing the uncertainty term reduces terminal utility under a matched query ratio; this is consistent with the intended allocation effect.” | 用消融支持关联，不用单一句断言因果 |

### 5.6 `Scope of analysis` 指针与 Gap Table 放置（v2.1）

**放置规则（修复 v2.0 根因）**

1. 完整 Assumption-vs-Implementation Gap Table（G1–G14）写入 `internal_audit/GAP_TABLE_INTERNAL.md`；`[DATA_REQ]` 同步进 `EXPERIMENT_DATA_REQUESTS.md`。**不要**把完整表、逐条缺口或 `unavailable / unrecorded / unresolved` 清单放进 §3 Method 正文，也不要把 Method 末尾写成道歉段落。
2. 主文正文只在 **Limitations**（或经批准的紧凑附录）**一次性**给出范围边界，每条限制配一个机制或证据位置；同一限制不在 Abstract / Introduction / Method / §4 复读（见 05 §2 家族 4、§6.7）。
3. Method 末尾（或理论小节结束处）只放 **2–3 句**中性的 `Scope of analysis` 指针：说明定理成立的条件域、实证与理论的关系（“consistent with” 而非 “validate”），并把完整边界指向 Limitations。不道歉、不罗列未测项、不写 `no ... claimed`。

**`Scope of analysis` 英文模板（Method 末尾，2–3 句）**：

```latex
\paragraph{Scope of analysis.}
The analysis in Section~\ref{sec:methodology} concerns the fixed-policy,
finite-horizon setting of Assumptions~\ref{ass:a1}--\ref{ass:a6}.
The results in Section~\ref{sec:experiments} are consistent with its
qualitative predictions; Section~\ref{sec:limitations} states the scope
of the claims and the assumptions that remain unverified in the
implementation.
```

中文对应（2–3 句）：

> 本节的分析针对假设 A1–A6 所定义的固定策略、有限时域设定。实验结果与分析给出的定性预测一致。声明范围与实现中尚未验证的假设统一见 Limitations。

**Limitations 英文模板（一次性写边界，可较长；不在 Method 重复）**：

```latex
\paragraph{Limitations.}
The guarantees stated in Section~\ref{sec:methodology} hold under the
assumptions listed there. The training record does not establish
held-tick coverage or the operating domain, and the timing profile
covers desktop hardware only. The evaluation uses the simulator and
five seeds described in Section~\ref{sec:experiments}, so the reported
performance is empirical.
```

**注意**：

- Limitations 模板只描述“哪些条件未在实现中验证或测量”，不写 `no ... claimed`、`not a universal law` 等防御口号；完整逐条分析在内部 Gap Table。
- 若作者选择在论文中呈现 Gap Table，只允许两种位置：Limitations 中的一段话（推荐），或 Limitations 之后经 Coordinator 批准的**紧凑附录删节版**（模板见 §6.8）；不得放入 Method。
- 摘要不写未测清单；若摘要突出实测收益，按 00 铁律 9 的成对核心取舍规则给出实测代价或删去该收益。

---

## 6. 规范 LaTeX 模板与片段

### 6.1 导言区：定理环境与宏包

以下模板适用于 `cas-dc.cls`。该文档类可能与 `amsthm` 的 `\openbox` 冲突；工作区稿件采用的兼容写法是在加载 `amsthm` 前执行 `\let\openbox\relax`。若使用 `IEEEtran.cls`，同样可以加载 `amsthm`；按目标期刊模板调整。

```latex
% Preamble, before \begin{document}
\usepackage{amsmath,amssymb,amsfonts}
\let\openbox\relax
\usepackage{amsthm}
\usepackage{bm}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{algorithm}
\usepackage{algpseudocode}

% Theorem-like environments: declare all in the preamble.
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{corollary}[theorem]{Corollary}

\theoremstyle{definition}
\newtheorem{assumption}{Assumption}
\newtheorem{definition}{Definition}

\theoremstyle{remark}
\newtheorem{remark}{Remark}

% Optional: share a counter for assumptions and definitions if the
% target journal uses sequential numbering. Do not mix styles.
```

注意事项：

- 所有 `\newtheorem` 声明放在导言区。不得在正文中途声明，例如在第一个 `lemma` 前才写 `\newtheorem{lemma}{Lemma}`；这会使编号依赖声明位置，并在模板切换时产生差异。
- 若期刊要求假设连续编号 `A1`、`A2`，可在导言区用 `\renewcommand{\theassumption}{A\arabic{assumption}}`；若要求与章节绑定，使用 `\numberwithin{assumption}{section}`。选择前查目标期刊模板，不要同时使用两套编号。
- `\theoremstyle{plain}` 用于定理、引理、命题、推论；`definition` 用于假设、定义；`remark` 用于注记。不要把 `Remark` 排成定理斜体。
- 若使用 `cleveref`，在 `hyperref` 之后加载，并统一引用命令；不要同时混用 `\ref` 与 `\cref` 造成格式不一致。
- 不要重复加载 `hyperref`；工作区稿件中曾出现重复加载，应在最终稿清理。

### 6.2 Assumption 与 Definition 块

```latex
\begin{assumption}\label{ass:bounded-reward}
For all $(x,a)\in\mathcal{X}\times\mathcal{A}$,
\begin{equation}
\lvert r(x,a)\rvert\le R_{\max}<\infty.
\end{equation}
\end{assumption}

\begin{definition}[Composite policy]\label{def:composite-policy}
Given a policy $\pi_{\theta_\pi}$ and a gate $g\colon\mathcal{X}\to\{0,1\}$,
the composite policy is
\begin{equation}
\widetilde{\pi}(a\mid x)
=
g(x)\pi_{\theta_\pi}(a\mid h)
+
[1-g(x)]\mathbb{I}\{a=a_{t-1}\}.
\label{eq:composite-policy}
\end{equation}
\end{definition}
```

规则：假设内的公式若被后文引用则编号；若只在本假设内使用，可用行内公式。定义中的 `a_{t-1}`、`h` 与 `x` 的关系必须写清，不得让读者猜测 `x` 包含哪些分量。

### 6.3 定理与紧随其后的 Remark

```latex
\begin{theorem}[Policy improvement under exact action values]
\label{thm:policy-improvement}
Suppose $Q_k=Q^{\widetilde{\pi}}$ for all $k=1,\dots,K_Q$.
Let $g'$ be the gate that sets $g'(x)=1$ when
$V_{\mathrm{query}}(x)>V_{\mathrm{hold}}(x)$ and $g'(x)=0$ otherwise.
Then the composite policy $\widetilde{\pi}'$ induced by $g'$ satisfies
\begin{equation}
V^{\widetilde{\pi}'}(x)\ge V^{\widetilde{\pi}}(x),
\qquad \forall x\in\mathcal{X}.
\label{eq:policy-improvement}
\end{equation}
\end{theorem}

\begin{remark}[Scope of Theorem~\ref{thm:policy-improvement}]
The inequality is stated for exact action values. With learned
estimators, the improvement is limited by the estimation error; see
Theorem~\ref{thm:gating-performance} and the scope statement in
Section~\ref{sec:limitations}.
\end{remark}
```

规则：定理与注记之间不插入实验描述、文献综述或实现细节；注记只解释定理的范围、假设必要性、与文献的关系，不引入新假设。

### 6.4 正文短证明与附录长证明

正文短证明：

```latex
\begin{proof}[Proof of Lemma~\ref{lem:contraction}]
% ... short derivation ...
\end{proof}
```

附录长证明，使用统一标题，并在开头重述所证命题的标签：

```latex
\section*{Appendix A. Proofs}
\label{app:proofs}

\subsection*{A.1 Proof of Lemma~\ref{lem:contraction}}
\label{app:proof-contraction}

\begin{proof}[Proof of Lemma~\ref{lem:contraction}]
% ... full derivation ...
\end{proof}
```

若使用 `amsthm` 的 `proof` 环境，环境末尾会自动放置 QED 符号；此时删除正文中的“This completes the proof.”，避免双 QED。若采用手写证明且不使用 `proof` 环境，则保留“This completes the proof.”并在末尾放 `\qed`。两种风格全文统一。

附录中多条证明连续排列时，每条以 `\subsection*` 或 `\paragraph` 起头；不要把多条证明合并到同一段落。每条证明结束处留出垂直间距，便于审稿人定位。

### 6.5 多行推导与标点

```latex
\begin{align}
V^{\pi_{\mathrm{full}}}(x)-V^{\widetilde{\pi}}(x)
&=
\frac{1}{1-\gamma}
\mathbb{E}_{x'\sim d^{\pi_{\mathrm{full}}}}
\bigl[A^{\widetilde{\pi}}(x',\pi_{\mathrm{full}})\bigr]
\label{eq:performance-difference} \\
&=
\frac{1}{1-\gamma}
\mathbb{E}_{x'\sim d^{\pi_{\mathrm{full}}}}
\bigl[
\mathbb{I}\{g(x')=1\}\,0
+
\mathbb{I}\{g(x')=0\}\,C^{\widetilde{\pi}}(x')
\bigr]
\notag \\
&\le
\frac{\delta}{1-\gamma}.
\label{eq:performance-bound}
\end{align}
```

规则：`\notag` 只用于中间行；被引用的最终界单独编号；每行关系符对齐；若整段推导只被引用一次，可用 `equation` + `aligned` 并只在末尾加标点。不要在 `\label` 前加标点；标点在公式内容末尾。

### 6.6 Algorithm 环境：简洁与可执行

算法块只描述过程，不写论证。审稿人阅读算法时应能在每行识别一个操作。禁止把整段解释塞入 `\Comment`。

```latex
\begin{algorithm}[htbp]
\caption{Gated rollout and update}\label{alg:gated-rollout}
\begin{algorithmic}[1]
\Require policy $\pi_{\theta_\pi}$, value function $V_\omega$,
Q ensemble $\{Q_k\}_{k=1}^{K_Q}$, gate $g$, replay buffer $\mathcal{D}_Q$
\Ensure updated policy and Q ensemble
\State Freeze rollout policy and gate configuration
\State $\mathcal{D}_{\mathrm{roll}}\gets\emptyset$,
$\mathcal{I}_{\mathrm{query}}\gets\emptyset$
\State Reset environment and initialize history $h_0$
\For{$t=0$ to $T-1$}
    \State Build online information state $x_t$
    \State Compute $g(x_t)$ and audit indicator $b_t$
    \State $q_t\gets g(x_t)+(1-g(x_t))b_t$
    \If{$q_t=1$}
        \State Sample $a_t\sim\pi_{\theta_{\pi,\mathrm{old}}}(\cdot\mid h_t)$
        \State $\mathcal{I}_{\mathrm{query}}\gets\mathcal{I}_{\mathrm{query}}\cup\{t\}$
    \Else
        \State $a_t\gets a_{t-1}$
    \EndIf
    \State Execute $a_t$; observe $(r_t,o_{t+1},d_t)$
    \State Update history and append transition to $\mathcal{D}_{\mathrm{roll}}$
    \If{$d_t=1$}
        \State \textbf{break}
    \EndIf
\EndFor
\State Compute query-level advantages and targets on $\mathcal{I}_{\mathrm{query}}$
\State Update $\pi_{\theta_\pi}$ and $V_\omega$ on $\mathcal{I}_{\mathrm{query}}$
\State Append episode to $\mathcal{D}_Q$; update $\{Q_k\}$ and targets
\State \Return $\pi_{\theta_\pi}$, $\{Q_k\}$
\end{algorithmic}
\end{algorithm}
```

算法规范：

- `\Require` 写输入对象及其定义；`\Ensure` 写输出；不要把超参数长表塞进 `\Require`，超参数放表格。
- 每行 `\State` 只写一个操作；单行不超过版面宽度；长表达式用 `\gets` 或拆行。
- `\If`、`\For`、`\While` 行不加 `\State`；循环体缩进由环境自动处理。
- 条件用数学表达式，不用自然语言长句；如 `\If{$d_t=1$}`。
- `\Comment` 只写必要时点，长度不超过半行；不得在 `\Comment` 中写定理、证明思路或实验解释。
- 不在算法中放行间公式；复杂更新写成子过程名称或在正文定义。
- 算法行号仅在该行被正文引用时保留；否则可用 `\begin{algorithmic}` 不带 `[1]`。
- 算法中的 `break` 用 `\textbf{break}` 或模板提供的命令；全文统一。
- 算法步骤与正文公式编号对应；例如 `Eq.~(\ref{eq:value-gate})` 指向正文公式，不在算法中重复定义。
- 若某个阈值是校准得到的，算法中写符号并在正文说明校准过程；不写“tuned threshold”这种不可复现描述。

### 6.7 符号总表 LaTeX 模板

```latex
\begin{table}[htbp]
\centering
\caption{Summary of main notation.}
\label{tab:notation}
\small
\begin{tabularx}{\columnwidth}{@{}l l X@{}}
\toprule
Symbol & Type & Definition \\
\midrule
$\mathcal{X}$ & set & Online information-state space, $\mathcal{X}\subseteq\mathbb{R}^{n_x}$ \\
$\mathcal{A}$ & finite set & Discrete action set, $\lvert\mathcal{A}\rvert=10$ \\
$x_t$ & vector & Online information state at step $t$ \\
$a_t$ & scalar & Action executed at step $t$ \\
$\pi_{\theta_\pi}$ & policy & PPO policy with parameters $\theta_\pi$ \\
$g(x_t)$ & indicator & Nominal query decision; $1$ query, $0$ hold \\
$\widetilde{\pi}$ & policy & Composite policy induced by $\pi_{\theta_\pi}$ and $g$ \\
$Q_k$ & function & $k$-th action-value estimate, $k=1,\dots,K_Q$ \\
$K_Q$ & integer & Number of ensemble members \\
$K_{\max}$ & integer & Maximum persistence length \\
$\gamma_Q$ & scalar & Discount factor for action-value estimation \\
\bottomrule
\end{tabularx}
\end{table}
```

若表格列宽不足，改用 `table*` 或拆表；不要用 `\resizebox` 缩小字号。符号总表放在首次使用这些符号的章节之后或附录，不得让读者在读到公式时才发现表格。

### 6.8 缺口表模板（内部审计；默认不进正文）

完整 Assumption-vs-Implementation Gap Table（G1–G14 全部适用项）保存在 `internal_audit/GAP_TABLE_INTERNAL.md`，作为 L4 锁定件与提交审计证据，**默认不以 `\begin{table*}` 形式进入 §3 Method 正文**（v2.1）。

只有在目标期刊/审稿人明确要求，或作者决定以“紧凑附录”呈现删节版时，才在论文中出现；位置只能是 Limitations 之后或附录（不得放在 Method），表注写明其为删节版、完整逐条记录在内部审计文件。模板：

```latex
% 仅用于经批准的紧凑附录删节版；不要放在 §3 Method 正文
\begin{table*}[htbp]
\centering
\caption{Assumption--implementation gaps (abridged). E: exact;
A: controlled approximation; V: violated; U: unverified.}
\label{tab:gap}
\footnotesize
\begin{tabularx}{\textwidth}{@{}l l X X c@{}}
\toprule
ID & Assumption & Theoretical form & Implementation & Level \\
\midrule
G1 & Tabular $Q$ & $Q_k(x,a)$ exact table & Neural network $Q_k(\cdot;\theta_{Q_k})$ & A/V \\
G2 & Discounts & $\gamma$ and $\gamma_Q$ & Set $\gamma_Q=\gamma$ in code & E/A \\
G3 & Fixed target & Fixed $\widetilde{\pi}$ in operator & Online updates and target networks & V \\
G4 & Nominal data & Gate without audit & Audit probability $\epsilon_{\mathrm{audit}}>0$ in training & V/A \\
G5 & Normalization & $1/N$ or $1/N_q$ estimator & Masked mean over batch & A \\
G6 & Stability & Lyapunov certificate & Empirical win rate only & V \\
\bottomrule
\end{tabularx}
\end{table*}
```

表格过宽时拆为两张：一张列假设与理论形式，一张列实现、级别与影响。不要用 `\resizebox{\textwidth}{!}{...}` 压缩到 6 pt 以下。若仅在内部审计文件中维护，使用 Markdown 表即可（列结构同 §5.3），无需 LaTeX 浮动体。

### 6.9 常见 LaTeX 错误

| 错误 | 现象 | 修正 |
|---|---|---|
| 在正文中间 `\newtheorem` | 编号依赖声明位置；模板切换后编号错乱 | 所有声明移到导言区 |
| 使用 `'` 表示转置 | 与导数撇号混淆；不满足 TAC 规范 | 使用 `\top` |
| 未加 `~` 的单位 | 单位与数字被断行分开 | `0.2~\mathrm{s}` |
| 公式末尾无标点 | 公式与后文句子黏连 | 按语法加 `,` 或 `.` |
| `We have:` | 冒号陷阱 | 删除冒号；直接接公式 |
| `\left`/`\right` 滥用 | 括号过大、行距异常 | 改用 `\bigl`/`\bigr` 或普通括号 |
| `\label` 在 `\caption` 之前 | 图表引用编号错误 | `\caption{...}` 后紧跟 `\label{...}` |
| `\nonumber` 与 `align*` 混用 | 编译警告或编号混乱 | `align*` 中不用 `\nonumber` |
| 算法 `\Comment` 过长 | 破坏版面，读者无法扫描 | 删除论证性文字；必要时放正文 |
| 双 QED | `proof` 环境加手写“This completes the proof.” | 删除其一 |
| 交叉引用未编译两次 | 出现 `??` | 编译两遍或使用 `latexmk` |
| 符号表与正文不一致 | 审稿人质疑定义 | 用脚本比对；以正文定义为准 |

---

## 7. 12 点审稿人证明审查清单

投稿前由作者逐项签字；任何一项为“否”，不得进入投稿系统。

| # | 检查项 | 通过标准 | 证据/位置 | 是/否 |
|---|---|---|---|---|
| 1 | 符号定义完整 | 每个符号首次出现前定义；符号总表与正文一致；图、表、算法、附录使用同一记号；图轴/图例/表头与正文符号、SI 单位一致（§1.7：`\mathrm{N\cdot m}`、`\mathrm{N\cdot m\cdot s}` 单一写法，无 `\sigma_k` vs `\sigma_t` 类错配） | 符号总表；全文检索记录；图件脚本 |  |
| 2 | 无符号重载 | `K`、`N`、`T`、`\gamma`、`\beta`、`\epsilon`、`\delta`、`d`、`p`、`M`、`Q`、`V` 全文单义；下标命名清楚 | 第 1.2 节检查表 |  |
| 3 | 定理自包含且非平凡 | 前提、对象、量化范围、结论完整；无辩护性括号、文献比较、实现旁注；这些内容在 `Remark`；通过 §4.7 恒真/平凡性测试（假设重述结论时已降级为 `Remark` / `Design Guideline`） | 逐条朗读定理；对照 §4.1、§4.7 |  |
| 4 | 量词与概率范围明确 | `\forall` 与 `\exists` 顺序正确；逐点界与一致界区分；高概率事件的随机性来源与同时性写清 | 定理陈述；第 D1、D2 条 |  |
| 5 | 假设完备且最小 | 证明中每处紧性、有界性、Lipschitz、可测性、独立性、正概率、步长条件均可追溯到编号假设；无未使用假设；定理头列出的每个 `Assumption`/`Lemma` 均在证明中被显式调用（§4.7 测试 1，无悬空 A1/A2 或未用 Lemma 1）；定义域与结论域匹配（§4.7 测试 3） | 依赖表；证明逐行标注；§4.7 记录 |  |
| 6 | 极限、期望、求和交换有条件 | DCT/MCT/Tonelli 条件写明；有界性、可积性、单调性检查；无穷和不省略绝对可和条件 | 证明中每个 `\lim`、`\mathbb{E}` 交换处 |  |
| 7 | 收敛性与随机逼近条件逐条核对 | Robbins-Monro 步长条件、噪声条件、有界性、遍历性或两时间尺度条件写清；固定策略与在线训练区分 | 定理 4 类证明；第 D5、D15 条 |  |
| 8 | 算子与不连续项正则性处理 | 指示函数、`\min`、`\max`、门控阈值处的连续性或可测性有说明；Lipschitz 传播未被错误使用 | 含 `g`、`\mathbb{I}`、阈值、覆盖数的证明 |  |
| 9 | 归一化与方差口径一致 | `1/N` 与 `1/N_q`、样本方差 `N-1` 与 `N`、总体与条件期望的口径在公式、证明、代码中一致 | 估计量定义；方差分解；代码实现 |  |
| 10 | 理论到实践缺口已列表（内部审计） | 第 5 节 Gap Table 覆盖 G1 至 G14 中适用项；每项有级别、影响、论文表述义务、验证或披露；完整表存放于 `internal_audit/GAP_TABLE_INTERNAL.md`（或经批准的紧凑附录），**不在 Method 正文**；Method 末尾仅有 2–3 句中性 `Scope of analysis` 指针，完整边界在 Limitations 一次写明 | `internal_audit/GAP_TABLE_INTERNAL.md`；Limitations；`Scope of analysis` 段 |  |
| 11 | 无未证明的稳定性与普适性声明 | 全文检索 `Lyapunov`、`stable`、`stability`、`guarantee`、`converges`、`optimal`；每处都有对应定理与条件；未证明时改为经验表述 | 全文检索结果；第 5.5 节句式表 |  |
| 12 | LaTeX 与引用卫生 | 导言区集中声明环境；公式标点正确；编号仅用于被引用公式；附录证明无双 QED；算法简洁；交叉引用无 `??`；编译日志无 overfull/underfull 严重警告 | 编译日志；PDF 校对；附录 A 检查命令 |  |

---

## 附录 A：投稿前检索命令与核对

以下命令在稿件根目录执行，用于快速定位常见问题。Windows 下可在 Git Bash 或 WSL 中运行；路径按实际文件名替换。

```bash
# 1. 查找撇号转置（应为 0 处）
grep -nE "[A-Za-z0-9}\)]'" paper.tex

# 2. 查找冒号陷阱
grep -nE "We have:|We obtain:|It holds:|The result is:" paper.tex

# 3. 查找无理由的“显然”类措辞
grep -nE "clearly|obviously|trivially|it is easy to see|standard arguments" paper.tex

# 4. 查找未证明的稳定性/保证措辞
grep -nE "Lyapunov|closed-loop stability|guaranteed convergence|stability guarantee" paper.tex

# 5. 查找正文中间的 \newtheorem 声明（应只在导言区）
grep -n "newtheorem" paper.tex

# 6. 查找单位写法（检查是否缺少 ~ 或 \mathrm）
grep -nE "[0-9]+(s|ms|km|m/s|Hz|M)\\b" paper.tex

# 7. 查找所有标签，检查命名前缀
grep -oE "\\\\label\\{[^}]+\\}" paper.tex | sort

# 8. 查找未被引用的公式标签（需配合脚本或 latexmk 日志）
grep -oE "\\\\ref\\{[^}]+\\}" paper.tex | sort -u
```

人工核对项：

- 打开 PDF，检查目录、图表目录、公式编号、附录编号是否连续。
- 检查每个 `Theorem` 后是否紧跟证明或“Proof ... in Appendix”指针。
- 检查每个 `Assumption` 是否至少被一条证明引用。
- 检查每个 `Remark` 是否含未经证明的新断言。
- 检查摘要与结论是否出现比定理更强的措辞。

---

## 附录 B：来源与边界

本文的规范依据限于 `research_notes/web_sources_digest.md` 中已核验的条目：

- Halmos 与 Knuth 的数学写作原则：公式作为句子成分、避免冒号陷阱、仅编号被引用公式、避免符号重载。
- IEEE Editorial Style Manual 与 IEEE CSS Reviewer Guidelines：假设必要性、证明完整性与可验证性、符号一致性、`Fig.~1` 与 `Figure~1` 用法、SI 单位排版。
- IEEE TAC 的稿件规范：编号假设、定义、引理、定理；完整可验证证明；粗体向量与矩阵；`\mathbb{R}^n`、`\mathcal{L}_2` 显式声明；`\top` 代替撇号；摘要与正文首次出现处定义缩写。
- Automatica 的规范：核心理论保证自包含；繁琐辅助引理可放附录或在线补充材料。
- AST 与 Elsevier 的模板事实：`cas-dc.cls` 双栏模板；`cas-common.sty` 的浮动体参数默认值；工作区修订记录中的浮动页问题。具体浮动体排版规范见 `04_EXPERIMENTS_STATS_FIGURES.md`。
- 工作区 AST 稿件的结构实例：复合策略、门控、Q 集合、审计查询、查询受限 PPO、可靠性分析。文中引用这些实例仅用于说明规范，不修改原稿，也不代表对原稿证明的审稿结论。

本文不提供未核验的期刊页面费、影响因子、审稿周期或引文格式细节；具体投稿要求以目标期刊最新作者指南为准。

---

**文档结束**

