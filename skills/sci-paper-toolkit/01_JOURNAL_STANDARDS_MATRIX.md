# 01 期刊标准对照矩阵：Aerospace / Automatic Control / AI-Applications

> **用途**：SCI Paper Toolkit 的基础文档。用于投稿前的选刊判断、格式合规核对、审稿预期管理。
>
> **事实边界**：本文所有页数上限、超页费、字数、DPI、披露政策，均来自 2026-12-28 联网核验的 `research_notes/web_sources_digest.md`（下称 Digest），以及本地 `els-cas-templates_v2` 与 AST 稿件实测（下称本地模板）。
> **影响因子、CiteScore、录用率等年度波动指标未做核验，本文一律不列**，投稿前请查当年 JCR/Scopus 与期刊官网。
>
> **标注约定（规则出处标签，Rule-Provenance Tag）**：每条规则必须可归入以下四类之一；旧标记 `[D]` 对应已核验的 `期刊规/出版社硬规`，`[T]` 对应 `模板默认`，`[E]` 对应 `写作建议`。
>
> - `出版社硬规`：出版商层面的强制政策（如 Elsevier Highlights 3–5 条 ≤85 字符、GenAI 披露位于 References 之前；IEEE AI 披露位于 Acknowledgments）。适用对象是出版商旗下全部期刊。
> - `期刊规`：目标期刊自身的 Guide for Authors / 投稿系统要求（如 TAC 12/16 页与超页费、TNNLS 摘要 <250 words、JGCD 字数制）。只对指定期刊生效。
> - `模板默认`：本地 `els-cas-templates_v2` / `cas-dc.cls` 实测的类文件行为（如 `\begin{highlights}` 单独占页、`\dblfloatpagefraction` 默认 0.95）。是模板事实，不等于期刊硬规。
> - `写作建议`：编辑经验与写作规范，不是期刊门槛（如引言 900–1,400 words、图注 2–4 句）。不得把经验值写成硬限制。
>
> **每条规则应可追溯四个字段**：`出处标签` + `官方入口 URL` + `复核日期` + `核验人/责任人`。正文表格已保留旧标记便于检索；转入投稿合规清单或项目决策日志时，必须补齐 URL、复核日期与责任人，未补者按“待核验”处理。`未核验` = Digest 或本地模板无记录，本文不填数字，以当次 Guide for Authors 为准。
>
> **期刊口径**：本文的“八刊矩阵”固定指 §1 主表的 8 本核心期刊（AST、CJA、JGCD、TAES、TAC、Automatica、TNNLS、EAAI）；TCYB 仅作为附注备选刊单列，不计入八刊。

---

## 0. 三条使用纪律

1. **数字必须有出处。** 页数、费用、字数、DPI 只引用 `[D]` 或 `[T]`；没有核验的栏目写"以 Guide for Authors 为准"，不凭印象补数字。写入项目清单时同时保留出处标签、官方 URL、复核日期与核验人四字段。
2. **政策不跨刊套用。** Elsevier 的 Highlights、图件 DPI、GenAI 披露位置，不能套到 IEEE 或 AIAA；同一出版商下的不同期刊，评审模式（单盲/双盲）仍可能不同。`出版社硬规`、`期刊规`、`模板默认` 与 `写作建议` 不得混写成一栏。
3. **最终依据是当次投稿页。** 期刊指南会改版；本文用于做计划与自查，投稿当天仍须打开目标刊的 Guide for Authors / Author Center 逐条复核。

### 规则出处标签速查（Rule-Provenance Tag）

| 标签 | 作用范围 | 旧标记 | 证据要求 | 示例 |
|---|---|---|---|---|
| `出版社硬规` | 该出版商旗下期刊 | `[D]` | 出版商官方政策页 URL + 复核日期 + 核验人 | Elsevier Highlights 3–5 条 ≤85 字符；AI 披露在 References 前 |
| `期刊规` | 单一期刊 | `[D]` | 目标刊 Guide for Authors URL + 复核日期 + 核验人 | TAC Full 12 页 / 硬上限 16 页；TNNLS 摘要 <250 words |
| `模板默认` | 本地模板文件版本 | `[T]` | 模板文件路径/版本 + 实测日期 + 核验人 | `cas-dc.cls`：`\dblfloatpagefraction` 默认 0.95 |
| `写作建议` | 全领域参考 | `[E]` | 依据文献或团队规范；**不得**写成投稿门槛 | 引言 900–1,400 words；图注 2–4 句 |

### 0.1 快速定位

| 稿件核心贡献 | 首选 | 次选 | 先读本文 |
|---|---|---|---|
| 控制理论定理、完整证明、稳定性/最优性/估计理论 | TAC、Automatica | — | §2、§9.5、§9.6 |
| 飞行器动力学 + 制导/控制/自主算法 + 物理仿真 | JGCD、AST、CJA | TAES（若含估计/多传感器） | §2、§9.1–§9.3 |
| 雷达/导航/跟踪/多传感器/航空电子系统 | TAES | TNNLS（若学习是核心） | §2、§9.4 |
| 应用 AI / 强化学习工程系统 | EAAI、TNNLS、AST | TCYB | §2、§9.7、§9.8 |
| 网络化系统、计算智能、控制与学习交叉 | TCYB | TNNLS | §9.9 |

---

## 1. 八刊全景表（出版商、定位、文章类型）

本表固定为 **8 本核心期刊**；TCYB 仅为附注备选刊，见本节末附注与 §9.9，不计入“八刊矩阵”。

| 期刊（简称） | 出版商 / 主管 | 定位与典型选题 | 常见文章类型 | 投稿系统 |
|---|---|---|---|---|
| *Aerospace Science and Technology*（AST） | Elsevier | 航空航天工程综合：飞行器设计、空气动力学、推进、制导导航控制、自主系统 | Regular research article（标准研究论文）；其他类型以指南为准 `[D]` | Editorial Manager（CRediT 经此提交）`[D]` |
| *Chinese Journal of Aeronautics*（CJA） | Elsevier + 北京航空航天大学 / 中国航空学会（CSAA） | 航空航天工程综合，中国航空航天学界对外窗口 | 研究论文；其他类型以指南为准 `[D]` | Editorial Manager `[D]` |
| *Journal of Guidance, Control, and Dynamics*（JGCD） | AIAA | 制导、导航、控制、飞行动力学、空间动力学与自主 | Full-Length Paper；Technical/Engineering Note；Survey Paper `[D]` | AIAA 投稿系统（以官网为准） |
| *IEEE Transactions on Aerospace and Electronic Systems*（TAES） | IEEE（AESS） | 雷达、声呐、导航、制导、估计、跟踪、航空电子、航天电子系统 | Regular Paper；Correspondence（更短）`[D]` | IEEE Author Portal |
| *IEEE Transactions on Automatic Control*（TAC） | IEEE（CSS） | 控制理论：线性/非线性系统、最优控制、鲁棒控制、随机系统、学习与控制理论 | Full Paper；Technical Note `[D]` | IEEE Author Portal |
| *Automatica* | Elsevier / IFAC | 控制理论、系统与信号处理的理论性论文 | Regular Paper；Brief Paper `[D]` | Elsevier 投稿系统 |
| *IEEE Transactions on Neural Networks and Learning Systems*（TNNLS） | IEEE（CIS） | 神经网络、机器学习、学习系统理论、强化学习、学习与控制交叉 | Full/Regular Paper；Brief Paper；Survey Paper；Comments Paper `[D]` | IEEE Author Portal |
| *Engineering Applications of Artificial Intelligence*（EAAI） | Elsevier | AI 方法在工程中的落地：方法贡献与应用贡献须分别讲清 | Regular research article（其他类型以指南为准）`[D]` | Elsevier 投稿系统 |

**附注（备选刊，不计入八刊矩阵）：*IEEE Transactions on Cybernetics*（TCYB）** — IEEE（SMC）；定位为控制论、计算智能、系统与机器人。Digest 仅核验“格式严格、按 IEEE SMC 指南执行、超页收费”`[D]`，具体页数与费用**未核验**；需要时按 §9.9 与 §10.1 决策流单独核对，不参与八刊页数/费用横向比较。

**审稿模式（单盲/双盲）**：Digest 未逐刊核验，本文不做判断。投稿前在 Guide for Authors 的 "Peer review" 一节确认，并按 §11.3 的清单处理匿名化。

---

## 2. 篇幅、页数与超页费用

| 期刊 | 文章类型 | 标准篇幅 | 硬上限 | 超页费 / 超长处理 | 来源 |
|---|---|---|---|---|---|
| AST | Regular | 初投无刚性惩罚上限；常规约 **10–14 印刷页（双栏）**，或约 **18–26 页稿件**（随图、表、附录变化） | 未设统一硬上限 | 初投不按页罚费；录用后按版面排 | `[D]` |
| CJA | Regular | 未核验 | 未核验 | 以 Guide for Authors 为准 | — |
| JGCD | Full-Length Paper | 约 **10,000–12,000 words**（含摘要、正文、公式、表、图、参考文献），约 10–14 印刷页、约 20–26 页双倍行距审稿稿 | 字数制，无页数硬上限 | 公式密集稿按约 **+10% word-equivalent** 计；超长会挤压评审空间 | `[D]` |
| JGCD | Technical / Engineering Note | 约 **2,500–3,500 words**，约 1–3 印刷页 | — | 同上 | `[D]` |
| JGCD | Survey Paper | 约 **18,000–20,000 words** | — | 同上 | `[D]` |
| TAES | Regular Paper | **≤10 印刷页免费** | — | 约 **$200/页**（超过 10 页部分）；不必要加长在评审中实际扣分 | `[D]` |
| TAES | Correspondence | 明显短于 Regular（未给具体页数） | — | 以当次作者指南为准 | `[D]` |
| TAC | Full Paper | **12 页**（含作者简介与照片） | **16 页** | 超过 12 页 **$125/页** | `[D]` |
| TAC | Technical Note | **6 页** | **8 页**（不含照片与简介） | 超过 6 页 **$125/页** | `[D]` |
| Automatica | Regular Paper | 通常约 **6–8 印刷页**；Your Paper Your Way 下初投可灵活排版，终排常见上限约 10–12 页（视内容） | — | 以录用后排版为准 | `[D]` |
| Automatica | Brief Paper | — | **严格上限 8 页** | 超页直接退改或拒稿 | `[D]` |
| EAAI | Regular | 未核验 | 未核验 | 以 Guide for Authors 为准 | — |
| TNNLS | Full / Regular Paper | **10 页** | **15 页** | 超过 10 页 **$200/页** | `[D]` |
| TNNLS | Brief Paper | **6 页** | **9 页** | — | `[D]` |
| TNNLS | Survey Paper | **15 页** | **21 页** | — | `[D]` |
| TNNLS | Comments Paper | **3 页** | — | — | `[D]` |

> 附注：备选刊 TCYB 的页数与超页费未核验（Digest 仅核验“按 IEEE SMC 指南执行、超页收费”`[D]`），不列入本表；需要时按 §9.9 单独核对，不与八刊横向比较。

**操作含义（`[E]`）**：

- TAC、TNNLS、TAES 的硬上限与超页费是刚性预算。写稿前先定"目标页数"，再分配图表数量；不要写完再删。
- JGCD 是字数制。公式、表格、图件、参考文献全部计入，公式多的稿件按 +10% 估算；投稿前用脚本统计正文词数。
- Automatica 的 Brief Paper 8 页是硬约束，适合单一核心定理 + 一个紧致应用示例；理论链条超过 8 页应改投 Regular Paper。
- AST 初投不设刚性惩罚上限，但"concise, readable engineering length"是编辑预期；常规目标按 24 页稿件、10–14 页印刷版控制（§11.4 的 28p → 24p 案例）。

---

## 3. LaTeX 模板与版式

| 期刊 | 模板 / 版式 | 参考文献 | 初投宽容度与检查点 |
|---|---|---|---|
| AST | **`cas-dc.cls`**（双栏）或 **`cas-sc.cls`**（单栏）；`a4paper,fleqn` 选项；前导信息溢出时加 `longmktitle` | 默认 `cas-model2-names`（作者-年份，natbib）；也可 `model1-num-names`（数字编号）`[T]` | Your Paper Your Way：初投版式灵活，录用后按 Elsevier 严格排版 `[D]` |
| CJA | Elsevier 投稿规范；模板以 CJA 官网下载版为准，不要默认与 AST 的 `cas-dc` 完全一致 | 以模板为准 | 摘要清晰、章节结构化、图表连续嵌入与连续引用、声明齐全 `[D]` |
| JGCD | AIAA 期刊 LaTeX 模板（以 AIAA 官网当前版本为准）；**Nomenclature 放于 Abstract 与 Introduction 之间**，仅列符号与单位（**不含缩写**），按大写字母（正体→希腊）→小写字母（正体→希腊）→数字与特殊符号排序 | AIAA 数字方括号 `[1]` 格式 | 审稿副本常用 12 pt、双倍行距、1 英寸页边距；**公式全稿顺序编号 `Eq. (1)`，不用按节编号 `Eq. (3.2)`** `[D]` |
| TAES | **`IEEEtran.cls`**，双栏单倍行距 `[D]` | IEEE 格式 | IEEE Author Center 模板与检查工具 |
| TAC | **`IEEEtran.cls`**，双栏 10 pt Times Roman `[D]` | IEEE 格式 | 定理、假设、定义按编号环境写；符号规范见 §3.1 |
| Automatica | Elsevier 模板（`autart.cls` 或 `elsarticle`；Your Paper Your Way 初投灵活）；证明用 `\begin{pf}...\end{pf}` 或 `\begin{proof}` 并以 $\blacksquare$ 结束 | Elsevier 格式 | 核心理论保证须自洽可读；繁琐引理可放附录/在线补充 `[D]` |
| EAAI | Elsevier 模板 | Elsevier 格式 | 必须提交 Graphical Abstract、Highlights、CRediT、Data Availability Statement `[D]` |
| TNNLS | **`IEEEtran.cls`** journal mode `[D]` | IEEE 格式 | 摘要 <250 words；4–5 个 index terms；提供 ORCID iDs `[D]` |
| TCYB | IEEE SMC 格式 `[D]` | IEEE 格式 | 严格执行 IEEE SMC 页面与格式要求 |

### 3.1 TAC 的数学写作硬要求（`[D]`）

- 编号的 Assumption、Definition、Lemma、Theorem 分环境书写。
- 证明完整、可核验；不得用"显然""类似可证"跳过关键步骤。
- 向量/矩阵用粗体，或全文统一另一套约定，但不得混用。
- 维数与空间显式写出，如 `\mathbb{R}^n`、`\mathcal{L}_2`。
- 转置用 `\top`，不用 `'`（撇号表示导数或转置的二义性是审稿人常抓的问题）。
- 缩写在摘要与正文首次出现处都要定义一次。

### 3.2 IEEE 通用排版惯例（`[E]`）

- `Fig.~1` 句中引用，`Figure~1` 句首；全文一致。
- 公式是句子成分：后接 `where` 时用逗号收尾，句末用句号；不要在公式前加冒号（"We have:" 错误，"We have $x$" 正确）。
- 仅对后文引用到的公式编号。
- SI 单位正体并用不换行空格：`5~\mathrm{m/s}`、`0.2~\mathrm{s}`。

---

## 4. 摘要与关键词规则

| 期刊 | 摘要 | 关键词 / Index Terms | 其他 |
|---|---|---|---|
| AST | Elsevier 惯例：约 150–250 words，无参考文献、无未定义缩写 `[E]`；未核验具体字数上限 | `\begin{keywords}` 内用 `\sep` 分隔，通常 4–7 个 `[T]` + `[E]` | 摘要内不使用公式编号 |
| CJA | "clear abstract" `[D]` | 以指南为准 | 结构化章节 `[D]` |
| JGCD | 单段 **100–200 words**，无引文、无未定义缩写；计入总字数 `[D]` | 以 AIAA 模板为准 | 摘要字数从 10,000–12,000 words 中扣除 `[D]` |
| TAES | IEEE 惯例：约 150–250 words，无引文 `[E]` | Index Terms，通常 4–7 个，按字母序排列 `[E]` | IEEE 摘要不得含未定义缩写 `[E]` |
| TAC | 缩写在摘要与正文首次出现处均须定义 `[D]` | Index Terms | 摘要应出现核心定量/定性结论 `[E]` |
| Automatica | 约 150–250 words `[E]` | 以指南为准 | Brief Paper 摘要与正文合计受 8 页约束 |
| EAAI | 以指南为准 | 以指南为准 | 摘要须同时点明 AI 方法贡献与工程应用贡献 `[D]`+`[E]` |
| TNNLS | **<250 words** `[D]` | **4–5 个 index terms** `[D]` | 提供 ORCID iDs `[D]` |
| TCYB | IEEE 惯例 `<250 words` `[E]` | 以指南为准 | — |

---

## 5. Highlights、Graphical Abstract 与补充材料

| 项目 | 适用期刊 | 规则 | 来源 |
|---|---|---|---|
| **Highlights** | Elsevier 各刊（AST、CJA、Automatica、EAAI；EAAI 为必需） | **3–5 条**，**每条 ≤85 个字符（含空格）**，作为**独立可编辑文件**上传 | `[D]` |
| Highlights 在 `cas-dc` 中的渲染 | AST / Elsevier CAS 模板 | 放进 `\begin{highlights}` 会生成**独立无编号的第 1 页**；独立文件提交时应整段注释掉 | `[D]` + `[T]` |
| **Graphical Abstract** | EAAI（必需）`[D]`；AST 模板提供可选 `\begin{graphicalabstract}` 环境 `[T]` | 原则上单独上传图片，并可在稿件中占位；不承担传递未经正文支持的新数据的功能 `[E]` | `[D]`/`[T]` |
| 补充材料 | Elsevier / IEEE / AIAA | 各出版商规则不同；通常用于过长证明、附加实验结果、代码与数据说明；正文须有引用指向补充材料 `[E]` | `[E]` |
| Highlights / Graphical Abstract（IEEE 四刊） | TAES、TAC、TNNLS、TCYB | Digest 未核验 IEEE 期刊设 Elsevier 式 Highlights；投稿时以各刊 Author Information 为准 | 未核验 |
| Highlights（AIAA JGCD） | JGCD | 不设 Elsevier 式 Highlights；按 AIAA 投稿指南执行 | 未核验 |

**写 Highlights 的操作要点（`[E]`）**：

- 3–5 条分别覆盖：问题、方法、核心机制、关键定量结果、边界或条件性结论。
- 85 字符包含空格与标点，按字节之外的字符数统计；用 `awk '{print length}'` 或 Word 字符计数核对。
- 每条是完整陈述句或名词短语，不用引号，不写 `etc.`，不在第一条写 "This paper proposes..."。
- 数值结论必须与摘要、正文一致；有置信区间重叠的结果不要写成"优于"。

---

## 6. Endmatter：CRediT、Data Availability、Competing Interests、Bio/Photo

| 期刊 | CRediT | Data Availability | Competing Interests | Funding / Acknowledgements | Bio / Photo | GenAI 披露位置 |
|---|---|---|---|---|---|---|
| AST | 支持并鼓励，经 Editorial Manager 提交 `[D]` | 按 Elsevier 声明，以投稿系统与指南为准 | 按指南 | 按指南 | 模板提供 `\bio` 环境，按需 `[T]` | 参考文献之前 `[D]` |
| CJA | 以指南为准 | **必需** `[D]` | **必需** `[D]` | **必需**（经费来源）`[D]` | 以指南为准 | 参考文献之前（Elsevier 规则）`[D]` |
| JGCD | 以 AIAA 指南为准 | 以 AIAA 指南为准 | 以 AIAA 指南为准 | 以 AIAA 指南为准 | 以 AIAA 指南为准 | 透明披露，按 AIAA 投稿说明 `[D]` |
| TAES | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 致谢区 | 以指南为准 | **Acknowledgments** `[D]` |
| TAC | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 致谢区 | **Full Paper 计入 12 页标准页内**；**Technical Note 不含照片/简介** `[D]` | **Acknowledgments** `[D]` |
| Automatica | 以指南为准 | 以指南为准 | 以指南为准 | 致谢区 | **Regular/Brief 一般不要求** `[D]` | 参考文献之前（Elsevier 规则）`[D]` |
| EAAI | **必需** `[D]` | **必需** `[D]` | 按 Elsevier 规则 | 按 Elsevier 规则 | 以指南为准 | 参考文献之前 `[D]` |
| TNNLS | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 以 IEEE 指南为准 | 致谢区 | **ORCID iDs 需提供** `[D]` | **Acknowledgments** `[D]` |
| TCYB | 以 IEEE SMC 指南为准 | 以 IEEE SMC 指南为准 | 以 IEEE SMC 指南为准 | 致谢区 | 以指南为准 | **Acknowledgments**（IEEE 规则）`[D]` |

**CRediT 角色清单（标准 14 类，投稿系统勾选时对照）**（`[E]`，来自 CRediT 标准术语）：
Conceptualization、Data curation、Formal analysis、Funding acquisition、Investigation、Methodology、Project administration、Resources、Software、Supervision、Validation、Visualization、Writing – original draft、Writing – review & editing。

**Endmatter 的放置顺序**（Elsevier CAS，`[T]` + `[E]`）：

```
Conclusions
Appendix（如有）
Acknowledgements / Funding（如指南要求进正文）
CRediT authorship contribution statement  →  \printcredits
Data availability
Declaration of competing interest
Generative AI disclosure（README: 紧邻 References 之前）
References
Author biographies（\bio ... \endbio，按需）
```

**注意**：`cas-dc-template.tex` 本身**没有** Competing Interest、Data Availability、Acknowledgements 环境，只有 `\printcredits`、`\bibliography`、`\bio`（见 §11.2）。这些声明是否写入正文、还是只在 Editorial Manager 表单填写，以期刊当次指南为准；不要在模板里臆造类文件未定义的 `\begin{competinginterest}`。

---

## 7. 图件分辨率规格（DPI）

| 出版商 | 线图（line art） | 组合图（combination art） | 半色调/照片（halftone） | 来源 |
|---|---|---|---|---|
| Elsevier（AST、CJA、Automatica、EAAI） | **≥1000 dpi** | **≥500 dpi** | **≥300 dpi** | `[D]` |
| IEEE（TAES、TAC、TNNLS、TCYB） | Digest 未核验具体数值，以 IEEE Author Center 当前图件规范为准 | 同左 | 同左 | 未核验 |
| AIAA（JGCD） | Digest 未核验具体数值，以 AIAA 投稿指南为准 | 同左 | 同左 | 未核验 |

**操作建议（`[E]`）**：

- 折线图、架构图优先输出矢量 PDF/EPS；确需位图时按 Elsevier 档位分别导出，不要用一张 300 dpi 位图通投所有位置。
- 双栏宽图用 `figure*`，宽度一般设 `0.9\textwidth`；单栏图控制在 `\columnwidth` 内。
- 图中字号在印刷尺寸下不小于正文脚注字号；坐标轴单位正体；色盲友好配色，灰度打印可区分。
- 照片、渲染图、截图需记录来源与生成方式；生成式 AI 不得用于生成或修改科学图像数据本身（Elsevier 明确禁止将其用于科学图表与数据可视化 `[D]`）。

---

## 8. 生成式 AI 披露政策与准确放置位置

| 出版商（适用刊） | 允许的使用范围 | 明确禁止 | 披露要求与位置 | 责任 |
|---|---|---|---|---|
| **Elsevier**（AST、CJA、Automatica、EAAI） | 仅用于提升可读性与语言表达，且有人工监督 `[D]` | 不得列为作者；不得用于生成或修改科学图表、数据可视化、代码输出 `[D]` | 超出基础拼写/语法检查时，**必须披露，位置在 References 之前** `[D]` | 作者对内容负全责 `[D]` |
| **IEEE**（TAES、TAC、TNNLS、TCYB） | 基础拼写/语法检查通常豁免（仍建议披露）`[D]` | AI 不得列为作者；审稿人不得将保密稿件上传到公共 AI 工具 `[D]` | **在 Acknowledgments 中披露**：写明 AI 系统名称与版本、受影响的章节、参与程度（文本/图/图像/代码）`[D]` | 作者负全责 `[D]` |
| **AIAA**（JGCD） | 以 AIAA 指南为准 | AI 不得列为作者 `[D]` | 透明披露，与伦理指南一致；具体落点按 AIAA 投稿说明 `[D]` | 作者对准确性、完整性、引用、避免抄袭负全部责任 `[D]` |

**英文披露句式（按出版商要求字段组装，`[E]`）**：

Elsevier（放 References 之前，单独一节）：

```latex
\section*{Declaration of generative AI and AI-assisted technologies in the writing process}
During the preparation of this work the authors used [tool name and version] in order to
[reason, e.g., improve language and readability in Sections 2 and 4]. After using this
tool/service, the authors reviewed and edited the content as needed and take full
responsibility for the content of the publication.
```

IEEE（放 Acknowledgments 内）：

```latex
\section*{Acknowledgments}
During the preparation of this work, the authors used [tool name and version] to
[purpose, e.g., improve language and readability in Sections III and V]. After using
this tool, the authors reviewed and edited the content as needed and take full
responsibility for the content of the publication.
```

**实验室执行规则（`[E]`）**：

- 建立 `AI_USE_LOG.md`（模板见 `examples/ai_use_log_template.md`；各出版商完整披露模板见 `examples/cover_letter_and_highlights_template.md`）：日期、工具与版本、使用章节、用途（润色/结构建议/代码调试）、人工修改说明。投稿时从日志生成披露段落，避免"有无使用"记不清。
- 只用于语言润色时，Elsevier 可写"未超出基础校对的无需披露"，但日志仍保留；IEEE 建议照写。
- 任何 AI 生成或改写的图、表、代码片段，必须逐项人工核验并记录；无法核验的不用。
- 语言层面的去 AI 痕迹按 `research_notes/web_sources_digest.md` 第 4 节的词表与结构家族自查（另见 `02_SECTION_BLUEPRINTS.md` §15）。

---

## 9. 审稿人评价焦点：各刊 desk reject 与录用画像

> 本节除标注 `[D]` 的条目外，均为 `[E]`：基于编辑部与审稿实践的判断，用于写稿前预演审稿人，不是期刊官方评分表。

### 9.1 AST（Aerospace Science and Technology）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 范围 | 航空航天工程问题是否真实、明确 | 纯算法论文，缺少航空/航天场景；或纯综述无新框架 | 有明确飞行器/航天器/推进/结构/空管背景，方法服务于工程指标 |
| 贡献 | 工程贡献与方法贡献至少一项清楚 | 换数据集、换基线的增量；只报仿真曲线无对照 | 提出可复用的建模/控制/决策机制，并有物理仿真或实验验证 |
| 验证 | 物理合理性、对比公平、参数来源 | 状态方程量纲错误；对手/基线未调参；单一场景即断言普适 | 多工况、多初始条件、置信区间、消融与失效分析齐全 |
| 写作 | 结构清楚、英文可读 | 摘要堆数字或空话；引言无缺口；结论重复摘要 | 遵循 `02_SECTION_BLUEPRINTS.md` 的结构预算，图表自洽 |

### 9.2 CJA（Chinese Journal of Aeronautics）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 范围 | 航空航天工程与基础研究的结合 | 与航空无关的通用 AI/控制 | 明确中国航空航天问题背景或通用航空工程价值 |
| 合规 | 声明齐全（竞争利益、基金、伦理、数据可用性）`[D]` | 缺失任一强制声明；图表未连续编号/未连续引用 `[D]` | 投稿前逐项打勾，声明与正文一致 |
| 证据 | 仿真/实验可复现，对比充分 | 只有单次运行；缺少与经典方法的比较 | 提供多种子统计或重复实验，参数可查 |

### 9.3 JGCD（Journal of Guidance, Control, and Dynamics）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 范围 | 制导、导航、控制、飞行动力学、空间动力学 | 把无关的纯机器学习/优化论文投来；缺少动力学建模 | 动力学方程、坐标系、执行机构约束清楚；控制律/制导律与飞行任务绑定 |
| 理论 | 推导正确、假设合理、稳定性/性能有依据 | 教科书级推导当创新；证明跳步；假设强到退化 | 有明确设计定理或性能界，且与仿真一致 |
| 篇幅 | 是否在 10,000–12,000 words 内讲清 `[D]` | 明显超出且无必要；Technical Note 写了 Full Paper 的体量 | Full-Length 或 Note 二选一，按贡献大小定 |
| 验证 | 物理保真度、闭环仿真、工况覆盖 | 只做开环对比；不含噪声/扰动；无保守性讨论 | 含标称与鲁棒性工况，及与经典方法的对照 |

### 9.4 TAES（IEEE Transactions on Aerospace and Electronic Systems）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 范围 | 雷达/声呐/导航/估计/跟踪/航空电子/航天电子系统 | 纯 RL 决策论文无电子系统或估计问题；范围错配 | 多传感器融合、目标跟踪、制导导航、电子战、航天器系统等 |
| 方法 | 信号处理/估计/控制的严谨性 | 基线弱；指标定义不清（RMSE、CRLB、检测概率无定义） | 与理论界（CRLB 等）或主流算法对照，统计显著 |
| 篇幅 | 是否值得占版面 | 不必要加长，超 10 页仍注水 `[D]` | 10 页内讲完主线，细节进附录或补充材料 |
| 证据 | 仿真条件、蒙特卡洛次数、统计口径 | 单次试验；未报方差；用有利工况 | 蒙特卡洛、置信区间、多场景压力测试 |

### 9.5 TAC（IEEE Transactions on Automatic Control）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 理论贡献 | 是否推进控制理论本身 | 把已有定理换符号；假设过强导致平凡；缺关键证明 | 新定理/新界/新构造，假设可检验且与已有结果可比 |
| 证明质量 | 完整、可核验、无逻辑跳跃 `[D]` | 关键引理无证明且未引文；反例可构造 | 主文自洽，长证明入附录，编号假设贯穿 |
| 写作规范 | 符号一致性、转置 `\top`、空间维数、缩写定义 `[D]` | 记号冲突；向量/矩阵混用；摘要与正文缩写不一致 | 通过 CSS 审稿清单逐项自查 `[D]` |
| 篇幅 | 12 页 Full / 6 页 Note `[D]` | 超 16 页或 8 页直接退；Note 内容单薄 | 按贡献体量选类型；Full 含简介照片 |

### 9.6 Automatica

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 贡献 | 对控制/系统理论有普适价值 | 纯数值算例无理论；应用细节过重 | 有清晰的理论结果，且对领域有一般性意义 |
| 自洽性 | 核心理论保证在正文内讲清 `[D]` | 核心证明依赖未提供的长附录；假设未讨论必要性 | 正文给主定理与证明骨架，繁琐引理入附录/在线补充 `[D]` |
| 篇幅 | Regular 约 6–8 页；Brief ≤8 页 `[D]` | Brief 超页；Regular 冗长 | Brief 用于单一结果，Regular 用于完整理论链 |
| 写作 | 精炼、符号统一 | 引言过短未定位；图表冗余 | 引言按 CARS 三动作写清缺口 |

### 9.7 EAAI（Engineering Applications of Artificial Intelligence）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 双贡献 | **AI 方法贡献**与**工程应用贡献**必须分开讲清 `[D]` | 只有"用了某算法解决某问题"；应用场景虚构或过于玩具化 | 方法有可复用的改动或分析，应用有真实工程约束与指标 |
| 方法严谨 | 对比、消融、统计、可复现 | 新"隐喻式元启发式"缺严格验证 `[D]`；基线不调参；无代码或数据说明 | 与 SOTA 公平对比，多种子统计，消融解释每项设计 |
| 可复现 | 数据可用性声明、超参数、代码 | 拒交数据可用性声明（必需）`[D]`；关键参数缺失 | 按 §6 提交 CRediT 与 Data Availability `[D]` |

### 9.8 TNNLS（IEEE Transactions on Neural Networks and Learning Systems）

| 维度 | 审稿人关注 | 常见 desk reject 触发点 | 可接受稿件画像 |
|---|---|---|---|
| 范围 | 学习系统与方法本身的贡献 | 纯控制工程论文不涉及学习；纯应用报告 | 新学习算法、理论分析、表示/优化/泛化/RL 分析 |
| 新颖性 | 相对强基线是否有实质改进 | 模块堆叠；只换注意力/损失函数；缺消融 | 机制明确，消融能定位收益来源，统计可靠 |
| 严谨 | 理论或大规模实证至少一项扎实 | 5 种子报点估计、无置信区间；超参未说明 | 符合 Henderson 2018、Agarwal 2021 报告规范（见 `02` §9） |
| 格式 | 摘要 <250 words、4–5 index terms、ORCID `[D]` | 超页超 15 页；摘要超限 | 10 页内正文，细节入补充材料 |

### 9.9 附注：TCYB（IEEE Transactions on Cybernetics，八刊矩阵之外的备选刊）

Digest 仅核验了"格式严格、按 IEEE SMC 指南执行、超页收费" `[D]`。投稿前查阅 IEEE SMC 当前 Author Guidelines 获取页数与费用；评审关注控制论/计算智能/系统方向的实质贡献、证明或实证严谨性，以及格式合规。其余判断按 `[E]`：与 TNNLS 类似，强调方法新颖性与统计严谨，不接受纯工程报告。本节不改变“八刊矩阵”口径；选刊比较时不得把 TCYB 与本表第 2 节的八刊页数横向混排。

---

## 10. 选刊决策指南

### 10.1 决策流（按顺序回答）

1. **核心主张是否是一条控制/系统理论定理？**
   - 是，且证明是主要贡献 → 走 **TAC**（12–16 页 Full，6–8 页 Note）或 **Automatica**（Regular 6–8 页，Brief ≤8 页）。
   - 是，但理论只是组件级保证，主要价值在工程系统与仿真验证 → 走 **AST / CJA / JGCD**，证明放附录。
2. **问题是否绑定飞行器动力学与制导/导航/控制任务？**
   - 是 → **JGCD**（10,000–12,000 words Full；注意动力学与闭环验证）、**AST**（工程综合，篇幅更宽）、**CJA**（声明齐全）。
3. **问题是否是雷达、估计、跟踪、导航、多传感器或航空电子系统？**
   - 是 → **TAES**（≤10 页免费，超页 $200/页；注意与理论界或统计基准对比）。
4. **核心是否是学习/优化方法本身的改进并落在工程系统上？**
   - 是 → **EAAI**（方法贡献与应用贡献必须分开论证，Graphical Abstract + Highlights + CRediT + Data Availability 齐全）、**TNNLS**（要求学习系统层面的新颖性，摘要 <250 words，4–5 index terms）、**AST**（ aerospace 工程框架更重时）。
   - 若属于网络化系统、计算智能与控制论交叉 → **TCYB**（按 SMC 指南核对格式与页数）。
5. **都不是**：重新界定贡献，或改投领域内更匹配的期刊；不要用格式伪装范围。

### 10.2 论文属性到期刊的映射

| 论文属性 | 首选 | 次选 | 不宜投 | 理由 |
|---|---|---|---|---|
| 完整 Lyapunov/ISS/收缩性证明，假设可检验 | TAC | Automatica | AST、EAAI | 后两者要求工程场景与实验验证，纯理论会被判范围不符 |
| 约 6–8 页单一控制结果 | Automatica（Regular/Brief） | TAC Technical Note | JGCD Full | JGCD 按字数计，短理论文缺少飞行应用 |
| 飞行动力学 + 新制导律 + 闭环物理仿真 | JGCD | AST | TAC | TAC 不接收以仿真为主的工程稿 |
| 1v1 空战 RL 决策 + 多基线 + 消融 + 公平性统计 | AST、EAAI | TNNLS（若算法通用性足够） | JGCD（除非含明确制导/飞行动力学建模）、TAES（除非含估计/传感器问题） | 范围与验证标准不同 |
| 雷达/多传感器融合/目标跟踪/组合导航 | TAES | AST（航空应用） | TNNLS、EAAI | 学习不是核心贡献时不匹配 |
| 通用 RL 算法（理论保证 + 多域基准） | TNNLS | TCYB | JGCD、TAES | 需要学习系统贡献 |
| AI 方法 + 工业/工程落地 | EAAI | AST（若为航空航天） | TAC、Automatica | EAAI 明确要求应用与方法两条贡献线 `[D]` |

### 10.3 常见误配（投稿前排除）

- **把纯理论投 AST/EAAI**：缺少物理/工程验证，编辑会以 "not of interest to the readership" 直接拒。
- **把纯仿真工程稿投 TAC**：没有定理层面增量，会被要求改投。
- **把 RL 基准论文投 JGCD/TAES**：若没有飞行动力学/制导建模或电子系统问题，会被判范围不符。
- **把"新隐喻元启发式"投 EAAI**：期刊已明确警告此类缺严格验证的工作 `[D]`。
- **超页赌审稿人不在意**：TAES 明确"不必要加长在评审中扣分" `[D]`；TAC/TNNLS 有硬上限与费用，超页是不必要的风险。

### 10.4 被拒后的转投策略（`[E]`）

- 先区分拒稿原因：**范围不符**、**贡献不足**、**验证不足**、**写作/格式**。只有贡献不足才需要换刊层级；范围不符换刊即可，不要大改。
- TAC → Automatica：压缩为 Brief（≤8 页），保留主定理，删去次要推论。
- TAC → JGCD/AST：补飞行动力学建模与工程指标；理论降为附录，不要原样转投。
- TNNLS → EAAI：补工程问题定义、应用指标与数据可用性声明，并显式分写方法贡献与应用贡献 `[D]`。
- EAAI → AST：强化航空航天场景与物理约束，弱化"AI 应用报告"口吻。
- TAES → AST：补航空平台背景，避免只写信号处理。
- 转投时如实回应前次审稿意见；不要隐藏已接收/在审的重复投稿记录。

---

## 11. Elsevier `cas-dc.cls` 实操陷阱（本地模板实测）

以下均来自 `els-cas-templates_v2/els-cas-templates/cas-dc-template.tex`、`cas-common.sty` 与 AST 稿件实测（`[T]`/`[D]`）。

### 11.1 `\begin{highlights}` 会单独占第 1 页

- 模板把 `highlights` 环境放在 abstract 与 `\maketitle` 之间；编译后它渲染为一个**无编号的独立第 1 页** `[D]`。
- Elsevier 要求 Highlights 作为**独立可编辑文件**上传（3–5 条，≤85 字符/条）`[D]`。因此稿件中应整段注释掉：

```latex
% Research highlights are submitted as a separate file for Elsevier/AST.
% \begin{highlights}
% \item ...
% \end{highlights}
```

- 若同时保留页内版本和独立文件，等于重复提交，排版页数也会多出 1 页。AST 现行稿件（`path/to/manuscript.tex`）已采用整段注释的写法。

### 11.2 模板缺少声明类章节

`cas-dc-template.tex` 只包含：`\credit{}`（每位作者）→ `\printcredits`；`\bibliography`；`\bio`/`\endbio`。**没有** Competing Interest、Data Availability、Acknowledgements、Generative AI 声明环境。

- `\credit{}` 填写的 CRediT 角色由 `\printcredits` 统一输出，位置在参考文献之前 `[T]`。
- 其余声明先查目标刊 Guide for Authors 与 Editorial Manager 表单：若只要求系统内填写，正文不写；若要求正文出现，用 `\section*{...}` 手工添加，不要写类文件未定义的 `\begin{competinginterest}`。
- 只加入"期刊或投稿系统明确要求"的区块；模板外的自创章节会增加版面并可能与排版规范冲突。

### 11.3 双盲 / 非匿名检查

投稿前先在 Guide for Authors 确认评审模式（Digest 未逐刊核验 AST/CJA 的盲审模式，不做假设）。

**若为双盲**，逐项删除或替换：

- `\author` 姓名、`\affiliation`、`\ead`、`\tnotemark`/`\tnotetext`、`\fnmark`/`\fntext`、`\cormark`/`\cortext`；
- `\shortauthors`、`\credit{}`、`\bio` 与照片；
- 致谢、基金号、数据仓库链接、代码链接中的实验室或用户名；
- 正文第一人称自引（"our previous work [12]"改为第三人称）；
- PDF 元数据中的作者信息（`hyperref` 的 `pdftitle`、`pdfauthor`）；
- 文件名、批注、修订痕迹、`.tex` 注释中的姓名。

**若为单盲/非匿名**：按模板补全全部字段，包括 ORCID、通讯作者标记与 CRediT。

### 11.4 `\dblfloatpagefraction` 陷阱

- 类文件默认值：`\floatpagefraction{.9}`、`\dblfloatpagefraction{.95}`（`cas-common.sty`）`[T]`。
- 实测教训：稿件中曾设置 `\renewcommand{\dblfloatpagefraction}{0.7}`，结果跨栏两个大图被推到近乎空白的浮动页上，出现大面积空白 `[D]`。
- 修正做法：**恢复类默认 0.95**；宽图用 `\begin{figure*}[tbp]`；宽度设为 `0.9\textwidth`；避免连续叠放两个 `figure*`。该修正消除了纯浮动页，并配合其他压缩把稿件从 28 页降到 24 页 `[D]`。
- 经验：不要为了"让图快点出现"而下调 `\dblfloatpagefraction` 或 `\floatpagefraction`，它们控制浮动页产生条件，下调通常增加空白页。

### 11.5 其余模板残留与选项

| 位置 | 现象 | 处理 |
|---|---|---|
| `cas-dc-template.tex` 顶部 | `\def\floatpagepagefraction{1}`、`\def\textpagefraction{.001}` | 保留模板原样，不要自行改为极端值 |
| 摘要内 | `\nocite{*}` 注释写着 "Remove this line from your manuscript" | 删除 |
| 第 1 节之后 | `\clearpage` 注释写着 "Remove this from your manuscript" | 删除 |
| 导言区选项 | 前导信息（长标题/多作者/长摘要）溢出首页时 | 改用 `\documentclass[a4paper,fleqn,longmktitle]{cas-dc}` |
| 参考文献 | 默认 `cas-model2-names`（作者-年份，natbib）；数字编号用 `model1-num-names` | 按目标刊要求二选一，不混用 |
| 浮动体位置 | 双栏宽图用 `[tbp]`，不用 `[h]` | `figure*` 只支持页顶/页底/浮动页 |
| 图形摘要 | `\begin{graphicalabstract}` 默认注释 | 仅当期刊要求正文占位时取消注释并单独上传图片 |
| 作者简介 | `\bio{pic1}...\endbio` 默认注释 | 按期刊要求启用；TAC Technical Note 不允许，Automatica 一般不要求 `[D]` |
| 书签 | `\let\WriteBookmarks\relax` | 保留，避免模板书签冲突 |

---

## 12. 投稿前合规检查单

### 12.1 Elsevier 通用（AST、CJA、Automatica、EAAI）

- [ ] 摘要 150–250 words 左右，无引文、无未定义缩写（按目标刊上限复核）
- [ ] Highlights：3–5 条，每条 ≤85 字符（含空格），独立可编辑文件已上传；正文 `\begin{highlights}` 已注释
- [ ] 关键词 4–7 个，`\sep` 分隔
- [ ] 图件：线图 ≥1000 dpi、组合图 ≥500 dpi、照片 ≥300 dpi；矢量优先
- [ ] EAAI：Graphical Abstract、CRediT、Data Availability 齐全
- [ ] CRediT 每位作者至少一项角色（若要求）
- [ ] Competing Interest、Funding、Data Availability、Ethics（如适用）按指南提供
- [ ] GenAI 披露（如超出基础语言校对）位于 References 之前
- [ ] 双盲/单盲按期刊要求处理
- [ ] 未使用生成式 AI 生成科学图像

### 12.2 IEEE 通用（TAES、TAC、TNNLS；TCYB 按 §9.9 另核）

- [ ] `IEEEtran.cls` 正确模式（TNNLS journal mode）
- [ ] 页数：TAES ≤10 页免费（超页 $200/页）；TAC Full ≤12/硬顶 16，Note ≤6/硬顶 8（超页 $125/页）；TNNLS 10/15、Brief 6/9、Survey 15/21、Comments 3
- [ ] 摘要 <250 words（TNNLS 硬要求）；Index Terms 4–5（TNNLS）/ 4–7，字母序
- [ ] 缩写在摘要和正文首次出现处均定义（TAC）
- [ ] TAC：编号 Assumption/Definition/Lemma/Theorem；证明完整；`\top`；粗体向量；显式维数
- [ ] ORCID iDs（TNNLS 必需）
- [ ] GenAI 披露在 Acknowledgments：工具名与版本、受影响章节、参与程度
- [ ] 作者简介与照片：TAC Full 计入 12 页；TAC Technical Note 不放
- [ ] 超页预算确认（录用后按页收费）

### 12.3 AIAA（JGCD）

- [ ] 字数统计覆盖摘要、正文、公式、表、图、参考文献；公式密集按 +10% 估算
- [ ] 类型选择：Full 10,000–12,000 / Note 2,500–3,500 / Survey 18,000–20,000 words
- [ ] 审稿副本：12 pt、双倍行距、1 英寸页边距
- [ ] AI 使用透明披露；作者对准确性、引用、原创性负全责
- [ ] 动力学方程、坐标系、单位、闭环验证齐全

---

## 13. 核验边界：本文明确不写的内容

以下数值/政策未在 Digest 或本地模板中核验，本文不提供，使用前必须查官方页面：

1. 任何期刊的影响因子、CiteScore、录用率、审稿周期。
2. CJA、EAAI、TCYB 的具体页数上限与超页费标准。
3. IEEE 与 AIAA 的图件 DPI 具体数值与格式清单。
4. JGCD 的 LaTeX 类文件名与模板版本号。
5. AST / CJA / JGCD / TAES / TAC / Automatica / EAAI / TNNLS 各自的单盲或双盲评审模式。
6. AIAA 对 GenAI 披露的精确章节位置与措辞要求。
7. 各刊对 Highlights 是否为强制的逐刊差异（仅核验了 Elsevier 通用规则与 EAAI 必需项）。

更新本文时，请同步更新 `research_notes/web_sources_digest.md` 的核验日期，并保留下述出处标注：正文保留 `[D]`/`[T]`/`[E]` 旧标记；项目清单与决策日志按 §0 规则出处标签速查补齐 `出处标签（出版社硬规/期刊规/模板默认/写作建议）`、`官方入口 URL`、`复核日期` 与 `核验人/责任人` 四个字段。凡未完成四字段登记的规则，状态记为“待核验”，不得当作硬门槛使用。
