# 05 · Anti-AI Style Guide：SCI 论文“去 AI 味”写作、审稿风控与人工化检查

> **工具包位置**：`SCI_Paper_Toolkit/05_ANTI_AI_STYLE_GUIDE.md`
> **版本 / 日期**：v2.1 / 2026-12-28（v2.1 新增：§2 家族 4 反过度防御规则与主正文防御词预算 <8、摘要成对核心取舍规则、§6.6 实测代价与未测自贬的区分、`max_sentence_words` 门禁（Abstract / Intro / Conclusions：>65 warn、>80 fail）、§6.7 跨节母题重复规则，对齐 `tools/audit_paper.py` v2.1；v2.0 新增：最小防御原则、非防御性摘要禁令、§6.6 Abstract Defensiveness Check）
> **配套文件**：`tools/ai_lexicon.json`（机器可读词表与正则）、`tools/audit_paper.py`（自动审计脚本）、`research_notes/web_sources_digest.md`（来源核验记录）
> **适用期刊**：*Aerospace Science and Technology* (AST)、*Chinese Journal of Aeronautics* (CJA)、*Journal of Guidance, Control, and Dynamics* (JGCD)、*IEEE Transactions on Automatic Control* (TAC)、*IEEE Transactions on Aerospace and Electronic Systems* (TAES)、*Automatica*、*IEEE TNNLS*、*Engineering Applications of Artificial Intelligence* (EAAI)
> **适用语种**：正文与示例均为英文写作；说明与编辑规程为中文。

**一句话原则**：审稿人真正识别出来的“AI 味”，主要不在几个华丽形容词，而在**句法模板、先发制人的防御性免责声明、文学化隐喻、跨节复制粘贴和语域接缝**。去 AI 味的正确目标是恢复**具体、可验证、以工程对象为主语、以数值与条件校准**的航空航天/控制论文声音——而不是做同义词替换或“人性化洗稿”。

---

## 0. 30 秒速查（Executive Summary）

1. **两层指纹，两层都要治**：
   - **Layer 1（词汇层）**：Kobak et al. (2025) 等实证发现的“超额风格词”（*delve, underscore, showcase, intricate, pivotal, tapestry, meticulous, foster, garner, surpass, encompass, comprehensive, crucial, realm, landscape, bolster, elevate* 等）。容易发现，也容易机械替换。
   - **Layer 2（结构/修辞层，更难也更危险）**：成对戏剧化 `---...---`、`not X, but Y` / 伪强调句、三段式堆叠、先发制人防御声明、文学隐喻、段末双层情态对冲、跨节逐字复制、格式与语域接缝。**即使 Layer 1 命中为零，Layer 2 仍然会让审稿人一眼认出 LLM 文本。**
2. **度量优先于形容词**：把“显著提升/有效降低”改写成“指标 + 数值 + 区间/种子数/基线”。没有数字的强调，删掉。
3. **防御性声明集中管理，能少则少；实测代价必须成对给出**：假设写进 Assumption；适用范围与缺口在 Limitations（或经批准的紧凑附录）写一次，完整缺口表在 `internal_audit/GAP_TABLE_INTERNAL.md`，不进入 Method 正文；不要在 Theorem、Case Study、每段段末反复声明“not a heuristic / without claiming / no ... metric is claimed”。**摘要只写问题 → 方法 → 正面/事实性关键结果 → 一句核心适用范围**，禁止主动列未做/未测事项（如 `leaving global Lyapunov stability open`、`with higher tail latency and STM32 timing unmeasured`、`no compute savings claimed`、末句 `([PLACEHOLDER: repository URL])`）。未证不称、未测不称仍须遵守，但用“省略 + 中性边界写一次”实现，见 §2 家族 4 与 §6.6。**成对核心取舍规则（v2.1）**：若摘要突出某项实测收益（如 `p50`/median 步时下降 [measured percentage]），须在同一句用半个从句中性给出实测代价（`p95`/`p99`、峰值 RAM），或不在摘要宣传该收益；实测代价是事实，不属于防御性表述。**反过度防御规则（v2.1）**：主正文（排除 Abstract / Conclusions / Appendix / Limitations 与 `\datareq` 框）防御性词项合计 <8 次（≥8 报 warn，不单独 fail），每条边界只写一次，先写“做了什么 + 在什么条件下成立”。
4. **格式接缝就是指纹**：重写段与旧段之间 `---`、`\emph{}`、平均句长的突变，2,000 字符不换行的单行段落与 80 字符硬折行混排，残留 `% <-- 修改此处`、孤立字符、图注标点错误 `(a),`，都要在投稿前一并清除。
5. **合规红线**：本指南提升的是**科学清晰度、简洁性与作者声音**，不是用来掩盖未披露或期刊禁止的 AI 使用。Elsevier、IEEE、AIAA 均有明确的 GenAI 披露政策（见 §5.5）。
6. **长句与母题重复门禁（v2.1）**：Abstract / Introduction / Conclusions 中单句 >65 词报 warn、>80 词 fail（`audit_paper.py v2.1 --strict`）。同一概念、机制或限制母题（即使换词改写）不得在 Abstract / Introduction / Method / §4 / Conclusions 五处正式陈述 ≥4 次，见 §6.7。


---

## 1. 为什么审稿人能识别 AI 写作：实证证据

### 1.1 语料级词汇证据：Kobak et al. (*Science Advances*, 2025)

- **论文**：Kobak et al., “Delving into LLM-assisted writing in biomedical publications through excess vocabulary,” *Science Advances*, Vol. 11, No. 27, July 2025（代码库：`berenslab/llm-excess-vocab`）。
- **数据与方法**：对 2010–2024 年 1,500 万+ 篇 PubMed 摘要做逐词频率的逐年超额分析。
- **关键发现**：
  - ChatGPT 发布后出现陡增的是**风格词（style words）**，而不是研究内容名词；
  - 估计 2024 年至少有 **13.5%** 的生物医学摘要有 LLM 参与，部分子语料高达 **40%**；
  - 代表性超额词：*delve / delves / delving*、*underscore / underscores*、*showcase / showcasing*、*intricate*、*pivotal*、*testament*、*meticulous / meticulously*、*tapestry*、*highlight / highlighting*、*foster / fostering*、*garner / garnering*、*surpass / surpassing*、*encompass / encompassing*、*comprehensive*、*crucial*、*realm*、*landscape*、*bolster*、*elevate*。
- **对本指南的含义**：这类词单独出现不一定判死刑（尤其 *highlight, comprehensive, landscape* 有正当技术/引用语境），但它们应当成为审计器的第一道低阈值过滤器。对应 `tools/ai_lexicon.json` 的 `excess_vocab` 与 `false_positive_exclusions`。

### 1.2 机制解释：Juzek & Ward (COLING 2025)

- **论文**：Juzek & Ward, “Why Does ChatGPT ‘Delve’ So Much? Exploring the Sources of Lexical Overrepresentation in Large Language Models,” COLING 2025。
- **发现**：隔离出 21 个“焦点词”，将词汇过度代表性主要归因于 **RLHF / 人类偏好对齐**，而不只是预训练语料或模型架构。
- **对本指南的含义**：RLHF 偏好的“周全、礼貌、平衡、避免过度承诺”会同时产生两类痕迹——Layer 1 的 *comprehensive, crucial, delve*，以及 Layer 2 的“先免责再论证”“两端都不表态”“层层对冲”。这就是为什么只删词治标不治本。

### 1.3 跨学科扩散：Gray (2024)

- **论文**：Gray, “ChatGPT ‘contamination’: estimating the prevalence of LLMs in the scholarly literature,” arXiv:2403.16887。
- **发现**：在 Dimensions 语料中，2022 年之后 *intricate*、*meticulously*、*pivotal*、*showcasing* 等词的出现率出现数倍跃升，覆盖多个学科而非仅生物医学。
- **对本指南的含义**：工程类期刊（AST / JGCD / TAC）的审稿人同样置身于这一语料环境，对这些词及其同构叙事高度敏感。

### 1.4 评审与投稿流中的规模检测：Liang et al. (2024/2026)

- **工作**：Liang et al., “Monitoring AI-Modified Content at Scale”。
- **发现（按 `web_sources_digest.md` 核验口径）**：对 NeurIPS / ICLR / EMNLP 评审意见做语料级 MLE 追踪，ChatGPT 之后 **6.5%–16.9%** 的评审意见被大幅 LLM 修改；临近截稿与评审置信度较低时比例更高。
- **对本指南的含义**：AI 文本检测已从“人肉猜词”转向统计检测；稿件与评审双方都在被观察。清晰、具体、有作者判断的写法既降低误伤，也提升评审置信度。

### 1.5 社区编纂的结构性特征：Wikipedia *Signs of AI writing*

维基百科社区编辑指南总结了超越单词层面的标志性写法：
- **Negative parallelism**：“It’s not just X, it’s Y”“not X, but Y”；
- **Rule of three**：不自然的、强凑的三元组/三形容词/三从句排比；
- **Dramatic em-dash (`---`)** 插入语（作为混合信号仍然显眼，尤其在工程散文中成簇出现时）；
- **Puffery / promotional tone**：推销式、宏大叙事式措辞；
- **Coping / hedge templates**：模板化免责声明与情态对冲。

### 1.7 两层指纹对照

| 维度 | Layer 1：词汇层 | Layer 2：结构 / 修辞 / 防御补丁 / 接缝 |
|---|---|---|
| 典型表现 | *delve, underscore, showcase, intricate, pivotal, tapestry, meticulous, realm, landscape, bolster, elevate* | 成对 `---`；`not X, but Y`；三段式堆叠；免责声明；文学隐喻；双层情态；复制粘贴；格式接缝 |
| 实证来源 | Kobak 2025；Gray 2024；Juzek & Ward 2025（RLHF 偏好） | Wikipedia *Signs of AI writing* + AST 稿件 2026-12-27/28 审计 |
| 审稿人感知 | “用词浮夸/模板化” | “整段像模型写的 / 作者在预先防审稿人 / 不像本领域作者” |
| 自动检测 | 词表正则 + 每千词密度（`excess_vocab`） | 结构正则 + 章节阈值 + 跨节 n-gram + 语域突变（`structural_patterns`、`section_thresholds`） |
| 修复方式 | 删除或换成具体技术动词/数值 | 重写句式与论证结构，不能只换同义词 |
| 复发风险 | 低 | 高（RLHF 倾向会在修订时回流） |

---

## 2. 八大结构性 AI 指纹家族（诊断测试 + 阈值 + 修复）

> 以下 pattern ID 与正则均来自 `tools/ai_lexicon.json`。正则为 Python 3.7 `re` 语法，可在 `audit_paper.py` 中直接编译运行。除非特别说明，均在**去除 LaTeX 注释、引用键、行内/行间公式后的正文**上匹配；标记“raw source”的规则在原始源码上匹配。

### 家族 1：戏剧化成对 em dash（`---...---`）括号插入语与定理内打断

- **识别信号**：一句话中间用一对 `---` 插入补充说明或自我辩护；或定理/证明陈述被 `---` 插入语打断。LaTeX 中 `---` 是 em dash（长破折号），`--` 是 en dash（连接号，例如 `query--hold`、`[13--16]`）——**`query--hold` 不是 em dash，不应被误报**。
- **自动诊断**：

| Pattern ID | 正则 | Flags | 严重度 | 权重 | 阈值建议 |
|---|---|---|---:|---:|---|
| `em_dash_pair` | `---[^-\n]{1,180}---` | `i` | high | 1.6 | Abstract / Intro / Conclusions 为 **0**；全篇 ≤ 4 |
| `em_dash_prose` | `---` | `i` | medium | 0.5 | 全篇计数；单处不阻断，成簇即红旗 |
| `em_dash_unicode` | `[\u2013\u2014]` | `i` | medium | 0.4 | 0（源码必须用 LaTeX `--` / `---`，不可直接用 Unicode 破折号） |

- **为什么审稿人看得出**：成对 em dash 插入语是 LLM“补充限定又不想另起一句”的高频句法；在控制/航空论文中显得文学化、打断公式阅读，且在定理陈述内出现会破坏严谨性。
- **修复**：拆成独立句、逗号从句或括号；定理中直接删除插入语，必要时另设 Assumption/Remark。不要简单把 `---` 换成逗号却保留插入语本身。
- **Before**：`The gate compares two values --- a value that is learned online and never tied to handcrafted rules --- and holds the previous action when persistence is better.`
- **After**：`Let $Q_\phi^Q(s,a)$ and $Q_\phi^H(s,a)$ denote the ensemble estimates for querying and holding. The gate holds $a_{t-1}$ when $Q_\phi^H(s_t,a_{t-1}) - Q_\phi^Q(s_t,a_t) > \tau$.`
- **定理内打断 Before**：`Theorem 1. The induced operator $\mathcal{T}^{\pi_g}$ --- which depends on the gate, not on any specific opponent --- is a $\gamma$-contraction.`
- **After**：`Theorem 1. Under Assumption 1, the operator $\mathcal{T}^{\pi_g}$ is a $\gamma$-contraction on $\mathbb{R}^{|\mathcal{S}||\mathcal{A}|}$ for every opponent policy in $\Pi_{\mathrm{opp}}$.`

### 家族 2：否定平行 / 伪强调句口号（Negative parallelism & pseudo-cleft slogans）

- **识别信号**：通过“否定旧对象 + 抬高新对象”的对比句式制造洞见感：`"not X, but Y"`、`"It's not just X; it's Y"`、`"What replaces X is Y"`、`"What matters is ..."`、`"not a heuristic rule"`、`"not merely"`。这是 Wikipedia 指南与 AST 审计中最顽固的 Layer 2 指纹之一。
- **自动诊断**：

| Pattern ID | 正则 | 严重度 | 权重 |
|---|---|---|---:|
| `negative_parallelism_not_just_but` | `\bnot\s+(?:just\|only\|merely)\b[^.\n]{1,60}\bbut\b` | high | 1.2 |
| `negative_parallelism_not_x_but_y` | `\bnot\s+(?:a\|an\|the)\s+[\w-]+(?:\s+[\w-]+){0,3}\s*,?\s+but\s+(?:a\|an\|the\|to)\b` | high | 1.1 |
| `pseudo_cleft_what_is` | `\bwhat\s+(?:replaces\|matters\|distinguishes\|drives\|makes\|separates\|links\|remains)\b[^.\n]{1,60}\bis\b` | high | 1.0 |
| `pseudo_cleft_it_is_not_just` | `\bit\s+is\s+not\s+(?:just\|merely\|simply\|only\|about)\b[^.\n]{1,60}\b(?:it\s+is\|but)\b` | high | 1.1 |
| `not_only_but_also` | `\bnot\s+only\b[^.\n]{1,80}\bbut\s+also\b` | low | 0.4 |
| `rather_than_merely` | `\brather\s+than\s+merely\b` | low | 0.5 |

- **阈值**：Abstract / Intro / Conclusions 中 `negative_parallelism_*` 与 `pseudo_cleft_*` 合计 **0 处**；全篇不超过 1 处且必须有真实对照语义。`not only ... but also` 语法正确，但全篇 ≤ 1 次。
- **修复**：直接陈述正面命题与机制。把“X 不是 A，而是 B”改写成“B 的定义/公式 + 与 A 的差异（可量化）”。
- **Before**：`This is not merely a heuristic for reducing computation; rather, it is a principled paradigm shift.`
- **After**：`The gate compares the estimated value of querying with the estimated value of persisting the previous action, and queries the policy only when the value difference exceeds a threshold $\tau$.`
- **Before**：`What replaces the handcrafted rule is a learned value comparison.`
- **After**：`The gate replaces the handcrafted rule with the learned value difference $\hat{Q}^Q(s_t,a_t)-\hat{Q}^H(s_t,a_{t-1})$.`

### 家族 3：三段式 / 节奏三元组过载（Rule-of-three & rhythmic triad overload）

- **识别信号**：每个列表都是三项（`A, B, and C`）；同一段内出现 `A; B; and C` 与 `E, F, and G` 两次三元组；机械的 `First, ... Second, ... Third, ...` 铺陈。LLM 通过“三项排比”制造节奏感，但真正的人类工程写作中列表长度由事实决定（2 项、4 项、5 项都常见；组件数若不是 3，不要凑成 3）。
- **自动诊断**：

| Pattern ID | 正则 | 严重度 | 权重 |
|---|---|---|---:|
| `triad_semicolon` | `\b[\w-]+(?:\s+[\w-]+){0,4};\s+[\w-]+(?:\s+[\w-]+){0,4};\s+and\s+[\w-]+` | medium | 0.7 |
| `stacked_triads` | `(?:A, B, and C ... D, E, and F)` 同句双三元组（见 JSON 完整正则） | medium | 0.8 |
| `first_second_third_mechanical` | `\bFirst,\s[^.\n]{10,160}\.\s+Second,\s[^.\n]{10,160}\.\s+Third,` | medium | 0.7 |

- **阈值**：每段至多 1 个有事实依据的三元列表；同句不得出现两个三元组；`First/Second/Third` 机械枚举仅保留在 Introduction 的研究问题段（且确实存在 3 个问题）或 Contributions 列表中。
- **修复**：检查真实项目个数（例如两个基线、四个组件、三种机制）；把并列从句拆成不同长度的句子；用“问题—方法—证据”的 C-C-C 结构（Context–Content–Conclusion，Mensh & Kording 2017）代替排比节奏。
- **Before**：`The framework is scalable, robust, and efficient; it reduces queries, preserves performance, and improves reliability.`
- **After**：`The gate reduces the mean query rate from 100% to 31.7% (Table II). Task performance and the reliability analysis are reported in Sections IV.B and IV.C.`
- **Before**：`The method is not only sample-efficient but also robust and generalizable.`
- **After**：`In the 1-vs-1 BVR scenario, the gate reaches the same win rate as full-query PPO with 31.7% of the policy queries (Section IV.C).`

### 家族 4：堆叠的先发制人防御性免责声明与嵌套 rebuttal 括号

- **识别信号**：作者像在“预判审稿人攻击”一样，在定理、Remark、实验段落中反复插入：`without claiming ...`、`claim neither ... nor ...`、`not a universal law`、`strictly qualitative`、`no ... metric is claimed`、`should not be read as ...`、`we make no claim ...`；`Remark.` 被当作“补丁”粘在证明后，且括号嵌套括号进行自辩。其心理语感是“模型被对齐成不敢下结论、先自证清白”。
- **摘要专项禁令（v2.0，v2.1 细化“实测代价 vs 未测自贬”）**：摘要中**不得**出现主动的未做/未测/未证清单。典型反例：`leaving global Lyapunov stability open`、`with higher tail latency and STM32 timing unmeasured`、`no compute savings claimed`、`without claiming...`、`we do not claim statistical separation`、末句硬塞 `([PLACEHOLDER: repository URL])`。**实测的负向结果/代价不是禁令对象**：若摘要突出某项实测收益（如 `p50` 延迟下降），须按成对核心取舍规则在同一句给出成对的实测代价（如 `p95` 上升、RAM 增加），或不在摘要宣传该收益；`STM32 timing unmeasured` 这类“未测”声明仍不得进摘要，归入 Limitations。科学诚实不变：未证不称、未测不称；正确做法是摘要只保留正面/事实性结果与一句中性适用范围，把边界一次性放进 Limitations（或经批准的紧凑附录；完整缺口在 `internal_audit/GAP_TABLE_INTERNAL.md`）。
- **最小防御原则（全文）**：防御性表述能少则少。先陈述方法/数据“做了什么”与“适用范围”，不写道歉清单；同一限制只在 Limitations（一次）出现；完整 Gap Table 存于 `internal_audit/GAP_TABLE_INTERNAL.md`，**不放 Method 正文**，Method 末尾仅 2–3 句中性 `Scope of analysis` 指针（详见 03 §5.6）；不得把 rebuttal 语气写进正文。
- **反过度防御规则（Anti-Over-Defensiveness Rule，v2.1，防“审计报告腔”）**：
  1. **正文防御词预算**：在主正文（Introduction、Problem、Method、实验/讨论等；排除 Abstract、Conclusions、Appendix、Limitations/Conclusions 小节、`\datareq`/`\figplaceholder` 框与内部审计文件）中，防御性词项合计 **<8 次**：`unverified`、`unresolved`、`leaves open`、`remains open`、`unrecorded`、`unavailable`、`omits`、`does not assert`、`cannot verify`、`pending`（含同义改写）。达到 8 次时 `audit_paper.py v2.1` 报 **warn**（不单独 fail），由作者逐条改写到 Limitations 或删除。
  2. **每条边界只写一次**：同一限制/缺口只在指定单点（Limitations，或经批准的紧凑附录）出现一次；不得在 Intro、Remark、Method 表、§4、Appendix 各复述一遍（the proposed configuration 试投稿实测：“held-tick 校准不可用”在 Intro/Remark/Table 2 重复 3 次；Method 正文中的 5 行 Gap Table 全部是缺口自白）。
  3. **先写“做成了什么 + 条件”**：段落开头先陈述方法、结果与成立条件（`The gate triggers ... when ...`），边界只在句末以一次中性说明出现（`Results pertain to ... in Section 2`）；不以缺失清单开头。
  4. **两种声音分开**：Compliance/Fact-Check Auditor 的内部风险日志（逐条缺口、`unavailable/unrecorded/unresolved` 清单）只进 `reports/compliance_audit.md` 与 `internal_audit/GAP_TABLE_INTERNAL.md`；Main-Draft Writer 只接收“允许主张边界”，写建设性、自信的工程散文（00 §3.1）。
  5. **审计报告腔的典型反例**：连续三句 `... is unavailable / ... is unrecorded / ... remain unspecified`，或把 5/5 行全是缺口自白的 Gap Table 放进 Method 正文。这类内容应移入内部审计或 Limitations，Method 只保留组件定义、条件与结果。
- **自动诊断**（全部运行在正文）：

| Pattern ID | 正则（关键片段） | 严重度 | 权重 |
|---|---|---|---:|
| `not_a_heuristic` | `\bnot\s+a\s+(?:heuristic\|rule\|trick\|gimmick)\b` | medium | 0.8 |
| `not_tied_to` | `\bnot\s+tied\s+to\b` | medium | 0.7 |
| `not_a_universal_law` | `\bnot\s+a\s+universal\s+law\b` | medium | 0.9 |
| `without_claiming` | `\bwithout\s+claiming\b` | medium | 0.9 |
| `claim_neither_nor` | `\bclaim(?:s\|ed\|ing)?\s+neither\b[^.\n]{1,60}\bnor\b` | medium | 0.9 |
| `no_metric_claimed` | `\bno\s+[^.\n]{1,40}?\s+(?:is\|are)\s+claimed\b` | medium | 0.9 |
| `strictly_qualitative` | `\bstrictly\s+qualitative\b` | medium | 0.8 |
| `explicit_regularity_assumption` | `\bexplicit\s+regularity\s+assumption\b` | low | 0.6 |
| `explicit_modeling_gap` | `\bexplicit\s+modeling\s+gap\b` | low | 0.6 |
| `we_make_no_claim` | `\bwe\s+(?:do\s+not\|make\s+no)\s+claim\b` | medium | 0.8 |
| `should_not_be_read_as` | `\bshould\s+not\s+be\s+(?:read\|interpreted\|construed\|taken)\s+as\b` | medium | 0.8 |
| `remark_defensive_opener` | `\b(?:Remark\|Note)\.\s+(?:We\s+(?:do\s+not\|make\s+no)\|This\s+(?:is\s+not\|does\s+not\|should\s+not)\|Nothing\s+here\|The\s+above\s+(?:is\|does)\s+not)\b` | medium | 0.8 |
| `double_paren_defensive` | 嵌套括号 `\(...\(...\)...\)`（5–120 字符级） | medium | 0.7 |
| `cited_for_completeness` | `\bcited\s+for\s+completeness\b` | medium | 0.7 |
| `extends_broadly` | `\bextends?\s+broadly\b` | medium | 0.6 |
| `strictly_restricted` | `\bstrictly\s+restricted\b` | low | 0.5 |
| `unified_training_procedure` | `\bunified\s+training\s+procedure\b` | low | 0.35 |

- **阈值**：上述防守型模式在 Abstract / Intro / Conclusions 中应为 **0**；全文同一类声明只允许在 Assumption / Limitations 出现 **1 次**；任何段落不得嵌套括号。**摘要专项**：未做/未测/未证清单（`not established`、`unmeasured`、`no ... claimed`、`without claiming`、`left open`）计数为 **0**；摘要中的 `[PLACEHOLDER: ...]` 与占位链接为 **0**；摘要范围边界句至多 **1 句**且必须中性、非道歉。**v2.1 补充**：主正文防御性词项合计 <8 次（≥8 为 `audit_paper.py v2.1` warn，不单独 fail）；成对实测代价（`p50` 收益 + `p95`/RAM 代价）不计入防御命中。
- **修复协议（五步）**：
  0. **摘要省略未证项**：摘要开头只保留“问题 → 方法 → 正面/事实性结果 → 核心适用范围”；把“未证明什么、未测量什么”从摘要删除，改在 Limitations 一次性写明；**实测代价例外**：若保留某项实测收益，须按成对核心取舍规则同句给出实测代价（§6.6）。
  1. **正向陈述**：先写“本文证明了/估计了/比较了什么”，给出公式或数值；
  2. **条件前置**：把适用范围写成 Assumption / Theorem 假设（如 Lipschitz、coverage、sufficient statistic），而不是在正文反复说“not a universal law”；
  3. **局限集中**：把所有限制写进 Conclusions 最后一段或独立 “Limitations” 小节，每条限制配一个具体机制或未来工作；
  4. **删除元评论**：`without claiming`、`no ... metric is claimed`、`should not be read as` 等一律删除——审稿人不需要作者在句子里自我审查。
- **Before（摘要）**：`Under explicit assumptions, we establish contraction and a gating-loss bound, leaving global Lyapunov stability open; STM32 timing is unmeasured and no compute savings are claimed. Experiments reach [X]% win rate with higher tail latency than full-query PPO ([PLACEHOLDER: repository URL]).`
- **After（摘要）**：`Under explicit assumptions, we establish composite-operator contraction and a gating-loss bound. On a physics-based 1-vs-1 benchmark with five seeds, the gate reaches [X]% win rate at a [Y]% deployment query rate, compared with [Z]% for full-query PPO; results pertain to the simulated scenario in Section 2.`
- **Before**：`Remark. We do not claim that this bound is tight; no tightness metric is claimed here, and the result is not a universal law.`
- **After**：`Remark. The bound in Theorem 1 scales with $(1-\gamma)^{-1}$; the gating analysis uses only the sign of the value difference, so tightness of the constant is not required.`
- **Before**：`The gate holds the previous action (which, as noted in Section III (and verified in Appendix A.4), is not a heuristic) whenever persistence is estimated to be better.`
- **After**：`The gate holds $a_{t-1}$ whenever $\hat{Q}^H - \hat{Q}^Q > \tau$; Appendix A.4 bounds the resulting value error.`
- **Before（Method 审计报告腔，v2.1）**：`The training record does not specify the ensemble loss, threshold schedule, minimum hold duration, or projection objective weights. Calibration for held ticks is unavailable. Snapshot IDs and the freeze procedure are unrecorded. The compact operating domain remains unspecified.`
- **After（Method 建设性陈述 + 一次中性指针）**：`The gate compares the predicted error $\widehat{e}_{k+1}$ plus the uncertainty penalty $\lambda_u\sigma_k$ against the adaptive threshold $\delta_k$; on a trigger, the safety projection enforces the tube and the recorded torque and momentum limits. Section 5 states the scope of the analysis and the implementation records that remain to be confirmed.`

### 家族 5：文学化/散文式隐喻与推销式措辞

- **识别信号**：用非技术隐喻替代对象名或操作名——*three-rung decision-timing ladder*、*absorbing blind spots*、*hard brake*、*maneuver-execution ribbon*、*starving held regions*、*tactically salient moments*、*conditional boundary conditions*、*error budget*、*echoing*、*arbitrates*、*exposes the cost*、*invert that source*、*we invert*、*deliberately aligns*；以及推销词 *revolutionize, transformative, groundbreaking, paradigm shift, unleash, unlock, seamless, holistic, synergy, game-changer* 等。审稿人（尤其控制/航空背景）会认为这些词**不可证伪、无单位、无对应公式**。
- **自动诊断**：
  - `excess_vocab` 中 `category` 为 `metaphor` / `promotional_puffery` / `business_cliche` 的词条（见 `tools/ai_lexicon.json`，共 40+ 条）；
  - `structural_patterns` 中 `category = "metaphor"` 的 28 个 pattern（`conditional_boundary_conditions`、`headline_gain`、`directional_support`、`directionally_necessary`、`absorbing_blind_spots`、`hard_brake`、`implicit_warm_up`、`explicit_error_budget`、`starving_evidence`、`practical_reliability_proxy`、`three_rung_ladder`、`maneuver_execution_ribbon`、`typically_absorbed`、`vanishes_altogether`、`serves_this_purpose`、`conservative_by_construction`、`default_to_query_rule`、`generic_hook`、`inactive_safety_cap`、`conceptual_basis`、`invert_that_source`、`exposes_the_cost`、`we_invert`、`shows_compatibility_with`、`unprofiled`、`object_of_improvement`、`deliberately_aligns`、`progressively_admit`）。
- **阈值**：Abstract / Intro / Conclusions 中 high 与 medium 隐喻类 finding 为 **0**；全篇如确需保留，需在正文给出严格定义并统一按定义使用。
- **修复（隐喻 → 工程直述对照）**：

| AI 味隐喻 | 工程直述（AST / TAC / JGCD 写法） |
|---|---|
| three-rung decision-timing ladder | fixed action repetition; state-triggered interruption; value-based query--hold gating |
| absorbing blind spots | sampling policy actions in states where the gate would otherwise hold; retaining action coverage for queried actions |
| hard brake | forced query when ensemble disagreement $\sigma_\phi$ exceeds $\sigma_{\max}$ |
| maneuver-execution ribbon | executed action sequence over the engagement (Fig. 6) |
| tactically salient moments | time steps where the estimated value difference exceeds $\tau$ (or: where target range crosses the launch boundary) |
| starving held regions of evidence | reduced action coverage in held states; fewer distinct actions in the Q target for queried actions |
| conditional boundary conditions | conditions under which Theorem 2 holds (Assumption 2) |
| error budget | the bound $\|Q_\phi - Q^{\pi_g}\|_\infty \le \epsilon$ (only if an actual numeric tolerance allocation exists) |
| echoing prior studies | same as the fixed-interval strategy of [X] |
| the gate arbitrates between query and hold | the gate compares $\hat{Q}^Q$ and $\hat{Q}^H$ and selects the larger after the disagreement penalty |
| exposing the cost of persistence | persistence raises the unsafe-hold rate from 2.1% to 6.8% (Table IV) |
| invert that source of bias | replace the on-policy action with the held action in the Bellman target |
| deliberately aligns with | matches / is computed from the same trajectory distribution as |

- **Before**：`The repair term absorbs blind spots in held regions, effectively inverting the source of bias introduced by action persistence.`
- **After**：`The audit term executes the policy action every $N_{\mathrm{audit}}$ held steps, so the Q target for queried actions contains more distinct actions than it would under pure persistence.`

### 家族 6：单调段末收束、双层情态对冲与连续连接词开头

- **识别信号**：
  1. 段末连续出现 “..., suggesting that X may ...”“..., indicating that ..., consistent with ...”；
  2. 同一从句叠加两层对冲（`suggests that ... may ...`、`can potentially`、`may potentially`、`might possibly`、`appears to`）；
  3. 段首连续使用 `Overall,` / `Notably,` / `Importantly,` / `Taken together,` / `In parallel,` / `In summary,` / `It is important to note that`；
  4. 贡献与贡献列表机械重复 `First, ... Second, ... Third`。
- **自动诊断**：

| Pattern ID | 正则（关键片段） | 严重度 | 权重 |
|---|---|---|---:|
| `suggests_that_may` | `\bsuggest(?:s\|ing)?\s+that\b[^.\n]{1,80}\bmay\b` | high | 0.9 |
| `consistent_with_ing_ed` | `\bconsistent\s+with\b[^.\n]{1,80}\b\w+(?:ing\|ed)\b` | medium | 0.7 |
| `appears_to` | `\bappears?\s+to\b` | medium | 0.7 |
| `may_not_be_solely` | `\bmay\s+not\s+be\b[^.\n]{1,40}\bsolely\b` | medium | 0.7 |
| `can_potentially` | `\bcan\s+potentially\b` | high | 0.9 |
| `may_potentially` | `\bmay\s+potentially\b` | high | 0.9 |
| `might_possibly` | `\bmight\s+possibly\b` | high | 0.9 |
| `overall_opener` | `\bOverall,\s` | medium | 0.6 |
| `notably_opener` | `\bNotably,\s` | medium | 0.6 |
| `taken_together_opener` | `\bTaken\s+together,\s` | medium | 0.6 |
| `in_parallel_opener` | `\bIn\s+parallel,\s` | medium | 0.6 |
| `in_summary_opener` | `\b(?:In\s+summary\|In\s+conclusion\|To\s+summarize),\s` | medium | 0.7 |
| `expletive_it_is_important_to` | `\bit\s+(?:is\|should\s+be)\s+(?:important\|worth\|noteworthy\|necessary)\s+(?:to\s+)?(?:note\|distinguish\|mention\|emphasize\|stress\|highlight)\b` | medium | 0.8 |
| `it_should_be_emphasized` | `\bit\s+should\s+be\s+(?:emphasized\|noted\|mentioned\|stressed)\b` | medium | 0.6 |

- **阈值**：
  - 同一句只允许 **1 个情态词**；双层对冲 = high，必须改；
  - 连续 3 段不得使用相同模式收尾（如都以 `suggesting/indicating/consistent with` 结尾）；
  - `Overall,` 全篇 ≤ 1 次（仅 Conclusions）；`Notably,` / `Importantly,` / `Taken together,` / `In parallel,` 在正文中合计 ≤ 2 次；`In summary,` / `In conclusion,` 仅在真正的结尾段出现一次。
- **修复**：用“数值 + 区间 + 条件”替代情态叠加；段末用结果、限制条件或下一节的引子收束，并变换句式。例如把 `These results suggest that the gate may potentially reduce query frequency.` 改为 `The gate reduced the mean query frequency from 100% to 31.7% (95% CI [29.2, 34.1], 10 seeds).`
- 详细替换规则见 §3.5。

### 家族 7：跨章节逐字复制粘贴（Cross-section verbatim copy-paste）

- **识别信号**：同一句话/短语在不同章节原样重复：Abstract 的贡献句出现在 Introduction 末尾与 Conclusions 首段；Method 的组件列表在 Introduction、Method、Conclusion 三次逐字出现；同一句否认（`no simulator truth state`、`without handcrafted tactical rules`）在 3–4 处重复；特征元组（例如 rollout tuple 定义）在方法/实验/附录重复两次。**改写重复（v2.1）**：逐字查重抓不到换词复述——同一概念/机制/限制母题（如“`K=[ensemble size]` 集成每拍运行、只跳过 QP”）即使措辞各异，在 Abstract / Intro / Method / §4 / Conclusions 正式陈述 ≥4 次同样违规，详见 §6.7。
- **自动诊断（非正则，n-gram 检测）**：
  - 将各顶级 `\section` 正文去除 LaTeX 后转为小写词序列；
  - 抽取连续 **8 词 shingle**，计算章节对重叠率：`|S_A ∩ S_B| / |S_B|`；
  - 检测章节对：Abstract–Introduction、Introduction–Method、Method–Conclusions、Conclusions–Abstract；
  - 阈值：重叠率 > **8%**（排除技术名白名单：`query--hold gate`、`Q ensemble`、`composite-policy action value`、`PPO`、`audit queries`、`credit-assignment horizon`、算法/环境专名）即红旗；任何长度 > 12 词的连续相同句子直接列为 high。
  - JSON `meta.metric_definitions.cross_section_duplication_pct` 给出了同一口径。
  - **改写重复（§6.7，`audit_paper.py v2.1`）**：同一母题跨节正式陈述 ≥4 次即违规（人工/审计 warn，即使 12-gram 逐字查重为 0）；`audit_paper.py v2.1` 另以归一化 4 词内容短语跨 ≥4 个非附录章节报 info、≥5 个章节报 warn 作为自动辅助信号（advisory）。
- **为什么危险**：逐字复用是“把同一段生成结果填补到不同章节”的直接痕迹，也是审稿人判断“内容注水”的最快依据。
- **修复**：按章节功能重写同一事实，而不是换词：
  - Abstract：问题 → 方法一句话 → 关键结果数值；
  - Introduction：动机（为什么 BVR 与 WVR 不同）→ 现有方法的缺口 → 本文做法 → 贡献列表；
  - Method：符号定义、公式、算法步骤；
  - Conclusions：结论与边界（limitations）+ 未来工作。
  - 重复的否认句只保留在 Method 一次定义（如 `The gate uses only deployment-available observations; simulator truth state is not used.`），在 Limitations 中用不同措辞说明影响，而不是复读。
  - 改写重复：为每个母题指定唯一主位（见 02 §13.2 信息归属矩阵），其余位置只写指针或承担不同功能的句子；限制类母题只在 Limitations 一次完整陈述。
- **Before（三节重复）**：`The method combines an action-conditioned Q ensemble, a conservative query--hold gate, and training-time audit queries without handcrafted critical-state rules.`
- **After（Abstract）**：`An action-conditioned Q ensemble estimates the value of querying and the value of holding; ensemble disagreement penalizes unreliable persistence.`
- **After（Method）**：`The gate $g_\psi(s_t, h_t, a_{t-1})$ returns 1 (query) or 0 (hold) from the estimated values and the ensemble standard deviation $\sigma_\phi$ (Algorithm 1).`
- **After（Conclusions）**：`Reliability and ablation analyses attribute the query reduction to the value comparison and the decline in unsafe holds to the disagreement penalty.`

### 家族 8：语域与格式接缝（Register & formatting seams）

- **识别信号**：重写段与旧段显著“不像同一个人写的”：
  - `---` / `\emph{}` / 句长密度在相邻章节间突变；
  - **2,000 字符不换行的单行 LLM 粘贴段落**与全篇 80 字符硬折行并存；
  - 残留中文/编辑注释（`% <-- 修改此处`、`% 待改`、`TODO`、`FIXME`）；
  - 模板遗留注释、孤立字符行（单独一行 `f`）、关键词行残留占位注释；
  - 图注标点错误（`(a),`）、Unicode 破折号、引用格式不统一。
- **自动诊断**：

| Pattern ID / 阈值 | 检测内容 | 严重度 | 阈值 |
|---|---|---|---:|
| `seam_emdash_jump` | 相邻章节 em dash 密度差 `\|emdash/1k(S_i) − emdash/1k(S_{i+1})\|` | 阈值 | ≤ 2.0（规范建议两节均 ≥ 300 词；`audit_paper.py` 默认 `words ≥ 60` 即参与检测） |
| `seam_emph_jump`（general） | 相邻章节 `\emph{}` 每千词密度差 | 阈值 | ≤ 2.0 |
| `max_avg_sentence_words` / `min_avg_sentence_words` | 全文平均句长 | 阈值 | 10–32 words |
| `max_sentence_words` | 最长句 | 阈值 | ≤ 65 words |
| `mega_line_chars` / `unwrapped_mega_line` | 单行源码长度 | medium | 分三层：暴露/seam 统计 `400` 字符（且 ≥30 词）；结构正则 `> 800` 字符；词典硬上限 `> 1,000` 字符 |
| `cjk_comment` | `%[^\n]*[\u4e00-\u9fff]`（raw source） | medium | 0 |
| `editing_comment_marker` | `%[^\n]*(?:<--\|-->\|TODO\|FIXME\|XXX)`（raw source） | medium | 0 |
| `stray_single_letter_line` | `^[ \t]*[a-z][ \t]*$`（multiline） | low | 0 |
| `caption_label_comma` | `\([a-h]\),\s+[A-Z]` | low | 0（图注内） |
| `em_dash_unicode` | `[\u2013\u2014]` | medium | 0 |

- **阈值**：任一接缝指标越界即视为“重写未收尾”，在投稿前必须统一：折行宽度（建议 80–100 列）、`---` 与 `\emph{}` 使用规则、句长分布、图注标点、命令一致性。
- **修复**：把 2,000 字符单行段按 80 列重新折行；删除所有编辑注释与模板残留；统一 `Fig.~\ref{}` / `Figure~\ref{}`（句首用 `Figure`，句中用 `Fig.~`）；统一 `\emph{}` 只用于关键定义强调（每千词 ≤ 2 次）；把残留孤立字符并入或删除并回读该段。
- **Before（实际审计样例）**：`% <-- 修改此处`、`% quadrupole exciton \sep polariton \sep \WGM \sep \BEC`、单独一行 `f`、`\caption{... (a), Full-query PPO ...}`。
- **After**：全部删除/修正；`\caption{... (a) Full-query PPO ...}`；整篇重新按统一宽度折行。

### 2.9 八大指纹家族总表

| # | 家族 | 核心线索 | 主要 Pattern IDs / 指标 | 快速阈值 | 优先级 |
|---|---|---|---|---|---:|
| 1 | 成对 em dash / 定理打断 | `--- ... ---` | `em_dash_pair`, `em_dash_prose`, `em_dash_unicode` | Intro/Abstract/Concl = 0；全文 ≤ 4 | P0 |
| 2 | 否定平行 / 伪强调句 | `not X, but Y`; `What ... is ...` | `negative_parallelism_*`, `pseudo_cleft_*` | 前三节 = 0；全文 ≤ 1 | P0 |
| 3 | 三元组过载 | 双三元组同句；`A; B; and C` | `triad_semicolon`, `stacked_triads`, `first_second_third_mechanical` | 每段 ≤ 1 个真实三元组 | P1 |
| 4 | 防御性免责声明 / 嵌套括号 | `without claiming`; `no ... claimed` | `not_a_heuristic`, `without_claiming`, `claim_neither_nor`, `no_metric_claimed`, `remark_defensive_opener`, `double_paren_defensive` 等 | 前三节 = 0；同类声明全文 ≤ 1（Limitations）；Limitations 外防御词 <8（v2.1）；成对实测代价不算命中 | P0 |
| 5 | 文学隐喻 / 推销措辞 | *hard brake*, *three-rung ladder*, *revolutionize* | `category=metaphor` 28 条 + `excess_vocab` 中 metaphor/promotional/business 词条 | high/medium 隐喻在前三节 = 0 | P0 |
| 6 | 段末单调 / 双层对冲 / 连接词开头 | `suggests that ... may`; `Overall,` | `suggests_that_may`, `can_potentially`, `*_opener`, `expletive_it_is_important_to` | 每句 ≤ 1 情态词；连续 3 段不得同模式收尾 | P1 |
| 7 | 跨节复制粘贴 | 8 词 shingle 重合；>12 词原句；改写母题复述 | `cross_section_duplication_pct`（n-gram 检测）；母题计数（§6.7） | 章节对 ≤ 8%（白名单除外）；同一母题跨节正式陈述 <4 次 | P1 |
| 8 | 语域 / 格式接缝 | `---`/`\emph{}`/句长突变；单行巨段；注释残留 | `seam_emdash_jump`, `mega_line_chars`, `unwrapped_mega_line`, `cjk_comment`, `editing_comment_marker`, `stray_single_letter_line`, `caption_label_comma` | 见 §6 | P0 |

---

## 3. 航空航天 / 控制工程“人类作者声音”标准

### 3.1 句子节奏与句长分布

- **目标**：平均句长 15–25 words（全文 10–32 可接受），句长标准差明显大于 0；长短句交替。
- **推荐分布**：每段包含 1–2 个 8–14 词的定义/判断短句，以及 1–2 个 25–40 词的机制或条件句；避免连续 3 句超过 40 词；单句软上限 65 词（`general.max_sentence_words = 65`；`audit_paper.py v2.1` 对 Abstract / Introduction / Conclusions 中 >65 词报 **warn**，>80 词为 **fail**；其余章节在 general 风格表按 ≤65 报告）。
- **不要均匀**：所有句子都在 22 词左右、所有段落都是 5 句，是明显的模板节奏。Human engineering 段落的节奏示例：
  - 主题句（短，直接判断）：`The gate reduces policy queries without a preset interval.`
  - 机制句（中长，带符号）：`At step $t$, it compares the ensemble values $\hat{Q}^Q(s_t,a_t)$ and $\hat{Q}^H(s_t,a_{t-1})$ and holds when the gap exceeds $\tau$ after subtracting $\beta\sigma_\phi$.`
  - 证据句（中，带数字）：`On 10 seeds, the mean query rate falls from 100% to 31.7% (Table II).`
  - 限定句（短，具体条件）：`This comparison assumes that the history encoder is a sufficient statistic for the held policy (Section V).`
- **反例**：一段 6 句、每句 20–24 词、每句都是 `The proposed X ... which ... , thereby ...` 的相同骨架——这是 AI 模板的典型指纹。

### 3.2 具体主语-谓语-宾语，与主动/被动平衡

- **优先主动语态 + 明确主语**：IEEE / AST / JGCD 都接受第一人称 `We`（`We formulate...`、`We minimize...`、`We report...`），尤其在贡献、方法选择与结果陈述处。
- **被动语态只用于“动作执行者不重要”的程序描述**：`The initial states are sampled uniformly...`、`PPO updates are restricted to query states.`。全文主动:被动建议约 6:4 至 7:3；不要整段被动堆叠（`It is shown that ... is achieved by ...`）。
- **消灭名词化与空洞主谓**：

| AI / 名词化写法 | 工程直述 |
|---|---|
| `The utilization of ensemble disagreement facilitates the mitigation of unreliable holds.` | `The gate subtracts $\beta\sigma_\phi$ from the persistence value to discourage holds with high ensemble disagreement.` |
| `It can be observed that a reduction in query frequency is achieved.` | `Table II shows that the gate reduces the query frequency by 68.3%.` |
| `The proposed framework exhibits superior performance.` | `The gate reaches a win rate of 0.61 versus 0.59 for full-query PPO (5 seeds; 95% CI overlaps).` |
| `There exists a necessity to determine when to query.` | `The agent must decide at each step whether to query the policy.` |
| `A comparative analysis was conducted between A and B.` | `We compare A with B in Table III.` |

- **工程对象的“具体主语”清单**：`the gate`, `the Q ensemble`, `the Bellman target`, `the PPO update`, `the rollout`, `the observed state`, `Table II`, `Theorem 1`, `Assumption 2`, `the 0.2 s decision interval`——用它们做主语，比 `the framework / the paradigm / it / this approach` 更可信。

### 3.3 分章节时态矩阵（Tense Matrix）

| 章节 / 内容 | 主时态 | 示例 |
|---|---|---|
| Abstract：问题与背景 | 一般现在时 | `Querying a policy at every primitive step creates redundant decisions.` |
| Abstract：本文方法与结果 | 方法一般现在时；具体实验过去时/现在时均可，但全篇统一 | `We propose a query--hold gate... Experiments show that the gate reduces...` |
| Introduction：领域现状与事实 | 一般现在时 | `BVR engagements involve longer tactical horizons and partial observability.` |
| Introduction：已有工作做了什么 | 一般过去时 / 现在完成时 | `Fixed repetition executes an action for a preset number of steps [X].` / `Recent work has explored learned repetition durations [Y].` |
| Introduction：研究缺口 | 一般现在时 | `These methods do not compare the value of querying with the value of holding.` |
| Introduction：本文贡献与结构 | 一般现在时 | `We formulate... Section II presents...` |
| Related Work：对既有方法的一般性陈述 | 一般现在时（作者观点）/ 现在完成时（研究线） | `Dense RL recognizes that not all states contribute equally.` |
| Problem Formulation / Method：定义、公式、算法 | 一般现在时 | `The state $s_t$ contains... The gate outputs $u_t \in \{0,1\}$.` |
| Theorems / Lemmas / Proofs | 一般现在时（假设引导 + 陈述） | `Suppose that Assumption 1 holds. Then the operator is a contraction.` |
| Experiments：做了什么（流程、设置、训练） | 一般过去时 | `We trained each configuration for 5 seeds on a 32-core workstation.` |
| Experiments：图表与结果读法 | 一般现在时 | `Table II reports the mean query rate over 5 seeds.` |
| Results 解读 | 一般现在时 + 过去时报告观测值 | `The gate lowers the query rate to 31.7%, while win rate differs by 1.4 percentage points.` |
| Conclusions：本文做了什么 | 一般过去时 | `This paper proposed a value-based query--hold gate...` |
| Conclusions：结论与限制 | 一般现在时 | `The gate is policy-dependent: the Q ensemble must track the composite policy.` |
| Future Work | 一般将来时 / 现在时（计划） | `Future work will examine richer history encoders.` / `Future work examines...` |

**规则**：同一小节内不要频繁在现在时、过去时、现在完成时之间来回跳；同一图表/结果句的时态全篇统一。

### 3.4 SI 单位、符号、缩略语与排版规范

1. **单位正体 + 不换行空格**：`300~\mathrm{s}`、`0.2~\mathrm{s}`、`5~\mathrm{m/s}`、`240~\mathrm{km}`；单位绝不用斜体，数字与单位之间用 `~`。
2. **范围与连接号**：数值范围用 en dash `--`（`[13--16]`、`240--300~\mathrm{km}`）；复合名词用 `--`（`query--hold`、`policy--gate`）；em dash `---` 原则上不用（见家族 1）。
3. **图表引用**：句中用 `Fig.~1` / `Table~II`；句首写 `Figure~1` / `Table~II`；全篇一致（不要混用 `Fig. 1` 与 `Figure 1`）。
4. **缩略语**：在 Abstract 中首次出现给全称+缩写（`beyond-visual-range (BVR)`），正文首次出现再定义一次（IEEE/Elsevier 惯例）；不要在正文反复重定义；摘要与正文分别定义是常见要求。
5. **数学排版**：
   - 向量/矩阵粗体一致（`\mathbf{x}`、`\mathbf{A}` 或 `\boldsymbol{x}` 任选一种贯穿全文）；实数空间 `\mathbb{R}^n`；转置用 `\top`，不用 `'`；
   - 行间公式是句子的一部分：句末公式加 `.`，后接 `where` 的公式加 `,`；不要在公式前乱加冒号（`We have $y=mx+c$.` 而非 `We have: $y=mx+c$.`）；
   - 只给被引用的公式编号（或关键里程碑），不要每个公式都编号；
   - 每个符号首次使用前定义；避免一符多义与符号膨胀；符号表仅在符号确实很多时使用。
6. **定理环境**：Assumption / Definition / Lemma / Theorem / Corollary / Proof 编号与引用规范；Proof 以 `Proof.` 开头、以空方框 `\square` 结束；证明中引用引理编号而非重复陈述。
7. **数字与统计**：数值精度一致（例如 31.7%、0.2 s）；`±` 明确是标准差还是标准误；写明 seeds 数、CI 水平与显著性检验；不要混用 `%` 与 `\%`（LaTeX 源码中必须 `\%`）。
8. **图注/表注**：自包含、句首大写、子图 `(a) Label`（不带逗号）、缩略语在图注中定义、表头带单位（`Query rate (%)`、`Win rate`）、不要用戏剧化形容词。

### 3.5 诚实校准的 hedging vs 机器人式 hedging

Hedging 不是原罪；问题在于 **有没有携带信息**。

| 类型 | 特征 | 示例 |
|---|---|---|
| **诚实校准（保留）** | 给出量、区间、样本量、条件；告诉读者“结论的有效边界” | `With 5 seeds, the 95% bootstrap CI for the win-rate difference is [-3.9, 1.1] percentage points; we therefore do not claim a win-rate improvement.` |
| **诚实校准（保留）** | 明确限制来源与影响 | `The value comparison relies on the history encoder being a sufficient statistic; under strong partial observability this assumption may fail, which would bias the hold decision toward querying.` |
| **机器人式对冲（删除）** | 无数字、无条件、叠加情态 | `These results suggest that the proposed gate may potentially provide a promising direction, which is consistent with the possibility that ensemble disagreement could be informative.` |
| **防御性模板（删除）** | 预判审稿人质疑但没有实质内容 | `Without claiming universal applicability, we make no claim that these results extend broadly; no generality metric is claimed here.` |

**判定规则**：
1. 每个 hedge 必须回答三者之一：(a) 不确定性有多大（CI / std / seeds / p 值）；(b) 在什么条件下成立（Assumption / 区间 / 工况）；(c) 什么证据会推翻它。
2. 同一从句 **最多 1 个情态词**；禁止 `suggests/appears/indicating + may/might/could potentially` 叠加。
3. 当 5 seeds 且 CI 重叠时，直接写“we do not claim a difference”或“intervals overlap”，不要写 `statistically significant`（参见 Colas et al. 2018；Henderson et al. 2018）。
4. 报告统计时优先使用分层 bootstrap 95% CI、IQM 或完整分布（Agarwal et al. 2021），并在文中说明 seeds 数与检验方法；进程、硬件、运行时间在实验设置中给出（Pineau et al. 2021 / NeurIPS checklist）。
5. 若确实只做了定性分析，直说做了什么分析、要看什么现象，而不是贴 `strictly qualitative` 标签。

### 3.6 定理、证明与 Remark 的写作纪律

- **定理 = 假设 + 结论**：所有适用范围写成编号 Assumption 或定理条件，不要用“not a universal law”“not a heuristic”“conservative by construction”之类口号替代数学条件。
- **Remark 的用途**：解释技术含义、放宽条件、与文献对比；**一条 Remark 只讲一件事**；不要写成“给审稿人的辩护便条”。
- **证明**：按“定义/引理 → 代数或概率推导 → 结论”推进；每一步依赖明确；不要写“the proof gently accounts for ...”这类修辞；避免证明内嵌套括号，必要时用 `\begin{enumerate}` 或分步 `Step 1`。
- **限制的位置**：放在 Conclusions 最后一段或独立 `Limitations` 小节，每条限制配一个机制解释与（可选）未来工作；不要在每章末重复同一句否认。完整 Gap Table 存于 `internal_audit/GAP_TABLE_INTERNAL.md`，**不放进 Method 正文**；Method 末尾只写 2–3 句中性 `Scope of analysis` 指针（03 §5.6）。
- **Before**：`Remark. We do not claim that the bound is tight; claim neither universality nor necessity; no tightness metric is claimed here; the result is not a universal law.`
- **After**：`Remark. The bound depends on $\epsilon$ through $(1-\gamma)^{-1}$; the gating analysis uses only the sign of the value difference, so tightness is not required. Assumption 1 states the scope.`

### 3.7 图注、表注与指标报告

- 图注结构：`Fig. 4. Query rate versus step for (a) full-query PPO, (b) fixed repetition (hold length 5), and (c) the query--hold gate. Curves are means over 5 seeds; shaded bands denote ±1 standard deviation.`
- 禁止在图注中使用 `dramatically`, `significantly better`, `showcases`；用数字说明（`0.61 vs. 0.59`）。
- 表格列头写单位，表注写 seeds/CI；`±` 语义（SD 或 SE）在图注中明确。
- 子图标签 `(a)`, `(b)` 后直接接文字（不接逗号）；正文引用 `Fig. 4(a)`。

---

## 4. 35+ 改写对照表：AI-ish → Plain Human（AST / TAC / JGCD 场景）

> 所有“AI-ish”句均演示 Layer 1 和/或 Layer 2 指纹（括号内为触发模式/词条）；“Plain Human”句为可直接用于 AST / TAC / JGCD 风格的技术写作示例。数字均为示例格式，请替换为论文中的真实数值。

### A. Abstract（6 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 1 | In this paper, we delve into the intricate decision-timing landscape of beyond-visual-range air combat, showcasing a comprehensive and seamlessly integrated framework that revolutionizes policy querying. *(delve, intricate, landscape, showcase, comprehensive, seamless, revolutionize)* | This paper studies when a high-level policy should be queried in beyond-visual-range (BVR) air combat. We propose a query--hold gate that compares the estimated value of re-evaluating the policy with that of persisting the previous action. |
| 2 | It is important to note that our method is not merely a heuristic for reducing computation; rather, it is a principled and pivotal paradigm shift in reinforcement learning. *(expletive_notably / not merely / pivotal / paradigm shift)* | The gate uses an action-conditioned Q ensemble to estimate both values under the composite behavior of the policy and the gate. The decision is made online at every step rather than at a preset interval. |
| 3 | Extensive experiments demonstrate that the proposed method achieves superior performance across a wide range of scenarios, underscoring its robustness and generalization capability. *(puffery; triad; unquantified)* | Across 10 seeds and three opponent policies, the gate lowers the mean query rate from 100% to 31.7% (95% CI [29.2, 34.1]) and changes the win rate by -1.4 percentage points (95% CI [-3.9, 1.1]). |
| 4 | These findings shed light on the pivotal role of ensemble disagreement, offering valuable insights into the interplay between value estimation and adaptive decision timing. *(shed light, pivotal, interplay)* | Removing the disagreement term increases the rate of holds that occur when the policy should be queried from 2.1% to 6.8% of steps (Table IV). |
| 5 | Our contribution is not just a smaller number of policy evaluations; it is a fundamentally new way to decide when a decision is needed. *(negative_parallelism_not_just_but)* | Policy-query frequency is set by the estimated value difference rather than by a fixed interval, and training-time audit queries retain action coverage. |
| 5b | Under explicit assumptions, we establish contraction and a gating-loss bound; however, global Lyapunov stability is left open, STM32 timing is unmeasured, no compute savings are claimed, and we do not claim statistical separation ([PLACEHOLDER: repository URL]). *(abstract_negative_scope / defensive_disclaimer / placeholder tail)* | Under explicit assumptions, we establish composite-operator contraction and a gating-loss bound. Across five seeds, the gate reaches [X]% win rate (95% CI [L, U]) at a [Y]% deployment query rate, compared with [Z]% for full-query PPO; results pertain to the 1-vs-1 simulated scenario in Section 2. |
| 5c | The gate cut median step time by [measured percentage] while all five ensemble members still ran every tick. *(only the favorable measured side; selective reporting — v2.1 paired core tradeoff)* | The gate cut median step time by [measured percentage] ([baseline latency] to [proposed latency] ms) while p95 and p99 rose to [tail latency] and [tail latency] ms (from 2.14 and 2.86 ms), with all five ensemble members still running every tick. |

### B. Introduction（6 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 6 | BVR air combat represents a highly complex and dynamic domain characterized by a myriad of intricate interactions, which poses a formidable challenge that has garnered significant attention. *(myriad, intricate, garner, puffery)* | A 300 s BVR engagement with a 0.2 s decision interval contains up to 1500 high-level policy evaluations. Many consecutive evaluations reproduce the previous action and add little new tactical information. |
| 7 | Although prior work has made commendable progress, a comprehensive understanding of decision timing remains elusive, and a critical gap persists in the existing literature. *(commendable, comprehensive; empty gap statement)* | Fixed action repetition holds an action for a preset number of steps, and state-triggered interruption ends a hold when the state leaves a safety region. Neither approach compares the value of querying the policy with the value of holding the previous action. |
| 8 | This problem is not merely about reducing the number of decisions; it is about fundamentally rethinking when a decision should be made. *(negative_parallelism_not_just_but)* | The problem is to decide, at each step, whether the current tactical action remains valid or the policy must be queried again. |
| 9 | The remainder of this paper is structured as follows. Section II delves into the problem formulation; Section III showcases the proposed framework; Section IV presents comprehensive experiments; and Section V concludes the paper. *(delve, showcase, comprehensive; mechanical four-part template)* | Section II formulates the partially observable decision problem. Section III derives the composite-policy action-value estimator and the query--hold gate. Section IV reports training, reliability, and ablation results, and Section V summarizes the findings. |
| 10 | This work addresses the challenge by utilizing the synergy of value estimation, uncertainty quantification, and adaptive gating, thereby facilitating more efficient decision-making. *(utilize, synergy, facilitate, nominalization)* | We estimate the value of querying and the value of holding with a shared Q ensemble, and subtract a disagreement penalty from the persistence value before each gate decision. |
| 11 | To the best of our knowledge, and without claiming universal applicability, this is the first framework that is not tied to handcrafted critical-state rules. *(without_claiming, not_tied_to, first-claim)* | The gate requires no handcrafted critical-state labels: all value comparisons are learned from interaction data, and the disagreement term handles unreliable persistence. |

### C. Related Work（4 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 12 | A plethora of pioneering studies have explored temporal abstraction, shedding light on a vibrant research landscape. *(plethora, pioneering, shed light, vibrant, landscape)* | Temporal abstraction methods fall into three groups: fixed action repetition, learned action-repetition durations, and state-triggered interruption. |
| 13 | Dense reinforcement learning has been shown to bolster learning efficiency by underscoring the pivotal importance of critical states, paving the way for query--hold architectures. *(bolster, underscore, pivotal, pave the way)* | Dense RL reweights transitions at critical states and shows that the resulting gradient estimator is unbiased. Its critical-state discriminator is derived from expert rules, expert knowledge, or expert data. |
| 14 | These studies are closely aligned with our work, and taken together, they underscore the seamless interplay between value estimation and policy improvement. *(taken_together_opener, underscore, seamless, interplay)* | These methods change the reward, the training distribution, or the action duration. They do not compare the value of querying with the value of holding under the composite policy. |
| 15 | While existing approaches have achieved commendable results, they suffer from inherent limitations that remain unresolved in the current landscape. *(commendable, landscape; vague gap)* | Expert-designed gates require tactical labels that are expensive to collect and may not cover all engagement geometries. |

### D. Method（6 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 16 | The gate compares two values --- a value that is learned online and never tied to handcrafted rules --- and holds the previous action when persistence is better. *(em_dash_pair, not_tied_to)* | Let $Q_\phi^Q(s,a)$ and $Q_\phi^H(s,a)$ denote the ensemble estimates for querying and holding. The gate holds $a_{t-1}$ when $Q_\phi^H(s_t,a_{t-1}) - Q_\phi^Q(s_t,a_t) > \tau$. |
| 17 | What distinguishes our estimator is that it evaluates the composite behavior induced jointly by the PPO policy and the query--hold gate. *(pseudo_cleft_what_is)* | The target $y_t$ is computed from the trajectory generated by the policy $\pi_\theta$ and the gate $g_\psi$: the bootstrap step uses the action actually executed at $t+1$, which may be a held action. |
| 18 | The disagreement term, i.e., the standard deviation across ensemble heads (without claiming that it is a calibrated uncertainty estimate), is subtracted from the persistence value. *(without_claiming; nested parenthetical)* | We subtract $\beta \sigma_\phi(s_t,a_{t-1})$ from the persistence value, where $\sigma_\phi$ is the standard deviation across the $K$ ensemble heads and $\beta > 0$ controls the penalty. |
| 19 | Audit queries serve as a mechanism that repeatedly probes the policy --- echoing a scheduled exploration scheme --- so that candidate actions do not become starved of evidence. *(em_dash_pair, echoing, starving evidence)* | Every $N_{\mathrm{audit}}$ steps at which the gate holds, the agent executes the policy action instead of the held action. This keeps the action log for the query branch populated. |
| 20 | The optimization procedure leverages the utilization of advantages derived from complete trajectories, facilitating stable gradient updates and enabling seamless integration with standard PPO. *(leverage, utilize, facilitate, seamless; triad)* | PPO updates are restricted to query states. The advantage at each query state is computed from the complete rollout, including steps at which the gate held the previous action. |
| 21 | When ensemble disagreement exceeds the threshold, the gate applies a hard brake and forces re-querying, exposing the cost of unreliable hold decisions. *(hard_brake, exposes_the_cost)* | If $\sigma_\phi(s_t,a_{t-1}) > \sigma_{\max}$, the gate queries the policy regardless of the estimated value difference. |

### E. Theorems / Remarks / Proofs（5 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 22 | Theorem 1 (informal). The query--hold gate is not a heuristic rule --- it is conservative by construction and is not tied to a specific opponent. *(not_a_heuristic, em_dash_pair, conservative_by_construction, not_tied_to)* | Theorem 1. Suppose Assumption 1 holds and $\|Q_\phi^Q - Q^\pi\|_\infty \le \epsilon$. Then the gated policy $\pi_g$ satisfies $\|V^{\pi_g} - V^{\pi}\|_\infty \le 2\epsilon/(1-\gamma)$. |
| 23 | Remark. We do not claim that this bound is tight; claim neither universality nor necessity; no tightness metric is claimed here. *(we_make_no_claim, claim_neither_nor, no_metric_claimed)* | Remark. The bound depends on $\epsilon$ through $(1-\gamma)^{-1}$. Tightness is not required for the gating analysis, which uses only the sign of the value difference (Appendix A.2). |
| 24 | The gate holds the previous action (which, as noted in Section III (and verified in Appendix A.4), is not a heuristic) whenever persistence is estimated to be better. *(double_paren_defensive, not_a_heuristic)* | The gate holds $a_{t-1}$ whenever $\hat{Q}^H - \hat{Q}^Q > \tau$; Appendix A.4 bounds the resulting value error. |
| 25 | What matters in Theorem 2 is not the exact form of the gate, but the contraction property of the induced Bellman operator. *(pseudo_cleft_what_is / negative_parallelism)* | Theorem 2 uses only the contraction property of the induced Bellman operator $\mathcal{T}^{\pi_g}$. The gate enters through the bound on $\|Q_\phi - Q^{\pi_g}\|_\infty$. |
| 26 | Proof. It is worth noting that the proof does not claim that the trajectory distribution remains unchanged; rather, it proceeds by gently accounting for the states that are progressively admitted by the gate. *(it_worth_noting, we_make_no_claim, progressively_admit, "gently")* | Proof. Let $\mathcal{S}_{\mathrm{q}}$ be the set of query states. Between query states the action is fixed, so the induced kernel $P_g$ equals the composition of the environment kernel with the held-action map. Lemma 2 bounds $\|P_g - P^{\pi}\|_\infty$ on $\mathcal{S}_{\mathrm{q}}$. |

### F. Experiments / Ablations（6 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 27 | Extensive ablation studies demonstrate the pivotal role of each component, underscoring that removing the disagreement term leads to a noticeable degradation across a wide range of metrics. *(pivotal, underscore, unquantified)* | Removing the disagreement term raises the unsafe-hold rate from 2.1% to 6.8% and lowers the win rate by 3.7 percentage points (Table IV). |
| 28 | Notably, the proposed method achieves remarkable query reduction while maintaining competitive performance. Importantly, this trend holds across all scenarios. *(notably_opener, importantly_opener, remarkable)* | The gate reduces the mean query rate to 31.7%, 28.4%, and 34.9% in scenarios A, B, and C, respectively. The win rate differs from full-query PPO by less than 2 percentage points in each scenario (Table II). |
| 29 | These results suggest that the value estimator may potentially provide informative estimates, which is consistent with the possibility that ensemble disagreement captures estimation error. *(suggests_that_may, can_potentially, consistent_with_ing_ed; triple hedge)* | The Spearman correlation between disagreement $\sigma_\phi$ and absolute TD error $\lvert\delta\rvert$ is 0.41, 0.38, and 0.44 in the three runs (Table III). Disagreement is therefore informative but is not a calibrated error estimate. |
| 30 | We utilize 5 random seeds due to computational constraints and report statistically significant improvements. *(utilize; overclaim with small n)* | We run 5 seeds per configuration on a 32-core workstation (about 14 h per seed). Because the seed count is small, we report 95% bootstrap confidence intervals and Welch's $t$-test $p$-values, and we do not claim a difference where intervals overlap. |
| 31 | Table II showcases the superiority of our method over baselines, where Full-query PPO, fixed repetition, random gating, and the expert gate are comprehensively compared. *(showcase, superior, comprehensive)* | Table II compares the gate with full-query PPO, fixed repetition (hold length 5), random gating at the same hold rate, and an expert-designed critical-state gate. |
| 32 | A comprehensive set of metrics, including win rate, average reward, survival time, and query frequency, is adopted to holistically evaluate the framework. *(comprehensive, holistic; nominalization)* | We report win rate, average return, engagement duration, and query frequency. Each value is the mean over 5 seeds; $\pm$ denotes one standard deviation. |

### G. Case Study / Discussion（4 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 33 | The case study reveals a tactically salient moment in which the agent refrains from querying the policy during a sustained missile-support phase, echoing the behavior of a human pilot. *(salient, echoing, anthropomorphic claim)* | Fig. 6 shows a 41 s segment in which the target remains inside the missile launch zone. The gate holds the missile-support action for 37 consecutive steps and re-queries when the target changes heading. |
| 34 | The three-rung decision-timing ladder, together with the interplay between value estimation and disagreement, exposes the cost of holding actions in tactically salient regions. *(three_rung_ladder, interplay, exposes_the_cost, salient)* | Fixed repetition holds for a preset number of steps. State-triggered interruption ends a hold when a handcrafted condition is met. The query--hold gate holds when the estimated persistence value exceeds the query value after the disagreement penalty. |
| 35 | The repair term absorbs blind spots in the held regions, effectively inverting the source of bias introduced by action persistence. *(absorbing_blind_spots, invert_that_source)* | The audit term executes the policy action in states where the gate would otherwise hold. This keeps distinct actions in the Q target for queried actions; without it, the target uses fewer distinct actions. |
| 36 | While these findings are interesting and promising, we make no claim that they extend broadly beyond the considered setting; additional studies are needed. *(we_make_no_claim, extends_broadly, vague)* | All experiments use one 1-vs-1 scenario and a rule-based opponent. Whether the gate generalizes to multi-aircraft engagements or human opponents is untested; Section V lists this as future work. |

### H. Conclusions（4 条）

| # | AI-ish（English） | Plain Human AST / TAC / JGCD（English） |
|---|---|---|
| 37 | This paper has proposed a transformative and holistic framework that integrates value estimation, uncertainty-aware gating, and coverage-preserving audit queries; experiments demonstrate its effectiveness, efficiency, and robustness. *(transformative, holistic; triad; policy-word ending)* | This paper proposed a value-based query--hold gate for partially observable discrete-action control and evaluated it in a 1-vs-1 BVR air-combat simulation. The gate reduced policy-query frequency while maintaining task performance relative to full-query PPO, fixed repetition, random gating, and an expert-designed gate. |
| 38 | It is important to note that the proposed method does not rely on expert experience, expert knowledge, or expert data, nor does it require handcrafted critical-state rules. *(expletive, repeated denial from Intro)* | Since all values are learned from interaction data (Section III.D), the gate requires no tactical labels or handcrafted critical-state rules. |
| 39 | Overall, taken together, these results underscore the potential of the framework to pave the way for future research in intelligent air combat. *(overall_opener, taken_together_opener, underscore, pave the way)* | Disagreement correlates with absolute TD error (Spearman $\rho \approx 0.4$ in all runs), and the ablations attribute the query reduction to the value comparison and the lower unsafe-hold rate to the disagreement penalty. |
| 40 | Future work will delve into a myriad of directions, harnessing the power of advanced representation learning to unlock unprecedented capabilities. *(delve, myriad, harness, unlock, unprecedented)* | Future work will examine three limitations: richer history encoders under strong partial observability, online recalibration of the gate threshold as the policy changes, and extensions to multi-aircraft and continuous-action engagements. |

---

## 5. 去 AI 味编辑流程与人工化检查

### 5.1 九步编辑流程（建议按序执行）

1. **冻结科学与数字**：先锁定所有实验结果、公式、引用与术语；后续只改表达，不改数值与引用。若需补引文，回到原始文献核验，不得为了“像人写的”编造引用或实验细节。
2. **跑自动审计**：`python tools/audit_paper.py <paper.tex> --lexicon tools/ai_lexicon.json --json audit_report.json`（具体参数以 `audit_paper.py --help` 为准）。
3. **处理 Layer 1 词表**：对每个 `excess_vocab` 命中，先问“删掉是否损失信息？”；多数情况下删除或换成具体技术动词/数值。不要用另一批同义词（`investigate`, `explore`, `examine` 反复替换）制造新的模板。
4. **逐家族处理 Layer 2**：按 §2 顺序过一遍 8 个家族；优先 P0（成对 em dash、否定平行/伪强调句、防御性声明、文学隐喻、语域接缝），再 P1（三元组、段末对冲、复制粘贴）。同时核对：主正文防御词 <8（§2 家族 4 反过度防御规则）、摘要成对实测代价（§6.6）、`max_sentence_words`（Abstract / Introduction / Conclusions 中 >65 warn、>80 fail）。
5. **跨节查重**：用 8 词 shingle 对比 Abstract–Intro–Method–Conclusions；把“同一事实的四种角色”分别重写：摘要=问题/方法/结果数值；引言=动机/缺口/贡献；方法=定义/公式；结论=发现/边界/未来工作；再做**母题级**重复检查（§6.7：同一概念/机制/限制跨节正式陈述 <4 次）。
6. **定理与 Remark 复核**：检查每个 Theorem 是否只含 Assumption + 结论；Remark 是否只解释技术含义；删除所有嵌在定理/证明里的防御性括号和口号。
7. **语域与格式归一化**：统一折行宽度（80–100 列）；删除 `% <--` / CJK / TODO 注释与模板残留；修正 `(a),` 图注、Unicode 破折号、孤立字符；统一 `Fig.~`/`Figure~`、`\emph{}` 使用规则、`\%` 写法、单位正体与 `~`。
8. **人工回读 + 审稿人模拟**：出声朗读全文；对每个结论问三个问题：“我信吗？证据是哪张表/哪条定理？边界条件写在哪？”；若答案只能回到形容词或情态词，重写该句。
9. **合规核查**：按目标期刊 GenAI 政策核对披露要求（见 §5.5），并在 Acknowledgments / 声明位置补齐披露（如适用）。

### 5.2 人工化检查清单（投稿前打勾）

**词汇与句法**
- [ ] `excess_vocab` 中 high 词条在 Abstract / Intro / Conclusions 为 0；全文 medium/low 词条已逐条复核（保留的属于技术术语或引用标题）。
- [ ] 没有用“同义词替换器”批量替换（如把 *delve* 换成 *investigate* 却在同一段出现 4 次）。
- [ ] 每句 ≤ 1 个情态词；没有 `suggests/appears + may/might/could potentially` 叠加。
- [ ] 平均句长 10–32 词，最长句 ≤ 65 词（>65 为 `audit_paper.py v2.1` warn；Abstract / Introduction / Conclusions 中 >80 词 fail）；长短句有变化，不是所有句子 20–24 词。
- [ ] `Overall,` / `Notably,` / `Taken together,` / `In parallel,` / `In summary,` 未连续出现；全篇合计符合阈值。

**结构与修辞**
- [ ] 成对 `---...---` = 0；全篇 `---` ≤ 4，且不在定理/证明内。
- [ ] `not X, but Y`、`What ... is ...`、`It's not just X; it's Y` 在 Abstract / Intro / Conclusions = 0，全篇 ≤ 1 且语义真实。
- [ ] 没有 `without claiming` / `claim neither ... nor` / `not a universal law` / `strictly qualitative` / `no ... metric is claimed` / `not a heuristic` / `not tied to`。
- [ ] 没有嵌套括号；所有限制集中在 Limitations 段/小节各出现一次。
- [ ] **非防御性摘要**：摘要只写问题 → 方法 → 正面/事实性结果 → 一句中性适用范围；无 `not established` / `unmeasured` / `no ... claimed` / `without claiming` / `left open` 等未请求否定清单；无 `[PLACEHOLDER]` 或占位链接（§6.6）。
- [ ] **成对核心取舍**：摘要若突出实测收益（如 `p50`/median 延迟下降），已同句给出成对实测代价（`p95`/`p99`、RAM），或已删去该收益宣传；实测代价不计入防御性命中（§6.6）。
- [ ] **反过度防御**：主正文（排除 Abstract / Conclusions / Appendix / Limitations 与 `\datareq` 框）防御性词项合计 <8 次（`audit_paper.py v2.1` ≥8 报 warn，不单独 fail）；每条限制只在 Limitations（或批准附录）写一次；Method 不含完整 Gap Table，末尾仅 2–3 句中性 `Scope of analysis` 指针（§2 家族 4；03 §5.6）。
- [ ] **跨节母题**：同一概念/机制/限制在 Abstract / Introduction / Method / §4 / Conclusions 五处中正式陈述 <4 次，即使措辞不同（§6.7）。
- [ ] 隐喻词替换为对象/操作/公式（见 §3.5 对照表）；没有 `revolutionize / transformative / groundbreaking / paradigm shift / unleash / unlock / seamless / holistic / synergy`。
- [ ] 三元组确实对应真实数量为 3 的事实；同句无两个三元组；`First/Second/Third` 仅在有真实顺序时出现。
- [ ] 段末句式多样；连续 3 段不是同一收束模板（`..., suggesting/indicating/consistent with ...`）。

**跨节一致性**
- [ ] 8 词 shingle 重叠率章节对 ≤ 8%（技术名白名单除外）；无 > 12 词原句跨节重复。
- [ ] 同一否认句（如 `no simulator truth state`）只在一处正式定义；其余处不复读。
- [ ] 组件清单在 Abstract/Intro/Method/Conclusions 中各自承担不同功能，而不是逐字重复同一串名词。

**数据、定理与引用**
- [ ] 每个核心结论都有数值 + 区间/种子数/检验；5 seeds 时报告 CI 与差值检验结果，不写“we do not claim”道歉句。
- [ ] 所有符号首次使用前定义；向量/矩阵粗体一致；`\top` 表示转置；公式有句读标点；只编号被引用的公式。
- [ ] 定理假设完整、证明可验证、Remark 只解释技术含义；没有口号代替条件。
- [ ] 所有引用真实可核验；未编造文献、数据或实验。

**语域与格式**
- [ ] 源码折行宽度统一（无 > 1,000 字符的单行巨段；无 2,000 字符粘贴段）。
- [ ] 无 `% <--`、`TODO`、`FIXME`、CJK 行内/注释残留、模板占位注释、孤立字符行。
- [ ] 无 Unicode 破折号；LaTeX 中 `--`（en dash）与 `---`（em dash）正确；`query--hold` 未被误计为 em dash。
- [ ] `\emph{}` 密度 ≤ 阈值，且 `\emph{et al.}`、`\emph{i.e.}`、`\emph{e.g.}` 未被计入 pad。
- [ ] 图注/表注：`(a) Label` 无多余逗号；图注自包含；表头带单位；`Fig.~`/`Figure~` 用法一致。
- [ ] Abstract 150–260 词；Intro 600–1,800 词；Conclusions 180–600 词；全篇主文 3,500–15,000 词（或符合目标期刊字数）。

**合规**
- [ ] 已按 Elsevier / IEEE / AIAA 政策评估是否需要 GenAI 披露，并在规定位置写明系统名称/版本、涉及章节与使用程度（如适用）。
- [ ] 所有 AI 辅助仅用于语言/可读性改进，作者对内容、引用、数据和图片负全部责任。

### 5.3 快速命令行复核（示例）

```bash
# 1) 自动审计（参数以 tools/audit_paper.py --help 为准）
python tools/audit_paper.py paper.tex --lexicon tools/ai_lexicon.json --json audit_report.json

# 2) 正则快速排查（Git Bash / ripgrep；注意转义）
rg -n -- '---' paper.tex                          # em dash 出现处（人工确认不是 --）
rg -n -- '\\emph\{' paper.tex                     # emphasis 使用
rg -n -- '%[^\n]*[\x{4e00}-\x{9fff}]' paper.tex   # 残留中文注释
rg -n -- '%[^\n]*(<--|-->|TODO|FIXME|XXX)' paper.tex
rg -n -- '\([a-h]\),\s+[A-Z]' paper.tex           # 图注/子图标点
python - <<'PY'
import re
lines = open('paper.tex', encoding='utf-8').read().splitlines()
for i, l in enumerate(lines, 1):
    if len(l) > 800 and not l.lstrip().startswith(('%', '\\')):
        print(i, len(l), l[:70])
PY
```

```python
# 3) 跨节 8 词 shingle 重复率（精简版，可并入 audit_paper.py）
import re, collections
src = open('paper.tex', encoding='utf-8').read()
src = re.sub(r'(?<!\\)%[^\n]*', '', src)
parts = re.split(r'\\section\{', src)[1:]
secs = {}
for p in parts:
    name = p.split('}', 1)[0].strip()
    body = p.split('}', 1)[1]
    body = re.sub(r'\\(?:cite[a-zA-Z]*|ref|label)\{[^}]*\}', ' ', body)
    body = re.sub(r'\$[^$]*\$', ' ', body)
    body = re.sub(r'\\[a-zA-Z]+\*?(?:\[[^\]]*\])?', ' ', body)
    toks = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", body.lower())
    secs[name] = set(tuple(toks[i:i+8]) for i in range(max(0, len(toks)-7)))
names = list(secs)
for i in range(len(names)):
    for j in range(i+1, len(names)):
        a, b = secs[names[i]], secs[names[j]]
        if not a or not b: continue
        ov = len(a & b) / max(1, len(b))
        if ov > 0.08:
            print('duplication %.1f%%: %s -> %s' % (100*ov, names[i][:28], names[j][:28]))
```

### 5.4 常见误区

1. **只换同义词**：把 *delve* 换成 *investigate*、把 *crucial* 换成 *important*，句法骨架与防御性结构不变，AI 味依旧。
2. **越洗越像机器**：盲目使用“humanizer / paraphrase”工具会引入新的模板、错误术语、语法瑕疵与虚假的句式起伏；人工按本指南重写才是可控路径。
3. **故意加错别字/碎句装人**：人为制造不完美本身会被审稿人视为写作质量差；偶尔一个突兀短句要服务于逻辑，而不是伪装。
4. **为了像人而编造细节**：虚构数值、引用、实验协议或对手配置是学术不端，比 AI 味严重得多。
5. **把限制删光**：去 AI 味不是删掉 limitations，而是把限制从“防御性补丁”改成“集中、具体、可验证的边界陈述”。
6. **忽略格式接缝**：内容重写完成后不统一折行、不清理注释，仍会被同一篇稿件里“新旧两种写法”出卖。

### 5.5 学术诚信与 GenAI 披露合规（Elsevier / IEEE / AIAA）

> **声明**：本指南的目的是提高**科学清晰度、简洁性与作者声音**，**不是**用来掩盖未披露的 AI 使用，也不是规避任何期刊禁止的 AI 使用。作者对稿件的准确性、完整性、引用与原创性承担全部责任。

- **Elsevier（AST、CJA、Automatica、EAAI 等）**：生成式 AI 仅允许用于改进可读性与语言表达，且须有人类监督；**不得**列为作者，**不得**用于生成科学图形、数据可视化或研究代码输出；超出基本拼写/语法检查的使用，必须在 **References 之前**设置披露声明。
- **IEEE（TAC、TAES、TNNLS、TCYB 等）**：需要在 **Acknowledgments** 中披露 AI 系统名称与版本、受影响的章节/内容以及参与程度（文本、图形、图像或代码）；基本拼写/语法检查通常豁免（仍建议披露）；AI 不得列为作者；审稿人不得把保密稿件上传至公共 AI 工具。
- **AIAA（JGCD 等）**：作者对准确性、完整性、引用与避免抄袭负全部责任；AI 不得列为作者；应依伦理指南作透明披露。
- **实务建议**：（1）投稿前按目标期刊最新作者指南核对披露格式；（2）若使用过 AI 辅助语言润色且超出拼写检查范围，如实写明系统名称/版本、涉及章节与辅助范围；（3）本指南的“去 AI 味”修订应由作者逐句理解、改写并负责，而不是把未披露的生成内容伪装为人工写作。

---

## 6. 快速红旗阈值表（与 `tools/audit_paper.py`、`tools/ai_lexicon.json` 对齐）

### 6.1 章节阈值（`section_thresholds`，与 `ai_lexicon.json` 完全一致）

| 指标键 | 计算口径（简述） | `abstract` | `introduction` | `conclusions` | `general` |
|---|---|---:|---:|---:|---:|
| `min_words` | 去除注释/引用/公式/LaTeX 命令后的正文词数下限 | 150 | 600 | 180 | 3,500 |
| `max_words` | 同上，上限（`general` 针对主文，不含参考文献/附录） | 260 | 1,800 | 600 | 15,000 |
| `max_emdash` | 字面 `---` 出现次数上限（`--` 不计） | 0 | 0 | 0 | 4 |
| `max_emph_per_1k` | `\emph{}`/千词上限（豁免 `et al.`/`i.e.`/`e.g.`） | 0.0 | 2.0 | 2.0 | 2.5 |
| `max_pct_in_intro` | 该节正文中数值百分数声明次数上限（`\d+%` 或 `percent`；注释已剥离） | 3 | 2 | 2 | 3 |
| `max_pm_in_intro` | 该节正文中 `\pm` 或 `±` 次数上限 | 1 | 0 | 0 | 1 |
| `max_cites_per_sentence` | `\cite` 次数 / 句子数 | 0.5 | 1.5 | 0.5 | 1.5 |
| `max_display_eq_in_intro` | 该节行间公式环境数上限 | 0 | 1 | 0 | 1 |
| `max_tables_in_intro` | 该节 `table` 环境数上限 | 0 | 1 | 0 | 1 |
| `mega_line_chars` | 允许的最长非注释源码行（字符数；超过视为未折行巨段） | 1,000 | 1,000 | 1,000 | 1,000 |
| `seam_emdash_jump` | 相邻章节 `---` 每千词密度差的绝对值上限（规范建议两节均 ≥ 300 词；脚本实现 `words ≥ 60`） | 2.0 | 2.0 | 2.0 | 2.0 |

**`general` 附加阈值（节奏与 emphasis 接缝）**：

| 指标键 | 含义 | 阈值 |
|---|---|---:|
| `max_sentence_words` | 最长句词数（soft） | 65（Abstract / Introduction / Conclusions 中 >65 **warn**；其余章节仅在 `general` 风格表报告） |
| `max_sentence_words_fail` | Abstract / Introduction / Conclusions 最长句硬上限 | 80（>80 **fail**，接入 `--strict`） |
| `min_avg_sentence_words` | 全文平均句长下限 | 10 |
| `max_avg_sentence_words` | 全文平均句长上限 | 32 |
| `seam_emph_jump` | 相邻章节 `\emph{}` 每千词密度差上限 | 2.0 |
| `body_defensive_terms`（v2.1） | 主正文（排除 Abstract / Conclusions / Appendix / Limitations 与 `\datareq` 框）防御性词项计数 | **<8**（≥8 **warn**，不单独 fail） |
| `motif_repetition_count`（v2.1） | 归一化 4 词内容短语在 ≥4 个不同非附录章节重现的母题数（advisory） | **<4**（4 节 info；≥5 节 **warn**；最多 10 条） |

> 说明：`max_pct_in_intro` / `max_pm_in_intro` 等键名中的 `_in_intro` 为历史命名；在 `abstract` / `conclusions` / `general` 行中，统计量按**该节（或全文）**的对应口径计算后与该阈值比较。所有 `*_in_intro`、`emph_per_1k` 等指标均先执行 `false_positive_exclusions` 中 `strip_before_scan` 规则。

### 6.2 `ai_lexicon.json` 结构与统计

| 顶层键 | 内容 | 规模 |
|---|---|---:|
| `meta` | 版本、日期、6 个 `grounded_sources`、schema 说明、`metric_definitions`、`audit_hints` | — |
| `excess_vocab` | 词/词干正则 → `{category, severity, weight, source, replacement_hint}` | **89** 条（high 28 / medium 47 / low 14） |
| `structural_patterns` | `{id, name, regex, flags, severity, weight, category, hint}` | **76** 条（high 12 / medium 42 / low 22） |
| `section_thresholds` | `abstract` / `introduction` / `conclusions` / `general` | 4 组 |
| `false_positive_exclusions` | `{id, pattern, flags, applies_to, action, reason}`；`action ∈ {strip_before_scan, exempt_term, suppress_match}` | **27** 条 |

**正则类别（`structural_patterns`）**：`em_dash`（2）、`negative_parallelism`（4）、`pseudo_cleft`（2）、`discourse_opener`（7）、`defensive_disclaimer`（17）、`metaphor`（28）、`modal_hedging`（7）、`rhythm`（3）、`register_seam`（6）。

**词表类别（`excess_vocab`）**：`style_word`、`rhetorical_filler`、`promotional_puffery`、`business_cliche`、`verbosity`、`metaphor`（与 Kobak 2025 / Gray 2024 / Juzek & Ward 2025 / Wikipedia *Signs of AI writing* / AST 审计对应）。

**严重度处置**：

| severity | 处置 |
|---|---|
| `high` | 投稿前必须修正；阻断风格门禁 |
| `medium` | 修正或给出技术理由；审稿人可见指纹 |
| `low` | 复核；若属技术必需可保留 |

**建议聚合门禁（`audit_hints`）**：任一 high finding 残留、成对 em dash > 0、或任一章节指标越界 → 不通过；词汇命中按每千词与权重聚合评估，避免把单个普通词误判为致命错误。

### 6.3 误报豁免（`false_positive_exclusions`，27 条）摘要

| 类别 | 规则 ID 示例 | 处理 | 说明 |
|---|---|---|---|
| LaTeX 非正文区域 | `fp_latex_cite_strip`, `fp_latex_ref_strip`, `fp_latex_path_strip`, `fp_latex_comment_strip`, `fp_math_inline_strip`, `fp_math_display_strip`, `fp_bibliography_strip`, `fp_frontmatter_strip`, `fp_code_identifiers` | `strip_before_scan` | 引用键、标签、路径、注释、公式、参考文献、作者元数据、代码标识符不参与词汇/指标扫描；`(?<!\\)%` 保证 `\%` 不被当注释 |
| 西文缩写斜体 | `fp_emph_latin` | `exempt_term` | `\emph{et al.}`、`\emph{i.e.}`、`\emph{e.g.}`、`\emph{vs.}`、`\emph{cf.}` |
| 控制/优化/稳定性术语 | `fp_robust_control`, `fp_optimal_control`, `fp_stable_control`, `fp_standard_domain_terms` | `exempt_term` | `robust`, `optimal/suboptimal`, `stable/stability/stabilize`, `state-of-the-art`, `next-generation`, `autonomous`, `deep reinforcement learning`, `model predictive control` 一律不罚 |
| `comprehensive` | `fp_comprehensive_survey` | `suppress_match` | `comprehensive survey/review/overview/assessment/evaluation/benchmark/comparison` 合法 |
| `landscape` | `fp_landscape_ml`, `fp_landscape_layout` | `suppress_match` | `loss/fitness/optimization/objective/energy/reward/policy/hyperparameter landscape`；页面横版/版式 |
| `pivotal` | `fp_pivot_matrix` | `suppress_match` | 矩阵选主元 `pivot/partial pivoting/pivot element`（形容词 `pivotal` 仍计入） |
| `leverage` | `fp_leverage_stats` | `suppress_match` | `leverage score(s)/values/sampling/high-leverage`（统计与 RL 术语） |
| `beacon` | `fp_beacon_avionics` | `suppress_match` | `radar/IFF/TACAN/transponder/navigation beacon`、`beacon code/signal` |
| `arbitrate` | `fp_arbitration_bus` | `suppress_match` | 总线/内存/信道仲裁与 `arbiter` |
| `harness` | `fp_harness_hardware` | `suppress_match` | `wiring/umbilical/electrical/test harness` |
| `salient` | `fp_saliency_vision` | `suppress_match` | `saliency`、`salient features/regions/maps/detection` |
| `echoing` | `fp_radar_echo` | `suppress_match` | `radar/target echoes`（`echoing the/this/that` 仍计入） |
| `hard brake` | `fp_aircraft_brake` | `suppress_match` | `air/speed/dive/wheel/landing/emergency brake` |
| `explicit error budget` | `fp_error_budget_gnc` | `suppress_match` | `navigation/pointing/attitude/tracking/control/sensor/angular error budget` |
| Latin 缩写 | `fp_vocab_no_duplicate_penalty` | `exempt_term` | `et al.` / `i.e.` / `e.g.` 不应因词汇扫描被改写 |

### 6.4 度量定义速查（与 `meta.metric_definitions` 一致）

- **words**：剥离注释、引用、行内/行间数学与 LaTeX 命令后的空白分词词数；数字计为词；排除 `thebibliography` 与前言元数据。
- **emdash**：非注释源码中字面 `---` 计数；`--`（en dash，如 `query--hold`）**不计**。
- **emph_per_1k**：`1000 × count(\emph{...})（排除 fp_emph_latin）/ max(1, words)`。
- **pct_in_section**：`\d+(?:\.\d+)?\s*\\?%` 或 `\d+(?:\.\d+)?\s*percent`（剥离注释后）。
- **pm_in_section**：`\pm` 或 Unicode `±`（U+00B1）计数。
- **cites_per_sentence**：`count(\cite...) / max(1, sentences)`；句子按 `[.!?]` 后接空白切分。
- **display_eq_in_section** / **tables_in_section**：该节 `equation/align/gather/multline/eqnarray` 与 `table` 环境数。
- **mega_line_chars**：最长非注释源码行字符数；忽略以 `\` 开头的命令行、表格行与作者块。当前 `audit_paper.py` 使用三层口径：分段暴露/seam 统计用 `MEGA_LINE_CHARS=400`（且 ≥30 词），正则 `unwrapped_mega_line` 用 `> 800` 字符，词典 `section_thresholds` 硬上限为 `1,000` 字符。
- **seam_emdash_jump** / **seam_emph_jump**：相邻顶级章节（规范建议各 ≥ 300 词；`audit_paper.py` 当前实现 `words ≥ 60` 即纳入）每千词密度差的绝对值。
- **cross_section_duplication_pct**：设计规范目标为 8 词 shingle 重叠率 ≤ 8%（技术名白名单除外）；当前 `audit_paper.py` 实际实现为 **12-gram 最长公共词串**（12–13 词 low、14–15 词 medium、≥16 词 high；涉及附录降一级），未输出 8% 百分比指标。8–11 词重复须结合人工或上方 8-gram 脚本复查。
- **max_sentence_words / max_sentence_words_fail**（v2.1）：按句切分统计每句词数，仅对 **Abstract / Introduction / Conclusions** 三节启用门禁：>65 词为 **warn**、>80 词为 **fail**（接入 `--strict` 退出码）；其余章节不设 >80 fail，仅在 `general` 风格表以 `max_sentence_words`（参考 ≤65）报告。
- **body_defensive_terms**（v2.1）：主正文（Introduction、Problem、Method、实验/讨论；排除 Abstract、Conclusions、Appendix、Limitations/Conclusions 小节、`\datareq`/`\figplaceholder` 框与公式）中防御性词项（`unverified`、`unresolved`、`leaves open`、`remains open`、`unrecorded`、`unavailable`、`omits`、`does not assert`、`cannot verify`、`pending`）的总命中数；**<8 通过，≥8 warn（永不单独触发 strict fail）**；成对实测代价（paired tradeoff）不计入。
- **motif_repetition_count**（v2.1）：`audit_paper.py v2.1` 自动检测归一化 4 词内容短语（去停用词，排除 Abstract/Appendix/高亮块）出现在 **≥4 个不同非附录章节**记 **info**、**≥5 个章节**记 **warn**（advisory，不 fail，最多列 10 条）；语义母题仍按 §6.7 五处正式陈述 **<4** 由作者/审计人工复核。
- **图注与 Abstract 口径说明**：`audit_paper.py` 默认遮蔽 `figure` 环境（含图注），图注的 Unicode 破折号与 `(a),` 标点由 `check_tex_hygiene.py` 兜底；`section_thresholds.abstract` 中的 `max_pct_in_intro` / `max_pm_in_intro` 为 advisory 参考值，不进入 `--strict` 门禁。

### 6.5 与 `tools/audit_paper.py` 的对接约定

1. 脚本读取 `tools/ai_lexicon.json` 后，按 `false_positive_exclusions` 顺序执行：先 `strip_before_scan`，再做 `excess_vocab` 与 `structural_patterns` 匹配，最后对 `suppress_match` 做**同句/重叠窗**抑制；`exempt_term` 为全局豁免。
2. `structural_patterns` 中标注 “Run on raw source” 的规则（`cjk_comment`、`editing_comment_marker`、`unwrapped_mega_line`、`stray_single_letter_line`）在**未剥离注释的原始文本**上运行；其余在剥离后的正文上运行。
3. 每条 finding 输出：`id/pattern`、`category`、`severity`、`weight`、`section`、`line`、`match`、`hint`；汇总按 `severity` 与 `category` 分组，并按 `section_thresholds` 给出 pass/fail。
4. 当结构模式与词汇条目重叠（如 `not merely` 同时命中 `negative_parallelism_not_just_but` 与 `merely`），**结构 finding 记一次，词汇不重复扣分**。
5. 可通过 `python tools/audit_paper.py paper.tex --lexicon tools/ai_lexicon.json --json report.json` 输出机器可读报告；具体命令行参数与退出码以 `audit_paper.py --help` 为准。
6. **v2.1 新增门禁项**：`max_sentence_words`（Abstract / Introduction / Conclusions 中 >65 warn、>80 fail，接入 `--strict` 退出码）、`body_defensive_terms`（主正文 <8，≥8 warn，不单独 fail）、`motif_repetition_count`（归一化 4 词内容短语跨 ≥4 个非附录章节重现：4 节 info、≥5 节 warn，advisory）；摘要成对核心取舍为人工复核项（实测代价不计入 Abstract Defensiveness 命中，§6.6）。各指标口径见 §6.1、§6.4、§6.6、§6.7。

### 6.6 Abstract Defensiveness Check 与成对核心取舍（与 `tools/audit_paper.py` v2.1 对齐）

| 检查项 | 判定规则（摘要正文，去除 LaTeX 注释与公式后） | 处置 |
|---|---|---|
| **Abstract Defensiveness Check（未请求否定/未测自贬 = BAN）** | 摘要中出现主动的未请求否定/缺失清单（如 `not established`、`not proved`、`left open`、`leaving ... open`、`unmeasured`、`no ... claimed`、`without claiming`、`we do not claim`、`cannot guarantee`）或支持性道歉句；或出现 `[PLACEHOLDER`、`TODO`、`TBD`、未核验的 `[URL]` / 占位链接；或范围边界句多于 1 句 | 任一命中：`--mode submit` 下 `audit_paper.py v2.1 --strict` 直接失败；`--mode draft` 下计 warn，`--strict` 对严重项或 ≥2 处命中同样失败。删除否定清单，只保留一句中性适用范围；未证/未测边界移到 Limitations（或经批准的紧凑附录；完整缺口在 `internal_audit/GAP_TABLE_INTERNAL.md`）一次 |
| **成对核心取舍（Paired Core Tradeoff，实测代价 = ALLOWED）** | 摘要若突出某项实测收益（如 `p50`/median 步时下降 [measured percentage]），须在同一句中用半个从句中性给出对应的实测代价（`p95`/`p99`、峰值 RAM 等，来自 L1 台账）；或不在摘要宣传该收益。实测代价是事实性结果，**不计入** Abstract Defensiveness | 只报收益而隐去已测得代价 → 视为选择性报告风险（人工复核）：补成对实测代价或删去该收益。不得把未测项（如 `STM32 timing unmeasured`）当作代价写进摘要 |
| Abstract 强声明与定理一致性 | 摘要出现 `stable`、`stability`、`guarantee`、`convergence`、`optimal` 等强词时，必须对应 `03_THEOREM_PROOF_GUIDE.md` §5.1 中可发布主张为“条件蕴含已证”的定理；否则视为越界 | 删除或按 03 §5.1 三列表降级；不得用摘要措辞替代证明 |
| Abstract 范围边界规范 | 至多 1 句，中性、非道歉，陈述场景/对象/口径（如 `Results pertain to the 1-vs-1 simulated scenario in Section 2.`） | 超过 1 句或含辩护语气时合并/改写；把细节移入 Limitations |
| Abstract 数值与成本口径 | 关键字结果带 CI/种子数、对照与口径；CI 重叠用事实句（区间 + 差值检验）而非 `we do not claim...`；成本类收益句须按上行成对给出实测代价 | 按 02 §2.5 改写；数字与主表核对 |

**允许 vs 禁止（v2.1 判定边界）**：

- **BAN（删除）**：未请求的否定、未测或未证清单——`leaving ... open`、`left open`、`not established`、`not proved`、`unmeasured`（如 `STM32 timing unmeasured`）、`no ... claimed`、`without claiming`、`we do not claim`、`cannot guarantee`、`not a universal law`、末句 `[PLACEHOLDER: ...]` 或占位链接。
- **ALLOWED（中性事实，保留）**：与实测收益成对的实测代价。正例：`The gate cut median step time by [measured percentage] ([baseline latency] to [proposed latency] ms) while p95 and p99 rose to [tail latency] and [tail latency] ms (from 2.14 and 2.86 ms), with all five ensemble members running every tick.` 这是事实性结果，不是道歉，也不计入 Abstract Defensiveness 命中数。
- **判定问题**：该短语是“实测结果”还是“未测/未证声明”？有 L1 数字与测量协议的实测结果 → 允许中性给出（收益与代价成对）；无测量或未证明 → 不得写进摘要，也不得伪造成“negative cost”。既不想给代价又想宣传收益时，删去该收益句。

**使用说明**：

- 该检查是 `05 §2` 家族 4 与 02 §2.2 最小防御规则在摘要上的自动落点；规则命中只说明“摘要出现防御性/占位模式”，是否删除由作者结合真实性判断，但不得用“保留科学性”为理由把未做/未测清单写回摘要。
- `audit_paper.py v2.1` 报告中的摘要防御性条目与 `excess_vocab`、`defensive_disclaimer` 分开统计，便于在 `reports/audit.md` 直接定位；扫描前同样执行 `false_positive_exclusions` 的 `strip_before_scan`（引用键、公式、注释不参与）；实测代价句不进入摘要防御性计数。
- 成对核心取舍由作者按本表与 `00_MASTER_CHARTER.md` 铁律 3/9 自查（人工复核项，不以工具命中替代判断）。
- Mode B（Submission-Ready，定义见 `00_MASTER_CHARTER.md` §0.1）下本项必须为 0；Mode A 下可作为待修项，但 `\datareq`/`\figplaceholder` 不得出现在摘要中。

### 6.7 Cross-Section Motif Repetition Rule（跨节母题重复规则，v2.1）

**要解决的问题**：逐字查重（12-gram / 8 词 shingle）抓不到**换词改写后的重复**。the proposed configuration 试投稿复盘（2026-12-28）实测：“`K=[ensemble size]` 集成每拍运行、仅跳过 QP”在 Abstract + Introduction 出现 5 次、全文 8–9 次，措辞各异，12-gram 重复检测为 0；“held-tick 校准不可用”在 Intro、Remark、Method 表重复 3 次。这类改写重复构成“注水 + 免责声明刷屏”的结构指纹。

**规则**：

1. **母题（motif）定义**：一个可独立辨认的事实、机制或限制主题，例如“集成每拍运行只省 QP”“held-tick 覆盖未验证”“无手工临界规则”“触发率 27%”。按语义计数，不按字符串计数。
2. **五处计数**：在 **Abstract、Introduction、Method、§4（结果/讨论）、Conclusions** 五处中，同一母题承担正式陈述（非指针）的次数必须 **<4**；最佳为 1 个主位 + 其余位置只写指针或承担不同功能的一句话（见 02 §13.2 信息归属矩阵）。
3. **改写不豁免**：换词、换句式、换语态不改变母题计数；只删除同义替换不算修复，必须收敛陈述数量。
4. **限制/缺口类母题**：只在 Limitations（或经批准的紧凑附录；完整项在 `internal_audit/GAP_TABLE_INTERNAL.md`）完整陈述一次；其余位置至多一句中性 `Scope of analysis` 指针。
5. **工具**：`audit_paper.py v2.1` 自动对归一化 4 词内容短语跨 ≥4 个不同非附录章节重现报 **info**、≥5 个章节报 **warn**（advisory，不 fail，最多列 10 条）；该自动项只能抓字面 4-gram 改写簇，语义母题计数仍由作者按本节五处正式陈述 <4 人工复核，见 §6.4 `motif_repetition_count`。

| 母题 | 允许 | 不允许 |
|---|---|---|
| 集成每拍运行、只跳过 QP | Abstract 结果半句（若提延迟收益须成对给 `p95`/RAM）；Method 定义一次；§4.5 解释一次 | Intro 连写 3 处 + Abstract + Method + §4 反复声明（v2.0 实测 5 处） |
| held-tick 覆盖未验证 | Limitations 一次；Method 末尾 `Scope of analysis` 指针一句 | Intro、Remark、Method 表、§4、Appendix 各写一遍 |
| 无手工临界规则 | Method 定义处一次 | Abstract、Intro、C1–C4、Method、Conclusions 逐节复读 |

**修复**：为每个母题指定唯一主位；其余位置改写成指针（`see Section~\ref{sec:...}`）或换成承担不同功能的句子（摘要报结果、方法给定义、讨论解释机制）。

---

## 参考来源（Grounded Sources）

> 以下条目均取自 `research_notes/web_sources_digest.md` 的已核验记录；不添加未经核验的影响因子、版面费或引文细节。

**AI 写作实证与结构特征**
1. Kobak, D., et al. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances*, 11(27). Repo: `berenslab/llm-excess-vocab`.
2. Juzek, T., & Ward, A. (2025). Why Does ChatGPT “Delve” So Much? Exploring the Sources of Lexical Overrepresentation in Large Language Models. *COLING 2025*.
3. Gray, C. (2024). ChatGPT “contamination”: estimating the prevalence of LLMs in the scholarly literature. arXiv:2403.16887.
4. Liang, W., et al. (2024/2026). Monitoring AI-Modified Content at Scale.
5. Wikipedia contributors. *Signs of AI writing*. Wikipedia (community editorial guide).
6. AST manuscript overhaul audit (2026-12-27/28), internal empirical findings (`SCI_Paper_Toolkit/research_notes/web_sources_digest.md` §4).

**科研写作、统计报告与可复现性**
7. Swales, J. M. (1990/2004). *Genre Analysis / Create a Research Space (CARS)*.
8. Mensh, B., & Kording, K. (2017). Ten simple rules for structuring papers. *PLOS Computational Biology*.
9. Halmos, P. *How to Write Mathematics*; Knuth, D. *Mathematical Writing*; IEEE Editorial Style Manual.
10. Henderson, P., et al. (2018). Deep Reinforcement Learning that Matters. *AAAI 2018*.
11. Colas, C., Sigaud, O., & Oudeyer, P.-Y. (2018). How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments.
12. Agarwal, R., et al. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. *NeurIPS 2021*.
13. Pineau, J., et al. (2021). Improving Reproducibility in Machine Learning Research (NeurIPS Paper Checklist). *JMLR*.
14. Kaufmann, E., et al. (2023). Champion-level drone racing using deep reinforcement learning. *Nature*.
15. Wurman, P. R., et al. (2022). Outracing champion Gran Turismo drivers with deep reinforcement learning. *Nature*.
16. Recht, B. (2019). A Tour of Reinforcement Learning: The View from Continuous Control. *Annual Review of Control, Robotics, and Autonomous Systems*.
17. Kiumarsi, B., et al. (2018). Optimal and Autonomous Control Using Reinforcement Learning: A Survey. *IEEE TNNLS*.

**期刊与 GenAI 政策（详见 `web_sources_digest.md` §1）**
18. Elsevier: *Aerospace Science and Technology* (AST), *Chinese Journal of Aeronautics* (CJA), *Automatica*, *Engineering Applications of Artificial Intelligence* (EAAI) — Guide for Authors / GenAI disclosure policy.
19. AIAA: *Journal of Guidance, Control, and Dynamics* (JGCD) — Author guidelines / GenAI policy.
20. IEEE: *Transactions on Automatic Control* (TAC), *Transactions on Aerospace and Electronic Systems* (TAES), *TNNLS*, *TCYB* — Editorial policies / GenAI disclosure in Acknowledgments.

---

*End of file — v2.1 (2026-12-28). Companion machine-readable rules: `tools/ai_lexicon.json`.*
