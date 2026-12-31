# 00 总纲：SCI 论文写作十二条铁律与智能体治理章程

> **文件性质**：SCI Paper Authoring Toolkit 的纲领性文件（Constitution）。模块 [01](01_JOURNAL_STANDARDS_MATRIX.md)、[02](02_SECTION_BLUEPRINTS.md)、[03](03_THEOREM_PROOF_GUIDE.md)、[04](04_EXPERIMENTS_STATS_FIGURES.md)、[05](05_ANTI_AI_STYLE_GUIDE.md)、[06](06_AGENT_WORKFLOW_AND_PROMPTS.md) 是执行细则；本文件给出不可协商的原则、优先级与多智能体协作的治理规则。
>
> **版本 / 日期**：v2.1 / 2026-12-28
>
>
> **冲突裁决顺序**：目标期刊当次 Guide for Authors / Author Center 与编辑决定 > 目标刊近 3 年同类论文的通行结构 > 本总纲与模块 01–06 > 个人或智能体偏好。任何例外写入项目决策日志，并注明依据与日期。
>
> **v2.0 更新说明（User Mandates 1–5）**
>
> 1. **非防御性摘要、简洁比例与克制数字（v2.0/v2.2）**：摘要保持精炼，按“研究背景 1–2 句 → 本文方法及其原理/作用/功能 2–5 句 → 实验与核心结果 1–2 句 → 方法意义 0–1 句”组织；**全文摘要仅保留 0–3 个最关键数字**（完全不放数字也属常见规范，切忌把所有实验数字与细节倾倒进摘要）；禁止在摘要中主动列举未做/未测事项；全文防御性表述能少则少，范围边界在中性位置只写一次（见 §0.1、铁律 9）。
> 2. **大叙事漏斗引言 + 五步多智能体对抗实验室**：首段以系统/任务层利害抓住编辑与广泛读者，按“宏观利害 → 物理/作战瓶颈 → 范式族 → 结构缺口 → 本文机制 → C1–C4”收缩；文献以近 5 年 Q2+ SCI 高被引为主并经 Crossref/DOI 核验；引言按 A–E 五步多智能体迭代定稿（见铁律 1、[02](02_SECTION_BLUEPRINTS.md) §5）。
> 3. **多版本题目工程**：定稿前完成 3–4 轮、8–12 个候选题目，覆盖 5 种原型，按 6 维评分卡淘汰、融合、对齐（见铁律 1、[02](02_SECTION_BLUEPRINTS.md) §1）。
> 4. **主动实验数据请求**：初稿阶段生成 `EXPERIMENT_DATA_REQUESTS.md`，正文以 `\datareq{REQ-XX}{...}` 标出每个待补数字；不得编造数据或实验叙述（见 §0.1、铁律 12）。
> 5. **双模式交付（`Draft-Ready` / `Submission-Ready`）**：默认 `Draft-Ready`，要求内容完整、图位占位框 + 图注 + 交叉引用齐全、数据请求显式；正式投稿切换 `Submission-Ready`，要求占位符清零、图件与三层引用/原始数据签核达标（见 §0.1）。
>
> **v2.1 更新说明（外部评审复盘，2026-12-28）**
>
> 1. **Gap Table 移出 Method 正文（铁律 5）**：完整 Assumption-vs-Implementation Gap Table（`G1–G14`）与 `[DATA_REQ]` 归入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md` 与 `EXPERIMENT_DATA_REQUESTS.md`；主文正文干净陈述假设，范围边界在 Limitations 一次性给出（或按需的紧凑附录）；Method 末尾仅保留 2–3 句中性的 `Scope of analysis` 指针，不写道歉清单。
> 2. **审计与写作解耦（§3.1）**：Compliance/Fact-Check Auditor 只输出“允许主张边界 + 内部风险日志”；Main-Draft Writer 只接收允许主张边界，撰写建设性、自信的工程散文，不得把内部审计清单倒进 Method。
> 3. **成对核心取舍规则（铁律 3/9 与摘要）**：摘要继续禁止未请求的否定与未测自贬（如 `leaving ... open`、`STM32 timing unmeasured`）；但若摘要突出某项实测收益（如 `p50` 延迟下降），须在同一句中用半个从句中性给出实测的成对代价（`p95`/RAM），或不在摘要中宣传该收益。
> 4. **定理非平凡性（铁律 5 与 03 §4.7）**：假设重述结论的恒真命题不得称 `Theorem`，降级为 `Remark` / `Design Guideline` 或删除；定理头列出的每个 Assumption/Lemma 必须在证明中被实际调用。

---

## 0. 章程的地位与使用方式

1. **“铁律”对所有稿件生效**，不因期刊、语种或由谁执笔而改变。模块 01–05 给出数字、模板与检查方法；本总纲给出“必须/禁止”的边界。
2. **每条铁律绑定可判定的检查**：能用脚本判定的，写明脚本与退出码；不能自动判定的，写明人工审查项与证据位置。
3. **未测不写，未证不称**。没有测量的数字不编造，没有证明的结论不声称，没有核验的文献不引用。证据不足时写 `UNKNOWN`，并列入 Limitations 或内部 Gap Table（`internal_audit/GAP_TABLE_INTERNAL.md`，不放进 Method 正文）。
4. **先锁后写，先证后述**。期刊、骨架、符号、假设、定理与结果数字在动笔前锁定；引言在结果冻结之后定稿。
5. **规则优先级只有在更高层规则明确允许时才可偏离**。偏离时必须记录理由、批准者与失效条件。

### 0.1 两种交付模式：`Draft-Ready` 与 `Submission-Ready`

本工具箱服务两个不同目标，默认 **Mode A**。不得用 Mode B 的门槛否定 Mode A 的交付价值，也不得把 Mode A 的占位符带入正式投稿。

| 维度 | Mode A：`Draft-Ready`（初稿/评估交付，默认） | Mode B：`Submission-Ready`（正式投稿） |
|---|---|---|
| 定位 | 给作者、导师、合作者审阅的完整论文；用于评估内容与叙事是否成立 | 可直接进入期刊投稿系统的稿件、图件与附件 |
| 内容、叙事与结构 | 必须完整：题目、摘要、引言、方法、理论、实验叙述、讨论、结论、参考文献齐全；按本文件 v2.1 的叙事与题目标准执行 | 同左，并完成全稿统一编辑与终读 |
| 数学与数据组织 | 定理与证明按 03 完成；完整 Gap Table 与 `[DATA_REQ]` 在 `internal_audit/GAP_TABLE_INTERNAL.md` 与 `EXPERIMENT_DATA_REQUESTS.md`，主文只写假设与一次性的范围边界；数字来自 L1 台账；缺数据用 `\datareq{REQ-XX}{...}` 显式标出 | 无未决 `\datareq`；所有数字与原始记录同源；统计口径锁定并签核 |
| 图件 | **图位占位框 + 完整图注 + 交叉引用**（4 参数 `\figplaceholder{FIG-XX}{width}{caption_spec}{details}` 或规则占位框）；允许草图/待渲染图 | 出版级图件：DPI、MediaBox、字体嵌入、印刷字号、逐页排版检查全部通过 |
| 引用 | 结构完整、无虚构；未完成第三层核验的条目显式标注 `UNVERIFIED` 且不得进入正文 | 三层核验签核（存在性、元数据、主张支持）；`verify_citations.py v2.0 --strict --check-crossref --reference-year <YYYY>` 通过 |
| 实验数据与溯源 | 允许原始数据溯源尚未签核，但须逐项标注待核状态；主动输出 `EXPERIMENT_DATA_REQUESTS.md`；示例/合成/未签核数据**不得**写成实测语态 | 原始数据来源签核（真实实验或可追溯仿真记录）；未测项进入 Limitations |
| 作者与声明 | 作者信息可为占位；作者声明使用条件模板 | 作者顺序、单位、CRediT、基金、利益冲突、数据可用性、GenAI 披露、原创性与一稿一投声明齐全并签核 |
| 允许的占位符 | `\datareq{REQ-XX}{...}`、4 参数 `\figplaceholder{FIG-XX}{width}{caption_spec}{details}` 与规则限定的 `[PLACEHOLDER: ...]`（作者/单位/仓库等），全部登记在占位清单 | **零** `\datareq`、**零** `\figplaceholder`、**零** `[PLACEHOLDER]`；`audit_paper.py v2.1 --strict --mode submit` 通过 |

**Mode A 的硬边界**：占位只替代“尚不存在的材料”，不替代“必须完成的论证”。初稿模式仍禁止编造数字、伪造实验、虚构引用；允许的是把缺口显式标出并转化为可执行的请求。

**切换条件（Mode A → Mode B）**：`EXPERIMENT_DATA_REQUESTS.md` 全部关闭并签核；所有 `\datareq`、`\figplaceholder`、`[PLACEHOLDER]` 清零；图件与引用通过严格门禁；§3.7 的 Mode B 清单逐项打勾。

**本总纲的六份配套文件**

| 文件 | 回答的问题 |
|---|---|
| [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) | 投哪本刊、什么文章类型、多长、什么模板、哪些合规项、图件多少 DPI、GenAI 披露放哪 |
| [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) | 每一节写什么、写多长、按什么顺序写、禁止放什么、信息如何跨节分配 |
| [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) | 符号、假设、定理、证明、Remark 与理论到实践缺口表怎么写 |
| [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) | 实验怎么设计、统计怎么报、消融与案例怎么讲、图表与浮动体怎么排 |
| [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) | 哪些词汇与结构会暴露 AI 写作、如何改写成工程作者声音、阈值是多少 |
| [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) | 从原始材料到投稿包的 7 阶段流程、提示词模板、并行分派与 50 项总门禁 |

---

## 1. 十二条铁律

### 铁律 1 · 单一贡献主线与 Swales CARS

**条文**：一篇论文只有一个核心，**全文所有文字、数据、公式、图、表与引用都必须服务于这个核心**，确保它说得清、立得住：摘要与结论简介这个核心，绪论引出这个核心，前人工作/符号与问题建模铺垫这个核心，方法部分介绍并说明这个核心，实验与测试部分支撑这个核心。理论上不应存在与核心无关的字符，不节外生枝、不说无关的话、不做无必要引申、不放无关的图或表。引言按 Swales CARS 构造（Move 1 确立领域，Move 2 指出缺口，Move 3 占据缺口），Move 2 的缺口必须与 Move 3 的方法、贡献清单和实验问题一一对应。

**操作要求**

1. 在 Stage 1 建立“贡献主线表”：`C1 问题形式化 / C2 方法 / C3 理论 / C4 实证`（无论文时 C3 可省），每条写明指向的节、定理、表或图。
2. **贡献清单（2–5 条，严格仅限本文独有，慎之又慎）**：只写在引言，建议 3–4 条、允许 2–5 条。**必须是本文独有的原创工作才能作为贡献，凡是前人提出的内容一律不得列为本文贡献**（例如整体框架由前人提出而本文仅在该框架内做了若干改进，则绝不能宣称该框架是本文贡献，只能声明本文的具体改进）。贡献的常见合法类别包括六类：① 提出一种新的方法论/工具；② 建立理论体系/进行理论证明；③ 发现新现象；④ 研究或揭示一种新机理；⑤ 对某个事物/问题给出新解释或新视角；⑥ 验证某一套流程/方法的可行性或有效性。措辞必须客观、谨慎、严谨，禁止夸大；一般避免堆积过多符号与数字；对后文章节、定理或定义的交叉引用可选；适当时可简明写出相对具体既有工作的改进方向或已核验的改进幅度，但不得把贡献写成结果表。
3. 缺口句必须可被实验检验。缺口说“现有触发条件与决策价值脱钩”，实验就必须有“触发与价值变化关系”的诊断；否则审稿人会指出实验没有验证缺口。
4. 引言 P7 给 1 句中性范围边界（场景、对手、动作空间、口径；至多 2 句，不写道歉式否定清单），然后给 2–3 句路线图。
5. **零冗余原则**：任何模块、段落、实验、图表或延伸讨论若不能直接服务核心或映射到某条贡献，一律删除（确属复现所需的细节移入附录/补充材料）；任何贡献若没有对应证据，撤回该贡献。
6. **大叙事钩子与漏斗式引言**：引言首段先写系统/任务层的利害（该问题对任务、平台或领域为何重要），不得开门即写算法细节；全节按“宏观领域利害 → 物理/作战瓶颈 → 范式族（按主题归并）→ 结构缺口 → 本文机制与定位 → C1–C4 贡献 → 范围与路线图”逐层收缩（[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §5.2）。
7. **多版本题目工程**：定稿前执行 3–4 轮、8–12 个候选题目，覆盖机制主导、问题-影响主导、应用锚定、短式冒号双段、方法缩写五种原型；按 6 维评分卡（编辑钩子、技术精度、检索词可得性、简洁 10–16 词、零过度承诺、目标刊契合）评分，经淘汰、融合、对齐三步定稿（[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §1）。
8. **五步多智能体对抗式引言实验室**：按 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §5.4 与 [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) 的提示词执行：(A) 并行网络文献检索（近 5 年、Q2+ SCI 高被引为主，Crossref/DOI 核验）→ (B) 大叙事漏斗初稿 → (C) 四视角尖锐批评（处理编辑 “So what?”、控制/理论怀疑者、领域实践者、AI/基准怀疑者）→ (D) 融合迭代 → (E) 叙事严谨性压力测试与题目/摘要/§3/§4/结论对齐。
9. **成对核心取舍（摘要与引言）**：若摘要或引言以某项**实测收益**作头条（如 `p50`/median 步时下降 [measured percentage]），必须在同一语义单元内用半个从句中性给出对应的**实测代价**（如 `p95`/`p99` 上升、峰值 RAM 增加），或不在摘要/引言中宣传该收益。只报收益、隐去已测得的代价会被审稿人视为选择性报告；这与“禁止未测自贬”不冲突——被禁的是未请求的否定与未测清单，实测代价是事实性结果。

**判定标准**：贡献主线表完整；C1–C4 与定理/表/图双向可追溯；引言缺口与实验小节一一对应；全文无“第二主线”；引言漏斗七段齐全；题目评分卡与 5 步实验室迭代记录归档；近 5 年文献占比经 `verify_citations.py v2.0 --reference-year <YYYY>` 检查。

**对应模块**：[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §0.2、§1、§5、§13；[06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) Stage 1、Stage 3、Stage 3b；`tools/verify_citations.py`。

---

### 铁律 2 · 严格的期刊匹配与篇幅纪律

**条文**：动笔前锁定目标期刊与文章类型；文章类型决定篇幅、结构、模板、摘要上限、声明与图件要求。不为某一刊写的稿子不做“格式伪装”后转投。篇幅在写作前按节分配，不在写完后硬删。

**已核验的硬数字（2026-12-28）**

| 期刊 | 文章类型 | 篇幅与费用 |
|---|---|---|
| TAC | Full Paper | 标准 12 页（含作者简介与照片），硬上限 16 页；超过 12 页 $125/页 |
| TAC | Technical Note | 标准 6 页，硬上限 8 页（不含照片与简介）；超过 6 页 $125/页 |
| Automatica | Brief Paper | 严格上限 8 页 |
| Automatica | Regular Paper | 通常约 6–8 印刷页；终排常见上限约 10–12 页（以录用后排版为准） |
| TAES | Regular Paper | ≤10 印刷页免费；超过 10 页约 $200/页；不必要加长在评审中扣分 |
| TNNLS | Regular / Brief / Survey / Comments | 10/15 页（超 10 页 $200/页）、6/9 页、15/21 页、3 页 |
| JGCD | Full-Length / Note / Survey | 约 10,000–12,000 / 2,500–3,500 / 18,000–20,000 words（含摘要、正文、公式、表、图、参考文献；公式密集约 +10%） |
| AST | Regular | 初投无刚性惩罚上限；常规约 10–14 印刷页或 18–26 页稿件（随图表与附录变化） |

**操作要求**

1. 按 [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §10.1 的决策流逐题回答，写下目标刊、文章类型、模板与理由。
2. **按核心紧密度分配篇幅（v2.2）**：论文篇幅是紧缺资源。各节、各段及图表的占位必须与“同核心关联是否紧密”成正比；核心方法、关键机理与主验证优先给足版面。**符号表、参数对照表、超参数表除非目标期刊明确要求（如 JGCD 的 Nomenclature）或符号极多难以在行文消解，否则一般不应在正文独立成表**——少量符号/参数在首次使用处融入正文说明，详尽复现参数移入附录或补充材料。用 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §14 的原型 A/B/C 分配预算时遵守本原则。
3. `cas-dc.cls` 稿件必须注释掉 `\begin{highlights}`（否则单独生成无编号第 1 页）；Elsevier 要求 Highlights 作为独立可编辑文件上传，3–5 条、每条 ≤85 字符（含空格）。
4. 不跨出版商套用政策：Elsevier 的 Highlights、DPI、GenAI 披露位置不适用于 IEEE 或 AIAA。
5. 投稿当天打开目标刊 Guide for Authors 逐条复核；未核验项（影响因子、录用率、CJA/EAAI/TCYB 页数上限、IEEE/AIAA 具体 DPI、各刊盲审模式）不得自行填数。

**判定标准**：目标刊与文章类型有书面理由；正文、图表、附录在预算内（`estimate_length.py` 与编译后页数/字数核对）；模板、Highlights、声明、摘要、关键词与目标刊一致。

**对应模块**：[01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §2–§12；[06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) Stage 1；`tools/estimate_length.py`、`tools/check_highlights.py`。

---

### 铁律 3 · 引言洁净

**条文**：引言只做四件事：说明问题是什么、为什么难、现有方法缺什么、本文做了什么且凭什么可信。引言不是结果章，不是方法附录，也不是文献目录。

**硬性禁入清单**

| 禁止项 | 目标 / 硬阈值 |
|---|---|
| 表格 | **优先 0 张**。含 `\%` 或 `\pm` 统计值的表使 `intro_tables = fail`；任意表（含概念分类表）在 `audit_paper.py` 均报 warn，一般建议移至 Related Work 或正文后续章节 |
| 图片 | **少数情况至多 1 张**（`0` 推荐，`1` 为 `info` 须人工确认，`>1` 为 `fail`）。若使用，仅限**示意性/概念性框图**，不得包含后文章节的具体公式、超参数或详细实验结果图 |
| 行间展示公式 | **0 个**。`audit_paper.py` 检测到任何 display equation 即 `intro_display_equations = fail` |
| 行内符号与公式 | **尽量避免**（`intro_inline_math`：`>3` 处触发 warn）。具体数学符号、变量与方程留到 Problem formulation / Method 集中定义 |
| `\pm` 统计 | 目标 0；`audit_paper` 门禁：>0 warn，>2 fail |
| 百分数 | 目标 ≤2 个；`audit_paper` 门禁：>6 warn（lexicon 指南 ≤2） |
| 详细实验数字 | **避免**在引言堆积算法实验得到的详细数字与结果（放摘要要点或 Results） |
| 引用墙 | 单句 ≥8 个唯一 cite key 为 warn，≥15 为 fail；建议每句 1–3 篇 |
| 超参数 | 不出现（学习率、批大小、集成成员数、分位阈值等），放 Experiments setup 或附录 |
| 头条数字 | 最多 0–2 个，放 P5/P6，并注明指向 Results 的节号 |
| 未定义缩写 | 0；全文首次出现处定义，摘要单独定义一次 |
| 首创/最优/颠覆声明 | 0；“The first”“state-of-the-art”等除非有可核查的对应定义与证据 |

**字数额度**：900–1,400 words（Brief Paper / Technical Note 压到 600–900）。`audit_paper.py` 默认：<900 或 >1,500 报警，>1,800 判失败。

**结构要求**：按 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §5.2 的漏斗式七段蓝图（宏观领域利害 → 物理/作战瓶颈 → 范式族综述 → 结构缺口 → 本文机制与定位 → C1–C5 贡献 → 范围与路线图）；首段必须是抓住编辑与广泛读者的大叙事钩子。章节分工遵循“**绪论 → 研究基础（Problem formulation）→ 方法（Method）**”：绪论尽量不放表格、符号、公式及大量实验细节数字，插图最多 1 张且须为不含后文细节的示意图；若 Related Work 独立成节，概念分类表移到 Related Work。

**判定标准**：`audit_paper.py --strict` 退出码 0，且 Introduction Compliance Gate 全部项通过；人工确认无结果倾倒、无“第一”声明、缺口与方法对应。

**对应模块**：[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §5；[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §6.1；`tools/audit_paper.py`；[examples/before_after_playbook.md](examples/before_after_playbook.md) 例 2。

---

### 铁律 4 · 章节分工、记号与假设位置

**条文**：严格区分**绪论 → 研究基础（Problem formulation）→ 方法（Method）**三章职责。`Problem formulation` 主要介绍**非本文提出**的理论基础、问题建模、研究基础与符号说明；**一般不把假设单独拆成独立小节（如 `\subsection{Assumptions}`）去强调**，而是在建模行文或方法/分析章节中需要引用时自然说明。一个符号只表达一个含义，首次使用前定义；记号、量纲、坐标、单位约定在全文、图、表、算法、附录中一致。

**操作要求**

1. 建立符号台账（[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §1.5 模板）：符号、含义、类型/维数、单位、首次出现节、LaTeX 宏。检查高风险冲突：`K`、`N`、`T`、`\gamma`、`\beta`、`\epsilon`、`\delta`、`d`、`p`、`M`、`Q`、`V`、`t` 与 `\tau`、`\pi`。
2. 显式写出空间与维数：`\mathbb{R}^n`、`\mathcal{L}_2`；转置用 `\top`，不用 `'`；向量/矩阵粗体约定全文统一。
3. SI 单位正体并与数值用不换行空格连接：`300~\mathrm{s}`、`0.2~\mathrm{s}`、`5~\mathrm{m/s}`；不用斜体单位。
4. 展示公式是句子成分：后接 `where` 时行末用逗号，句末用句号；公式前不加冒号；只对后文实际引用的公式编号。
5. 句中使用 `Fig.~1`、`Table~I`，句首写 `Figure~1`、`Table~I`，全文一致。
6. JGCD 稿件：Nomenclature 放在 Abstract 与 Introduction 之间，只列符号与 SI 单位，**不含缩写**，按大写正体 → 大写希腊 → 小写正体 → 小写希腊 → 数字与特殊符号排序；缩写只在正文首次出现处定义。公式全稿顺序编号 `Eq. (1)`，不用按节编号。
7. 假设 3–6 条为宜；**一般不在 `Problem formulation` 内单独设立 `Assumptions` 小节强调**，而是自然融入建模说明或紧邻方法/理论章节中引用它的陈述前给出（内部编号与依赖检查仍在 `internal_audit/` 维护）。每条假设须可检验、有工程依据且被实际调用，不在证明中临时追加假设。

**判定标准**：符号台账与正文一致；无符号重载；所有符号首次使用前定义；假设编号连续且每条至少被一个定理引用；`check_tex_hygiene.py --strict` 无标签/引用问题；人工抽查公式标点与单位。

**对应模块**：[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §1–§3；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §7；[01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §3.1；[examples/before_after_playbook.md](examples/before_after_playbook.md) 例 4。

---

### 铁律 5 · 自包含定理与诚实的理论到实践缺口

**条文**：定理陈述只包含前提、对象、量化范围与结论。辩护性括号、文献比较、实现说明全部移到紧随其后的 `Remark`。理论假设与代码实现之间的每一条差距，必须进入 Assumption-vs-Implementation Gap Table，并按其级别决定论文能声称什么。**完整 Gap Table（`G1–G14`）与 `[DATA_REQ]` 归入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md` 与 `EXPERIMENT_DATA_REQUESTS.md`，不放入 §3 Method 正文**；主文正文干净陈述假设，范围边界在 Limitations 一次性给出（或按需的紧凑附录），Method 末尾仅保留 2–3 句中性的 `Scope of analysis` 指针。

**操作要求**

1. 定理结构：`Assumption`（编号）→ 可选 `Lemma` → `Theorem`（自包含）→ `Proof`（正文短证明或附录完整证明 + 正文证明思路）→ `Remark`（技术含义、与已有结果关系、边界；不引入新断言）。
2. 量词顺序正确（`\forall` 与 `\exists` 不混）；逐点界与一致界区分；高概率界写清随机性来源与同时性。
3. 极限与期望交换、收敛性、算子正则性必须写出所需条件；禁止用“显然”“类似可证”“由收敛性可知”跳过关键步骤。
4. 逐条填写 [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §5.3 的缺口表 `G1–G14`，写入内部审计文件 `internal_audit/GAP_TABLE_INTERNAL.md`；级别分 `E`（精确成立）、`A`（近似可量化）、`V`（实现中不成立或未验证）、`U`（not measured）。每条写清影响与论文表述义务；`[DATA_REQ]` 项同步登记到 `EXPERIMENT_DATA_REQUESTS.md`。完整表不放进 §3 Method 正文；若投稿方明确要求，可在 Limitations 之后放经 Coordinator 批准的紧凑附录删节版。
5. 没有 Lyapunov 函数、闭环稳定性或收敛速率证明时，正文不得出现 `Lyapunov stable`、`closed-loop stability`、`guaranteed convergence`、`guaranteed safety`、`global optimality` 等表述。
6. 实验与理论的关系只能写 “consistent with the qualitative predictions of Theorem X”；不得写 “validate the theorem”“verify the bound”。实验不能验证全称概率命题。
7. 在方法末尾只写 2–3 句中性的 `Scope of analysis` 指针（模板见 [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §5.6）：说明定理成立的条件范围与实证对应，完整边界一次性放入 Limitations（或经批准的紧凑附录）。不写道歉清单、不重复 Gap Table 内容、不在 Method 罗列未测项。
8. **定理非平凡性（Theorem Non-Triviality）**：绝不强推恒真定理——若假设已经重述结论（删去前提只剩一个三角不等式、或把门控强制的 `m` 拍间距写成 `\ge m\Delta t` 这类定义/计数换算），降级为 `Remark` 或 `Design Guideline`（或删除），且每个列在定理头的 Assumption/Lemma 必须在证明中被实际调用（三项测试见 [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §4.7）。

**判定标准**：[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §7 的 12 点审查清单全部为“是”；每条定理有对应假设与证明位置；通过 03 §4.7 的依赖调用、恒真性与定义域匹配三项测试；缺口表覆盖全部适用 G 项且存放于 `internal_audit/GAP_TABLE_INTERNAL.md`（**不在 Method 正文**）；Method 末尾仅有 2–3 句中性 `Scope of analysis`；无未证明的稳定性/最优性/普适性措辞；摘要与结论不比定理更强。

**对应模块**：[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §4、§4.7、§5、§5.6、§7；[examples/before_after_playbook.md](examples/before_after_playbook.md) 例 5、例 11；[examples/rebuttal_letter_template.md](examples/rebuttal_letter_template.md)。

---

### 铁律 6 · 公平实验对照与 `rliable` 统计诚实

**条文**：禁止只报点估计；禁止在区间重叠或检验不足时声称分离；基线必须在交互预算、调参预算、查询比例、网络规模与评估协议上公平；分布性指标按 `rliable` 口径报告。

**操作要求**

1. 每个主要指标报告 `mean ± 95% CI`、种子数 `n`、区间方法（Student `t`、bootstrap 或分层 bootstrap）与离散度。
2. 种子：写明训练种子还是评估种子、种子列表或生成规则。5–10 个种子必须写明检验功效限制；不得把评估回合当作训练重复。
3. 基线公平：匹配环境交互步数、策略查询次数、PPO 更新次数与调参预算；提前截断的基线用 `\approx 60.5\mathrm{M}` 这类写法标记并在脚注说明截断准则；训练预算与部署预算分开报告。
4. 置信区间重叠时按 [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §2.6 措辞：报告差值 CI 与预定义检验；不得把“未显著”写成“无差异”“等价”“性能相当”；不得写“接近显著”“趋势表明更优”。
5. 分布性报告至少包含以下之一：IQM、最优性差距、性能剖面（CDF）、改进概率；使用分层 bootstrap 95% CI，并写明运行数与分层。
6. 多重比较先校正（Holm、Bonferroni 或明确 FDR）再措辞；报告效应量与差值 CI；不挑选显著结果。
7. 有界指标（胜率、成功率）的区间在未裁剪尺度上计算；显示时裁剪必须在表注写明并同时给出原始上下界；不得用裁剪后的区间做检验。
8. 消融一次只改一个因素；匹配查询比例、训练步数、网络规模与评估协议；阈值类变体在独立校准集上重新校准；报告全部变体；区分“冻结策略/冻结 Q 的诊断”与“重新训练的消融”。
9. 案例研究预先定义选择规则，标注种子、回合、面板来源；只写“illustrates / is consistent with / shows one possible behavior”，不得写“proves”“demonstrates that the method always”。

**判定标准**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §6 的 15 点清单第 1–12 项全部通过；所有主结果含区间与样本量；重叠处无“显著优于/等价”措辞；消融预算匹配已记录；案例图注含种子与“仅示例”。

**对应模块**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §1–§3、§6；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §9；`tools/stats_check.py`；[examples/before_after_playbook.md](examples/before_after_playbook.md) 例 7、例 8、例 9。

---

### 铁律 7 · 计算与查询核算诚实

**条文**：策略查询次数减少不等于计算量减少。任何“计算节省”“实时性”“机载可部署”的声明必须有对应测量；没有测量就不声明。

**操作要求**

1. 区分三层声明：决策采样（查询比例 `\rho_q`、平均保持长度、策略前向次数）、模型前向（每步策略/编码器/Q 集成前向次数与 FLOPs）、端到端（墙钟、吞吐、推理延迟、GPU 小时、能耗）。
2. 训练与部署分开报告：环境步数、策略查询次数、PPO 更新次数、Q 更新次数、墙钟、GPU 小时、硬件；总训练成本乘以种子数与调参运行数。
3. 推理延迟测 `p50`、`p95`、`p99`，批量大小为 1，预热并丢弃前若干次，同步计时（如 `torch.cuda.synchronize()`），写明硬件、驱动、线程、精度；实时性声明以 `p95`/`p99` 为准。
4. 不得写“computation reduced by X%”除非测了端到端；不得写“onboard real-time”“机载可部署”除非在目标嵌入式硬件与任务周期下测量；不得写“Q 集成开销可忽略”除非报告前向延迟、FLOPs 与显存。
5. 用 Amdahl 上限说明为何查询比例降低 `K` 倍不能推出端到端加速 `K` 倍（[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §4.1.3）。

**判定标准**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §4.1.4 的审查表逐条通过；正文、表注、摘要三处口径一致；未测项写入 Limitations。

**对应模块**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §4；[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §5.5 计算节省句式；[06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) 总门禁第 38 项。

---

### 铁律 8 · 简洁的两段式结论

**条文**：结论恰好两段，目标 200–300 words。第一段写做了什么、怎么做的与定性主结论；第二段写根本局限与对应的未来工作。结论不引入新数字、新引文、新定理复述。

**操作要求**

1. 第 1 段（约 100–160 words）：问题一句 + 方法名与核心机制一句 + 定性主结论（至多 1 个带 CI 的数字）。时态按 [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §3.3：本文做了什么用过去时，结论与限制用现在时。
2. 第 2 段（约 80–140 words）：1–2 条根本局限（机制层面，不是参数清单）+ 2–3 条与局限一一对应的未来工作。
3. 明确不放：多段数据倾倒、全部指标复述、逐定理复述假设、贡献清单再列、“首次/新颖”自夸、结果小节未出现的新数字、新引文、六条以上未来工作、空洞结尾（“paves the way for”“has great potential”）、学习率等参数细节。
4. 与摘要不逐字重复（8 词以上连续片段需检查）；与 Discussion 的局限不照抄同一句。

**判定标准**：目标 200–300 words、恰好 2 段；`audit_paper.py` 结论门禁通过：180–350 词为最佳区间，>400 warn，>550 fail；段落数 2–3 为佳；`%` 与 `\pm` 合计 >6 warn、>12 fail；`---` 为 0。人工确认无新数字、无新引文、无贡献复读。

**对应模块**：[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §11；[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §3.3、§4H；`tools/audit_paper.py`；[examples/before_after_playbook.md](examples/before_after_playbook.md) 例 10。

---

### 铁律 9 · 平实的航空航天/控制工程语言与零 AI 结构指纹

**条文**：以具体工程对象作主语，以数值、条件、公式与引用支撑判断。两层 AI 指纹都要清除：词汇层的超额风格词，以及结构层的句法模板、防御性免责声明、文学隐喻、跨节复制与语域接缝。去 AI 味靠重写论证，不靠同义词替换。

**操作要求**

1. **词汇层**：对 [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §1.1、§15.1 的已核验超额词（如 delve、underscore、showcase、intricate、pivotal、testament、meticulous、tapestry、highlight、foster、garner、surpass、encompass、comprehensive、crucial、realm、landscape、bolster、elevate）逐条处理：删掉，或换成具体技术动词与数字。不要换成另一批同义词反复出现。
2. **结构层八大指纹家族**（[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §2）：
   - 家族 1 成对 `---...---` 插入语：Abstract / Introduction / Conclusions 为 0，全篇 ≤4；成对出现即 fail。
   - 家族 2 否定平行与伪强调句（`not X, but Y`、`What ... is ...`、`not merely`、`not a heuristic`）：前三节为 0，全篇 ≤1 且语义真实。
   - 家族 3 三元组过载：每段至多 1 个有事实依据的三元列表；同句不得出现两个三元组；`First/Second/Third` 只用于真实顺序或贡献列表。
   - 家族 4 防御性免责声明与嵌套括号（`without claiming`、`we make no claim`、`claim neither ... nor`、`no ... metric is claimed`、`strictly qualitative`、`should not be read as`）：前三节为 0；同一限制只集中写一次（Assumption / Limitations）。
   - 家族 5 文学隐喻与推销措辞（three-rung ladder、absorbing blind spots、hard brake、ribbon、arbitrates、echoing、revolutionize、seamless、holistic、synergy、paradigm shift 等）：前三节 high/medium 为 0；换回领域对象与操作。
   - 家族 6 段末单调套句与双层情态对冲（`suggests/appears + may/might/could potentially`）：每句至多 1 个情态词；连续 3 段不得同一收束模式；`Overall, / Notably, / Taken together,` 不连续开头。
   - 家族 7 跨节逐字复制：章节对 8 词 shingle 重叠率 ≤8%（技术名白名单除外）；不得有 >12 词连续相同句；改写后的同一母题/限制在 Abstract、Introduction、Method、§4、Conclusions 中正式陈述 <4 次（§6.7 跨节母题重复规则）。
   - 家族 8 语域与格式接缝：统一折行（80–100 列）；`---` 与 `\emph{}` 密度相邻章节差 ≤2.0/千词；`\emph{}` 每千词 ≤2.5（Abstract 0；Intro/Conclusions ≤2.0；豁免 `et al.`、`i.e.`、`e.g.`、`vs.`、`cf.`）；不得有 >1,000 字符的单行巨段；不得残留 `% <--`、`TODO`、`FIXME`、中文注释、孤立字符行、图注 `(a),`。
3. **句子节奏**：全文平均句长 10–32 words，最长句软上限 65 words（`audit_paper.py v2.1` 对 Abstract / Introduction / Conclusions 中 >65 词报 warn，其余章节按 `general` 风格指标参考）；Abstract / Introduction / Conclusions 中任何 >80 词的句子为 fail；长短句交替；禁止连续 3 句超过 40 words。
4. **度量优先**：“显著提升/有效降低”改为“指标 + 数值 + 区间/种子数/基线”；没有数字的强调删掉。
5. **合规边界**：去 AI 风格不是掩盖 AI 使用；按铁律 12 如实披露。
6. **最小防御原则（Minimal Defensiveness）与成对核心取舍**：全文“防御性表述能少则少”——陈述方法/数据**做了什么**与**适用范围**，不写道歉清单。**摘要**只写：问题 → 方法 → 正面/事实性关键结果 → 核心适用范围；**禁止**在摘要中主动写入未做/未测/未证事项（反例：`leaving global Lyapunov stability open`、`STM32 timing unmeasured`、`no compute savings claimed`、`without claiming...`、末句硬塞 `[PLACEHOLDER: repository URL]`）。**成对核心取舍规则（Paired Core Tradeoff Rule）**：若摘要强调某项**实测收益**（如 `p50` 延迟下降 [measured percentage]），必须在同一句中用半个从句中性给出对应的**实测代价**（如 `p95` 上升至 [tail latency] ms、峰值 RAM [peak memory]），或不在摘要中宣传该延迟收益。实测代价是事实性结果，允许出现在摘要且不计入防御性表述；被禁的是未请求的否定、未测清单与单边报喜。科学诚实不变：未证明的稳定性、未测量的实时性不得声称；未证/未测边界只在 **Limitations**（或经批准的紧凑附录；完整缺口见 `internal_audit/GAP_TABLE_INTERNAL.md`）**一次性**写出中性、非道歉的陈述；主正文（排除 Abstract、Conclusions、Appendix、Limitations/Conclusions 小节与 `\datareq`/`\figplaceholder` 框）防御性词项合计 <8 次（`audit_paper.py v2.1` 达到 8 次报 warn，不单独 fail）。同一限制不得跨节复读（[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §2；[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §2 家族 4、§6.6、§6.7）。

**判定标准**：`python tools/audit_paper.py <tex> --strict` 退出码 0；默认阈值下总 AI 指纹分 <45（≥45 为 fail，≥27 为 warn；评级带 Clean <10、Low <25、Medium <45、High ≤70、Critical >70），任一分节 >70 为 fail；无 high 级 finding；上述八家族阈值全部满足；`audit_paper.py v2.1` 的 Abstract Defensiveness Check 通过（[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §6.6，允许中性的成对实测取舍）；主正文（排除 Abstract、Conclusions、Appendix、Limitations 与 `\datareq` 框）防御性词项 <8 次（≥8 warn，不单独 fail）；`max_sentence_words` 门禁通过（Abstract / Introduction / Conclusions 中 >65 warn、>80 fail）；跨节母题重复 <4 次（§6.7，自动 4-gram 检测的 4 节 info / ≥5 节 warn 为辅助信号）。

**对应模块**：[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §2、§3、§4、§6；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §15；`tools/audit_paper.py`、`tools/ai_lexicon.json`；[examples/before_after_playbook.md](examples/before_after_playbook.md)。

---

### 铁律 10 · 单一作者声音一致性

**条文**：全稿（摘要、引言、方法、结果、结论、附录、Cover Letter）必须像同一位作者在同一时间写成。术语、时态、记号、方法名、缩写策略、句长分布、强调密度、折行宽度与图表引用格式统一；不得出现重写段与旧段之间的语域接缝。

**操作要求**

1. 维护一张术语唯一化表（示例见 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §15.5）：每个概念只用一个英文词，如 query / hold (persist) / gate / composite policy / query-hold gap / audit query / deployment；禁止 sample-resample、repeat-skip-reuse、trigger-switch-scheduler 等同义混用。
2. 时态按 [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §3.3 的矩阵；同一小节内不在现在时、过去时、现在完成时之间来回跳。
3. 全稿统一：`Fig.~` 与 `Figure~` 分工、`\emph{}` 密度、`---` 预算、`\%` 写法、单位正体与 `~`、美式/英式拼写、缩写首用规则、方法名全称与简称。
4. 多智能体并行起草后，必须由唯一一名统一编辑做一次全稿语域归一化（见 §3）；协调者之外的智能体不得各自“顺手统一风格”。
5. 审稿回复中的辩护留在回复信；不得把 rebuttal 语气、括号式反驳或 `% reviewer 2` 类痕迹贴进正文与附录。

**判定标准**：`audit_paper.py --strict` 的 Seam Discontinuity、Cross-Section Duplicate Phrases、Comment Hygiene 门禁通过；术语表抽查无混用；人工通读相邻章节无句长、强调与折行突变。

**对应模块**：[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §3、§5；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §13、§15.5；本文件 §3；[examples/rebuttal_letter_template.md](examples/rebuttal_letter_template.md)；`tools/audit_paper.py`。

---

### 铁律 11 · 图表、浮动体工艺与出版商 DPI、AI 图禁令

**条文**：图件优先矢量，位图满足出版商分辨率；表格用三线表；图注与表注自包含；浮动体不得制造空白页、堆积、编号乱序或越过结论的孤儿图。禁止使用生成式 AI 生成或修改科学图件、数据可视化与代码输出图。

**操作要求**

1. **图件**：优先 PDF/EPS 矢量；Elsevier 位图下限：线图 ≥1000 dpi、组合图 ≥500 dpi、半色调/照片 ≥300 dpi；印刷宽度 90 mm（单栏）/140 mm（1.5 栏）/190 mm（双栏）；印刷尺寸下无衬线字体 6–8 pt（本工具箱按 ≥7–8 pt 设置，见 [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §0 规则 11）；线宽 0.5–1.0 pt；使用 Okabe-Ito 色盲友好配色（`#E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7 #000000 #999999`）；误差带含义写进图注；每个图可由脚本从原始数据重新生成。
2. **GenAI 图禁令**：Elsevier 明确禁止将生成式 AI 用于科学图件、数据可视化与代码输出图；不得生成或修饰伪数据图、轨迹、仿真截图；示意图若用工具辅助，作者须逐项核对结构、符号、箭头与数值，并按政策披露。
3. **表格**：`booktabs` 三线表（`\toprule`、`\midrule`、`\bottomrule`），禁止竖线与 `\hline`；单位写在表头；同列小数位一致；缺失值写 `--`，不适用写 `n/a` 并解释；加粗只用于有统计依据的差异并在表注说明；列数不宜超过 8 列。
4. **浮动体与正文引用解读**：`figure*`/`table*` 用 `[tbp]`，宽度用 `0.9\textwidth`；单栏用 `\columnwidth`；`\dblfloatpagefraction` 保持类默认 `0.95`，`\floatpagefraction` 保持 `0.90`；不得为“让图早出现”而下调；图块紧跟首次引用段落；编号按首次引用顺序。**全文所有图片和表格都必须在正文中显式引用（`\ref{...}`），并在必要时解释其目的、含义或主要结论**（说明它如何组织数据呈现，或帮助读者理解过程、原理与效果），严禁孤立摆放或仅作括号掠过式引用；不得出现空白浮动页、尾部堆积、孤儿图越过 Conclusions；具体参数与四类陷阱见 [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §5.3。
5. 图注 2–4 句，先说明画的是什么，再说明数据流/误差带/种子数，最后指向对应小节；子图标注 `(a) Label` 不加多余逗号。

**判定标准**：`check_tex_hygiene.py --strict` 退出码 0（Graphics Inventory 无缺图、**无未引用图/表标签**、Findings 无 critical/high、PDF Page Scan 无 <200 词且无节标题的浮动页）；人工复核每个图/表在正文均有对应的目的或解读说明；逐页检查无空白浮动页、无孤儿图、编号连续；图件分辨率、宽度、字体、配色与图注人工核对通过；`examples/journal_checklists_printable.md` 相应条目全部打勾。

**对应模块**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §5、§6；[01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §7、§11.4；[examples/latex_blocks.tex](examples/latex_blocks.tex)、[examples/pub_style_matplotlib.py](examples/pub_style_matplotlib.py)；`tools/check_tex_hygiene.py`。

---

### 铁律 12 · 完整可复现性与出版商合规的 GenAI 披露

**条文**：稿件附带可复现包，所有报告数字可回溯到原始结果与脚本；所有引用经三层核验；按目标出版商规定的位置与格式如实披露生成式 AI 使用。作者对内容、引用、数据与图片承担全部责任。

**操作要求**

1. **复现包**（[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §4.2）：代码仓库与许可证、提交哈希、依赖与环境版本、硬件、种子列表与确定性设置、完整超参数表与搜索范围、一键训练/评估/统计/绘图命令、原始与处理后结果、统计脚本（固定随机种子）、绘图脚本、评估协议、计算核算；README 至少包含环境安装、单种子训练命令与预计时间、全种子运行、评估与生成图表命令、预期输出与数值校验、硬件要求与已知限制、数据可用性、随机种子与确定性说明。
2. **引用三层核验**（[editorial_visual_citation_standards.md](research_notes/editorial_visual_citation_standards.md) §4）：第一层存在性（DOI 解析或 Crossref、arXiv、出版社页面，匹配标题/作者/年份）；第二层元数据准确性（独立标题检索、作者/会议/卷页一致，排除预印本与正式版重复、作者字段损坏）；第三层主张支持（读摘要或全文，确认该文献确实支持该句主张）。不得用 AI 自检替代确定性核验。
3. **GenAI 披露位置**：
   - Elsevier（AST、CJA、Automatica、EAAI）：仅允许提升可读性与语言表达并有作者监督；不得列为作者；不得生成或修改科学图表、数据可视化、代码输出；超出基础拼写/语法检查时必须在 **References 之前** 披露。
   - IEEE（TAES、TAC、TNNLS、TCYB）：在 **Acknowledgments** 内披露 AI 系统名称与版本、受影响章节及参与程度（文本/图/图像/代码）；基础拼写/语法检查通常豁免但仍建议披露；AI 不得列为作者。
   - AIAA（JGCD）：按 AIAA 说明透明披露；作者对准确性、完整性、引用与避免抄袭负全部责任。
4. 使用 [examples/ai_use_log_template.md](examples/ai_use_log_template.md) 记录每次使用；披露内容从日志生成，不凭记忆填写。
5. 引用完整性：未定义引用 0、重复 bib key 0、缺失必需字段 0、未使用条目清理；不编造参考文献、数据或实验细节。
6. **模式化数据请求与签核**：Mode A（`Draft-Ready`）必须生成 `EXPERIMENT_DATA_REQUESTS.md`，逐项列出缺失数字的指标、分母、单位、所需工况、优先级与负责人，并在正文用 `\datareq{REQ-XX}{...}` 指向；Mode B（`Submission-Ready`）要求原始数据来源签核、三层引用签核、全部 `\datareq`/`\figplaceholder`/`[PLACEHOLDER]` 清零（见 §0.1）。

**判定标准**：`verify_citations.py --strict --check-crossref` 退出码 0（未定义引用、重复 key、high issues 均为 0）；`check_tex_hygiene.py --strict` 的 Citations & BibTeX 无问题；复现包清单逐项可访问或说明匿名；GenAI 披露位置与内容与目标出版商一致；AI 使用日志与披露一致。

**对应模块**：[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §4.2–§4.3；[01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §6、§8、§12；[examples/cover_letter_and_highlights_template.md](examples/cover_letter_and_highlights_template.md)、[examples/ai_use_log_template.md](examples/ai_use_log_template.md)；`tools/verify_citations.py`。

---

## 2. 红线速查与阻断工具

| # | 铁律 | 一票否决信号 | 阻断方式 |
|---:|---|---|---|
| 1 | 单一贡献主线 | 贡献无对应定理/实验；实验无对应贡献；出现第二主线 | 人工主线表签核；Stage 1 门禁 |
| 2 | 期刊匹配与篇幅 | 文章类型与贡献类型错配；超硬上限；Highlights 留在正文 | `estimate_length.py`；`check_highlights.py --strict`；编译页数 |
| 3 | 引言洁净 | 引言出现行间公式、数值结果表、>2 个 `±`、引用墙、超参数 | `audit_paper.py --strict`：`intro_display_equations`、`intro_tables`、`intro_pm`、`intro_citation_walls` |
| 4 | 记号与假设 | 一符多义；未定义先用；假设藏在证明里；单位斜体 | 符号台账；`check_tex_hygiene.py --strict`；人工 03 §1–§3 |
| 5 | 定理与缺口 | 定理内有辩护括号；未证却写 stability/guarantee；恒真/平凡定理；Gap Table 缺失或错放进 Method 正文；Method 末尾写道歉式 Scope | 人工 03 §4.7 三项测试与 §7 清单；`audit_paper.py v2.1 --strict` 防御声明与 AI 门禁 |
| 6 | 实验与统计 | 只有点估计；CI 重叠仍称“显著优于/等价”；用 transition 当独立样本 | 04 §6 清单；`stats_check.py`；Stage 4 门禁 |
| 7 | 计算核算 | 由查询比例推算端到端加速；未测却写 onboard real-time | 04 §4.1.4 审查表 |
| 8 | 结论 | 多段数据倾倒、新引文、新数字、贡献复读 | `audit_paper.py --strict`：`concl_word_count`、`concl_paragraphs`、`concl_numeric` |
| 9 | 语言与 AI 指纹 | AI 总分 ≥45；成对 `---`；`not X, but Y`；防御声明；文学隐喻；摘要主动列举未做/未测事项或塞入占位链接；只报实测收益不提成对代价；主正文防御词 ≥8；Abstract/Intro/Conclusions 出现 >80 词长句；同一母题跨节陈述 ≥4 次 | `audit_paper.py v2.1 --strict` 退出码 0；Abstract Defensiveness Check；主正文防御词预算；`max_sentence_words`；母题重复（人工复核） |
| 10 | 单一声音 | 相邻章节 `---`/`\emph{}` 密度突变；>12 词跨节复制；中文/编辑注释残留 | `audit_paper.py --strict`：`seam_alerts`、`duplicate_phrases`、`cjk_comments`、`editing_comments` |
| 11 | 图表与浮动体 | 空白浮动页；孤儿图；缺图；位图低于 DPI；缺图注；GenAI 科学图；Mode B 残留 `\figplaceholder` | `check_tex_hygiene.py --strict`；逐页 PDF 检查 |
| 12 | 复现与披露 | 未定义引用/重复 key；引用不支持句意；披露位置错误；未记录 AI 使用；Mode B 残留 `\datareq`/`[PLACEHOLDER]` 或合成数据被写成实测 | `verify_citations.py v2.0 --strict --check-crossref`；人工第三层核验；`audit_paper.py v2.1 --strict` 模式门禁 |

**模式门禁（Two-Mode Gate）**：Mode A 允许 `\datareq`/`\figplaceholder` 与规则限定的 `[PLACEHOLDER]`，但要求占位清单完整、数据请求已生成、禁止把示例/合成数据写成实测；Mode B 要求上述占位全部清零且签核齐全。两模式不得混用判定标准（§0.1）。

---

## 3. 治理规则：协调智能体如何并行分派而不产生接缝

本节适用于一个协调智能体（Coordinator）带多个子智能体（Section Drafter、Auditor、Unifier）的协作，也适用于单人按同样顺序工作。核心问题只有两个：**谁能写哪个文件**，以及**什么在写作前必须锁定**。

### 3.1 角色与写权限

| 角色 | 职责 | 写权限 | 禁止 |
|---|---|---|---|
| Coordinator（协调者） | 选刊与骨架锁定、任务分派、合并、最终签字、对用户负责 | 锁定件、`paper.tex` 集成、最终提交包 | 不把未核验的 Worker 输出直接并入正文 |
| Main-Draft Writer / Section Drafter（主稿撰写者 / 分节起草者） | 按契约起草指定章节或小节，返回暂存稿与交接单；**只接收允许主张边界**，撰写建设性、自信的工程散文 | 仅自己的暂存文件（如 `drafts/sec_intro.tex`） | 不直接改 `paper.tex`；不改他人文件；不新增或修改数字与引用；不把内部审计清单、逐条缺口或自贬式括号写入 Method / 摘要 |
| Compliance/Fact-Check Auditor（合规与事实核查审计者） | 对照 00/03/05 与外部评审核查稿件；输出**允许主张边界 + 内部风险日志**；维护内部 Gap Table 与数据请求 | 只读正文；写 `reports/compliance_audit.md`、`internal_audit/GAP_TABLE_INTERNAL.md`；更新 `EXPERIMENT_DATA_REQUESTS.md` | 不写正文；不把内部风险日志、逐条缺口或 `unavailable/unrecorded/unresolved` 清单直接交给 Writer 写进 Method |
| Theory Auditor（理论审计） | 按 03 §4.7、§7 审查符号、假设、定理、证明、非平凡性与缺口表 | 只读正文；写 `reports/theory_audit.md` | 不改稿；不替作者补证明 |
| Stats/Figure Auditor（统计与图表审计） | 按 04 §6 核对 CI、公平性、消融、图表与浮动体 | 只读；写 `reports/stats_audit.md` | 不重算后悄悄替换数字；不生成科学图 |
| Citation Auditor（引用审计） | 运行 `verify_citations.py`，人工完成第三层主张支持核验 | 只读；写 `reports/citation_audit.md` | 不凭印象补文献；不用 AI 自检代替 Crossref/原文 |
| Style Unifier（统一编辑） | 唯一有权做全稿语域、术语、格式归一化的人 | 合并后的正文（在 Coordinator 授权后） | 不改科学内容、数字、公式、引用；不做同义词替换式“去 AI 味” |
| Coordinator 之外的任何角色 | 只读与报告 | 各自报告文件 | 不得写 `paper.tex`，不得并行写同一文件 |

**单一写者原则**：任何一个文件在同一时刻只有一个写入者。并行阶段写不同暂存文件；合并阶段只有 Coordinator（或 Coordinator 指定的唯一 Style Unifier）写正文。

**审计与写作解耦规则（v2.1）**：

1. **Compliance/Fact-Check Auditor 只输出两类产物**：(a) **允许主张边界（allowed-claim boundaries）**——逐条写明每项定理/实验可发布的最强措辞与禁止外推项，可直接放进 Writer 的任务契约；(b) **内部风险日志（internal risk log）**——全部缺口、`unavailable / unrecorded / unresolved / pending` 项、Gap Table 行（`G1–G14`）与 `[DATA_REQ]`，写入 `reports/compliance_audit.md`、`internal_audit/GAP_TABLE_INTERNAL.md` 与 `EXPERIMENT_DATA_REQUESTS.md`，供 Coordinator、审计者与作者使用。
2. **Main-Draft Writer 只接收允许主张边界**（加措辞禁令与数字 ID），**不接收内部风险日志与 Gap Table 清单**；不得把审计清单、逐条缺口、未测项列表或道歉式括号倒进 Method 或摘要。
3. **两种声音分开**：审计报告可以逐条列缺口；论文正文写建设性、自信的工程散文——先写“做了什么 + 在什么条件下成立”，范围边界在 Limitations（或经批准的紧凑附录）写一次，Method 末尾仅 2–3 句中性 `Scope of analysis` 指针。
4. **传递契约**：Coordinator 在分派给 Writer 的任务契约中只粘贴允许主张边界；内部风险日志留在审计文件，是否进入论文由 Coordinator 按 03 §5.6 决定（仅限 Limitations 或经批准的紧凑附录）。

### 3.2 五份锁定件（Single Source of Truth）

在并行起草开始前，Coordinator 必须先完成并冻结以下五份锁定件。子智能体只能读，不能改；需要修改时向 Coordinator 提申请，由 Coordinator 更新版本号并通知所有相关方。

| 锁定件 | 内容 | 依据 |
|---|---|---|
| L1 证据与数字台账 | 每个数字的 ID、原始值、单位、种子数、CI 方法、裁剪前后边界、来源文件；每个 `UNKNOWN` 的清单；由缺口生成的 `EXPERIMENT_DATA_REQUESTS.md` | [examples/evidence_inventory_template.md](examples/evidence_inventory_template.md)；[06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) Stage 0 |
| L2 期刊与骨架 | 目标刊、文章类型、页/词预算、各节词数、图表清单与编号、模板与合规项；题目工程候选与评分记录 | [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md)；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §1、§14 |
| L3 贡献主线与信息归属 | C1–C4 到节/定理/图表的映射；每条信息的主位（`●`）与指针（`○`），按 02 §13.2 矩阵 | [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §13 |
| L4 符号、假设与定理架构 | 符号台账、粗体与转置约定、Assumption 列表、定理依赖 DAG（含 03 §4.7 非平凡性/调用/域匹配三项测试记录）、证明位置、内部 Gap Table 初稿（`internal_audit/GAP_TABLE_INTERNAL.md`，不进入正文）、术语唯一化表；假设/定理登记必须含 `\label` 与定义文件两列 | [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §1.5、§2.2、§2.4、§4.7、§5.3 |
| L5 风格配置 | 折行宽度（80–100 列）、美式/英式拼写、`Fig.~/Figure~` 规则、`\emph{}` 与 `---` 预算、方法名全称与简称、时态矩阵、禁用词与豁免表 | [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §3、§6；[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §15 |

**没有 L1–L5，不启动并行起草。** 缺 L1 时子智能体会被迫编造数字；缺 L3 时两节会重复同一事实；缺 L4 时符号会冲突；缺 L5 时必然出现语域接缝。

### 3.3 并行分派与文件所有权

1. **分派单位是“文件 + 节 + 词数 + 契约”**，不是“你写一下方法部分”。每个任务必须写清：读取哪些锁定件、写入哪个暂存文件、词数预算、必须包含的要素、禁止出现的内容、引用的数字 ID、允许新增的符号（须在 L4 中预留）、交付格式。
2. **暂存目录约定**：`drafts/sec_<name>.tex`、`reports/<audit>_<name>.md`。子智能体只在各自文件写入；不得触碰 `paper.tex`、`refs.bib`、其他 `drafts/*`、锁定件。
3. **可并行的组合（L1–L5 已锁定后）**：
   - Problem Formulation（§2）与 Method（§3）可并行，但 Methods 只能使用 L4 已登记的符号；需要新符号时先提申请。
   - Experiments（§4）与 Discussion 可并行，前提是 L1 数字与表格已冻结。
   - Theory Auditor、Stats/Figure Auditor、Citation Auditor 可在正文草案形成后并行只读审计。
4. **不可并行的组合**：
   - Introduction 不得与 Experiments 并行定稿；引言在结果冻结后由一人最后写（Stage 3 规则）。可先保留骨架占位，不得提前写贡献数字与结论句。
   - Related Work 与 Introduction 的缺口论证只能在一处展开；由 L3 指定归属后，另一处只写指针。
   - 两个子智能体不得同时写同一节或同一文件。
   - Style Unifier 不得与任何正在写正文的智能体并行。
5. **集成由 Coordinator 完成**：Coordinator 按 L2 骨架把暂存稿合入 `paper.tex`，统一 `\label` 前缀与 `\ref` 引用，删除重复定义与重复过渡句，然后才交给审计与 Style Unifier。

### 3.4 阶段依赖与先后顺序

```
Stage 0 证据盘点（Coordinator + 领域作者）
   ↓  L1 冻结
Stage 1 选刊与骨架锁定（Coordinator）
   ↓  L2、L3 冻结
Stage 2 符号、假设、定理架构锁定（Coordinator + Theory Auditor）
   ↓  L4 冻结
Stage 3 并行起草 Problem / Method / Experiments / Discussion（Section Drafters）
   ↓  结果冻结、数字冻结
Stage 3b 题目工程 + 五步漏斗引言实验室 + 摘要最后定稿（单一 Drafter 或 Coordinator）
   ↓  L2（题目定稿）、L5 应用
Stage 4 统计、图表与可复现性核验（Stats/Figure Auditor，只读）
   ↓
Stage 5 风格审计 + 单一 Style Unifier 全稿归一化
   ↓
Stage 6 LaTeX 卫生、引用核验、干净编译、投稿包
   ↓
Stage 7 模式切换：Draft-Ready → Submission-Ready（§0.1 切换条件全部满足）
```

每个箭头都是硬门禁：上一阶段产物未通过检查，不进入下一阶段。任何回退（例如结果变更）必须回到受影响的最早阶段，更新锁定件版本，并重跑其后全部门禁。

Stage 2 的 L4 冻结包含 [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §4.7 的依赖调用、恒真性与定义域匹配三项测试记录，以及 `internal_audit/GAP_TABLE_INTERNAL.md` 初稿；Gap Table 是审计产物，不是正文交付物。

### 3.5 交接契约（Handoff Contract）

每个子智能体完成时只返回一段结构化交接单，Coordinator 不读其完整思考过程。交接单必须包含：

1. **写入文件**：精确路径与字数。
2. **读取的锁定件版本**：L1–L5 的版本号。
3. **使用的数字 ID**：逐个列出，未列出的数字视为未使用。
4. **新增符号**：符号、含义、类型、首次出现位置；未申请不得新增。
5. **新增引用**：cite key、核验层级（第一/二/三层）、支持的句子位置；未完成第三层核验的引用必须标记 `UNVERIFIED`，不得进入正文。
6. **未决问题**：`UNKNOWN` 项、需要 Coordinator 决定的事项、与锁定件冲突之处。
7. **自检结果**：该节对应的检查项与结果；如运行了 `audit_paper.py`，附退出码与关键指标。
8. **禁止项声明**：确认未改其他文件、未改 `paper.tex`、未编造数字或引用。

### 3.6 接缝防控七条

1. **同一条信息只有一个主位**：按 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §13.2 矩阵执行；其他位置只能简述或指针。两节出现同一完整陈述即为接缝，由 L3 归属错误引起，回退修改 L3 指定的归属方。
2. **同一术语只有一个写法**：L4 的术语唯一化表对所有 Drafter 强制生效；Coordinator 合并时先查术语混用。
3. **同一风格配置**：所有 Drafter 使用同一折行宽度、同一时态矩阵、同一 `Fig.~/Figure~` 与 `\emph{}` 规则；不得各自“润色”。
4. **过渡句由 Coordinator 负责**：各节首尾不写“如上所述”“在下文中我们将看到”等协调性套话；节间过渡由合并者统一补写或删除，避免重复。
5. **禁止跨节复制**：Drafter 不得从其他节复制句子来“保持连贯”；需要复用事实时写指针或改写为不同功能（例如摘要写结果，方法写定义）。合并后用 8 词 shingle 与 12 词重复句检查。
6. **每节写完后立即自审**：Drafter 在交接前自查：是否有防御性括号、是否有 `---` 成对插入、是否有隐喻、是否引入未登记符号、是否使用了 L1 之外的数字。自审输出随交接单返回。
7. **统一编辑只做一次且由一个人做**：合并后由唯一 Style Unifier 做全稿归一化，重跑 `audit_paper.py --strict` 与 `check_tex_hygiene.py --strict`；不得让多个智能体轮流“各自去一下 AI 味”，那会制造新的语域接缝。

### 3.7 合并前检查与完成定义

Coordinator 在宣布完成前必须逐项确认：

- [ ] L1–L5 版本号与最终正文一致；所有变更有记录。
- [ ] 贡献主线表 C1–C4 与实际节/定理/表/图双向对应。
- [ ] 所有正文数字可回溯到 L1；无 `UNKNOWN` 被写成确定结论。
- [ ] 符号台账无冲突；假设与定理依赖 DAG 无环、无未用假设、无隐藏假设；每条定理通过 03 §4.7 三项测试（假设/引理在证明中实际调用、非恒真、定义域匹配）。
- [ ] 完整 Gap Table（`G1–G14`）位于 `internal_audit/GAP_TABLE_INTERNAL.md`，**不在 §3 Method 正文**；Method 末尾仅有 2–3 句中性 `Scope of analysis` 指针；Limitations 一次性给出范围边界。
- [ ] 每个子任务有交接单；新增引用均有核验状态记录（Mode B 要求三层核验全部完成并签核；Mode A 允许 `UNVERIFIED` 仅停留在清单、不得进入正文）。
- [ ] `python tools/audit_paper.py <tex> --strict` 退出码 0（v2.1 自动项：Abstract Defensiveness、主正文防御词预算、`max_sentence_words`、母题重复；成对核心取舍为人工复核项）。
- [ ] `python tools/check_tex_hygiene.py <tex> --strict` 退出码 0。
- [ ] `python tools/verify_citations.py <tex> --strict --check-crossref` 退出码 0。
- [ ] `python tools/check_highlights.py <highlights.txt> --strict` 退出码 0（Elsevier）。
- [ ] 50 项投稿总门禁清单（[06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) §8）全部打勾或有书面例外。
- [ ] 干净重编（`pdflatex` → `bibtex` → `pdflatex` ×2 或 `latexmk`）无错误、无未定义引用、无空白浮动页。
- [ ] 投稿包齐全：正文、独立 Highlights（如需）、Cover Letter、声明、复现代码/数据说明、AI 使用日志、匿名化版本（如需）。

**按交付模式区分（§0.1）**

- **Mode A（`Draft-Ready`）**：内容、叙事、结构、数学、数据组织、图位占位框 + 完整图注 + 交叉引用、引用结构、`EXPERIMENT_DATA_REQUESTS.md` 与 `\datareq` 标注齐全；允许图件未做出版级渲染、原始数据溯源未签核、作者信息占位，但占位清单必须完整且不得把示例/合成数据写成实测。占位符门禁按 `audit_paper.py v2.1 --mode draft` 与 `check_tex_hygiene.py v2.0 --mode draft` 判定（占位仅计 inventory）。
- **Mode B（`Submission-Ready`）**：在 Mode A 全部条目之上，追加：零 `\datareq`、零 `\figplaceholder`、零 `[PLACEHOLDER]`；图件 DPI/MediaBox/字体嵌入/印刷字号合格；引用三层核验签核；原始数据来源签核；作者与条件声明签核；出版商 GenAI 披露完成；`audit_paper.py v2.1 --strict --mode submit`、`verify_citations.py v2.0 --strict --check-crossref --reference-year <YYYY>`、`check_tex_hygiene.py --strict --mode submit` 全部退出码 0。

### 3.8 例外、升级与回退

1. **子智能体发现锁定件错误**（数字冲突、符号冲突、定理缺假设）：停止写作，填写升级单，列出证据与影响；Coordinator 决定修改哪份锁定件并提升版本号，然后通知受影响的全部任务。
2. **子智能体连续两次未通过同一门禁**：由 Coordinator 接管该节，或换用更小范围的改写任务；不得让同一智能体反复刷报告。
3. **期刊规则与锁定件冲突**：以目标刊当次 Guide for Authors 为准，Coordinator 更新 L2 并记录依据。
4. **不得静默修改科学内容**：任何数字、公式、定理条件、引用或结果解释的变更都必须回到 L1/L4 与领域作者确认，不能以“润色”为名进行。

---

## 4. 生效与维护

- 本总纲随模块 01–06 同步维护；期刊政策变化时先更新 [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md)，再检查本总纲引用是否仍一致。
- `Draft-Ready` / `Submission-Ready` 双模式定义以本文件 §0.1 为准；模块 02、04、06 的门禁在引用模式时只写“按 00 §0.1”，不另立第二套定义。
- 每次使用本工具箱的投稿任务，应在项目目录保留：`EVIDENCE_INVENTORY.md`、`EXPERIMENT_DATA_REQUESTS.md`、`internal_audit/GAP_TABLE_INTERNAL.md`、锁定件、各阶段报告（`audit`、`hygiene`、`citations`、`stats`、`compliance_audit`）、题目工程与引言实验室记录、50 项总门禁清单与例外记录。
- 工具自检命令：`python tools/selftest.py`（预期 `SELFTEST OVERALL: PASS`，退出码 0）。
