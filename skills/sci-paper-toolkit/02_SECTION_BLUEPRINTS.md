# 02 SCI 论文分节蓝图（Section Blueprints）

> **用途**：SCI Paper Toolkit 的写作主文档。给出从题目到附录的逐节结构、字数预算、反例清单、跨节信息分配矩阵，以及三类论文的原型大纲。
>
> **版本 / 日期**：v2.1 / 2026-12-28
>
> **v2.1 变更（外部评审复盘，2026-12-28）**：§2 成对核心取舍规则（实测收益须同句给出实测代价，未测自贬仍禁）；§5.2.1 P3 拆分与概念表决策规则（>220 词或 >12 个被引 key 的 P3 拆为 2 段，或移入相关工作 + 1 张无数值概念表并记录决策）；§5.3 全文被引文献 30–50 篇目标与计数口径；§5.6 贡献条目单句 ≤45 词、禁止复述定理前提；§8.3 方法闭环信号流框图强制化与通用无参数方程；§8.6/§8.7 Gap Table 退出 Method 正文、`Scope of analysis` 指针。
>
>
> **标注约定**：`[依据]` = 有文献或核验来源；`[本地模板]` = 本地 Elsevier CAS 模板实测；`[规范]` = 编辑与写作经验；`[反例]` = 常见错误示例；`[正例]` = 可模仿的写法。英文句式示例中的 `[X]`、`[Method]` 等为占位符，须替换为真实名称与已核验数值。
>
> **双模式与占位符**：交付模式（`Draft-Ready` = Mode A，默认；`Submission-Ready` = Mode B）以 `00_MASTER_CHARTER.md` §0.1 为唯一定义。Mode A 允许三类显式占位并必须登记：`\datareq{REQ-XX}{...}`（缺实验数据，指向 `EXPERIMENT_DATA_REQUESTS.md`）、4 参数 `\figplaceholder{FIG-XX}{width}{caption_spec}{details}`（图位占位框 + 完整图注 + 交叉引用）、规则限定的 `[PLACEHOLDER: ...]`（作者/单位/仓库等）。Mode B 要求三类占位全部清零；不得把示例或合成数据写成实测。

---

## 0. 总纲：四套框架如何协同

### 0.1 论文的同心结构（C-C-C）

Mensh & Kording（2017）Rule 3 把 **Context–Content–Conclusion** 作为论文、章节、段落三个层级的共同骨架；Rule 2 要求作者按"不了解你工作的真人读者"来写；Rule 4 要求逻辑单向推进、避免来回折返，并列结构保持语法平行 `[依据]`。

| 层级 | Context（铺垫） | Content（主体） | Conclusion（落点） |
|---|---|---|---|
| 全文 | Introduction | Methods + Results | Discussion / Conclusions |
| 章节 | 首段：本节要解决什么 | 中间各段/小节：机制、证据 | 末段：得到什么、指向哪里 |
| 段落 | 首句：主题句 | 中间 2–4 句：论据、推导、对比 | 末句：含义或过渡 |

**段落五条硬规则** `[规范]`：

1. 一段只讲一个判断；判断写在首句。
2. 段长 3–6 句（约 80–150 words），超过 8 句拆分。
3. 承接前段信息，再给出新信息（given-new）。
4. 末句落到"所以呢"：含义、边界或指向下一节。
5. 相邻段落之间不得出现逻辑折返（先说优、再说劣、再回头说优）。

### 0.2 引言的缺口构造（Swales CARS）

Swales（1990/2004）的 Create a Research Space 模型把引言写成三个动作 `[依据]`：

| Move | 功能 | 典型信号（英文） | 常见失败 |
|---|---|---|---|
| Move 1 Establishing a Territory | 确立领域重要性、界定范围、概括已知 | "Recent work has shown...", "X is a central problem in..." | 空泛宏大开头；堆砌引用 |
| Move 2 Establishing a Niche | 指出已有工作的边界、矛盾或空白 | "However, ...", "These methods assume...; in [setting], ...", "What remains unclear is..." | 缺口写得像"别人都不行"；缺口与后文方法不对应 |
| Move 3 Occupying the Niche | 说明本文思路、贡献、范围与结构 | "In this paper, we...", "The contributions are as follows..." | 贡献清单与摘要逐字重复；提前倾倒结果 |

**硬约束**：Move 2 的缺口必须与 Move 3 的方法、Experiments 的验证问题一一对应。缺口说"现有触发条件与任务价值脱钩"，实验就必须有"触发条件与价值变化关系"的诊断；否则审稿人会指出"你的实验没有验证你的缺口"。

### 0.3 数学表述规范（Halmos / Knuth / IEEE）`[依据]`

- 展示公式是句子的语法成分：后接 `where` 时行末用逗号，句末用句号；公式前不加冒号（写 `We have $y = mx + c$.`，不写 `We have: $y = mx + c$`）。
- 只给后文引用的公式编号；不引用的不编号。
- 每个符号在首次使用前或使用处定义；避免一符多义（时间 $t$ 与阈值 $\tau$ 分开）。
- SI 单位用正体并与数值之间用不换行空格：`5~\mathrm{m/s}`、`0.2~\mathrm{s}`；单位一律不用斜体。
- 句中引用 `Fig.~1`，句首写 `Figure~1`；全文一致。
- TAC 额外要求：向量/矩阵粗体（或全文统一另一约定）、维数显式（`\mathbb{R}^n`、`\mathcal{L}_2`）、转置用 `\top` 不用 `'` `[依据]`。

### 0.4 四篇标杆工作的可迁移做法

| 工作 | 领域 | 可迁移的做法 | 对应本文档 |
|---|---|---|---|
| Kaufmann et al. (2023), *Nature*, "Champion-level drone racing using deep reinforcement learning" | 无人机竞速 RL | 物理基准定义清楚；方法、真实环境评测、局限三段分离；不用形容词替代评测 | §2、§9、§10、§11 |
| Wurman et al. (2022), *Nature*, "Outracing champion Gran Turismo drivers with deep reinforcement learning" | 赛车 RL | 问题形式化明确；训练架构完整；人类与基线对照公平；单列规则/行为边界分析 | §7、§8、§9.2、§10 |
| Recht (2019), *Annual Review of Control, Robotics, and Autonomous Systems*, "A Tour of Reinforcement Learning: The View from Continuous Control" | RL 与控制交叉 | 用控制理论语言校准 RL 主张；明确样本复杂度与无模型方法的边界；不夸大 | §7、§8.6、§11 |
| Kiumarsi et al. (2018), *IEEE TNNLS*, "Optimal and Autonomous Control Using Reinforcement Learning: A Survey" | 最优控制 + RL 综述 | 统一记号框架；按方法族归类而非按论文罗列；指出每族的适用条件 | §6、§13 |

### 0.5 语言层的去 AI 痕迹

Kobak et al.（*Science Advances*, 2025）在 1,500 万篇 PubMed 摘要中发现 ChatGPT 发布后"风格词"（非内容名词）异常增多，如 delve、underscore、showcase、intricate、pivotal、testament、meticulous、tapestry、highlight、foster、garner、surpass、encompass、comprehensive、crucial、realm、landscape、bolster、elevate；估算 2024 年至少 13.5% 的生物医学摘要得到 LLM 辅助 `[依据]`。Juzek & Ward（COLING 2025）把这 21 个焦点词的过度出现主要归因于 RLHF/人类偏好对齐，而非预训练或架构 `[依据]`。Gray（2024）在 Dimensions 语料中发现 2022 年后 intricate、meticulously、pivotal、showcasing 等词多倍增长 `[依据]`。Liang et al.（2024/2026）估计 NeurIPS/ICLR/EMNLP 评审中 6.5%–16.9% 在 ChatGPT 后被 LLM 实质修改，截稿期与低置信度评审更高 `[依据]`。Wikipedia "Signs of AI writing" 总结了否定式对举（"It's not just X, it's Y"）、三连排比、戏剧化破折号、吹捧语气、套话式对冲 `[依据]`。

更隐蔽的是**结构指纹**。本实验室在 AST 稿件修订中即使清空了上述词表，仍通过以下 7 类结构被识别并逐项清除 `[依据]`：

| 家族 | 表现 | 处理 |
|---|---|---|
| 1. 戏剧化双破折号插入语 | `---...---` 夹注、免责说明 | 改为逗号/括号短句，或删除 |
| 2. 伪左位强调与否定式重构 | "not X, but Y"、"not a heuristic"、"not merely" | 直接陈述是什么 |
| 3. 定理/案例中堆叠防御性免责 | 嵌套括号逐条反驳假想审稿人 | 把限制移到 Discussion 或 Assumption |
| 4. 自造文学隐喻 | "three-rung decision-timing ladder"、"absorbing blind spots"、"hard brake" | 用领域术语替换 |
| 5. 段末单调套句与三连结论 | 每段以 "suggests/indicating/consistent with + may" 收尾；结论三组排比 | 变换落点；结论只留两段 |
| 6. 跨节逐字复制 | 相同 rollout 元组、相同组件清单、相同免责句 | 按 §13 矩阵去向唯一化 |
| 7. 语域与格式接缝 | `---`/`\emph{}` 密度突变；2,000 字符长段与 80 字符硬换行混排；遗留批注 `% <-- 修改此处`；图注标点 `(a),` | 统一换行、清理批注、校对图注 |

### 0.6 依据优先级

期刊 Guide for Authors 与编辑决定 > 目标刊近三年同类论文的通行结构 > 本文档蓝图 > 个人写作偏好。发生冲突时，以期刊规则为准并在团队内记录例外。

---

## 1. 题目与短标题

### 1.1 功能

题目同时服务检索（标题词进入 Scopus/Inspec/Google Scholar 索引）、审稿人分流（编辑据题目判断是否符合范围）、承诺管理（题目承诺的内容必须在摘要与结果中兑现）。

### 1.2 五种可靠原型（5 archetypes）`[规范]`

| 原型 | 结构 | 示例（英文） | 适用 |
|---|---|---|---|
| 机制主导（Mechanism-Led） | [Mechanism] for [Problem] in [Setting] | "Value-Triggered Policy Querying for Sparse-Reward Beyond-Visual-Range Air Combat" | 有新命名方法或机制 |
| 问题-影响主导（Problem-Impact-Led） | [Problem/Core Question]: [Mechanism/Approach] | "When to Re-Query a Policy: Value-Based Decision Timing for Long-Horizon Reinforcement Learning" | 问题是主角，方法名次要 |
| 应用锚定（Application-Anchored） | [Mechanism] for [Platform/Mission]: [Application Scope] | "Composite-Policy Action-Value Querying for Beyond-Visual-Range Air Combat Guidance" | 工程期刊强调场景与任务 |
| 短式冒号双段（Short Two-Part Colon） | [Hook]: [Domain/Mechanism]，全题 ≤12 词 | "Query or Hold: Value-Gated Decision Timing in Long-Horizon RL" | 需要强编辑钩子且可压缩 |
| 方法缩写（Method-Acronym） | [ACRONYM]: [Mechanism] for [Problem] | "the proposed method: Composite Action-Value Querying for Sparse-Reward Air Combat" | 方法名拟长期复用；缩写须在摘要首用处展开 |

### 1.3 题目工程流程（强制）：3–4 轮 / 8–12 候选 / 6 维评分卡

题目不是一次写成，而是迭代筛出。定稿前至少完成 **3–4 轮**，累计 **8–12 个候选题目**，且覆盖 §1.2 的全部 5 种原型；全过程写入 `drafts/title_candidates.md`，定稿结果冻结进 L2。

**6 维题目评分卡**（每维 1–5 分，总分 30）：

| 维度 | 评分问题 | 5 分 | 3 分 | 1 分 |
|---|---|---|---|---|
| Editor Hook（编辑钩子） | 处理编辑读完题目能否立刻说出“为什么重要”？ | 系统/任务层利害清晰，非专家也能懂 | 领域内清楚，但缺少影响面 | 只有方法名词，读者不知道解决什么 |
| Technical Precision（技术精度） | 题目承诺是否与论文对象、条件一致？ | 机制、对象、范围逐词可兑现 | 略宽但正文能支撑 | 模糊或超出定理/实验范围 |
| Keyword Discoverability（检索词可得性） | 目标读者会用到的检索词是否在题？ | 领域词 + 问题词 + 方法词齐全且自然 | 覆盖两槽 | 自造词堆叠或只有泛词 |
| Brevity（简洁 10–16 词） | 是否落在 10–16 词目标带？ | 10–14 词，单行可排 | 15–16 词 | >18 词或 <8 词 |
| Zero Overclaim（零过度承诺） | 是否出现 novel/first/optimal/revolutionary 等无证据词？ | 无任何未证承诺 | 有轻度修饰但可删 | 含 first/optimal/guarantee 等越界词 |
| Target-Journal Fit（目标刊契合） | 术语与范围是否符合目标刊读者画像？ | 与目标刊近 3 年同主题论文用语一致 | 基本匹配 | 像另一学科或另一文章类型 |

**通过阈值**：总分 ≥24/30，且 Editor Hook、Technical Precision、Zero Overclaim 三维均 ≥3；任一维 ≤2 的候选不得进入下一轮。

**与工作流模板的对接**：候选题目、轮次与评分写入 `drafts/title_candidates.md`；多轮发散、评分淘汰与融合的操作提示词见 [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) §2.1 多轮标题工坊（Title Workshop），模板见 [examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)。本节定义的五原型与六维评分卡是规范口径。

**淘汰 → 融合 → 对齐（Prune / Fuse / Align）**：

1. **淘汰（Prune）**：每轮保留总分前 50%，删除任一维 ≤2 的候选；不得用“novel/first/optimal”抬高钩子分。
2. **融合（Fuse）**：从最高分候选中取一个的钩子/应用锚点，与另一个的技术精度/关键词组合成新候选，重新过 6 维评分；融合结果不得拼成 >18 词的长串。
3. **对齐（Align）**：定稿题目的核心名词必须与摘要首句、Keywords、§3 方法名、§4 小节标题、结论术语一致；题目不得与摘要句构成 >8 词连续重合；检查通过后在 L2 冻结并记录轮次、候选清单与评分。

### 1.4 禁止项 `[反例]`

| 反例模式 | 问题 |
|---|---|
| "A Novel Deep Reinforcement Learning Framework for Air Combat" | Novel 是空承诺；没有信息量；检索词过宽 |
| "Optimal and Robust ..."（未证明最优/鲁棒） | 题目承诺超出定理范围，审稿人直接质疑 |
| "X: A Survey"（实为新方法） | 类型错配 |
| "The First ..." / "Breakthrough ..." | 抢首创声明，触发优先权核查与反感 |
| 两个贡献用 and 并列超过 20 词 | 检索失焦，读者记不住 |
| 纯缩写堆叠（如 "the proposed method for BVR: POMDP RL"） | 索引器与读者无法解析 |
| 题目含具体数值（"83.5% Win Rate ..."） | 数值依赖实验条件，录用后晚期修改代价高；期刊也少见 |

### 1.5 长度与命名规范

- 英文题目控制在 10–18 词，目标带 10–16 词，单行/双行可排；避免超过 20 词 `[规范]`。
- 方法缩写首次出现给出全称；题目若用缩写，摘要首次出现必须展开。
- 题目中的关键词与 Abstract、Keywords 三处保持一致，不引入三套叫法。
- **短标题（running head）**：Elsevier CAS 用 `\shorttitle{}` 与 `\shortauthors{}` `[本地模板]`；AIAA/IEEE 也用独立 running title。短标题 5–8 词，写"方法 + 问题"的核心，不重复长题全部修饰语。
- 大小写风格全文一致（句首大写或标题大写，按目标刊模板）。

## 2. 摘要（Abstract）

### 2.1 定位

摘要是唯一会被单独索引、单独阅读、单独转发的段落。它必须**脱离正文独立成立**：不出现图表引用、文献引用、编号公式、未定义缩写 `[规范]`。

### 2.2 五句公式（5-sentence formula）

| 句位 | 功能 | 应写内容 | 字数占比 | 常见错误 |
|---|---|---|---|---|
| S1 | Background / Bottleneck | 场景 + 为什么难（可验证的瓶颈，如时域长度、稀疏反馈、部分可观测） | 15–20% | "In recent years, RL has achieved great success" 式空背景 |
| S2 | Problem / Gap | 现有方法做到什么 + 没解决什么（无引文） | 15–20% | 把缺口写成"还不够好" |
| S3 | Method | 问题形式化 + 方法名（全称 + 缩写）+ 核心机制一句 | 20–25% | 罗列模块清单、堆叠缩写 |
| S4 | Core Theory（如有） | 在明确假设下证明了什么（**正面陈述**）；未证内容不在摘要中列举，留给正文 `Scope of analysis` 指针、Limitations 与内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`，不入 Method 正文） | 15–20% | 把理想化结论写成"保证了收敛"；主动列举"we do not establish..."的未证清单 |
| S5 | Quantitative Results + Core Scope（+ 已有 Code URL） | 主指标 ± 置信区间、对照基线、成本口径；若报实测效率/时延收益，同句给出实测代价（§2.2 成对核心取舍）；CI 重叠用事实句报告两法与区间；一句中性适用范围；代码链接仅在已存在时写 | 20–25% | 只报最优种子；只报"提升显著"；省略成本口径；只报收益隐去实测代价；摘要内道歉句；末句塞 `[PLACEHOLDER: repository URL]` |

**摘要最小防御规则（强制，v2.1 成对核心取舍）**：

- 摘要只写四件事：**问题 → 方法 → 正面/事实性关键结果 → 核心适用范围**。
- **禁止**在摘要中主动写入未做、未测、未证的负面清单。以下写法一律删除或改为正面事实句：
  - `leaving global Lyapunov stability open`、`global stability is not established`
  - `STM32 timing unmeasured`、`real-time deployment was not tested`（未测项）
  - `no compute savings claimed`、`without claiming...`、`we do not claim statistical separation`
  - 末句硬塞 `([PLACEHOLDER: repository URL])`
- **成对核心取舍（v2.1 新增，强制）**：若摘要以某项**实测收益**作头条（如 `p50`/median 步时下降 [measured percentage]、求解次数减少 [measured percentage]），必须在**同一句**中用半个从句中性给出对应的**实测代价**（如 `p95 [tail latency] ms`、`p99 [tail latency] ms`、峰值 RAM `158 vs [baseline memory]`、全集成每拍仍在评估），或**不把该效率收益写进摘要**。示例（`[正例]`）：`...cut median step time by [measured percentage] (p95 [tail latency] and p99 [tail latency] ms) with all five ensemble members still running every tick.` 被禁的只是未测自贬（如 `STM32 timing unmeasured`）；实测代价属于事实性结果，必须与收益同句出现，不得只说收益、把代价留给 Limitations。
- 科学诚实不变：**不得声称**未证明的稳定性或未测量的实时性；正确做法是从摘要中**省略**未证否定项，并在 Problem/Scope、Limitations 或内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`，不入 Method 正文）**一次性**写出中性、非道歉的范围边界（例：`Results are reported for the 1-vs-1 scenario and the simulator in Section 2.`）。
- CI 重叠时用事实句代替道歉句：报告两种方法的均值/区间与差值检验结果，不写 `we do not claim...`，也不写 `comparable performance`；非显著差异不写成"等价/无差异"。
- 检查入口：`05_ANTI_AI_STYLE_GUIDE.md` §6.6 的 Abstract Defensiveness Check 与 `tools/audit_paper.py v2.1 --strict`；实测收益缺配对代价由人工审阅项核对（§2.6）。

**字数校验**：总长 150–250 words `[规范]`；TNNLS 硬性 **<250 words** `[依据]`；JGCD 摘要计入总字数 `[依据]`。句数可因合并 S1/S2 调整为 4–6 句，但五个功能缺一不可（无理论时 S4 可省）。

### 2.3 IEEE 与 Elsevier 摘要规则对照

| 项目 | IEEE（TAES、TAC、TNNLS、TCYB） | Elsevier（AST、CJA、Automatica、EAAI） |
|---|---|---|
| 长度 | 150–250 words；TNNLS <250 `[依据]` | 150–250 words `[规范]`；具体以上限指南为准 |
| 引文 | 不允许 `[规范]` | 不允许 `[规范]` |
| 编号公式 | 不允许 `[规范]` | 不允许 `[规范]` |
| 缩写 | 摘要与正文首次出现均须定义（TAC 明文）`[依据]` | 摘要内首用定义，正文首用再定义 `[规范]` |
| 结构 | 单段 | 单段；个别刊允许结构化摘要，按指南 |
| 关键词 | Index Terms 4–7（TNNLS 4–5）`[依据]` | Keywords 4–7 |
| 图形摘要/Highlights | 不设 Elsevier 式 Highlights | Highlights 3–5 条、每条 ≤85 字符、独立文件 `[依据]`；EAAI 另需 Graphical Abstract `[依据]` |

### 2.4 正反例

**`[反例]` 空话摘要**（常见 AI/润色产物）：

> In recent years, deep reinforcement learning has achieved remarkable success in many fields. However, applying it to complex air combat still faces many challenges such as long horizons and sparse rewards. To solve these problems, this paper proposes a novel framework combining multiple advanced techniques, which significantly improves performance and outperforms existing methods. Extensive experiments demonstrate the effectiveness and superiority of the proposed method. This work provides new insights and has great potential for practical applications.

问题：S1、S2 无信息；S3 无机制；S5 无数字、无成本口径；全篇不可核验。

**`[反例]` 防御性摘要（v2.0 明确禁止；v2.1 成对核心取舍）**：

> Under explicit assumptions, we establish composite-operator contraction and a gating-loss bound; however, global Lyapunov stability and neural-network convergence are not established, STM32 timing is unmeasured, and no compute savings are claimed. On a physics-based benchmark, [Method] reaches [X]% win rate at a [Y]% query rate, with higher tail latency than full-query PPO and a repository link ([PLACEHOLDER: repository URL]).

问题：成果句之后连续堆叠未做/未测清单（`not established`、`unmeasured`、`no ... claimed`），把摘要写成预先道歉；末句把占位链接塞进结果句，收益与代价也不在同一语义单元。v2.1 口径：未测清单仍禁；若摘要保留延迟/效率收益的头条，须把**实测代价**（如 `p95/p99`、RAM）与收益写在同一句（见上条 `[正例]`），否则从摘要删去该收益；占位链接一律删除。

**`[正例]` 五句结构（占位符待替换）**：

> S1: In sparse-reward beyond-visual-range (BVR) air combat, querying the policy at every simulator step spreads a single terminal outcome over horizons of several thousand decisions. S2: Existing remedies change what the policy learns, is rewarded for, or explores, while sparse-reward full-query training still stalls at [Z]% win rate; methods that reduce query frequency instead rely on timers, fixed repetition, or random gates that ignore the value of a fresh decision. S3: We formulate re-decision as a comparison between the value of a fresh query and that of holding the current action under the composite policy induced by the gate, and propose Composite-policy Action-Value Querying ([Method]), in which an action-conditioned Q ensemble estimates the query-hold value gap and an uncertainty-adjusted quantile gate re-queries when the gap is large. S4: Under explicit assumptions, we establish composite-operator contraction, a gating-loss bound, and frozen-gate gradient unbiasedness. S5: On a physics-based 1-vs-1 BVR benchmark with five seeds, [Method] reaches [X]% win rate (95% CI [L1, U1]) at a [Y]% deployment query rate, compared with [Z]% (95% CI [L2, U2]) for full-query PPO; all results pertain to the single-scenario simulation described in Section 2. Code is available at [URL].

**写法拆解**：

- S1 用"每个仿真步查询一次导致一次终端反馈摊到数千个决策"这一可核验瓶颈，而不是"RL 在空战中很重要"。
- S2 先说已有方法改了什么（what），再说它们在触发时机上缺什么（why），不使用"然而仍存在诸多挑战"式空句。
- S3 一句给出形式化视角（fresh query 与 hold 的价值比较）、方法名、机制（Q 集成 + 不确定性分位门），不列清单。
- S4 只正面陈述在明确假设下已证的结论；未证内容（如神经网络收敛、闭环稳定性）不写进摘要，由正文 `Scope of analysis` 指针、Limitations 与内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`，不入 Method 正文）一次性说明。
- S5 报点估计 + 区间 + 查询率口径 + 对照 + 一句中性适用范围；若报实测效率/时延收益，同句给出实测代价（p95/p99、RAM、每拍集成成本），否则删去该收益；CI 重叠时如实报告区间与差值检验即可，不写 "we do not claim" 道歉句；`Code is available at [URL]` 只在仓库已存在且 URL 已核实时保留，否则整句删除，不得留 `[PLACEHOLDER: repository URL]`。

### 2.5 事实边界与非防御性写法 `[规范]`

- 数字一律带离散度：`mean ± CI`，并写明种子数 $n$ 或样本量。
- 对照必须写成本口径：查询率、训练步数、参数量、算力至少一项匹配说明；成本口径不匹配的限定只写一次，放正文或 Limitations，不塞进摘要。
- 置信区间重叠时用事实句：报告两法区间、差值 CI 与预定义检验（如 "the 95% intervals overlap; the paired difference is ... (95% CI ...)"）；不写 `we do not claim...` 道歉句，也不写 `comparable performance` 掩盖。
- 未测量的不声称、未证明的不声称；边界只在中性位置（Problem/Scope、Limitations 或内部 Gap Table `internal_audit/GAP_TABLE_INTERNAL.md`，不入 Method 正文）写**一次**，摘要只保留一句适用范围。
- **成对核心取舍（v2.1）**：摘要或引言若把实测效率/时延收益当头条，同一句必须给出实测代价（见 §2.2）；未测代价不得编造，实测代价不得隐去。
- 数值与 Results 主表逐一核对；摘要、正文、结论三处数字必须同源。
- 代码/数据链接只在材料已存在且可访问时写；不得用 `[PLACEHOLDER: repository URL]` 占末尾。

### 2.6 自检

- [ ] 删去正文后，摘要能独立读懂
- [ ] 五功能齐全；无引文、无编号公式、无图表引用
- [ ] 所有缩写首次出现有全称（摘要内第一次，正文第一次再各一次）
- [ ] 每个数字与 Results 主表一致；CI 与种子数写明
- [ ] 摘要只写问题 → 方法 → 正面/事实性结果 → 一句适用范围；无 `not established` / `unmeasured` / `no ... claimed` / `without claiming` 等未请求的否定清单
- [ ] 摘要若以实测效率/时延收益作头条，同句已给出实测代价（p95/p99、RAM、每拍集成成本）或在摘要中删去该收益（§2.2 成对核心取舍）
- [ ] 摘要无 `[PLACEHOLDER]`、无占位链接；`Code is available` 仅在 URL 已核实时出现
- [ ] 未证/未测边界已在 Problem/Scope、Limitations 或内部 Gap Table（不入 Method 正文）一次性写明
- [ ] Abstract Defensiveness Check 通过（`05_ANTI_AI_STYLE_GUIDE.md` §6.6；`audit_paper.py v2.1 --strict`）
- [ ] TNNLS：用工具确认 <250 words

---

## 3. Highlights（Elsevier 专用）

### 3.1 规则（核验值）

- 数量：**3–5 条**；每条 **≤85 个字符（含空格）**；作为**独立可编辑文件**上传 `[依据]`。
- 不需要引文、编号、缩写（行业通用缩写除外）。
- 放入 `cas-dc` 的 `\begin{highlights}` 会变成无编号的第 1 页 `[依据]`，独立文件提交时必须注释掉该环境（见 `01` §11.1）。

### 3.2 五槽模板 `[规范]`

| 槽位 | 内容 | 英文示例（≤85 字符，含空格） |
|---|---|---|
| 1 | 问题/设定 | "Policy queries in sparse-reward BVR air combat are spread over long horizons" |
| 2 | 方法视角 | "Re-decision is formulated as a query-hold value comparison" |
| 3 | 核心机制 | "A composite-policy Q ensemble estimates the query-hold value gap" |
| 4 | 关键机制二（门控/训练） | "Uncertainty-adjusted quantile gating decides when to re-query" |
| 5 | 结果或理论边界 | "Component-level bounds cover gating and frozen-gate updates" |

### 3.3 写作规则

- 每条是一个可独立成立的判断；优先动词开头或名词短语开头，不写 "This paper..."。
- 不写未核验的百分数；如写数字，须与摘要一致且保留口径（例如 "at a 5% deployment query rate"）。
- 不用 "novel"、"first"、"significantly" 一类无信息修饰。
- 字符统计：含空格与标点，项目符号 `- ` 与首尾空白不计。统一使用下面这一条命令核对（不要用 `awk length($0)` 之类按原始行计数的写法，连 `- ` 一起数会在 85/86 字符边界产生 2 字符偏差）：

```bash
python tools/check_highlights.py submission/highlights.txt --strict
```

- 脚本职责边界：检查 3–5 条数量、每条 ≤85 字符、空条/活动 `\begin{highlights}` 环境等结构项；数字拥挤、置信区间堆叠、句末一致性等内容质量不由脚本判定，须人工复核。
- 英文示例的字符数在本文档写入时已逐条核对不超过 85。

### 3.4 自检

- [ ] 3–5 条
- [ ] 每条 ≤85 字符（含空格），已用脚本核对
- [ ] 无引文、无未定义缩写
- [ ] 数字与摘要/正文一致
- [ ] 独立文件已上传；稿件内 `\begin{highlights}` 已注释

---

## 4. Keywords / Index Terms

### 4.1 规则

- 数量：4–7 个 `[规范]`；TNNLS 要求 **4–5 个 index terms** `[依据]`。
- IEEE 期刊习惯按字母序排列 `[规范]`；Elsevier 用 `\sep` 分隔 `[本地模板]`。
- 每个词都应在题目或摘要中出现，或与它们构成同义检索入口。

### 4.2 四槽选词矩阵 `[规范]`

| 槽位 | 作用 | 示例（BVR RL 论文） |
|---|---|---|
| 应用/场景 | 被谁检索到 | "Uncrewed combat aerial vehicle"；"Beyond-visual-range air combat" |
| 问题类别 | 领域方法学检索 | "Decision timing"；"Sparse-reward reinforcement learning" |
| 方法族 | 方法同行检索 | "Reinforcement learning"；"Action-value estimation" |
| 核心机制 | 区分于同类工作 | "Value-triggered re-decision"；"Uncertainty-aware gating" |

可以只覆盖三槽，但不要出现同一槽 4 个同义词。

### 4.3 禁止与优化

- 禁止过宽词："Optimization"、"Control"、"Machine learning"、"Artificial intelligence"（除非期刊只收此类索引字段，通常不加分）。
- 禁止纯自造缩写单独成词；缩写需能展开。
- 避免同一概念的两种拼写（"UAV" 与 "Unmanned aerial vehicle" 二选一，或并用但只占一个槽）。
- 优化思路：查目标刊近两年同主题论文的 Keywords，复用领域通用词；把审稿人最可能用来检索你的机制词放进去。
- 题目、摘要、关键词三处术语一致（同一概念同一叫法）。

### 4.4 自检

- [ ] 4–7 个（TNNLS 4–5）
- [ ] 四槽至少覆盖三槽
- [ ] 每个词在题目或摘要中出现
- [ ] 无过宽词、无未展开缩写、无同义重复
- [ ] IEEE 按字母序

---

## 5. 第 1 节：Introduction

### 5.1 目标与预算

- 目标：让审稿人在 2 分钟内回答四个问题：问题是什么、为什么难、现有方法缺什么、本文做了什么且凭什么可信。
- 预算：**900–1,400 words**，约 **1.5–2 页双栏** `[规范]`；Brief Paper / Technical Note 压到 600–900 words。
- 引言是唯一会被每位审稿人完整读完的章节；比例失调（引言 3 页、方法 2 页）直接触发"结构臃肿"评价。
- **叙事要求（v2.0 强制）**：首段是 **Big Narrative Hook**——以系统/任务层利害抓住处理编辑与广泛读者（为什么这个问题对任务、平台或领域重要），不得首段即进入算法与超参数细节；全节按**漏斗式收缩**逐层收窄：宏观领域利害 → 物理/作战瓶颈 → 范式族 → 结构缺口 → 本文机制 → C1–C4 贡献与路线图。

### 5.2 漏斗式逐段蓝图（Funnel + CARS 对齐）

| 段 | Move | 漏斗层 | 功能 | 字数 | 必含要素 | 禁止 |
|---|---|---|---|---|---|---|
| P1 | M1 | 宏观领域利害 | Big Narrative Hook：系统/任务层为何重要 | 100–150 | 任务层级（如战术层/内环控制）、系统或作战后果、2–4 篇高被引地标引用 | 宏大空话；无引用断言；开门算法细节 |
| P2 | M1→M2 | 物理/作战瓶颈 | 具体场景与可验证瓶颈 | 150–200 | 定义关键术语（horizon、query、hold）；给出物理/作战层瓶颈机制 | 结果数字；方法细节 |
| P3 | M1/M2 | 范式族 | 已有路线按主题归并（3–5 族）；超过 220 词或 >12 个被引 key 时按 §5.2.1 拆为 2 段或移入 Related Work + 概念表 | 150–220 | 每族改进了什么、共同假设是什么 | "A did X. B did Y." 流水账；20 篇以上堆叠；单段承载 >12 个被引 key |
| P4 | M2 | 结构缺口 | 范式族与目标问题的结构性错配 | 150–200 | 现有触发/机制为何在结构上错配；为什么不能靠调参解决 | "尚无研究"式空断言；贬低他人 |
| P5 | M3 | 本文机制与定位 | 核心机制一句话 + headline positioning | 120–180 | 一句话核心机制 + 相对各族的位置 | 完整算法；公式推导 |
| P6 | M3 | C1–C4 贡献 | 贡献清单 | 150–220 | 3–4 条编号贡献，每条=做什么+怎么做+与谁不同+指向节；每条单句 ≤45 词（§5.6） | 重复摘要；复述定理原文；90–105 词的定理条件罗列句 |
| P7 | M3 | 范围与路线图 | 中性范围边界 + 简洁路线图 | 100–150 | 1 句中性边界（场景、对手、口径），然后 2–3 句路线图 | 长篇免责声明；重复贡献；道歉式否定清单 |

**总量校验**：上表合计 920–1,320 words，符合 900–1,400 预算。

**漏斗自检**：相邻两段必须“后段比前段更窄”，且 P2 必须承接 P1 的利害、P4 必须从 P3 的族中推出、P5 必须正面回应 P4。若 P1 可以原样放进另一篇同主题论文，说明钩子太泛；若 P2 已开始讲方法，把内容移到 P5。大钩子不等于夸张形容词：用可核验的事实（时域长度、决策次数、失误后果、成本量级）建立重要性。

#### 5.2.1 P3 拆分与概念表决策（v2.1 强制）

引言 P3 是最容易膨胀成“文献墙”的一段。试用稿实测：P3 为 233 audit 词 / 246 源词 / 322 PDF 渲染词（超 150–220 预算，渲染口径 +46%），19 篇被引文献集中在同一段（占全文 24 篇的 79%），9 句话覆盖 7 个方法族。v2.1 起按下述规则处理，并在 `research_notes/INTRO_LAB_LOG.md` 记录决策：

1. **触发条件**：P3 任一满足即必须处理——(a) 词数 >220（audit 口径；PDF 渲染口径一并参考）；(b) 被引 key >12 个；(c) 覆盖 >3 个方法族。
2. **处理方式（二选一，必须显式记录）**：
   - **拆段（默认）**：拆为 **2 个紧凑段落**——第一段写 2–3 个最相关的方法族及其共同假设，第二段写其余方法族并收束到“共同缺口”；每段 3–5 句、首句为主题句，两段各承担一个判断，不按“A 做 X。B 做 Y。”罗列；拆后逐段复核 ≤220 词且无引用墙。
   - **移入相关工作 + 1 张可选纯概念表**：当文献路线 >3 类且文字难以一次说清差异时，把主题综述移入 Related Work（独立 §2 或并入引言的压缩段），并在 P4 之后放 **1 张纯概念、无数值的分类对比表**（§5.8：行=方法族 4–6，列=2–4 个概念维度，单元格只写机制 + 引用；不出现胜率、排名、实验数值或“best”）。
3. **决策记录**：在 `INTRO_LAB_LOG.md` 写明选择（拆段 / 移入 Related Work + 表 / 两者）与理由；**不得既不拆段也不记录理由**。若 Related Work 独立成节，此表放 Related Work，引言不重复放表（§5.8）。
4. **校验**：`audit_paper.py v2.1` 报告 P3 词数（含渲染等价口径）与每段 cite key 数；`intro_tables` 门禁只允许 1 张无数值表（含 `%`/`\pm` 即 fail）。

### 5.3 文献检索与核验标准 `[规范]`

引言（及独立 Related Work）的文献必须来自可核验的广泛网络检索，不得凭记忆或语言模型补引。

1. **检索范围**：以**高被引经典**（奠定问题、方法或理论的基础工作）加**近 5 年 Q2 及以上 SCI 期刊论文**为主力，文献池规模 45–70 篇（约为被引目标的 1.4 倍，余量为核验后淘汰），且必须包含直接基线与 3–5 篇目标刊近 3 年论文；**全文被引文献目标 30–50 篇**（`[写作建议]`，Elsevier/AST 全文；Brief/Note 可降至 25–35 篇）；近 5 年文献占比目标 ≥50%，以经典理论为主的领域**不低于 45%**（试用稿 24 篇被引中 11 篇 = 45.8%，为下限实例）；高被引经典单独标注、不受该比例限制，但须逐条核验。
2. **检索方式**：按范式族拆分子主题并行检索；关键词覆盖“问题词 + 方法族词 + 场景词”；使用 Crossref、出版商官网、期刊页与可用的引文库记录。每条候选保存：`cite_key`、作者、年份、期刊/会议、卷期页、DOI、出版商 URL、核验日期、来源分级（Q2+/高被引/经典）、所支持的具体主张、可支撑的引言句子与原文摘录及位置、核验状态（`VERIFIED`/`UNVERIFIED`）。
3. **强制核验**：逐条执行 `00_MASTER_CHARTER.md` 铁律 12 的三层核验（存在性 → 元数据 → 主张支持）；DOI 经 Crossref/出版商解析；不得编造或“推测”DOI、页码、卷期。未通过第三层的条目不得进入正文，只能停留在检索清单并标 `UNVERIFIED`。
4. **近 5 年占比检查**：由 `verify_citations.py v2.0 --reference-year <YYYY>` 输出 `recent_5yr_count`、`recent_5yr_pct` 与经典文献计数；低于默认目标时在文献池文件头部与 `INTRO_LAB_LOG.md` 说明原因（如领域经典集中在早期）。该报告是统计口径，不是硬拒绝阈值。
5. **记录归档**：检索池、被淘汰候选及理由写入 `research_notes/funnel_lit_pool.md`（模板见 [examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)）；引用键与核验状态同步进 L1/L2 锁定件。
6. **禁止**：凑近 5 年比例而引不相关论文；用 “et al. (2024)” 式猜测条目；把综述当原始方法引用而不核对其所述；用 AI 生成参考文献。
7. **被引文献计数口径（v2.1）**：报告数量时分列 `cited`（正文实际 `\cite` 的唯一 key 数）、`.bbl` 条目数、`.bib` 条目数与未引条目数，禁止混用（例如把 24 篇被引写成 23，或把 `.bib` 的 28 条写成 28 篇被引）；全文被引 30–50 篇（`[写作建议]`，Elsevier/AST 全文）；`.bib` 中未引条目在投稿前清理或说明。

### 5.4 五步多智能体对抗式引言实验室（强制）`[规范]`

引言不得一次成稿。定稿前必须按 A→B→C→D→E 五步迭代；操作提示词、角色写权限与记录模板见 [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) §4.5“五步多智能体漏斗引言实验”（5-Step Multi-Worker Funnel Introduction Lab）与 [examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)。全过程记录写入 `research_notes/INTRO_LAB_LOG.md`，并随 L3 一起归档；实验在题目冻结（§1.3、06 §2.1）与结果/表格冻结之后运行。

| 步骤 | 执行者 / 角色（06 §4.5） | 目标 | 关键动作 | 产出与归档 | 通过条件 |
|---|---|---|---|---|---|
| A · 并行网络文献检索 | 3–4 个并行 Literature Retriever（按范式族分工） | 建立可核验文献池 | 45–70 篇：高被引经典 + 近 5 年 Q2+ SCI + 3–5 篇目标刊近 3 年论文；全文被引目标 30–50 篇；Crossref/DOI/出版商核验；记录原文摘录与支持句 | `research_notes/funnel_lit_pool.md`；`refs.bib` 候选与核验状态 | 零虚构条目；每篇 DOI/元数据/摘录可核验；近 5 年与经典计数写入池头部，`verify_citations.py v2.0 --reference-year <YYYY>` 复核 |
| B · 大叙事漏斗初稿 | Funnel Drafter | 写出有钩子、逐层收缩的 7 段 v1 | 按 §5.2 漏斗蓝图；P1 以系统/任务层利害开篇；每个引用位置标 `[CITE: claim]` 并绑定文献池 ID；缺口与贡献一一对应 | `drafts/funnel_draft_v1.tex` | 预算内；漏斗七段齐全；零行间公式、零结果表、零超参数；贡献 3–4 条；无未绑定引用 |
| C · 跨视角尖锐同行批评 | 4 个只读视角（可并行）：处理编辑 “So what?”、控制/理论怀疑者、领域实践者、AI/基准怀疑者（对应 06 §4.5 的 Editor Critic、Control/Theory Skeptic、Practitioner/AI Critic 三份 memo，其中实践者与 AI/基准视角分列） | 在投稿前暴露叙事与证据弱点 | 每个视角只批评不改稿：按“位置（段/句）→ 严重度（BLOCKER/MAJOR/MINOR）→ 问题 → 具体修改建议 → 所需证据/引文 ID”列出最强反对意见 | `reports/funnel_critique_editor.md`、`funnel_critique_theory.md`、`funnel_critique_practitioner.md`（AI/基准批评并入或单列） | 4 个视角齐全；每条意见绑定段落与证据；不得写泛泛赞美；缺失实验同步为 `EXPERIMENT_DATA_REQUESTS.md` 的 `REQ-XX` |
| D · 融合迭代 | Fusion Editor（可含原 Introduction Drafter） | 吸收有效批评形成 v2（必要时 v3） | 逐条建立“意见 → 修改 / 不修改及理由”响应矩阵；只用文献池条目与 `numbers.json` 数值；不得为平息批评而编造引用或夸大 | `drafts/funnel_draft_v2.tex`；`research_notes/INTRO_LAB_LOG.md` | 所有 BLOCKER/MAJOR 意见关闭或有书面理由；无新增未核验引用/数字；漏斗结构未被稀释 |
| E · 叙事严谨性压力测试与对齐 | Narrative Rigor Stress-Tester + Coordinator / Style Unifier（只读校验） | 保证故事线、证据与全稿一致 | 逐句建立“主张 → 引文 ID/核验层级 → 数字 ID/表/图/定理”链；检查题目 / 摘要 / §3 / §4 / 结论的术语、C1–C4 编号、范围边界只写一次、8 词重复、引用墙与近 5 年占比；记录一句话 “so what” 复述 | `reports/funnel_stress_test.md`；对齐结论写入 `INTRO_LAB_LOG.md` | 每条高风险句有证据位置；五处术语与承诺一致；无 >8 词跨节复制；`audit_paper.py drafts/funnel_draft_v2.tex --allow-fragment --mode draft` 记录 PASS，整稿后重跑 `--strict`；文献核验状态清零 |

**硬规则**：

- 跳过 C（批评）或 E（对齐）的引言不得进入 L3 终稿；C 的四个视角缺一不可。
- 批评视角必须在提示词中明确要求“尖锐、具体、按段落定位”，禁止只给“表达清晰、结构良好”式评语。
- D 步只改叙事与论证顺序；若批评指出证据缺口，登记进 `EXPERIMENT_DATA_REQUESTS.md` 或内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`），不得用文字掩盖，也不得把缺口清单倒进正文。
- 最终引言与摘要、结论的 8 词重复率、术语一致性和贡献编号一致性由 E 步负责；Style Unifier 不得改科学内容。

### 5.5 英文范式 `[规范]`

- P1（大叙事钩子）：`Beyond-visual-range engagements are decided through hundreds of sequential maneuver decisions, while the outcome of each decision is revealed only at the end of the engagement [refs].`
- P2：`At a [dt] decision interval, a [T]-step engagement horizon forces a single terminal outcome to be credited across thousands of decisions; many of these decisions repeat the preceding maneuver.`
- P4：`Existing methods differ mainly in what triggers a re-decision: ... None of these triggers compares the value of a fresh decision with the value of persisting.`
- P5：`We formulate re-decision as a value comparison and propose [Method], which ...`
- P6：

  ```latex
  \begin{enumerate}[label=(\arabic*)]
    \item \textbf{[Claim].} We formulate ... as ...; this differs from [family] in that ... (Section~3).
    \item \textbf{[Claim].} We propose ..., which combines ... (Section~4).
    \item \textbf{[Claim].} Under Assumptions 1--3, we establish ... (Section~4.6).
    \item \textbf{[Claim].} On [benchmark], ... (Section~5).
  \end{enumerate}
  ```

- P7（中性范围 + 路线图）：`The evaluation is limited to [scope]. Section~2 formulates ...; Section~3 presents ...; Section~4 reports ...; Section~5 concludes ...`

### 5.6 贡献清单的写法规则

- **数量 2–5 条**（常见 3–4 条），按"方法论提出 / 机理或理论发现与建立 / 方法验证"等维度组织，**只收录本文独有的原创贡献**。
- **客观、谨慎、严谨，不可夸大**：不写 "The first"、"revolutionary"、"guarantees" 等夸张或未证措辞；用可核查的陈述说明贡献本身。
- **少符号、少数字**：一般不在贡献条目中堆砌数学符号、超参数或大量实验数字；不逐条复述定理前提条件。
- **章节/定理引用可选**：有时可标注对应后文章节、定理或定义，但多数情况下可省略，不强行每条末尾都挂 `(Section~\ref{...})`。
- **相对前人改进可选**：适当时可简明指出相对特定论文/工作有哪些改进，或在有严格依据时注明已核验的改进幅度（避免变成结果表）。
- **单句上限 ≤45 词（v2.1/v2.2 强制）**：每条的每个句子 ≤45 words（含 bold 短语引导），禁止把定理前提逐条罗列成 90–105 词长句。
- 不与摘要逐字相同：摘要用段落概括，贡献用条目凝练；重复率高的句子必须改写。

### 5.7 显式禁入清单（DO-NOT-INCLUDE）

| # | 禁止项 | 为什么 | 正确位置 |
|---|---|---|---|
| 1 | 完整实验结果倾倒、整张主结果表 | 引言不是结果章；审稿人会认为作者用结果代替论证；挤占缺口论证的篇幅 | Results 主表 |
| 2 | 引言中放表格（尤其是含胜率/排名的结果表） | 引言一般尽量不放表格；比较协议尚未定义，过早放结果表会提前暴露未匹配成本 | Experiments（纯概念分类表也优先移至 Related Work） |
| 3 | 数学符号、行内/行间公式或误差界 | 违反"符号先定义"且增加阅读门槛；误差界脱离假设易被误读 | Problem formulation / Method / Theory |
| 3b | 超过 1 张图，或包含后文细节的图 | 引言极少放图，最多 **1 张**，且须为**示意性/概念性**图，不得塞入后文具体公式、参数或详细实验曲线 | 详细架构与实验图放 Method / Experiments |
| 4 | 硬编码超参数（学习率、批大小、分位阈值等） | 实现细节，随实验变；使引言像实验日志 | Experiments setup 或 Appendix 参数表 |
| 5 | 20 篇引用的堆叠墙（单句 5 个以上引用） | 无综合、像文献目录；是编辑判断"缺乏归纳"的信号 | 每句 1–3 篇；按主题拆段；放不下的进 Related Work |
| 6 | 贡献清单与正文定理/结果的重复复述 | 同一信息在摘要、引言、方法、结论重复出现（结构指纹之一） | 引言写"做什么"，定理在方法章精确陈述一次 |
| 7 | 超过 0–2 个头条数字 | 引言变成摘要或结果章 | 最多 0–2 个预览数字，放在 P5/P6，并注明 "see Section 5" |
| 8 | 首创/最优/颠覆等未证声明 | 审稿人只需一个反例即可否决 | 写具体差异与适用条件 |
| 9 | 未定义的缩写 | 读者流失 | 全文首次出现处定义；摘要另定义一次 |

### 5.8 可选的概念分类表（纯概念，不含胜率）

引言在 P4 之后允许放 **1 张** 方法族分类表，条件是：文献路线超过 3 类，且文字难以一次说清差异。v2.1 起当 P3 超过 220 词或 >12 个被引 key 且路线 >3 类时，必须按 §5.2.1 做二选一决策（拆 2 段 / 移入 Related Work + 本表）并记入 `INTRO_LAB_LOG.md`；未放表须写明理由。规则 `[规范]`：

- 行=方法族（4–6 行），列=2–4 个概念维度（如：触发依据、所需监督、是否改动奖励、保证类型）。
- 单元格只写机制描述并带引用；**不出现任何实验数值、胜率、排名或"最佳"**。
- 最后一行可以是 "This work"，同样只写机制，不放结果。
- 表的每一行在正文有对应段落；表注说明"分类依据"。
- 若 Related Work 是独立章节，此表移到 Related Work，引言不重复放表。

### 5.9 自检

- [ ] 字数在 900–1,400（或按文章类型的压缩预算）
- [ ] P1 为系统/任务层大叙事钩子，非算法细节开篇；七段按漏斗逐层收缩
- [ ] 缺口（P4）与方法（P5–P6）一一对应
- [ ] 贡献 2–5 条，仅含本文独有原创内容，客观谨慎无夸大；**每条每个句子 ≤45 词**，少符号少数字，无定理前提罗列句；章节/定理引用可选（§5.6）
- [ ] P3 满足 v2.1 规则：≤220 词且 ≤12 个被引 key，或已拆为 2 段 / 已移入 Related Work + 1 张无数值概念表；决策已记入 `INTRO_LAB_LOG.md`（§5.2.1）
- [ ] 头条数字 0–2 个，且与结果表一致；无大量详细实验数字堆积
- [ ] 无表格（优先 0 张）、无行间公式、尽量无行内符号/公式、无超参数、无引用墙；插图最多 **1 张**且仅为示意图（不含后文细节）
- [ ] 文献以高被引经典 + 近 5 年 Q2+ SCI 为主；全文被引 30–50 篇（`[写作建议]`，Elsevier/AST 全文）；近 5 年占比 ≥45%（默认 ≥50%）已由 `verify_citations.py v2.0 --reference-year <YYYY>` 报告；`cited/.bbl/.bib` 计数分列；无 `UNVERIFIED` 引用进入正文
- [ ] 已完成五步实验室：A 检索、B 漏斗初稿、C 四视角批评、D 融合迭代、E 叙事与全稿对齐；记录在 `research_notes/INTRO_LAB_LOG.md`（文献池 `research_notes/funnel_lit_pool.md`）
- [ ] 与摘要无逐字重复句（抽查 8 词以上连续片段）
- [ ] 范围边界 1 句（中性、非道歉）已写明

---

## 6. 相关工作（Related Work）

### 6.1 何时并入引言，何时独立成第 2 节

| 判据 | 并入引言（压缩为 1–2 段） | 独立成 Section 2 |
|---|---|---|
| 文献路线数量 | 1–2 条主线 | 3 条以上、彼此方法论不同（如 RL + 事件触发控制 + 数值优化） |
| 与本文的直接竞争 | 少，缺口一段能说清 | 多，需要逐族对比机制差异 |
| 跨学科程度 | 单一领域 | 两个及以上领域（学习与控制、估计与决策） |
| 期刊惯例 | AST、CJA、JGCD、Automatica 常见并入引言 `[规范]` | TNNLS、EAAI、TAC 常见独立章节 `[规范]` |
| 篇幅预算 | 紧张（Brief、Note、JGCD 字数制） | 充裕（Regular 10–14 页） |
| 是否需要分类表 | 不需要或 1 张小表 | 需要一张概念对比表 |

**硬规则**：无论并入还是独立，**缺口论证**只能在一处展开；独立成节时，引言 P3–P4 只写 1–2 句定位并指向 §2，不得把 §2 的内容再写一遍。

### 6.2 主题综合法（thematic synthesis）

独立 Section 2 按 **3–5 个主题**组织，每个主题一段，段内遵循同一骨架 `[规范]`：

1. 主题句：这一族方法在解决什么、共同假设是什么。
2. 代表工作：2–4 篇，写出其机制而非仅写名字。
3. 与该主题相关的未解问题：相对于本文场景，哪里不够。
4. 落点句：引出下一主题或回到本文问题。

**`[反例]` 流水账**：

> Smith et al. proposed a method for X. Jones et al. proposed a method for Y. Lee et al. improved Z. Wang et al. used attention. ...

**`[正例]` 主题段**：

> A second line of work reduces query frequency by holding actions over learned or fixed spans. Fixed repetition holds an action for a preset duration [ref]; dynamic repetition learns the hold length [refs]; boundary-triggered schemes interrupt a hold when the state leaves a learned safe set [ref]. These triggers are defined on duration or safety geometry and need not coincide with a change in the value of a fresh decision. In long-horizon tasks with delayed terminal rewards, the gap between these two events is the quantity that governs whether holding is safe.

### 6.3 概念对比表规则

- 位置：Section 2 末尾，1 张表；行 = 方法族（4–6 行，不是逐篇论文），末行可为 "This work"。
- 列（选 3–5 列）：核心触发/决策依据、所需监督或标注、是否改动奖励、理论保证、主要限制。
- 每个非本文行必须有引用；每个单元格不超过 15 词。
- **禁止**：实验数字、胜率、排名、"best"、"significantly better"；把自己写成全绿勾。
- 表格宽度超过双栏时用 `table*` 或横排页（`sidewaystable`），不缩小到不可读。
- 表注说明分类维度与阅读方式（例如 "Rows group methods by their trigger signal"）。
- 若主题综述由引言 P3 溢出迁入（§5.2.1），主题段仍按 §6.2 骨架组织，每主题 1 段；全节仍只放 1 张概念表，每个非本文行必须带引用。

### 6.4 字数与自检

- 独立 Related Work：500–900 words，约 1–1.5 页（含表）`[规范]`。
- 并入引言的版本：150–250 words，1–2 段。

自检：

- [ ] 每个主题有主题句与落点句，不是"作者-方法"罗列
- [ ] 自引比例合理（不形成自引墙）
- [ ] 对比表无实验数值、无排名
- [ ] 缺口只在引言或 §2 之一展开
- [ ] 近 3 年文献占合理比例，且包含该领域的经典奠基工作
- [ ] 与引言 P3 的引用集合不逐句重复

---

## 7. 问题形式化 / 研究基础（Problem Formulation / Preliminaries）

### 7.1 目标与章节边界

遵循“**绪论 → 研究基础（Problem formulation）→ 方法（Method）**”的分工：本节主要介绍论文需要用到的、**非本文提出**的理论基础、问题建模、研究基础与符号说明，把论文的"世界"写到可执行、可反驳的程度。**本文提出的创新方法、触发规则、算法与核心理论放在 Method 章节，不要混入本节；一般也不在本节将假设单独拆成 `\subsection{Assumptions}` 小节刻意强调。**

### 7.2 推荐小节顺序

| 小节 | 内容 | 关键检查 |
|---|---|---|
| 7.2.1 场景与范围 | 作战/任务场景、参与者、时间尺度、离散步长 $\Delta t$、终止条件 | 与图 1 和实验设置一致；写明不包含什么 |
| 7.2.2 坐标系与约定 | 惯性系、体轴系、视线系等；角度定义；旋转顺序；符号约定 | 超过 2 个坐标系时给坐标系表 |
| 7.2.3 平台动力学 | 3-DOF/6-DOF 方程、状态 $x$、控制 $u$、参数、离散化 | 量纲一致；$\Delta t$ 明确；参数来源 |
| 7.2.4 传感器/观测模型 | 观测量 $o_t$、噪声、延迟、遮挡/探测范围、部分可观测机制 | 观测与真实状态区分开 |
| 7.2.5 动作空间 | 离散/连续；可行动作集；hold 的语义（复用上一动作还是新采样） | "query" 与 "action change" 区分定义 |
| 7.2.6 代价/奖励与约束 | 终端效用、过程代价、约束集、安全边界 | 奖励项含义与量级；单位 |
| 7.2.7 决策过程形式化 | POMDP 七元组、MDP、ODE/LTI；历史/信念定义（仅限非本文提出的基础模型） | 符号与 §8 方法一致 |
| 7.2.8 假设（不单独成小节） | 建模所需前提随建模行文或紧邻后文定理自然说明，**一般不单列 `\subsection{Assumptions}`** | 后文定理引用清晰，无悬空前提 |

### 7.3 常见形式化模板（按论文类型）

**POMDP / RL 型** `[规范]`：

> A partially observable Markov decision process is defined by $(\mathcal{S}, \mathcal{A}, \mathcal{O}, P, Z, R, \gamma)$, where ... At step $t$, the agent receives $o_t \sim Z(\cdot \mid s_t, a_{t-1})$ and selects $a_t \sim \pi(\cdot \mid h_t)$ with history $h_t = (o_{0:t}, a_{0:t-1})$. The objective is $\mathbb{E}_\pi[\sum_{t=0}^{H-1} \gamma^t R(s_t, a_t)]$.

必须补齐：$H$ 是多少步、每步 $\Delta t$ 多少秒、终止与截断条件、策略类别（循环/前馈/注意力）、训练与部署的差异（若训练时有额外信息或审计，须写明）。

**控制理论型** `[规范]`：

> Consider the discrete-time system $x_{k+1} = f(x_k, u_k) + w_k$, $x_k \in \mathbb{R}^n$, $u_k \in \mathcal{U} \subset \mathbb{R}^m$, $w_k \in \mathcal{W}$. Assumption 1: ...

必须补齐：可行集 $\mathcal{U}$ 的凸性/紧性、扰动集 $\mathcal{W}$ 的有界性、信息结构（全状态/输出反馈/分布式）、采样与保持机制。

### 7.4 坐标系与符号/参数呈现（不滥用独立对照表）

- **按核心紧密度分配篇幅（v2.2）**：正文篇幅紧缺。**除非目标期刊明确要求（如 JGCD 的 Nomenclature），否则符号对照表、参数对照表、超参数表一般不应在正文独立成表**；少量符号和参数在首次出现处随行文给出含义与单位，完整复现参数表移入附录或补充材料。
- **坐标系表**（仅在 >2 个坐标系且正文难以说清变换时使用）：列 = 坐标系 | 原点 | 轴定义 | 用途 | 与其他系的变换。
- **符号表**（仅在期刊要求或符号极其密集、不列表会明显阻碍阅读时使用）：列 = 符号 | 含义 | 维数/取值域 | 首次出现节。按"标量、向量、矩阵、集合、算子"分组。
- 一符一义：$\pi$ 只表示策略；$\tau$ 只表示阈值或时滞之一；$t$ 只表示时间步。
- 上下标一致：$x_{k+1}$ 还是 $x_{k}$ 的递推全文统一；$Q_\theta$ 与 $Q^\pi$ 区分参数化与真值。
- 转置用 `\top`；范数写明类型（$\|\cdot\|_2$、$\|\cdot\|_\infty$）。

### 7.5 假设的写法

每条假设写成三段式 `[规范]`：陈述（可数学检验）→ 物理/工程依据 → 失效后果（并可指向 Discussion 的对应条目）。

| 编号 | 假设 | 依据 | 若不成立 | 用于 |
|---|---|---|---|---|
| A1 | 历史表示 $\phi(h_t)$ 对策略价值 Markov 充分 | 有限记忆近似 | 价值估计有偏，门控误判 | Thm 1, Thm 3 |
| A2 | 审计在 hold 区域提供充分动作覆盖 | 孤儿轨迹风险 | 备选动作价值陈旧 | Thm 4 |

- 假设数量控制在 3–6 条；超过 6 条通常说明问题被过度简化或可合并。
- **一般不在 `Problem formulation` 中将假设单独设为一个小节（如 `\subsection{Assumptions}`）刻意强调**；随问题建模段落自然交代基础前提，或紧邻 Method/Analysis 中调用该假设的命题/定理之前给出。
- 不在证明里临时追加隐藏假设；所有假设与依赖关系同步登记在 `internal_audit/`。

### 7.6 自检

- [ ] 场景图中的参数与公式符号一一对应
- [ ] 所有状态/观测/动作/奖励/约束都有定义与取值域
- [ ] $\Delta t$、时间地平线 $H$、单位齐全
- [ ] 坐标系定义无歧义，变换关系可复算
- [ ] 本节仅包含非本文提出的理论基础、问题建模、研究基础与符号说明，创新方法留在 Method
- [ ] 假设未单独成小节刻意强调，且与后文定理引用一一对应
- [ ] 数学符号无一符多义；粗体/斜体约定统一
- [ ] 公式作为句子成分有标点；只对引用公式编号

---

## 8. 方法（Methodology）

### 8.1 目标

让读者仅凭正文 + 算法 + 附录即可复现；每个设计选择都要有"为什么必须这样做"的理由，而不是功能清单。

### 8.2 推荐结构

| 小节 | 内容 | 备注 |
|---|---|---|
| 8.2.1 总览 | 闭环信号流框图（§8.3）+ 一段 5 步散文（输入 → 估计 → 门控/决策 → 更新 → 部署） | 不出现公式推导；图中不塞公式 |
| 8.2.2 组件 1 | 目的句 → 形式化 → 设计选择 → 与前作差异 | 例如价值估计器 |
| 8.2.3 组件 2 | 同上 | 例如门控规则 |
| 8.2.4 组件 3… | 同上 | 训练机制、优化器更新 |
| 8.2.5 算法 | 伪代码 1 份 + 调度说明 | 训练与部署分列或分栏 |
| 8.2.6 复杂度与实现说明 | 时间/空间复杂度；部署时额外开销 | 不夸大 |
| 8.2.7 理论分析 | 定理/引理/证明/注记 | 紧跟对应组件或单独一节 |

### 8.3 方法框图规则：闭环信号流框图（v2.1 强制）`[规范]`

**适用范围**：控制、强化学习、制导/导航与自主系统类方法章（原型 A、C，以及原型 B 中含反馈回路的论文）**必须**给出 1 张**闭环信号流框图**（block diagram）作为 §8.2.1 总览图。只有单向流水线或系统示意图、没有决策/反馈回路的，不算满足。

- **闭环结构**：框图必须画出闭环，而非单向流水线——至少包含 被控对象/环境（plant/environment）→ 状态与观测 → 决策/门控（hold / query 分支）→ 参考/求解器（仅在 query 拍运行）→ 控制器/执行机构 → 回到被控对象的反馈边。控制类论文的反馈边注明量测与采样拍；RL 论文必须画出策略查询与保持（hold）两个分支及其切换条件。
- **每条箭头标出传递的量**：如 $x_k$、$\hat{\sigma}_k$、$u_k$、$v_k$、$r_k$、$q_k\in\{0,1\}$；方向与符号必须与正文、算法、符号表逐一对应。
- **模块名称逐字一致**：图上叫 "Gate"，正文不叫 "Trigger module"；图上叫 "Reference governor"，正文不叫 "RG module"。
- **训练期/部署期分层**：用实线/虚线（或底色 + 图例）区分训练期路径（梯度、更新）与部署期路径（每拍前向、门控、求解）；部署期是闭环主线，训练期路径不得画成主反馈。
- **Draft-Ready 占位**：美术稿未就绪时，在正确浮动体内用 4 参数 `\figplaceholder{FIG-XX}{width}{caption_spec}{details}`（04 §5.5.1），`details` 写明上述闭环节点、每条边的量与训练/部署线型；不得用“figure omitted”或空图位。
- **图中不塞公式推导**：只放块名、信号符号与分支标签；关键符号与切换条件放图注。
- **图注 2–4 句**：先说明图是什么，再说明主数据流与闭环回路，最后指向对应小节（如 `Section~3.2`）。
- **不出现装饰性图标或未定义缩写**。

**通用、无参数方程（v2.1 强制）**：

- 方法章早期只写**通用、无自由参数**的结构性关系，例如 $u_k=\pi_\theta(x_k)$、$\mathbf{x}_{k+1}=f(\mathbf{x}_k,u_k)$、$q_k=\mathbb{1}[\hat{g}_k>\delta_k]$；阈值调度、迟滞复位、增益、学习率等实现参数在实验设置或附录给出一次。
- **不得补造更新律**：当记录只给出判据或框图，而没有给出迟滞复位规则、最小保持拍数、限幅顺序、QP 不可行回退、价值更新或策略改进公式时，不得按常识补写公式（如自行写出“若 $q_{k-1}=1$ 则保持 $N_{\min}$ 拍”或某显式更新律）；缺失处写 `\datareq{REQ-XX}{...}` 并登记进 `EXPERIMENT_DATA_REQUESTS.md` 与内部 Gap Table（§8.4 规则 9）。通用方程不得引入未在 §7 或符号表定义的符号。

### 8.4 伪代码清洁规则 `[规范]`

```latex
\begin{algorithm}[t]
\caption{Training with [Method]}\label{alg:training}
\begin{algorithmic}[1]
\Require initial policy $\pi_\theta$, ensemble $\{Q_{\phi_i}\}_{i=1}^{M}$, quantile schedule $\{\alpha_k\}$
\Ensure updated policy $\theta$
\State cold-start full queries for $K_0$ steps
\For{$t = 1, \dots, T$}
  \State observe $o_t$; compute $\hat{g}_t$ from ... \Comment{query-hold gap}
  \State $q_t \gets \mathbb{1}[\hat{g}_t > \tau_t]$ \Comment{$q_t=1$: fresh query}
  ...
\EndFor
\end{algorithmic}
\end{algorithm}
```

**硬规则**：

1. 输入（`\Require`）与输出（`\Ensure`）齐全；所有符号在正文或符号表定义。
2. 每行只做一件事；循环用 `\For/\EndFor`，条件用 `\If/\EndIf`，不用自然语言句子冒充步骤。
3. 注释（`\Comment{}`）只解释该行目的，不写论证。
4. 调度参数（冷启动长度、退火曲线、阈值分位）要么写进行内，要么在紧随其后的正文段落给出公式；不得只藏在附录。
5. 训练期与部署期的差异显式标出（例如训练期审计开关）。若某模块训练时启用、部署时关闭，算法中必须有对应开关与说明。
6. 不在伪代码里定义新方法名；全文方法名唯一。
7. 复杂度若在正文引用，算法后给出随步长或样本量的量级。
8. 伪代码不跨页断裂；与正文不重复整段推导。
9. **“判据已知、调度细节未知”不得补造**：当实验笔记只给出触发判据或门控结构，而缺少迟滞复位规则、最小保持拍数、限幅顺序、QP 不可行时的回退等调度细节时，不得凭常识补写。做法：算法只写可追溯的分支，缺失处标 `\datareq{REQ-XX}{...}`（或 `[EVIDENCE NEEDED: ...]`）并登记进 `EXPERIMENT_DATA_REQUESTS.md`；在内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`）或 §8.6 适用范围中列明缺失参数及其对结论的影响；未在实现中出现的分支不写进算法。禁止用“通常”“一般取”替代缺失记录。

   **示例**：笔记只写“估计价值差大于阈值时查询”，未记录迟滞复位与最小保持拍数。正确写法是给出可追溯的判据行 `\State $q_t \gets \mathbb{1}[\hat{g}_t > \tau_t]$`，并在紧随其后的正文写 `Hysteresis reset and minimum hold duration are not recorded in the lab notes (\datareq{REQ-XX}{gate hysteresis reset and minimum hold duration}); no guarantee in Section 4.6 assumes them.`；错误写法是擅自补上 `if q_{t-1}=1 then keep q_t=1 for N_min steps`。

### 8.5 复杂度讨论

- 写清每次决策或每步训练的时间与空间量级（用 $M$、$d$、$|\mathcal{A}|$ 等已定义符号）。
- 只有在实际测量过时才给墙钟时间，并注明硬件、批量、预热；未测量就不写，并把该限制在 Limitations 或内部 Gap Table 写一次（摘要不列未测清单，见 §2.2 最小防御规则）。
- 区分离线训练成本与在线部署成本；门控网络前向传播成本与策略网络前向传播成本分别说明。
- 若存在额外网络/集成，明确参数增量。

### 8.6 理论结果的放置

| 内容 | 位置 | 要求 |
|---|---|---|
| Assumption 1–n | §7 末尾 | 编号、依据、失效后果 |
| Lemma | 定理之前 | 只放被引用的引理 |
| Theorem | 紧跟所分析的组件 | 陈述精确；条件引用假设编号 |
| Proof | 短证明就地，长证明入附录 A.x | 主文留证明思路与关键步骤 |
| Remark | 定理后 | 解释含义、与已有结果关系、适用边界；不写新证明 |
| 未证明的声明 | 不写 | 若为直觉，用 "we conjecture" 并放入 Discussion |

- 每个定理至少有一个 Remark 说明"这个界在什么条件下紧/松"或"对设计意味着什么"。
- 理论名称与摘要、贡献清单一致；不新增未在摘要出现的方向性断言（反之亦然）。
- 对神经网络/仿真类论文，明确写出哪些结论只在理想化假设下成立，以及哪些未建立（如"不建立神经网络收敛与 Lyapunov 稳定性"）。这也是 Mensh & Kording 意义上的 Conclusion：每个小节末句告诉读者得到了什么。
- **Gap Table 不入 Method 正文（v2.1）**：完整 Assumption-vs-Implementation Gap Table（G1–G14，E/A/V/U 分级）存放在内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md`（如需可放经 Coordinator 批准的紧凑附录删节版）；**不得**在 §3 正文以 5 行“缺口自白”表出现（试用稿 Table 2 置于 §3.2、5/5 行为缺口陈述，即反例）。
- **Method 末尾只留 2–3 句中性的 `Scope of analysis` 指针**（替代 100+ 词的 “Scope of theoretical claims” 道歉段）：例如 `The analysis covers the sampled-error bound for a fixed policy and predictor; assumptions and their implementation gaps are recorded in Appendix A and the Limitations.` 不写“开放义务”清单、不逐条重复否定项；限制在 Limitations 一次性写全。
- 定理须通过 03 §4.7 的非平凡性三项测试（依赖调用、恒真性、定义域匹配）；假设重述结论的恒真命题降级为 `Remark` / `Design Guideline` 或删除（00 铁律 5）。

### 8.7 自检

- [ ] 总览图为**闭环信号流框图**（Draft-Ready 可用 4 参数 `\figplaceholder`）：plant → 观测 → 门控 → 求解/参考 → 控制 → 反馈闭合成环；每条边标注信号量；训练/部署线型可分；块名与正文、伪代码一致
- [ ] 方法章只含通用、无参数方程；未补造更新律、迟滞复位、最小保持拍数等未记录细节（缺失处 `\datareq{REQ-XX}{...}`）
- [ ] 完整 Gap Table 位于 `internal_audit/GAP_TABLE_INTERNAL.md`，未出现在 Method 正文；Method 末尾仅有 2–3 句中性 `Scope of analysis` 指针
- [ ] 每条定理通过 03 §4.7 非平凡性三项测试；定理头列出的每个 Assumption/Lemma 在证明中被实际调用
- [ ] 每个组件小节有"目的句"与"为什么不用更简单替代"的说明
- [ ] 伪代码输入输出完整、无未定义函数、有训练/部署区分
- [ ] 冷启动、退火、阈值等调度参数在正文可查；缺失的调度细节（迟滞复位、最小保持拍数、限幅顺序、QP 不可行回退）已用 `\datareq{REQ-XX}{...}` 标出并登记，无凭常识补造
- [ ] 定理的假设全部来自 §7 编号；证明可核验或明确指向附录
- [ ] 没有"在机载/边缘设备节省计算"之类未测量声明

---

## 9. 实验 / 仿真与结果（Experiments / Simulations & Results）

### 9.1 目标与原则

每个小节回答一个审稿人一定会问的问题。小节标题写成"问题式"或"结论式"（如 "Terminal performance under matched deployment query rate"），而不是 "Results 1"。

### 9.2 推荐小节顺序

| 小节 | 回答的问题 | 必含内容 |
|---|---|---|
| 9.2.1 实验设置 | 在什么系统上看什么？ | 平台/仿真器版本、动力学、场景、对手、观测、动作、奖励、时域、训练预算、种子数、硬件；参数表或附录索引 |
| 9.2.2 协议与公平性 | 比较是否在同一条件下？ | 基线来源与调参方式、匹配的预算/查询率/观测、指标定义、统计方法 |
| 9.2.3 主对比 | 主要结果是什么？ | 主表（均值 ± CI）+ 学习曲线或分布图；显著性检验；CI 重叠如实说明 |
| 9.2.4 扩展基线 | 强基线/近期方法是否比较？ | 同协议下的追加对比；失败或截断情况如实记录 |
| 9.2.5 消融 | 每个设计元素是否必要？ | 一次去掉一个元素；同协议；报告 CI 与差值 |
| 9.2.6 敏感性与鲁棒性 | 换条件是否还成立？ | 超参数扫描、初始条件、对手变化、噪声/延迟、种子方差 |
| 9.2.7 机制/可靠性诊断 | 为什么有效，何时失效？ | 门控触发分布、校准、覆盖率、决策间隔统计、失败轨迹分析 |
| 9.2.8 定性案例 | 过程长什么样？ | 单次对战数据曲线/轨迹；明确标注仅作示例，不作统计证据 |

### 9.3 统计报告规范（核验来源）

- **Henderson et al. (AAAI 2018)**：报告种子敏感性、实现/代码库方差；使用显著性检验（Welch's t-test、Mann-Whitney U、bootstrap）；开源代码；完整超参数；基线公平调参 `[依据]`。
- **Colas, Sigaud & Oudeyer (2018)**：小种子数放大第一类/第二类错误；建议 20+ 种子；受重仿真限制只能用 5 种子时，须如实报告置信区间，**CI 重叠时不得声称统计分离** `[依据]`。
- **Agarwal et al. (NeurIPS 2021, rliable)**：不报单点估计；用分层 bootstrap 95% CI；优先 IQM 与 Optimality Gap；用性能剖面（CDF）与 Improvement Probability 展示完整分布 `[依据]`。
- **Pineau et al. (JMLR 2021) / NeurIPS Checklist**：完整数学设定、伪代码、证明、数据集/仿真器规格与划分、代码与依赖说明、确切运行次数、超参数范围、集中趋势 + 离散度、计算基础设施与墙钟/算力核算 `[依据]`。

**最低报告模板**（表格与正文统一）：

| 项目 | 写法 |
|---|---|
| 主指标 | `win rate (%)`，`mean ± 95% CI`，注明种子数 $n$ |
| 离散度来源 | 不同随机种子（训练种子或评测种子，写清） |
| 显著性 | 检验名称 + 统计量/p 值；小样本用 bootstrap 或非参数检验 |
| 成本口径 | 部署查询率、训练查询数（若不同）、训练步数、参数量、推理延迟（若测） |
| 基线 | 名称、来源（原文/复现）、调参预算、是否使用相同观测与动作空间 |
| 复现 | 代码链接、配置说明、种子列表；盲审期用匿名仓库 |

### 9.4 表格与图的规则 `[规范]`

- 每张表/图在正文至少引用一次；编号连续；首次引用在对应小节。
- 表题自含：写清指标、种子数、± 含义（95% CI 或标准差）。例如："Win rate (%), mean ± 95% CI over 5 seeds. Higher is better."
- 加粗只用于有统计依据的差异，并在表注说明加粗规则；CI 重叠的行不加粗。
- 学习曲线画均值曲线 + 置信带，并注明阴影含义；横轴为环境步数而非墙钟（除非算力也是贡献）。
- 成本相关指标（查询率、参数量）与环境性能指标分开表，避免一张表同时比较不可比量。
- 失败/截断基线（如发散、截断训练）必须保留在表中，并说明原因，不删除。
- 颜色在灰度下可辨；图字号按最终印刷尺寸设定。

### 9.5 观察与解释分离

每个结果小节写成 "事实段 + 解释段"（或在 Results 只写事实，把解释留到 Discussion）`[规范]`：

- **事实句**：包含主语、条件、数值、离散度、指向表/图。例："At a [query rate] deployment query rate, [Method] reaches 83.5 ± 17.1% win rate, versus 45.2 ± 18.9% for the rate-matched random gate (Table 3)."
- **解释句**：显式使用推断动词，且不与事实句混在同一句里。例："The gap is consistent with the gate concentrating queries around value changes, although the overlapping intervals in the ablation prevent a stronger claim."
- 禁止在结果小节使用 "proves"、"demonstrates that our method is superior" 一类超出设计的推断；"indicates/consistent with" 仍需给出证据边界。
- 一个结果小节至多一段解释；若解释超过一段，移入 Discussion。

### 9.6 单案例与定性图的诚实标注

- 图注写明："Illustrative single engagement (seed [k]); not a statistical claim."
- 说明案例的选取规则：随机抽取、中位性能种子、还是最典型失败案例；不得只放最佳案例。
- 定性图展示时间线、决策时刻、查询/保持区间、事件标记（导弹发射、威胁等），每个事件有定义。
- 不从单案例推导总体结论；总体结论只来自 9.2.3–9.2.7 的统计结果。
- 3D 轨迹图注明坐标系、时间跨度、初始条件。

### 9.7 自检

- [ ] 设置小节足以复现：仿真器、动力学、对手、观测、动作、奖励、时域、预算、种子、硬件
- [ ] 每个基线都说明调参与匹配条件；截断/失败如实保留
- [ ] 每个主结果有 `mean ± CI`、种子数、检验方法
- [ ] CI 重叠处没有"优于/显著"字样
- [ ] 消融一次只改变一个设计元素
- [ ] 成本口径（部署/训练查询、算力）写明；未测的不声称
- [ ] 案例图标注"仅示例"；选取规则写明
- [ ] 正文没有把"观察"写成"证明"

---

## 10. Discussion

### 10.1 独立成节还是并入

| 条件 | 独立 Discussion 节 | 并入（结果末小节或 Conclusions 前的 Limitations 段） |
|---|---|---|
| 结果涉及多个相互作用的机制 | 是 | 否 |
| 存在反常/负面结果需要解释 | 是 | 否 |
| 需要讨论仿真到实装的差距（sim-to-real） | 是 | 视篇幅 |
| 期刊/篇幅：Regular 10–14 页（AST、TNNLS、EAAI） | 常用 | 可并入 |
| Automatica Brief、TAC Note、JGCD Note | 不宜独立 | 用 1 段 Limitations |
| 论文以定理为主（TAC） | 常用 Remark 分散讨论 | — |

独立 Discussion 篇幅 400–800 words（约 0.75–1.25 页）；并入版 150–250 words。

### 10.2 内容顺序 `[规范]`

1. **主发现复述（3–5 句，定性）**：不重复表格数字；说明这些结果合并起来意味着什么。
2. **机制解释**：为什么出现这种结果；与 9.2.7 诊断一致；不引入新数据。
3. **与预期/前作的关系**：哪些结果符合预期，哪些不符合；不符合的给出可能原因。
4. **失效模式与边界条件**：具体、可检验。每条写"条件下 + 现象 + 可能原因 + 影响范围"。
5. **真实世界差距 / sim-to-real**：建模中缺失的物理效应（传感器噪声、延迟、风扰、通信带宽、对手多样性、执行机构饱和），以及哪一项会最先导致方法失效。
6. **对实践的含义**：设计者应如何使用本文结论（可在什么条件下采用，不应在什么条件下采用）。
7. **局限** 可单列 `Limitations` 小节，也可作为最后一段；不要与 Conclusions 重复同一条。

### 10.3 失效模式的写法 `[反例]` / `[正例]`

- `[反例]`："Despite these promising results, there are still some limitations, and more work is needed in the future."
- `[正例]`："Value estimates lag when the policy changes rapidly: because the Q ensemble tracks the composite policy induced by the gate, a sudden shift in the policy distribution leaves the stored targets stale for roughly the mixing window. In our runs, stale estimates showed up as delayed gate triggers after large policy updates. This is a structural limitation of off-policy value estimation under a moving target rather than a tuning issue."

### 10.4 规则

- 不引入新结果、新图、新定理；需要引用数据时指向已有的表/图编号。
- 不写"future work"清单（放 Conclusions 第二段）。
- 不与结果小节重复整段；Reviewer 会在 Discussion 找"作者是否理解自己方法的边界"，而不是找第二次结果复述。
- sim-to-real 段要具体到缺失的物理/系统因素，不写"真实环境更复杂"。

### 10.5 自检

- [ ] 主发现为定性复述，未新增数字
- [ ] 至少 2 条具体失效模式（条件、现象、原因）
- [ ] 写明 sim-to-real 差距的最先失效项
- [ ] 与 Conclusions 的局限句不重复
- [ ] 无新定理、无新图表、无"future work"长清单

---

## 11. 结论（Conclusions）

### 11.1 现代两段式（硬模板）

总长 **200–300 words**，**恰好两段** `[规范]`：

| 段 | 字数 | 内容 | 句式 |
|---|---|---|---|
| 第 1 段 | 100–160 | 做了什么 + 怎么做的（方法名与核心机制一句）+ 定性主结论（可含至多 1 个带 CI 的数字） | "This article examined [problem]. We formulated ... and proposed [Method], which ... . On [benchmark], [Method] ... ." |
| 第 2 段 | 80–140 | 关键的根本性局限（1–2 条，不是参数清单）+ 聚焦的未来工作（2–3 条，与局限一一对应） | "These findings are limited by ... . Future work will pursue [方向 1], [方向 2], and [方向 3]." |

### 11.2 不写内容（明确禁入）

| 不放 | 原因 | 去处 |
|---|---|---|
| 多段数据倾倒、复述所有指标 | 结论不是结果表 | Results |
| 逐定理复述假设与条件 | 结论不是定理摘要 | Method §8.6 |
| 重复贡献清单/"首次/新颖"自夸 | 与引言、摘要形成三重复读 | 只写一次在引言 |
| 结果小节中未出现的新数字 | 不可核验 | 删除或回到 Results |
| 新引文 | 结论不引入新文献 | 删除 |
| 六条以上的未来工作清单 | 失焦，像基金申请 | 留 2–3 条具体方向 |
| 空洞结尾（"paves the way for ..."、"has great potential"） | 空话 | 删除 |
| 参数级细节（学习率、网络宽度） | 实现细节 | Appendix/Results |

### 11.3 英文范式（与五句摘要呼应）`[规范]`

> **Paragraph 1.** This article examined when a reinforcement-learning policy in sparse-reward beyond-visual-range air combat should be re-queried rather than reuse its previous action. We compared the value of a fresh query with that of persisting under the composite policy induced by the gate, and proposed [Method]. [Mechanism in one clause: an ensemble estimates the query-hold gap, a quantile gate decides re-query, and policy updates use gate-triggered queries only.] In a physics-based 1-vs-1 simulation, the procedure reduced the deployment-time query frequency and reached a higher final win rate than full-query and rate-matched random-gate baselines, while five-seed intervals overlapped across several ablations.
>
> **Paragraph 2.** These findings are limited by value-based timing in non-stationary, partially observable settings: the estimator must track a moving policy, and adequate action coverage in hold regions is difficult to guarantee under sparse terminal rewards. Training-query counts and computational cost were not profiled, and evaluation used a single opponent with discrete actions. Future work will pursue faster online value estimation, adaptive coverage guarantees, and extensions to multiple opponents and continuous-action control.

**拆解**：两段、约 230 words；第 1 段只给机制与定性结论，并保留"CI 重叠"这一事实；第 2 段先根本局限（非平稳、覆盖），再未测项与场景边界，最后三条未来工作分别对应前面的局限。没有新引文、没有逐定理复述、没有"首次"。

### 11.4 自检

- [ ] 恰好两段，200–300 words
- [ ] 第 1 段：问题 + 方法机制一句 + 定性主结论（数字 ≤1 个且带 CI）
- [ ] 第 2 段：根本局限 + 未来工作一一对应
- [ ] 无表格、无引文、无定理复述、无贡献清单复读
- [ ] 数值与结果表一致；无新数字
- [ ] 与摘要不逐字重复

---

## 12. 附录与文末事项（Appendix & Endmatter）

### 12.1 附录内容清单

| 类型 | 典型内容 | 规则 |
|---|---|---|
| 证明 | 长定理证明、引理证明 | 主文保留定理陈述与证明思路；附录给完整推导；编号 A.1、A.2；公式编号 (A.1) |
| 辅助推导 | 误差传播界、梯度估计方差推导 | 只放主文引用到的；每个附录节在正文有指针 |
| 超参数与实现 | 完整参数表、网络结构、优化器设置、硬件 | 与实验设置小节不重复；主文给范围，附录给全表 |
| 扩展实验 | 追加基线、种子曲线、参数扫描 | 结论方向与主文一致；若相反须在正文说明 |
| 仿真细节 | 动力学方程系数、传感器模型参数 | 支撑可复现 |

规则 `[规范]`：

- 每个附录节必须在正文被引用至少一次；不引用则删。
- 核心理论保证不能只放附录（Automatica 明文要求核心保证自洽 `[依据]`）；附录只承载机械推导与扩展数据。
- 附录不是"第二篇论文"：不引入新定理方向或新贡献。
- 主文与附录的符号、编号、方法名一致。

### 12.2 文末事项（按投稿系统对齐）

| 项目 | Elsevier（AST/CJA/Automatica/EAAI） | IEEE（TAES/TAC/TNNLS/TCYB） | AIAA（JGCD） |
|---|---|---|---|
| CRediT | 经 Editorial Manager 提交；EAAI 必需；模板用 `\credit{}` + `\printcredits` `[依据]` | 按 IEEE 指南 | 按 AIAA 指南 |
| Data Availability | 按期刊指南；EAAI 必需；CJA 必需 `[依据]` | 按 IEEE 指南 | 按 AIAA 指南 |
| Competing Interests | 按期刊指南；CJA 必需 `[依据]` | 按 IEEE 指南 | 按 AIAA 指南 |
| Funding / Acknowledgements | 按期刊指南；CJA 必需的经费来源声明 `[依据]` | Acknowledgments 区 | 按 AIAA 指南 |
| 生成式 AI 披露 | 超出基础语言校对时，置于 **References 之前** `[依据]` | 置于 **Acknowledgments**，写工具名与版本、章节、参与程度 `[依据]` | 按 AIAA 说明透明披露 `[依据]` |
| 作者简介/照片 | `\bio...\endbio`，按需；Automatica 一般不要求 `[依据]` | TAC Full Paper 计入 12 页；Technical Note 不放 `[依据]` | 按 AIAA 指南 |
| ORCID | 按系统 | TNNLS 要求 `[依据]` | 按系统 |

### 12.3 代码与数据

- 摘要末句或 Data Availability 给公开仓库 URL；双盲期间按期刊政策使用匿名仓库（不得含用户名、机构名）。
- 仓库需含：README（环境、依赖版本、运行命令）、配置文件、种子列表、生成主表的脚本。
- 论文中的超参数与仓库默认配置一致；不一致须在 README 说明。
- 数据/模型许可写明；第三方仿真器版本写明。

### 12.4 自检

- [ ] 每个附录节在正文有引用
- [ ] 主文定理必要假设可见（未全藏附录）
- [ ] 声明项与目标出版商的位置一致（Elsevier 在 References 前，IEEE 在 Acknowledgments）
- [ ] CRediT/Data Availability/Competing Interests 只在期刊要求处出现
- [ ] 仓库匿名性与可复现说明齐全

---

## 13. 跨节信息预算与反重复矩阵

### 13.1 图例

- `●` 主体内容（完整表述在此）
- `◐` 简述（1–2 句/一个短语/一个数字）
- `○` 仅指针（"见 §x/表 x" 或公式编号引用）
- `—` 不出现

### 13.2 信息分配矩阵

| 信息项 | 摘要 | 引言 | 相关 | 建模 | 方法 | 实验 | 讨论 | 结论 | 附录 |
|---|---|---|---|---|---|---|---|---|---|
| 1. 问题场景与设定 | ◐ | ● | — | ● | ○ | ◐ | — | ○ | — |
| 2. 现有方法缺口 | ◐ | ● | ● | — | — | — | ◐ | — | — |
| 3. 方法名称与总览 | ◐ | ◐ | ○ | — | ● | ○ | — | ◐ | — |
| 4. 组件细节与核心公式 | — | — | — | ◐ | ● | ○ | — | — | ◐ |
| 5. 定理/假设/误差界 | ◐ | ◐ | — | ◐ | ● | ○ | ◐ | — | ● |
| 6. 完整证明 | — | — | — | — | ◐ | — | — | — | ● |
| 7. 头条定量结果 | ● | ◐ | — | — | — | ● | ◐ | ◐ | — |
| 8. 完整结果表与图 | — | — | — | — | — | ● | ○ | — | ◐ |
| 9. 置信区间与统计检验 | ◐ | — | — | — | — | ● | ◐ | ◐ | ◐ |
| 10. 超参数与实现细节 | — | — | — | — | ◐ | ● | — | — | ● |
| 11. 消融/设计元素结论 | ◐ | — | — | — | ◐ | ● | ◐ | — | ◐ |
| 12. 失效模式与边界条件 | ◐ | ◐ | — | ◐ | ◐ | ◐ | ● | ◐ | — |
| 13. 未来工作 | — | — | — | — | — | — | ◐ | ● | — |
| 14. 代码/数据链接 | ◐ | ◐ | — | — | — | ◐ | — | — | ◐ |
| 15. 缩写与记号定义 | ◐ | ◐ | — | ● | ○ | ○ | — | ◐ | — |
| 16. 分类/对比表 | — | ○ | ● | — | — | — | — | — | — |
| 17. 定性案例细节 | — | — | — | — | — | ● | ◐ | — | ◐ |

注（v2.1）：未设独立 Related Work 时，§5.8 允许的 1 张无数值概念表可放引言 P4 之后（计入第 16 项的引言 `◐`），但主位仍是 Related Work；若按 §5.2.1 将 P3 主题综述移入相关章节，表格随综述一起迁移。

### 13.3 反重复规则（硬约束）

- **R1 单一归属**：每个事实只有一个"主位"（`●`）；其他位置只能 `◐` 或 `○`，且不得出现与主位相同的句子。
- **R2 数字配额**：定量数字允许出现在摘要（主结果）、实验（全部）、引言（0–2 个预览）、结论（至多 1 个且带 CI）；其余章节不出现主结果数字。
- **R3 定义一次**：缩写按出版商要求在摘要首用 + 正文首用各定义一次（TAC 明文要求两处都定义 `[依据]`）；符号只在建模/符号表定义一次；后文不重复定义。
- **R4 方法描述分层**：摘要 1 句机制；引言 P5 1–2 句思路 + P6 贡献条目；方法章完整推导；结论只给"方法名 + 机制半句"；讨论不复述机制步骤。
- **R5 局限分层**：讨论给完整失效模式；结论给 1–2 条根本局限；摘要给 1 个边界从句；引言 P7 给场景边界 1–2 句；同一表述不得跨节照抄。
- **R6 贡献只说一次**：贡献清单只在引言；结论不得重列"本文贡献有三"。
- **R7 公式不复制**：同一公式只在首次出现处编号，后文用 `(\ref{eq:...})` 引用。
- **R8 逐字复用检查**：投稿前扫描跨节重复的 8 词以上连续片段；重复片段的处理是改写其中一处或改为指针。

**检查脚本（示意）**：

```python
# 将 LaTeX 正文按句切分，报告跨节重复的 8-gram 片段
import re, collections
text = open("paper.tex", encoding="utf-8").read()
# 去掉注释后按句号切分，按所在 section 归组
chunks = [s.strip() for s in re.split(r"[.]\s+", text) if s.strip()]
# 简化实现：统计 8 词 n-gram 出现次数
grams = collections.Counter()
for s in chunks:
    w = s.split()
    for i in range(len(w) - 7):
        grams[" ".join(w[i:i+8])] += 1
dups = [(g, c) for g, c in grams.items() if c > 1]
print(len(dups), "repeated 8-grams")
```

### 13.4 三处高频重复点与处理

| 重复点 | 常见表现 | 处理 |
|---|---|---|
| 贡献清单 ↔ 摘要 ↔ 结论 | 同一句 "We propose ... which ..." 三次出现 | 摘要改写为结果导向；结论只写机制半句 |
| 方法总览 ↔ 引言 P5 ↔ 架构图注 | 同一机制描述逐字出现 | 图注只写数据流；引言只写思路；方法写完整 |
| 免责/边界声明 | "no onboard compute savings are claimed" 在摘要、引言、方法、结果、讨论各一次 | 保留摘要 1 次 + 讨论/结论 1 次；其余删除或改为节指针 |

---

## 14. 三类原型大纲

### 14.1 原型 A：AI 应用 / 深度强化学习工程论文（AST、EAAI、TNNLS）

**定位**：方法机制 + 工程系统 + 严格实证。假设示例：BVR 空战决策时机、无人机竞速、自主导航。

| 节 | 内容 | 预算（AST 版） | 预算（TNNLS 版） | 必备要素 |
|---|---|---|---|---|
| 1 Introduction | CARS 七段 | 1.5–2 页 | 1.5 页 | 缺口、贡献 3–4 条、范围 |
| 2 Related Work | 3–5 主题 + 概念表 | 0.75–1 页（可并入引言） | 1–1.5 页（独立） | 主题综合、无排名表 |
| 3 Problem Formulation | 场景、动力学、观测、动作、奖励、POMDP | 1.5–2 页 | 1.5–2 页 | 假设表、符号表 |
| 4 Method | 总览图、组件、算法、复杂度、理论 | 3–4 页 | 3–4 页 | 架构图 + 伪代码 + 组件级定理 |
| 5 Experiments | 设置、协议、主结果、扩展、消融、诊断、案例 | 3.5–5 页 | 3–4 页 | 5+ 种子 CI、公平基线、成本口径 |
| 6 Discussion | 机制、失效、sim-to-real | 0.5–1 页 | 0.5–1 页 | 具体失效模式 |
| 7 Conclusions | 两段 | 0.4–0.5 页 | 0.4 页 | 200–300 words |
| Appendix | 证明、参数、扩展表 | 2–4 页 | 补充材料 | 全部被正文引用 |

**图/表计划（约 6 图 4 表）**：

| 编号 | 类型 | 内容 |
|---|---|---|
| Fig. 1 | 场景/任务示意 | 平台、传感器、时空尺度 |
| Fig. 2 | 闭环信号流框图（§8.3） | plant → 门控 → 求解 → 控制 → 反馈闭合成环；训练/部署线型可分；模块名与正文一致 |
| Fig. 3 | 学习曲线 | 均值 ± 95% CI，横轴环境步数 |
| Fig. 4 | 主对比/分布 | IQM 或性能剖面 / 箱线或 CDF |
| Fig. 5 | 消融柱状/曲线 | 设计元素移除后的差值 + CI |
| Fig. 6 | 定性案例 | 单次对局时间线/轨迹，注"仅示例" |
| Table 1 | 符号表（可选） | **仅期刊要求或符号极密集时独立成表**；否则随正文首用说明 |
| Table 2 | 参数/设置（可选） | **优先放附录/补充材料**；除非期刊要求，不在正文占独立表位 |
| Table 3 | 主结果 | 方法 × 指标，mean ± 95% CI，n；正文头条引用的控制代价（饱和事件/控制量）直接入表（04 §5.1.7） |
| Table 4 | 消融/扩展基线 | 每行一个变体，含 CI 重叠说明 |

**理论布局**：组件级引理/定理紧跟组件；假设集中在 §3 末尾；摘要与引言只写正面可核验结论，不列未证清单（完整缺口表在 `internal_audit/GAP_TABLE_INTERNAL.md`）。

**审稿重点**：种子方差与 CI 是否如实、基线是否调参、成本是否匹配、是否验证了引言中的缺口、TNNLS 摘要 <250 词与 4–5 个 index terms、EAAI 的方法贡献与应用贡献是否分开陈述及 Graphical Abstract `[依据]`。

**常见失败**：引言放结果表；5 种子 CI 重叠仍写 "outperforms"；消融同时改两个因素；案例图只放最佳局；声称机载算力节省但未测；摘要/引言只报实测收益隐去实测代价；Method 正文塞 Gap Table 或 100+ 词道歉段；没有闭环信号流框图；C1–C4 出现 90–105 词的定理条件罗列句。

---

### 14.2 原型 B：控制理论 / 稳定性论文（TAC、Automatica）

**定位**：新定理、新界、新构造；应用示例只作说明，不承担证据责任。

| 节 | 内容 | 预算（TAC Full 12 页） | 预算（Automatica Regular 6–8 页 / Brief ≤8 页） | 必备要素 |
|---|---|---|---|---|
| 1 Introduction | 问题类、已有理论、缺口、理论贡献 | 1–1.5 页 | 0.75–1 页 | 贡献是定理层面；引用最近的理论对照 |
| 2 Preliminaries & Problem | 记号、系统、假设 A1–An、定义 | 1.5–2 页 | 1–1.5 页 | 假设可检验；与已有结果可比 |
| 3 Main Results | 定理 + 证明思路/短证明 + 注记 | 4–6 页 | 2.5–3.5 页 | 每个定理有 Remark；与已知界比较 |
| 4 Extensions / Special Cases | 放宽假设、特例、与经典结果的联系 | 1–2 页 | 0–1 页 | 显示一般性 |
| 5 Illustrative Example | 数值算例/仿真 | 0.5–1 页 | 0.5 页 | 只为验证理论趋势 |
| 6 Conclusions | 两段（缩短） | 0.3–0.5 页 | 0.3 页 | 100–200 words 可接受 |
| Appendix | 长证明 | 按需 | 按需（核心保证须在正文 `[依据]`） | 主文留证明骨架 |

**图/表计划**：1–2 图（算例轨迹/误差曲线）；0–1 表（假设-结论对照表可选）；不使用结果竞赛式表格。

**理论布局**：定理是正文主体。每个定理三件套：假设引用 → 结论 → 注记（紧性、与已知结果比较、失效条件）。不写"仿真验证了定理"；算例只展示数值与理论的吻合。

**审稿重点**：假设必要性与合理性、证明完整可核验、相对已有结果的真实增量、记号一致（粗体、`\top`、维数）、页数硬约束（TAC 16/8，Automatica Brief 8）`[依据]`。

**常见失败**：假设过强导致结论平凡；没有与最近同类定理比较；符号冲突（$t$ 表时间又表阈值）；主文省略关键证明且附录也不给；把仿真结果当理论验证。

---

### 14.3 原型 C：航空 制导 / 导航 / 自主 论文（JGCD、TAES、CJA）

**定位**：物理建模可信 + 制导/估计/控制设计 + 蒙特卡洛证据。三个代表方向：制导律与控制（JGCD）、估计与多传感器（TAES）、综合自主（CJA/AST）。

| 节 | 内容 | 预算（JGCD Full ≈10–12k words） | 预算（TAES ≤10 印刷页） | 预算（CJA，按 Elsevier 规范） | 必备要素 |
|---|---|---|---|---|---|
| 1 Introduction | 作战/任务背景、已有制导/估计/控制、缺口、贡献 | 1.5 页 | 1–1.5 页 | 1.5 页 | 与经典方法（PN、EKF 等）的定位关系 |
| 2 Dynamics & Problem Formulation | 坐标系、6-DOF/3-DOF 动力学、执行机构、传感器、约束、信息结构 | 1.5–2 页 | 1.5 页 | 1.5–2 页 | 坐标系表、参数表、假设 |
| 3 Guidance / Estimation / Control Design | 律推导、稳定性/性能分析、实现流程 | 3–4 页 | 2.5–3 页 | 3 页 | 稳定性证明或性能界 |
| 4 Simulation & Results | 场景矩阵、基线、蒙特卡洛、噪声/风扰/不确定性、指标 | 3–4 页 | 3–3.5 页 | 3–4 页 | 工况表、统计表、轨迹图 |
| 5 Discussion / Limitations | 边界、鲁棒性、实装差距 | 0.5 页（可并入） | 0.3–0.5 页 | 0.5–1 页 | 具体失效模式 |
| 6 Conclusions | 两段 | 0.3–0.5 页 | 0.3 页 | 0.3–0.5 页 | 200–300 words |
| Appendix | 推导、参数、额外工况 | 按需 | 补充材料 | 按需 | 被正文引用 |

**图/表计划**：

| 编号 | 类型 | 内容 |
|---|---|---|
| Fig. 1 | 几何/场景图 | 交战几何、坐标轴、角度定义 |
| Fig. 2 | 时间历程 | 状态、过载、速度、制导指令（多子图，共享时间轴） |
| Fig. 3 | 3D 轨迹 | 惯性系轨迹 + 初始条件 + 事件标记 |
| Fig. 4 | 统计分布 | 脱靶量/拦截概率/胜率的 CDF 或箱线，标注蒙特卡洛次数 |
| Table 1 | 坐标系表 | 原点、轴、变换 |
| Table 2 | 参数表（可选） | **仅期刊要求或参数极多时在正文独立成表**；否则融入正文或移至附录 |
| Table 3 | 工况与蒙特卡洛结果 | 工况 × 指标，mean/median + 离散度 + 样本数 |
| Table 4 | 对比基线 | 与经典方法在相同工况下的指标 |

**理论与验证的边界**：制导/控制律的稳定性或收敛性证明放在第 3 节；仿真统计放在第 4 节；两者互不替代。

**审稿重点**：物理保真度（6-DOF 还是 3-DOF、舵机/推力约束、传感器噪声）、坐标系与角度定义无歧义、蒙特卡洛样本量与离散度、基线与工况是否公平、TAES 是否包含电子系统/估计贡献、JGCD 字数是否合规、CJA 声明是否齐全 `[依据]`。

**常见失败**：坐标系或角度定义缺失导致无法复算；只给单一标称工况；没有蒙特卡洛离散度；不与经典制导律对照；用"仿真曲线平滑"代替统计；JGCD 超出字数且未裁减。

---

### 14.4 三原型对照速查

| 维度 | 原型 A（AI/RL 工程） | 原型 B（控制理论） | 原型 C（航空制导/导航） |
|---|---|---|---|
| 主战场 | 实验 + 机制 | 定理 + 证明 | 动力学建模 + 仿真统计 |
| 理论位置 | 组件级定理，附边界 | 正文主体 | 设计节内，配合仿真 |
| 最小证据 | 多种子 CI + 消融 + 诊断 | 完整证明 + 数值算例 | 蒙特卡洛 + 多工况 + 基线 |
| 典型图表量 | 6–8 图 4–6 表 | 1–2 图 | 4–6 图 3–5 表 |
| 关键审稿风险 | CI 重叠过度声称；基线不公 | 假设过强；证明跳步 | 坐标系/物理错误；工况单一 |
| 篇幅硬约束 | TNNLS/TAES 页数、JGCD 字数 | TAC 12/16、Note 6/8；Automatica Brief 8 | JGCD 字数、TAES 10 页免费 |

---

## 15. 语言卫生、数学风格与投稿自检

### 15.1 英文词表：已核验的 AI 风格词 `[依据]`

Kobak et al. (2025) 报告的过表现风格词（投稿前全文检索，逐个替换为具体动词或删除）：

`delve / delves / delving`, `underscore / underscores`, `showcase / showcasing`, `intricate`, `pivotal`, `testament`, `meticulous / meticulously`, `tapestry`, `highlight / highlighting`, `foster / fostering`, `garner / garnering`, `surpass / surpassing`, `encompass / encompassing`, `comprehensive`, `crucial`, `realm`, `landscape`, `bolster`, `elevate`。

Juzek & Ward（2025）指出这些词的过度出现主要源于 RLHF 偏好对齐；Gray（2024）与 Liang et al.（2024）分别从语料层面确认 2022 年后的激增与评审文本的 LLM 修改比例 `[依据]`。注意：个别词在专业语境中可能确实必要（如 `landscape` 在地理/景观语境），按语境判断。

### 15.2 结构自查表（7 类结构指纹）

| 家族 | 检索方式 | 修改动作 |
|---|---|---|
| 1 双破折号插入语 | 搜 `---` 成对出现；中文稿搜 `——` | 改逗号/括号或删除 |
| 2 否定式重构 | 搜 `not .* but`、`not merely`、`not a heuristic`、`rather than a` 的反问式 | 直接陈述正面事实 |
| 3 堆叠免责 | 搜定理/案例周围连续括号 `(...)` | 一条限制只留一处 |
| 4 自造隐喻 | 人工通读，标记非领域术语 | 换领域术语 |
| 5 段末套句与三连 | 统计段末 `suggests` / `indicating` / `consistent with` 出现率；检查三连排比 | 变换落点；结论只留两段 |
| 6 跨节逐字复制 | §13.3 的 8-gram 脚本 | 改写或改指针 |
| 7 格式接缝 | 搜超长单行段（>1200 字符）、遗留批注 `% <--`、图注标点 | 统一换行、清批注、校对图注 |

### 15.3 中文文档与内部写作规范

本工具箱面向中文团队，但下列原则同样适用：

- 禁用空话："赋能"、"抓手"、"闭环"（除控制术语外）、"全方位"、"深度融合"、"显著提升"、"无缝衔接"、"助力"、"打造"。
- 禁用感叹号、成对破折号插入语、连续三组以上排比。
- 一条判断一句；不用"不仅……而且……"制造递进气势。
- 术语首次出现给英文原词：如"决策时机（decision timing）"。

### 15.4 数学与符号自查

- [ ] 所有展示公式句末有标点（逗号或句号），前面无冒号
- [ ] 未引用的公式未编号
- [ ] 所有符号在首次使用前定义；无符号重载
- [ ] SI 单位正体 + `~` 不换行空格；无斜体单位
- [ ] 同一物理量在全稿文本、表格与坐标轴使用同一 SI 排版（如 `\mathrm{N\cdot m}`、`\mathrm{N\cdot m\cdot s}`）；不得有的地方写 `\mathrm{N\,m}`（无点）或图内 Unicode `N·m` 与正文不一致（v2.1）
- [ ] 图内符号与正文符号逐字一致（如 `\sigma_k` 不是 `\sigma_t`）；以 L4 符号表为准（v2.1）
- [ ] `Fig.~1` 与 `Figure~1` 分工正确
- [ ] TAC：粗体约定一致；`\top`；`\mathbb{R}^n`；`\mathcal{L}_2`
- [ ] 缩写：摘要首用 + 正文首用各定义一次
- [ ] 变量名与算法、图表、附录一致

### 15.5 术语一致性表（示例：BVR 决策时机论文）

| 概念 | 唯一写法 | 禁用同义混用 |
|---|---|---|
| 采样新动作 | query（policy query） | sample、resample 混用 |
| 沿用上一动作 | hold / persist | repeat、skip、reuse 混用 |
| 门控整体 | gate（query gate） | trigger、switch、scheduler |
| 策略 + 门控复合 | composite policy | gated policy、hybrid policy |
| 价值差 | query-hold gap | value margin、advantage gap |
| 训练期探测 | audit / audit query | probe、exploration query |
| 部署 | deployment | inference、test time（若指同一设定） |

### 15.6 投稿前自检（按顺序）

**结构**

- [ ] 题目、摘要、关键词三处术语一致；题目经 3–4 轮 / 8–12 候选与 6 维评分卡定稿（§1.3）
- [ ] 摘要五功能齐全；无引文、无公式、无图表引用；非防御性（无未请求否定/缺失清单，Abstract Defensiveness Check 通过）
- [ ] 摘要若以实测效率/时延收益作头条，同句给出实测代价（p95/p99、RAM、每拍集成成本）或删去该收益（§2.2 成对核心取舍）
- [ ] 引言 900–1,400 words；大叙事钩子 + 漏斗七段；五步实验室记录齐全；缺口与方法对应；贡献 3–4 条且每条每句 ≤45 词；P3 已按 §5.2.1 拆分或配概念表并记录决策；无结果表
- [ ] 方法有闭环信号流框图（Draft-Ready 可用 `\figplaceholder`）、通用无参数方程、伪代码、复杂度说明、定理-假设对应；完整 Gap Table 不在 Method 正文，末尾仅 2–3 句 `Scope of analysis`
- [ ] 结果按设置、协议、主结果、消融、敏感性、诊断、案例顺序展开；反直觉差值已按 04 §3.0 预写机制说明
- [ ] 讨论有具体失效模式；结论恰好两段 200–300 words
- [ ] 附录每条被正文引用
- [ ] §13 矩阵无同一信息的多处完整重复

**统计与复现**

- [ ] 每个主结果是 `mean ± CI` 并写明种子数
- [ ] CI 重叠处没有"优于/显著"措辞
- [ ] 基线调参、成本口径、截断情况写明
- [ ] 超参数完整（正文范围 + 附录全表 + 仓库）
- [ ] 代码/数据链接可用（双盲期匿名）
- [ ] 全文被引 30–50 篇（`[写作建议]`，Elsevier/AST 全文）；近 5 年 Q2+ 占比 ≥45%；经典逐条核验；`cited/.bbl/.bib` 计数分列（§5.3）

**合规**

- [ ] Highlights 3–5 条、≤85 字符、独立文件；稿内环境已注释（Elsevier）
- [ ] 图件 DPI 按出版商规格（Elsevier 1000/500/300）
- [ ] CRediT、Data Availability、Competing Interests、Funding 按刊提交
- [ ] GenAI 披露位置正确（Elsevier：References 前；IEEE：Acknowledgments）
- [ ] 页数/字数在预算内（TAC 12/16、Note 6/8；Automatica Brief 8；TAES 10；TNNLS 10/15；JGCD 10–12k words）

**语言**

- [ ] 15.1 词表零命中或逐条确认必要
- [ ] 15.2 七类结构自查通过
- [ ] 8-gram 跨节重复脚本无高危命中
- [ ] 无遗留批注、无修改痕迹、无编辑占位符
