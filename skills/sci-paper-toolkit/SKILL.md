---
name: sci-paper-toolkit
description: >-
  Public SCI manuscript authoring and auditing skill implementing the v2.2 ruleset
  (package v2.2.1). Use when drafting, restructuring, or pre-submission auditing
  an English engineering paper for AST, CJA, JGCD, TAES, TAC, Automatica, EAAI,
  TNNLS, or TCYB. Covers Draft-Ready and Submission-Ready modes, title and
  introduction workflows, experiment data requests, theorem and citation checks,
  anti-AI style auditing, review-response handling, and zero-dependency Python tools.
license: Academic Use License (see LICENSE)
metadata:
  version: 2.2.1
---
# SCI Paper Toolkit (v2.2)

## When to load / 何时加载

在以下任一情形加载本技能：

- 从零起草或重构一篇英文 SCI 工程期刊论文（AST、CJA、JGCD、TAES、TAC、Automatica、EAAI、TNNLS、TCYB）。
- 审稿前自检：结构、摘要、引言、结论、AI 风格指纹、LaTeX 卫生、引用完整性、Highlights。
- 需要产出 Draft-Ready 整稿（允许规范占位与 `\datareq`/`\figplaceholder`）或切换到 Submission-Ready 投稿包。
- 需要标题工作坊、多智能体引言漏斗实验、主动实验数据缺口清单或非防御性摘要。
- 收到审稿意见或发现缺项，需要判断是「可避免（按 v2.1 规则修）」还是「固有（不写 / 降级 / 中性假设 + `\datareq`）」。
- 把实验记录、代码结果或中文草稿整理为可投稿 `.tex` 与 PDF。
- 协调多个写作代理并行改稿，需要避免跨节接缝与文件写冲突。

不适用于：纯文献检索、与期刊投稿无关的代码开发、回复信之外的审稿流程。

## 运行模式（draft / submit）

- **Draft-Ready（默认，`--mode draft`）**：结构完整、可编译、可评审；缺数用 `\datareq{REQ-XX}{...}`、缺图用 4 参数 `\figplaceholder{FIG-XX}{width}{caption_spec}{details}`、缺项用 `[PLACEHOLDER:...]`；工具计 inventory，不阻断 `--strict`。
- **Submission-Ready（`--mode submit`）**：占位清零、真实图件（矢量 PDF、MediaBox、`pdffonts`、dpi、最终字号）、摘要非防御、P0 数据请求关闭；残留占位为 high finding，`--strict` 失败。
- 默认 `draft`；不得用 Draft-Ready 通过声称“可提交”。

## 读取顺序

以 [00_MASTER_CHARTER.md](00_MASTER_CHARTER.md) 为最高约束。按任务读取：

| 征兆 / 任务 | 先读 | 再读 |
|---|---|---|
| 不确定投哪个刊、篇幅与栏目 | [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) | 01 §10 决策流、§12 检查表 |
| 标题定稿、摘要/引言/方法/实验/结论怎么写 | [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) | 02 §13 信息分配、§14 原型；06 §2.1 标题工坊、§4.5 漏斗引言实验、§4.6 非防御性摘要 |
| 定理、证明、假设、Gap Table、命名法 | [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) | 03 §5 缺口表、§5.5 禁用句 |
| 缺哪些实验、统计、置信区间、消融、图表、复现、GenAI | [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) | 04 §1.4 数据请求、§5.5 图件双模式、§6 检查表 |
| 去 AI 味、单一声部、改写句模板 | [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) | 05 §4 改写对、§5 九步流程 |
| 全流程、提示词、并行派发、投稿门禁与状态 | [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md) | 06 §0.2 单一交付物总表、§2.1、§4.5、§4.6、§5.2、§8 |
| 审稿意见/缺项是「可避免」还是「固有」、能否让 AI writer 写 | [08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md](08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md) | 08 §1 裁决表 → §2 可避免矩阵 → §3 六类固有缺口 → §4 上料清单 |
| 具体 Before → After 句子示例 | [examples/before_after_playbook.md](examples/before_after_playbook.md) | 11 组实例与速查表 |
| 数据缺口清单 / 标题与引言实验模板 / 最小 CAS 模板 | [examples/](examples/) | `experiment_data_requests_template.md`、`title_and_intro_lab_template.md`、`minimal_ast_cas_dc/` |

## 工具使用

要求 Python 3.7+，仅标准库，无第三方依赖；所有脚本对输入文件只读，建议始终通过 `--out reports/<name>` 显式指定报告路径。在技能根目录执行：

```bash
python tools/selftest.py
mkdir -p reports
```

`selftest.py` 必须输出 `SELFTEST OVERALL: PASS`。若失败，先修复环境或脚本，不要继续审计。

### 1. 论文主审计（必跑）

```bash
python tools/audit_paper.py path/to/manuscript.tex --strict --mode draft --format both --out reports/audit
python tools/audit_paper.py path/to/manuscript.tex --strict --mode submit --format both --out reports/audit_submit
```

- 输出：`reports/audit.md` 与 `reports/audit.json`。
- 可选：`--mode draft|submit`（默认 `draft`）、`--allow-fragment`（仅用于分节片段自检，默认关闭）、`--lexicon path/to/ai_lexicon.json`（默认 `tools/ai_lexicon.json`）、`--max-hits 80`、`--json path.json`（兼容别名）。
- 退出码：`0` 通过；`1` `--strict` 门禁失败；`2` 输入或用法错误。
- `--mode draft`：`\datareq`、`\figplaceholder`、`[PLACEHOLDER:` 计 inventory；占位参数体在 AI 词频评分时剥离；摘要防御性措辞为 warn。
- `--mode submit`：残留占位、摘要防御性措辞与仓库占位 URL 失败；其余严格门禁不变。
- 无 `--allow-fragment` 时，0 个受审词或 0 个识别章节报 `source_coverage` gate=fail；片段自检加 `--allow-fragment`，合并后必须对唯一主源不加该参数重跑。
- 重点看：摘要 150–260 词、引言 900–1,400 词（≥1,800 fail；任一行间公式 fail；表格含 `%`/`\pm` fail；引用墙 ≥15 fail；引言 `---` >0 fail）、结论 180–350 词（>550 fail；2–3 段最佳）、AI 指纹总分（≥45 fail，≥27 warn）、Seam Discontinuity、Cross-Section Duplicate Phrases、Comment Hygiene、Highlights、占位清单。
- v2.1 新增：句长门禁（单句 `>65` 词 warn；Abstract / Introduction / Conclusions 中 `>80` 词 fail，接入 `--strict`；贡献条目每句 ≤45 词且禁止复述定理前提）、正文防御密度（摘要/结论保持 0 命中；Limitations 之外防御词合计 `<8`，超预算 warn；`\datareq` 不计）、母题重复（`K=5 every tick`、`only the QP`、`both branches incur` 类事实键跨节正式陈述 `≥4` 次触发，单一归位）。
- v2.2 新增：**摘要精炼与数字克制**（背景 1–2 句、方法原理/作用/功能 2–5 句、实验与结果 1–2 句、意义 0–1 句；全摘要仅 0–3 个关键数字，`abstract_conciseness_and_numbers` 超过 3 个数字或 >10 句 / >250 词触发 warn）、**引言洁净加强**（表优先 0 张，任意表 warn、数值表 fail；图最多 1 张且须为示意图，`>1` fail；行内符号/公式 `>3` 处 warn）、**贡献条目门禁**（2–5 条、严格仅限本文独有、绝不把前人框架写成自己贡献、落入六大合法贡献类别、客观谨慎、少符号少数字、章节引用可选）、**研究基础章节分工**（`Problem formulation` 中出现独立 `Assumptions` 小节触发 warn）、**核心服务一切与非必要对照表提醒**（`body_standalone_lookup_table`：正文中出现独立符号/参数/超参数对照表时 warn，除非期刊要求）。
- 阈值与判定细节见 `06 §8` 与 `05 §6.1`。

### 2. LaTeX 卫生与编译健康（必跑）

```bash
python tools/check_tex_hygiene.py path/to/manuscript.tex --strict --mode draft --format both --out reports/hygiene
python tools/check_tex_hygiene.py path/to/manuscript.tex --strict --mode submit --format both --out reports/hygiene_submit
```

- 自动探测：从 `\bibliography{...}` 找 `.bib`；默认读取同目录 `<stem>.log` 与 `<stem>.pdf`（PDF 扫描需系统有 `pdfinfo`/`pdftotext`）。
- 显式指定：`--bib path/to/refs.bib --log path/to/manuscript.log --pdf path/to/manuscript.pdf`。
- `--mode draft`（默认）：`\datareq`/`\figplaceholder`/`[PLACEHOLDER:` 作为 info/inventory 列出，不阻断 strict；`--mode submit`：任一残留为 high finding，阻断 strict。
- 输出：`reports/hygiene.md` 与 `reports/hygiene.json`。
- 退出码：`0` 通过；`1` 存在 critical/high 发现（submit 含残留占位）；`2` 输入或用法错误。
- 重点看：未定义 `\ref`/`\cite`、重复 label、缺图、图注标点、单位与排版、overfull、浮动页、构建日志警告与 PDF 页数。
- v2.1 新增：混合 SI 单位检查（`\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}` vs `\mathrm{N\,m}` / `\mathrm{N\,m\,s}` 必须统一）、`σ_t`/`σ_k` 图文符号一致（图脚本标签与正文/L4 符号表比对）。
- v2.2 新增：**未引用图/表升级为 high 阻断**（`unused_label_fig` / `unused_label_tab` 接入 `--strict`）以及 **掠过式图表引用提醒**（`bare_float_ref`，提醒在正文中解释图表的用途、过程/原理或结论）。
- 模板基线：`examples/minimal_ast_cas_dc/main.tex`（配套 `refs_min.bib`、`highlights.txt`）。

### 3. 引用与 BibTeX 核验（必跑）

```bash
python tools/verify_citations.py path/to/manuscript.tex --bib path/to/refs.bib --strict --reference-year <YYYY> --format both --out reports/citations
```

- 输出：`reports/citations.md` 与 `reports/citations.json`（`--out` 用无扩展名基名）。
- `--reference-year YYYY`（默认当前年）：计算 `recent_5yr_count`/`recent_5yr_pct`（`YYYY-4` 至 `YYYY`，含端点）与超过 10 年的经典文献计数；报告指标，不是硬拒绝阈值。
- 在线核验（可选，需网络）：追加 `--check-crossref`，配合 `--max-online 20 --timeout 8.0`。
- 退出码：`0` 通过；`1` `--strict` 下存在未定义引用、重复 key 或 high issues；`2` 输入或用法错误。
- v2.1 新增：BibTeX `{}` 花括号保护 linter（`.bib` 中大写 token 在 `.bbl` 被 sentence-case 降格即告警并给 `{Hamilton-Jacobi}`、`{MPC}` 修复建议）、`@book` 缺 publisher / `@inproceedings` 缺 pages 阻断、发表记录拼写白名单（如 IEEE TAC 的 `Nonparameteric`，不得误改）。
- 自动检查只是一至二层；第三层“引用是否支持该句主张”必须人工逐条核对。在线结果必须抽样人工复核，不能直接当作事实。

### 4. Elsevier Highlights（仅 Elsevier 目标刊需要）

```bash
python tools/check_highlights.py submission/highlights.txt --strict --max-chars 85
```

- 要求 3–5 条、每条 ≤85 字符（含空格）；必须是单独可编辑文件，不放在 `.tex` 里用 `highlights` 环境。
- 退出码：`0` 通过；`1` 违反规则、存在活动 `\begin{highlights}` 或无条目。
- IEEE 目标刊不需要 Highlights，跳过本步。

### 5. 篇幅估算（建议）

```bash
python tools/estimate_length.py path/to/manuscript.tex --journal all
```

- 可选 `--bbl path/to/manuscript.bbl`；`--journal` 取 `ast|jgcd|tac|automatica|tnnls|all`。
- 始终返回 0；结果为估算与提示，最终以目标刊模板编译页数为准。

### 6. 统计复核（重新计算，禁止手算）

```bash
python tools/stats_check.py --scores-json results/seed_scores.json --clip 0,100 --resamples 10000 --seed 0
python tools/stats_check.py --scores-json results/seed_scores.json --paired --clip 0,100 --resamples 10000 --seed 0
python tools/stats_check.py --demo
```

- `--scores-json` 是 `method_name -> [seed_scores...]` 的 JSON；`--scores` 可传单方法逗号分隔值。
- v2.0 输出：均值、SD、`iqr`（`q1`/`q3`/`iqr_width`）、Student `t` 区间、bootstrap 区间、IQM、Welch `t` 等 JSON。零方差常数数组返回 `welch_t=null` 与 `welch_df=null`（永不返回 inf）；非列表标量输入以非零码退出，不得把标量包成单元素列表。
- `--paired`：同一扁平 JSON、各方法 `n>=2` 且索引对齐同一种子顺序；输出配对差值均值、配对 Student `t` 95% CI、配对 `t` 与跨比较对 Holm-Bonferroni。配对关系未核实则不用配对检验。
- 有界指标（胜率等）必须显式 `--clip 0,100` 并同时在正文披露未裁剪区间。措辞规则见 `04 §2.6`。

## 操作纪律

1. **先读后写**：修改前先读 `00_MASTER_CHARTER.md`、目标刊对应的 `01` 与 `02` 模块；不要凭记忆引用阈值。
2. **证据先行**：任何数字必须来自 `EVIDENCE_INVENTORY` 或统一的 `numbers.json`（L1，唯一文件），并记录来源、种子数与统计方法；缺失就标 `[MISSING]` 或用 `\datareq{REQ-XX}{...}`，不得编造。
3. **主动提出数据缺口**：读完方法与实验流水线后执行 `04 §1.4` 九类扫描，输出 `EXPERIMENT_DATA_REQUESTS.md`（P0/P1/P2），并在草稿中插入对应 `\datareq`。
4. **不改科学内容**：文风与结构修订不改变数值、公式、定理条件、引用与实验结论；如需改变，先更新锁定件并全量重跑。
5. **数字唯一来源**：同一数值在各节舍入与精度一致；计算用全精度，显示位数与舍入规则在 L5 固定；由脚本重新计算而非手工填写。
6. **写作顺序**：先锁定 L1–L5（含标题工坊），方法、实验、讨论，最后写摘要与引言（引言用 §4.5 漏斗实验，摘要按 §4.6 非防御性）；禁止先写引言再倒逼结构。
7. **单一声部**：全文术语、时态、缩写、单位、英式/美式拼写、`\cite` 命令统一；跨节长句不得复制粘贴。
8. **结论边界**：定理只陈述已证内容；局限与未证事项只写一次；禁止 `guarantee`、`stable`、`converges` 等无证明强断言；摘要不写防御性措辞。
9. **改稿留痕**：并行或多人改稿时遵守 `00 §3` 的单一写者规则与五个锁定件；审计代理只读不写。
10. **退出码优先**：`--strict` 返回 1 就必须修复并重跑至 0；返回 2 是路径或参数错误；不得通过改小阈值来“通过”。
11. **模式纪律**：迭代用 `--mode draft`（默认）；只有显式进入投稿准备才切 `--mode submit` 并通过清零占位、真实图件与摘要检查；不得用 draft 通过声称可投稿。
12. **完成定义**：`06 §8.1` Draft-Ready Gate 50 项与（投稿时）`§8.2` S1–S18 全部有证据；投稿状态按 `§8.3` 准备 / 整合 / PDF核对 / 批准 / 上传分开记录。
13. **不伪装通过**：报告里如实写清执行过的命令、模式、退出码与未解决项；未运行的检查不得写成已通过。
14. **先分类再动笔（v2.1）**：按 [08](08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md) §1 把审稿主张/缺项判为 TRUE/PARTIAL/FALSE 与可避免/固有；可避免项按 §2 矩阵修，固有项按 §3 的「不写 / 降级为 Hypothesis 或 Remark / 中性假设 + `\datareq` + 提示作者」处理，不编造公式、数字或机制。四条参与 v2.1 流水线检查：**Audit–Writer 解耦**（完整 Gap Table 迁 `internal_audit/GAP_TABLE_INTERNAL.md` 或批准附录；Method 只留 2–3 句 `Scope of analysis` 指针）、**Mechanism-Why 预写**、**Theorem DAG / 非平凡性检查**（`03` §4.7 三项测试）、**Vision-Text Critic**（渲染后逐图核对峰值/单位/符号/采样/摊销标注）。

## 十二铁律速览

1. 单一贡献主线与 Swales CARS 结构。
2. 严格期刊匹配与篇幅纪律。
3. 引言干净：不放结果表、行间公式、超参数与数字堆积。
4. 记号唯一与假设可核验。
5. 定理自包含，诚实标注理论与实践差距。
6. 公平实验对照与 `rliable` 式统计诚实。
7. 计算与查询开销的如实记账。
8. 结论恰好两段、200–300 词。
9. 平实航空航天/控制语体，零 AI 结构指纹。
10. 全文单一声部一致。
11. 图表与浮动体工艺，遵守出版社 DPI 与生成式 AI 图禁令（确定性脚本绘图合规）。
12. 完整可复现与合规 GenAI 披露。

完整条文与判定标准见 [00_MASTER_CHARTER.md](00_MASTER_CHARTER.md) §1。

## 常见任务入口

**投稿前全检（最小集）**

```bash
mkdir -p reports
python tools/audit_paper.py path/to/manuscript.tex --strict --mode submit --format both --out reports/audit_submit
python tools/check_tex_hygiene.py path/to/manuscript.tex --strict --mode submit --format both --out reports/hygiene_submit
python tools/verify_citations.py path/to/manuscript.tex --bib path/to/refs.bib --strict --reference-year <YYYY> --format both --out reports/citations
python tools/check_highlights.py submission/highlights.txt --strict   # 仅 Elsevier
python tools/estimate_length.py path/to/manuscript.tex --journal all
```

**Draft-Ready 草稿检查**：上述前两条改 `--mode draft`；片段自检用 `audit_paper.py drafts/sec_xxx.tex --allow-fragment`。

**标题与引言**：`06 §2.1` 多轮标题工坊 → `06 §4.5` 五步多智能体漏斗引言实验 → `06 §4.6` 非防御性摘要；记录写入 `examples/title_and_intro_lab_template.md` 对应结构。

**缺实验/数据缺口**：读 `04 §1.4` 与 `06 §5.2`，用 `examples/experiment_data_requests_template.md` 生成 `EXPERIMENT_DATA_REQUESTS.md` 与 `\datareq`。

**图件与表格**：Draft-Ready 按 `04 §5.5.1` 写 4 参数 `\figplaceholder`；Submission-Ready 按 `04 §5.5.2` 核验 MediaBox、`pdffonts`、dpi 与最终字号；表格按 `04 §5.1.6–§5.1.7` 补 Panel A/B、分母、工作负载与来源列。

**期刊选择与切换**：读 `01 §10.1`、`§10.4`、`§11`，再看 `examples/cover_letter_and_highlights_template.md` 与 `examples/journal_checklists_printable.md`。

**结构重构**：读 `02 §13` 信息分配矩阵与 `02 §14` 原型 A/B/C，然后按 `06` Stage 1–3 执行；句子级改写直接套用 `examples/before_after_playbook.md`。

**定理与证明补强**：先填 `03 §5` 的 G1–G14 缺口表，再按 `03 §0` 十条硬规则逐条核对。

**固有缺口与审稿应对（v2.1）**：先读 `08 §1` 裁决表确认哪些审稿主张是 TRUE/PARTIAL/FALSE，再按 `08 §2` 的 Avoidable 矩阵逐项修（Audit–Writer 解耦、Theorem DAG/非平凡性、Generic-eqs + 框图、Mechanism-Why 预写、Vision-Text Critic、摊销 ≠ p50、BibTeX `{}`、SI 单位、`σ_t`/`σ_k`），无法修的按 `08 §3` 六类 Inherent 情境执行「不写 / 降级 / 中性假设 + `\datareq`」并写 `internal_audit/INHERENT_GAPS.md`（与 `internal_audit/GAP_TABLE_INTERNAL.md` 并列）；调用 AI writer 前过 `08 §4` 清单。

**去 AI 味**：运行 `audit_paper.py`，按 `05 §5` 九步流程处理 `Prioritized Hit List`，用 `05 §4` 改写对替换，最后复跑至 AI 分低于 27（越接近 0 越好）。

**多代理并行**：使用 `06 §4.4` 的 Coordinator prompt，按单一写者规则分配 `drafts/sec_*.tex`，由单一 Style Unifier 合稿。

## 交付约定

完成任务时报告：运行模式（draft / submit）与目标期刊/文章类型、修改或新增文件清单、已运行命令与退出码、占位与 `EXPERIMENT_DATA_REQUESTS.md` 状态、未解决的门禁项与 `[MISSING]` 证据、Gap Table 中新增或变更的编号、新增的 Avoidable/Inherent 分类与 `internal_audit/INHERENT_GAPS.md` 条目。不要声称未执行的检查已通过。
