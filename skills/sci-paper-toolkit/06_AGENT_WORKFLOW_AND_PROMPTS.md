# 06 智能体端到端工作流与提示词模板（v2.1 · 7 阶段 SOP）

> **用途**：把“原始工作、代码、实验结果、证明草稿”推进到“可投稿的 SCI `.tex` 与 PDF”的可执行标准作业流程（SOP）。每个阶段给出输入、任务、门禁、工具命令与可直接复制的英文提示词模板。
>
> **上游文件**：[00_MASTER_CHARTER.md](00_MASTER_CHARTER.md)（十二条铁律与多智能体治理）、[01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md)（期刊标准）、[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md)（分节蓝图）、[03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md)（定理与证明）、[04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md)（实验统计图表）、[05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md)（去 AI 风格）、[08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md](08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md)（固有缺口与审稿应对，v2.1）。
>
> **配套文件**：[examples/evidence_inventory_template.md](examples/evidence_inventory_template.md)、[examples/experiment_data_requests_template.md](examples/experiment_data_requests_template.md)、[examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)、[examples/minimal_ast_cas_dc/main.tex](examples/minimal_ast_cas_dc/main.tex)、[examples/before_after_playbook.md](examples/before_after_playbook.md)、[examples/journal_checklists_printable.md](examples/journal_checklists_printable.md)、[examples/cover_letter_and_highlights_template.md](examples/cover_letter_and_highlights_template.md)、[examples/rebuttal_letter_template.md](examples/rebuttal_letter_template.md)、[examples/reviewer_red_flags_quickcard.md](examples/reviewer_red_flags_quickcard.md)、[examples/ai_use_log_template.md](examples/ai_use_log_template.md)。
>
> **版本 / 日期**：v2.1 / 2026-12-28
>
> **v2.0 变更**：单一阶段交付物总表（§0.2，消除 `numbers.json` 等产物在三处散落）；Draft-Ready（默认）/ Submission-Ready 双模式门禁；多轮标题工坊（§2.1）；多智能体漏斗引言实验（§4.5）与非防御性摘要提示词（§4.6）；主动实验数据请求智能体（§5.2）；v2.0 CLI 参数（`--mode draft|submit`、`--allow-fragment`、`--paired`、`--reference-year`）；50 项总门禁拆分为 Draft-Ready Gate 与 Submission-Ready Addendum，并分离 `准备 / 整合 / PDF核对 / 批准 / 上传` 五种投稿状态（§8）。
>
> **v2.1 变更（外部评审复盘，2026-12-28）**：
> - **审计–写作解耦（§4.3）**：合规审计者（Compliance Auditor，Prompt E）先产出 `internal_audit/GAP_TABLE_INTERNAL.md`、`EXPERIMENT_DATA_REQUESTS.md`、`drafts/ALLOWED_CLAIMS.md`；主稿写作智能体只读 L1–L5 + `ALLOWED_CLAIMS.md` + 文献池 + 蓝图，不读内部审计/批改备忘，写建设性工程散文。
> - **检出项转为局部结构/分工修正**：Intro P3 超长拆分、C1–C4 单句 ≤45 词（§4.5）；Stage 2 定理非平凡性与 DAG 核查（§3.1，03 §4.7）；Method 闭环信号流框图与无参数通用方程（02 §8.3）；Stage 4 机制解释预写门（§5.5，04 §3.0）；Stage 5 多模态视觉-文本评审门（§6.5，04 §5.7）；`p50` 轴不得放摊销均值；二值脉冲降采样警告；`pdftotext` 数学斜体丢失说明；文献池 45–70 / 全文被引 30–50。
> - **门禁口径（§0.6）**：句长门（Abstract/Intro/Conclusions 单句 >65 词 warn、>80 词 fail；贡献句 ≤45 词、P3 上限为人工硬规则）、正文防御密度（`body_defensiveness` ≥8 warn）、母题重复（`recurring_motifs`）、BibTeX `{}` 大括号保护（`unprotected_title_case` low；`missing_field` high）、混合 SI 单位与双时间下标、固有缺口；50 项总门禁扩为 S1–S24（Submission-Ready Addendum 增补 S19–S24，§8.2）。

---

## 0. 总览

### 0.1 输入与输出

- **输入**：研究问题与贡献想法；代码与仿真环境；实验结果、原始分数、日志；定理与证明草稿；图表脚本与数据；文献清单；算力与硬件记录；AI 使用记录。
- **输出（Draft-Ready）**：可编译、结构完整、带规范占位的整稿 `paper.tex` + `paper.pdf`、锁定件 L1–L5、`EXPERIMENT_DATA_REQUESTS.md`、`reports/{audit,hygiene,citations,stats_audit,stats?}.md`、字段完整的交接单。
- **输出（Submission-Ready）**：投稿包，包括 `paper.tex` 与编译后的 `paper.pdf`、`.bib`、渲染后的图件文件、独立 Highlights 文件（Elsevier）、Cover Letter、声明（CRediT / Competing Interests / Funding / Data Availability / GenAI）、复现包说明、审计报告、门禁退出码记录与作者签核。

### 0.2 单一阶段交付物总表（唯一权威）

**本表是各阶段必交产物的唯一清单**；各阶段提示词、门禁与审计报告均以本表为准，不再在别处另行定义必交文件。命名统一：**L1 = `numbers.json`（项目根目录，唯一文件，不再另建 `locks/L1_numbers.json`）**；L2–L5 位于 `locks/`。默认运行模式为 Draft-Ready（`--mode draft`）；只有显式进入 Submission-Ready 时才附加 `--mode submit` 门禁。

| 阶段 | 目标 | 必交产物（唯一清单） | Draft-Ready 门禁（默认，`--mode draft`） | Submission-Ready 附加门禁（`--mode submit`） | 主要依据与工具 |
|---|---|---|---|---|---|
| Stage 0 | 证据与资产盘点 | `EVIDENCE_INVENTORY.md`；`numbers.json`（L1）；`EXPERIMENT_DATA_REQUESTS.md` 初稿（缺口只登记，不在本阶段补数） | 每个拟写数字有 `source`/`status`/`n`；每个 `UNKNOWN` 已列；所有 `UNVERIFIED` 引用列出；无“先编后核” | 主指标均有原始产物、版本与负责人；支撑主声明的条目无 `UNKNOWN`；采集真实性由作者签核 | 00 铁律 1/6/7/12；[evidence_inventory_template.md](examples/evidence_inventory_template.md)、[experiment_data_requests_template.md](examples/experiment_data_requests_template.md) |
| Stage 1 | 选刊、骨架与标题锁定 | `locks/L2_journal_skeleton.md`；`locks/L3_contribution_map.md`；`drafts/title_candidates.md`（标题工作坊候选、评分与淘汰记录） | 目标刊/文章类型有书面理由；各节预算与图表计划锁定；C1–C4 双向可追溯；标题完成 3–4 轮工作坊并留 6 维评分表；Introduction 标记 `DRAFT LAST` | 当次 Guide for Authors 复核记录带日期、网址与核验人；模板与字数上限未引用过期数字 | 01 §10；[02](02_SECTION_BLUEPRINTS.md) §13–§14；`estimate_length.py`；§2.1 标题工坊提示词 |
| Stage 2 | 记号、假设、定理与风格配置锁定 | `locks/L4_notation_theorems.md`；`locks/L5_style_config.md`（折行、术语、禁用词、**显示位数与舍入规则**）；`reports/theorem_nontriviality.md`（v2.1，非平凡性与 DAG 核查）；`internal_audit/GAP_TABLE_INTERNAL.md`（v2.1，由合规审计者维护） | 一符一义；假设编号且被使用；定理自包含；缺口 E/A/V/U 已分级；范围声明已写；L5 已登记统一显示精度；**每条 Theorem 通过 03 §4.7 三测试（依赖调用、恒真性、定义域匹配）** | 每条定理有可核验证明或 `GAP_TABLE_INTERNAL.md` 对应的限定措辞；无未证强声明词；恒真命题已降级为 Remark/说明 | 03 §1–§5、§4.7；Theory Auditor；§3.1 |
| Stage 3 | 模块化起草（引言最后写；Title/Introduction Lab） | `drafts/sec_*.tex`（含 `sec_problem.tex`、`sec_method.tex`、`sec_experiments.tex`、`sec_discussion.tex`、`sec_conclusions.tex`、`sec_abstract.tex`、`sec_intro.tex`）；`drafts/ALLOWED_CLAIMS.md`（v2.1，合规审计者签发的允许主张边界）；每节 `HANDOFF_<SEC>.md`；合并稿 `paper.tex`（唯一可编译主源）；`INTRO_LAB_LOG.md`（§4.5 五步漏斗记录） | 每节在预算内；C-C-C 段落；无未登记符号/数字/引用；片段可用 `audit_paper.py --allow-fragment` 检查（仅此脚本支持）；结果冻结后才写摘要与引言；引言完成漏斗实验；**主稿写作者只读 `ALLOWED_CLAIMS.md` 与 L1–L5，不读内部审计表** | 分节副本与 `paper.tex` 无漂移（同标签/同数字）；无未解决的 `\datareq` 或说明其对应 Limitation；无越出 `ALLOWED_CLAIMS.md` 的主张 | [02](02_SECTION_BLUEPRINTS.md) §1–§12；00 §3 治理规则；§4.2–§4.6 |
| Stage 4 | 实验缺口分析、统计与可视化核验 | `EXPERIMENT_DATA_REQUESTS.md`（更新优先级与状态）；`tables/*.tex`；`figures/fig_*.pdf` 或正文中的 4 参数 `\figplaceholder` 规格；`reports/stats_audit.md`；`reports/mechanism_notes.md`（v2.1，机制解释预写）；`reports/vision_text_audit.md`（v2.1，多模态视觉-文本评审）；更新后的 `numbers.json` | 04 §6 第 1–12 项与 §6.1 第 16/18/19/21/22 项、§6.2 第 23/25/26/27 项通过；`--mode draft` 跟踪 `\datareq`/`\figplaceholder`/`[PLACEHOLDER:`；P0/P1/P2 已排序；数值同源且舍入统一 | 04 §6 第 13–15 项与 §6.1 第 17/20 项、§6.2 第 24/28/29 项通过；真实图件（矢量、MediaBox、`pdffonts`、dpi、最终字号）；所有 P0 关闭或转 Limitation；`--mode submit` 零占位；每条反直觉 delta 已落稿或转 `\datareq`/Limitation | 04 §1–§5（§3.0、§5.6–§5.7）；`stats_check.py` v2（`iqr`、`--paired`、零方差 null）；`pub_style_matplotlib.py`；§5.2 数据请求提示词；§5.5–§5.6 提示词 |
| Stage 5 | 去 AI 风格与单一声音统一 | 统一后的 `paper.tex`；最终 `reports/audit.md` 与 `reports/audit.json`；`reports/change_log_style.md`；`reports/vision_text_audit.md`（复核并闭合） | `audit_paper.py <tex> --strict --mode draft` 退出码 0（占位计 info，摘要防御性措辞为 warn；句长、正文防御密度、母题重复等 v2.1 指标写入报告） | `audit_paper.py <tex> --strict --mode submit` 退出码 0：摘要无防御性措辞与仓库占位 URL，其余严格门禁清零；§6.2 第 24 项视觉-文本 FINDING 全闭合 | 05 §2、§4–§6；`audit_paper.py`、`ai_lexicon.json`；§6.5 |
| Stage 6 | LaTeX 卫生、引用与主张核验、干净编译、投稿包 | `reports/hygiene.md/.json`；`reports/citations.md/.json`；`reports/final_gate.md`；干净 `paper.pdf`；`submission/highlights.txt`、`cover_letter.txt`、`declarations.tex`、`ai_use_log.md` | `check_tex_hygiene.py <tex> --strict --mode draft` 退出码 0；`verify_citations.py <tex> --strict --reference-year <YYYY>` 退出码 0；干净重编 0 错误；Draft-Ready Gate（第 1–50 项）通过 | `check_tex_hygiene.py <tex> --strict --mode submit` 退出码 0（零 `\datareq`/`\figplaceholder`/`[PLACEHOLDER:`；混合 SI 单位、符号一致、BibTeX 大括号保护清零）；`verify_citations.py <tex> --strict --check-crossref` 退出码 0；`check_highlights.py --strict` 退出码 0（Elsevier）；Submission-Ready Addendum（S1–S24）全过；作者签核与投稿状态到“批准” | 01 §11–§12、03 附录 A、04 §5.3；`check_tex_hygiene.py`、`verify_citations.py`、`check_highlights.py`、`estimate_length.py`；[journal_checklists_printable.md](examples/journal_checklists_printable.md)；§8 |

### 0.3 命令基线

在 `SCI_Paper_Toolkit` 目录下执行。将 `<tex>` 替换为稿件主文件的实际路径（例如 `../path/to/manuscript.tex` 或项目内 `paper.tex`），将 `<bib>` 与 `<pdf>` 按实际文件名替换；省略时 `check_tex_hygiene.py` 会按 `\bibliography{...}`、同名 `.log` 与同名 `.pdf` 自动探测。**v2.0 默认 `--mode draft`**；提交前显式使用 `--mode submit`。

```bash
# 自检
python tools/selftest.py

# Stage 1 / 6：篇幅估算
python tools/estimate_length.py <tex> --journal all

# Stage 3：分节草稿的 AI 审计（仅 audit_paper.py 接受 --allow-fragment）
# 不加 --allow-fragment 时，0 个受审词或 0 个识别章节会报 source_coverage gate=fail；
# 片段审计通过不代表整稿通过，合并后必须对主源重跑。
python tools/audit_paper.py drafts/sec_experiments.tex --allow-fragment --format md --out reports/audit_fragment

# Stage 4：统计汇总（JSON 形如 {"Method A": [seed1, ...], ...}；v2.0 新增 iqr、零方差 welch_t=null）
python tools/stats_check.py --scores-json results/seed_scores.json --clip 0,100 --resamples 10000 --seed 0
# 已核实同种子、同检查点、等长时使用配对模式（输出配对差值 CI、配对 t 与 Holm-Bonferroni）
python tools/stats_check.py --scores-json results/seed_scores.json --paired --clip 0,100 --resamples 10000 --seed 0

# Stage 5：AI 痕迹与分节合规审计（draft 默认：占位计 info，摘要防御性措辞为 warn）
python tools/audit_paper.py <tex> --strict --mode draft --format both --out reports/audit
# Submission-Ready：阻断残留占位与摘要防御性措辞/仓库占位
python tools/audit_paper.py <tex> --strict --mode submit --format both --out reports/audit_submit

# Stage 6：LaTeX 卫生（建议在编译后运行，便于扫描 .log 与 PDF）
python tools/check_tex_hygiene.py <tex> --strict --mode draft --format both --out reports/hygiene
python tools/check_tex_hygiene.py <tex> --strict --mode submit --format both --out reports/hygiene_submit

# Stage 6：引用与 BibTeX 完整性（--check-crossref 会联网查询 DOI；--reference-year 为近 5 年/经典文献统计的锚定年份）
python tools/verify_citations.py <tex> --strict --reference-year <YYYY> --format both --out reports/citations
python tools/verify_citations.py <tex> --strict --check-crossref --reference-year <YYYY> --format both --out reports/citations

# Stage 6：Elsevier Highlights 独立文件
python tools/check_highlights.py submission/highlights.txt --strict

# 模板基线：用最小 CAS 投稿例验证本机模板、字数与浮动体行为（不产生占位）
python tools/check_tex_hygiene.py examples/minimal_ast_cas_dc/main.tex --strict --mode draft --format md

# Stage 4/5（v2.1）：PDF 渲染核查（图件/页面 PNG 供多模态视觉-文本评审；文本层只作定位）
pdftoppm -f 6 -l 6 -r 150 -png paper.pdf reports/pages/p6
pdftoppm -f 8 -l 8 -r 300 -png paper.pdf reports/pages/p8
pdftotext -layout paper.pdf reports/pdf_text_layer.txt   # 数学斜体可能丢失，不得据此判缺字
pdffonts paper.pdf

# Stage 5/6（v2.1）：同一 --strict 调用同时输出句长、正文防御密度、母题重复、
# BibTeX 大括号保护、混合 SI 单位与双时间下标等指标（字段与严重度见 §0.6）
python tools/audit_paper.py <tex> --strict --mode submit --format json --out reports/audit_submit
python tools/check_tex_hygiene.py <tex> --strict --mode submit --format json --out reports/hygiene_submit
python tools/verify_citations.py <tex> --strict --check-crossref --reference-year <YYYY> --format json --out reports/citations
```

**v2.0/v2.1 参数速查**

| 参数 | 接受脚本 | 语义 |
|---|---|---|
| `--mode draft\|submit` | `audit_paper.py`、`check_tex_hygiene.py`（默认 `draft`） | draft：`\datareq`、`\figplaceholder`、`[PLACEHOLDER:` 计 info/inventory，不使 `--strict` 失败；submit：残留占位为 high finding 阻断 `--strict`；`audit_paper.py` 在 submit 下对摘要防御性措辞与仓库占位 URL 失败 |
| `--allow-fragment` | 仅 `audit_paper.py`（默认关闭） | 允许对分节片段做审计，不因缺少文档包装而失败；关闭时 0 受审词或 0 识别章节报 `source_coverage` gate=fail |
| `--paired` | `stats_check.py` | 同一扁平 JSON、等 `n>=2`、索引对齐种子；输出配对差值均值、配对 Student `t` 95\% CI、配对 `t` 及跨比较对 Holm-Bonferroni |
| `--reference-year YYYY` | `verify_citations.py`（默认当前年） | 计算 `recent_5yr_count`/`recent_5yr_pct`（`reference_year-4` 至 `reference_year`，含端点）与经典（>10 年）计数的锚定年份；报告指标，不是硬拒绝阈值 |
| `--strict`（v2.1 扩展） | `audit_paper.py`、`check_tex_hygiene.py`、`verify_citations.py` | 除 v2.0 项外，v2.1 新增的句长门、正文防御密度、母题重复、BibTeX `{}` 保护、混合 SI 单位、双时间下标进入报告（字段名见 §0.6）；其中只有句长门（Abstract/Intro/Conclusions 单句 >80 词）与缺必需 BibTeX 字段会置 `fail`/high 并使 `--strict` 返回 1；其余为 warn/low/info，**不改变退出码但必须读报告并清零** |

### 0.6 v2.1 门禁口径表

v2.1 新增六类门禁，均已在 `tools/` 中实现（`audit_paper.py` v2.1、`check_tex_hygiene.py` v2.1、`verify_citations.py` v2.1）。**严重度语义**：`fail`/`critical`/`high` 使 `--strict` 返回 1（退出码 1）；`warn`/`low`/`info` 只入报告，`--strict` 仍可返回 0。因此 `--strict` 退出码 0 **不等于** v2.1 项清零：必须同时检查 `reports/audit.md` 的 `body_defensiveness`、`recurring_motifs`、句长检查，`reports/hygiene.md` 的 `mixed_unit_formats`、`mixed_time_subscripts`，以及 `reports/citations.md` 的 `unprotected_title_case`；非零项要么修复，要么在 `reports/final_gate.md` 写明书面理由。人工硬规则（贡献句 ≤45 词、P3 ≤220 词/≤12 引文）工具不自动判，按 02 §5.2.1、§5.6 人工核对。

| 门禁 | 检什么 | 通过口径 | 试用稿实测（为什么加） | 工具/字段与严重度 |
|---|---|---|---|---|
| 句长门 | Abstract / Introduction / Conclusions 的最长单句词数（`max_sentence_words` 默认 65） | 单句 ≤65 词；>65 词 warn；前三节 >80 词 `fail`（阻断 `--strict`）；**正文其他节按 ≤65 词人工自查**；贡献句 C1–C4 ≤45 词、P3 ≤220 词且 ≤12 引文为人工硬规则 | C3 单句 88–97 词含 6 个前提；另有 99 词长句；P3 正文 233 词、19/24 引文堆在一段 | `audit_paper.py`：`*_sentence_length`（fail/warn，接入 `--strict`）；`max_sentence_words`；02 §5.2.1、§5.6 |
| 正文防御密度 | 主文正文（排除 `\datareq`/`\figplaceholder` 参数体、Abstract、Appendix、Conclusions 与 Limitations/Conclusions 小节）中 10 个防御/免责词：`unverified`、`unresolved`、`leaves open`、`remains open`、`unrecorded`、`unavailable`、`omits`、`does not assert`、`cannot verify`、`pending` | 命中 <8 为 ok；≥8 为 warn（不阻断 `--strict`）；同时人工核对：Method 正文无 Gap Table/caveat 清单，同一局限只在 Limitations/Conclusions 一处 | 试用稿更宽词族人工扫描 18–19 处（§3 5、§4 9、附录 A 3；摘要 0、§5 0）；Table 2 Gap Table 5/5 行在 §3.2 正文 | `audit_paper.py`：`body_defensiveness`（warn at ≥8，永不 fail）；00 铁律 9；02 §2 |
| 母题重复 | 归一化 4 词内容短语在 ≥4 个不同非附录章节重复出现（排除标题、表体、公式占位与停用词短语） | `recurring_motifs` 为 0 或逐条有理由；核心机制说明全稿 ≤5 次；“K=[ensemble size] ensemble 每拍运行、仅跳过 QP”这类母题不得在摘要与引言各写两遍 | 该母题在摘要+§1 出现 5 次、全稿 8–9 次 | `audit_paper.py`：`recurring_motifs`（advisory info/warn，不阻断）；05 |
| BibTeX `{}` 大括号保护 | `.bib` 标题中的未保护专名/缩写（会被 `cas-model2-names.bst` 的 `change.case$` 降格）；必需字段（`@book` publisher、`@inproceedings` pages 等） | 专名用 `{...}` 保护（`{Hamilton--Jacobi}`、`{MPC}`、`{POMDP}`），`.bbl` 无 `Hamilton-jacobi`/`mpc`；缺必需字段补齐（以出版社页为准，不编造）；`Nonparameteric` 为已发表拼写列入 allowlist 不改 | `.bbl` 出现 `Hamilton-jacobi`×3、`mpc` 小写；`wie2008space` 缺 publisher、`henderson2018deep` 空 pages | `verify_citations.py`：`unprotected_title_case`（low，报告）；`missing_field`（high，阻断 `--strict`）；§7.1 |
| 混合 SI 单位与双时间下标 | 文本/表内力矩、角动量单位写法是否多风格并存；同一符号是否同时用 `_t` 与 `_k` 时间下标 | 单一 SI 格式 `\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`，无 `\mathrm{N\,m}`（无点）与图内 Unicode `N·m`；`\sigma_k` 全稿与图内一致，无 `\sigma_t`；两报告项均为 0 | 正文 6 处带点、4 处 `\mathrm{N\,m}` 无点；图内 Unicode `N·m`；Fig. 3 纵轴 `\sigma_t`、正文 `\sigma_k` 12 处 | `check_tex_hygiene.py`：`mixed_unit_formats`（low）、`mixed_time_subscripts`（info）—均不阻断，读报告清零；04 §5.7 #3/#4 |
| 固有缺口 | 目标刊/方法族无法消除的审稿风险 | 逐条对照 [08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md](08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md)：标注“可补实验关闭 / 只能 Limitation / 回复信处理”三类，禁止用合成数据或文字遮掩 | 受限角动量 $h_k$ 无逐拍日志、STM32 时序未测、HIL 未做 | 人工；08；04 §5.7 #6；00 铁律 1 |

### 0.4 智能体行为总则

1. **先读锁定件，再写字**。未拿到 L1–L5 不开始起草；不读锁定件写出的段落视为无效输出。
2. **禁止编造**。数字、引用、版本号、实验配置、定理结论、审稿人观点均不得从记忆补全。缺失就写 `UNKNOWN` 或 `[EVIDENCE NEEDED: ...]`。
3. **不越权写文件**。子智能体只写分配到的暂存文件或报告文件；不改 `paper.tex`、`refs.bib`、锁定件或他人文件。
4. **只改表达，不改科学**。润色、去 AI 风格、统一声音阶段不得改数字、公式、定理条件、引用或结果解释。
5. **引用必须核验**。新增或改写的引用必须完成 [editorial_visual_citation_standards.md](research_notes/editorial_visual_citation_standards.md) §4 的三层核验；`UNVERIFIED` 引用不得进入正文。
6. **把辩护留在回复信**。审稿回复的语气、括号式反驳、`% reviewer` 批注不得进入正文与附录。
7. **门禁以退出码为准，但退出码 0 不等于干净**。`--strict` 返回 1 即未通过；不得用“报告看起来还行”代替退出码 0。反过来，v2.1 的 warn/low/info 项（`body_defensiveness`、`recurring_motifs`、`mixed_unit_formats`、`mixed_time_subscripts`、`unprotected_title_case`）不改变退出码，必须读报告并清零或在 `final_gate.md` 写明理由，不得以 rc=0 略过（§0.6）。
8. **每次都留报告**。把 `audit`、`hygiene`、`citations`、`stats` 报告存入 `reports/`，与锁定件版本号对应。
9. **任何科学变更触发回退**。数字、定理、引用或实验结果发生变化时，回到 Stage 0/2 更新锁定件，重跑 Stage 4–6。
10. **工具只做确定性检查**。脚本不能判断物理正确性、统计解释合理性与引文语义支持；这些由领域作者与人工审计完成。
11. **默认 Draft-Ready，显式切换 Submission-Ready**。起草与迭代阶段用 `--mode draft`（默认）；只有作者决定进入投稿准备时才切到 `--mode submit` 并以 submission 模式通过全部门禁。不得在 draft 模式下宣称“可提交”。
12. **主动提出缺失实验**。读完方法与实验流水线后，必须执行 §5.2 的数据缺口扫描并把请求写入 `EXPERIMENT_DATA_REQUESTS.md`；缺数用 `\datareq{REQ-XX}{...}`，缺图用 4 参数 `\figplaceholder`，不得沉默略过或补编数值。
13. **摘要不做防御性辩护**。摘要只写方法、结果与一条可接受的边界；`leaving ... open`、`unmeasured`、`no ... claimed` 等防御性措辞与仓库占位 URL 不得进入摘要（§4.6；`--mode submit` 下阻断）；**实测代价不在此列**：已测量的代价（尾延迟、RAM、饱和事件）可在一句内与收益配对写出（02 §2）。
14. **审计与写作解耦（v2.1）**。合规审计者（Compliance Auditor，§4.3 Prompt E）先产出 `internal_audit/GAP_TABLE_INTERNAL.md`、`EXPERIMENT_DATA_REQUESTS.md` 与 `drafts/ALLOWED_CLAIMS.md`；主稿写作者只读 `ALLOWED_CLAIMS.md` 与 L1–L5，**不读**内部 Gap Table、审计备忘或批改清单；把缺口改写成建设性工程陈述（假设、设计选择、限定范围、所需数据），不得在正文列 caveat 清单。审计者与写作者不得为同一角色在同一轮同时担任。
15. **成对核心取舍（v2.1）**。引用延迟/计算效率收益时，若代价已实测，必须在同一句或相邻句给出（如 `p50 ... cut by [measured percentage] (p95 [tail latency] and p99 [tail latency] ms)`）；不得只报收益后接无限定免责句，也不得把“未测代价”写成代价（00 铁律 9）。
16. **恒真命题不得称 Theorem（v2.1）**。定理必须通过 03 §4.7 三测试（依赖调用、恒真性、定义域匹配）；仅重述假设或恒真的命题降级为 Remark/定义/说明（§3.1 `reports/theorem_nontriviality.md`）。

### 0.5 推荐项目目录

```text
project/
  EVIDENCE_INVENTORY.md          # Stage 0 资产盘点
  numbers.json                   # L1 数字唯一台账（唯一文件，项目根）
  EXPERIMENT_DATA_REQUESTS.md    # Stage 0 初稿，Stage 4 更新状态（REQ-XX / P0-P2）
  locks/
    L2_journal_skeleton.md       # 期刊、文章类型、预算、骨架、图表计划、合规表
    L3_contribution_map.md       # C1–C4 映射与信息归属（02 §13）
    L4_notation_theorems.md      # 符号、假设、DAG、定理/Remark、Gap Table、术语表
    L5_style_config.md           # 折行、拼写、引用格式、禁用词、时态、术语唯一化、显示精度与舍入
  drafts/
    title_candidates.md          # Section 2.1 Title Workshop 评分记录
    ALLOWED_CLAIMS.md            # v2.1 合规审计者签发的允许主张边界（主稿写作者唯一读的审计产物）
    sec_problem.tex
    sec_method.tex
    sec_experiments.tex
    sec_discussion.tex
    sec_intro.tex
    sec_abstract.tex
    sec_conclusions.tex
    HANDOFF_<SEC>.md             # 每节交接单（见 4.3 第 4 条）
  internal_audit/                # v2.1 内部审计，主稿写作者不读
    GAP_TABLE_INTERNAL.md        # Gap Table 唯一存放处（不进 Method 正文）
  research_notes/
    INTRO_LAB_LOG.md             # 4.5 五步漏斗引言实验记录
  results/
    raw/  processed/  seed_scores.json
  tables/                        # 表源或脚本生成的表片段
  figures/  scripts/
  reports/
    audit.md  audit.json
    hygiene.md  hygiene.json
    citations.md  citations.json
    stats_audit.md  theory_audit.md  citation_audit.md  final_gate.md
    theorem_nontriviality.md     # v2.1 定理非平凡性与 DAG 核查（§3.1）
    mechanism_notes.md           # v2.1 机制解释预写（§5.5，04 §3.0）
    vision_text_audit.md         # v2.1 多模态视觉-文本评审（§6.5，04 §5.7）
    pages/                       # 150–300 dpi 渲染 PNG（视觉评审用）
    change_log_style.md
  submission/
    highlights.txt  cover_letter.txt  declarations.tex  ai_use_log.md
  paper.tex  refs.bib  paper.pdf  # paper.tex 为唯一可编译主源
```

---

## 1. Stage 0：证据与资产盘点

**目标**：让后续所有写作只引用被盘点过的数字、环境、定理、图表与文献。Stage 0 的输出是“唯一事实源”，不是论文正文。

**任务清单**

1. **定位与边界**：目标期刊（暂定）与文章类型；是否会议扩展（若是，写清会议、年份、引文与实质新增比例，目标 ≥40–50%）；单盲/双盲；核心研究问题一句；方法全称与简称；方法贡献与应用贡献（EAAI 必须分开）；明确不主张的事项（Anti-Overclaim 边界）。
2. **环境与可复现资产**：仿真器/物理模型与版本；语言与关键库版本；硬件；决策间隔 `\Delta t`、时域 `H`/`T`；观测与动作空间维数；传感器噪声与刷新率；对手/扰动模型与随机化分布；种子数 `n` 与总步数预算；评估协议；CI 口径与裁剪说明；仓库链接（双盲匿名化）；训练与部署预算差异。
3. **结果唯一数据源**：每个方法一行：训练完成步数、均值、原始 95% CI（未裁剪）、裁剪后 CI、备注（截断、公平性差异）。写出精确差值（如 `57.83 - 5.42 = 52.41` 个百分点）；列出所有 CI 重叠的对比组；列出全部消融变体与唯一改动项、预算是否重校准；列出机制/可靠性诊断数据（留出回合数、总转移数、平均回合长度、bootstrap 层级、MAE/RMSE/Spearman）；列出台阶性案例素材（种子、回合、选择规则）。
4. **理论盘点**：每条 Lemma/Theorem 的编号、一句话结论、依赖假设、证明位置、理论到实现差距；明确是否证明了 Lyapunov 稳定性、闭环收敛或神经网络端到端收敛。
5. **图表与文献盘点**：图号、文件名、类型（line/combo/halftone）、物理宽度、分辨率/矢量、脚本；核心必引文献分组（背景、目标刊近 2–3 年、直接基线、理论工具），每篇标注核验状态（DOI / publisher / `UNVERIFIED`）。
6. **计算与 AI 记录**：训练墙钟、GPU 小时、推理延迟、FLOPs（若测）；AI 使用日志（工具与版本、章节、用途、人工修改）。
7. **实验缺口初扫**：按 04 §1.4.2 的十类问题（缺失基线、匹配预算消融、种子与功效、OOD 扫描、超参数敏感性、失败模式、计算/HIL、二值率分母、证据口径、机制归因数据）建立 `EXPERIMENT_DATA_REQUESTS.md` 初稿（模板见 [examples/experiment_data_requests_template.md](examples/experiment_data_requests_template.md)），每条给 `REQ-ID` 与暂定优先级；不要求本阶段补齐实验。

**门禁（Draft-Ready 默认）**

- [ ] 模板 [examples/evidence_inventory_template.md](examples/evidence_inventory_template.md) 已逐项填写；未知项写 `UNKNOWN / UNRECORDED`。
- [ ] `numbers.json`（L1 唯一文件）的每个数值有 `source` 与 `status`；所有拟进入摘要/正文/图表/结论的数字可回溯。
- [ ] `EXPERIMENT_DATA_REQUESTS.md` 初稿已建，已知缺口均列。
- [ ] 所有 `UNVERIFIED` 引用已列出，且不会在未核验状态下进入正文。
- [ ] Anti-Overclaim 边界有明确条目。
- [ ] 没有为了“让故事完整”而补填任何未测数值。

**Submission-Ready 附加**（进入投稿准备时复核）

- [ ] 支撑主声明的原始产物、日志版本、配置哈希与采集负责人已签核；主指标无 `UNKNOWN`。
- [ ] 原始实验数据与示例/试用数据的来源分开标注，未来源化数据不得进入主表。

**Prompt Template · Stage 0 Evidence Inventory**

```text
ROLE: Research evidence auditor for a scientific manuscript.
TASK: Build the Stage 0 Evidence Inventory before any manuscript text is written.

INPUTS:
- Raw materials (paths): [evaluation results, logs, configs, code, figure scripts, theorem notes, citation list]
- Tentative target journal and article type: [JOURNAL / TYPE]
- Template: examples/evidence_inventory_template.md

RULES:
1. Extract only facts present in the inputs. If a value, version, setting, or citation is missing, write UNKNOWN or UNRECORDED. Never estimate, round, infer, or invent.
2. For every number, record: value, unit, n (seeds/episodes), CI method, clipping bounds, source file, and status. Put it in numbers.json.
3. For every planned claim, record the exact supporting artifact (table, figure, theorem, ablation). Mark claims without evidence as BLOCKED.
4. Record the anti-overclaim boundaries: list what the manuscript must NOT claim (for example wall-clock savings, onboard real-time, Lyapunov stability, broad generalization).
5. List theorem assets with dependencies, proof locations, and theory-vs-implementation gaps. Mark missing proof steps as GAP.
6. Group references by role (background, direct baselines, theory tools, target-journal recent work). Mark each as VERIFIED or UNVERIFIED. Do not add any reference from memory.
7. Report inconsistencies between files (different seed counts, different CI methods, different means) instead of silently choosing one.

DELIVERABLES:
- Filled EVIDENCE_INVENTORY.md
- numbers.json (keys, values, units, CI, n, source, status)
- A blocking-unknowns list

STOP CONDITION: Do not write manuscript prose. End with a handoff summary: files written, counts of verified numbers, UNKNOWN items, and blocked claims.
```

---

## 2. Stage 1：目标期刊选择与骨架锁定

**目标**：锁定目标刊、文章类型、篇幅预算、模板与合规要求；锁定章节骨架、图表计划与贡献主线（L2、L3）。

**任务清单**

1. **选刊决策**：按 [01_JOURNAL_STANDARDS_MATRIX.md](01_JOURNAL_STANDARDS_MATRIX.md) §10.1 逐题回答（核心主张是否为控制理论定理？是否绑定飞行器动力学与制导/导航/控制？是否为雷达/估计/跟踪/导航/多传感器？是否为学习方法改进并落在工程系统？是否都不匹配？）。记录首选、次选、不宜投与理由。
2. **文章类型与硬预算**：从 01 §2 抄录所选类型的标准/硬上限/费用；未核验的栏目写“以 Guide for Authors 为准”，不填数字。
3. **模板与合规清单**：文档类（`cas-dc.cls`、`cas-sc.cls`、`IEEEtran.cls`、AIAA 模板等）；参考文献风格（作者-年份或数字）；摘要上限；关键词数量；Highlights；JGCD Nomenclature；公式编号方式；Endmatter 要求；盲审模式；图件 DPI；GenAI 披露位置。
4. **原型与预算**：从 [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §14 选择原型 A（AI/RL 工程）、B（控制理论）、C（航空制导/导航）；为每节分配词数/页数、图表数量与编号。
5. **贡献主线表**：C1 问题形式化、C2 方法、C3 理论（可省）、C4 实证；每条映射到节、定理/表/图与证据 ID。反向检查每个图表/定理是否服务于某条贡献。
6. **信息归属**：按 02 §13.2 矩阵标注每条信息的主位与指针位置，明确“缺口论证只在引言或 Related Work 展开”“贡献清单只在引言出现”“方法机制只在方法章完整写”。
7. **预留引言**：在骨架中只放 Introduction 标题与占位，标记 `DRAFT LAST`。

**门禁（Draft-Ready 默认）**

- [ ] 目标刊、文章类型、首选/次选理由已写入 L2。
- [ ] 篇幅预算覆盖软/硬上限（含页数或字数）、图表数量与各节预算；与原型一致。
- [ ] 贡献主线表 C1–C4 双向可追溯；无孤儿证据。
- [ ] 合规清单覆盖模板、摘要、关键词、Highlights、Nomenclature（如 JGCD）、引用风格、Endmatter、盲审、图件 DPI、GenAI 披露。
- [ ] Introduction 已标记为最后起草。
- [ ] 标题工作坊完成（§2.1）：`drafts/title_candidates.md` 含 3–4 轮记录、5 类原型、6 维评分与最终推荐。

**Submission-Ready 附加**

- [ ] 当次 Guide for Authors 的期限、摘要字数、模板版本已带日期与网址复核并写入 L2；未核验项已标“以官网为准”。
- [ ] 目标刊近期 3 年标题惯例有取样依据（标题长度、问句/缩写使用）。

### 2.1 多轮标题工坊（Multi-Round Title Workshop）

标题是审稿人与编辑看到的第一条信息。不要一次成型，也不要让单个作者凭灵感定稿。用 3–4 轮、8–12 个候选，覆盖 5 类原型，按 6 维评分卡淘汰与融合，产出主标题与备选各一条。过程与评分写入 `drafts/title_candidates.md`，模板见 [examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)。

**五类标题原型**

| 原型 | 结构 | 适用场景 | 注意 |
|---|---|---|---|
| A 对象–机制直陈型 | `[Task/System]: [Mechanism] for [Property]` | 工程任务清楚、机制是主要贡献 | 避免把任务写成宽泛领域词 |
| B 问题–解法对称型 | `[Specific Problem]: [Method] with [Key Mechanism]` | 论文核心是把一个具体问题重新表述并解决 | 冒号两侧不得重复同一概念 |
| C 机制–结果限定型 | `[Mechanism]-Driven [Task] under [Constraint]` | 机制带来可测收益/约束改善 | 结果词要有主表支撑，不写 “optimal” |
| D 系统/框架命名型 | `[Name/Acronym]: A [Framework] for [Task]` | 有完整框架且名称已在正文使用 | 缩写须可读、可检索；不得只有缩写 |
| E 受限问句型 | `[Question]? [Subtitle]` | 仅当目标刊近 3 年常见问句标题 | 不用修辞性/悬念式问句；控制类期刊慎用 |

**六维评分卡**（每维 1–5 分；准确性权重 ×2，其余 ×1，满分 35 分）

| 维度 | 1 分 | 3 分 | 5 分 | 检查依据 |
|---|---|---|---|---|
| 1 准确性（×2） | 夸大或遗漏核心主张 | 基本覆盖但有歧义 | 与 C1–C4 及摘要主张逐字相符，无过度声明 | L3 贡献主线 |
| 2 信息量与可检索性 | 只有领域大词 | 含任务或方法之一 | 含任务、机制、关键限定，读者可凭题名检索到 | 关键词表、目标刊近 3 年题名 |
| 3 具体性与区分度 | 可套用于任意同类工作 | 有方法名但无机制差异 | 点明与最近同类工作的区别维度 | 相关工作对照 |
| 4 长度与可读性 | >20 词或堆叠缩写 | 15–20 词，略拗口 | ≤18 词（按目标刊限制）、一次读懂、无未定义缩写 | 01 期刊格式 |
| 5 期刊契合度 | 像其他学科标题 | 词域基本匹配 | 与目标刊近 3 年题名的术语与结构一致 | 目标刊样例 |
| 6 新颖性与钩子 | 空泛或夸张 | 平淡但准确 | 有克制的记忆点，不靠隐喻、双关或 “revolutionary” | 禁用词表 |

**轮次流程**

1. **第 1 轮（发散）**：产出 8–12 个候选，5 类原型每类至少 1 个、至多 3 个；只记原文、原型、词数与术语来源，不淘汰、不评分。
2. **第 2 轮（评分与修剪）**：按六维评分卡打分；淘汰后 50%，保留 4–6 个；逐项核对题名中的每个断言能否在 L3/摘要草稿中找到对应；含未定义缩写、夸张形容词、比喻、双关的直接淘汰。
3. **第 3 轮（融合与变异）**：取高分候选的强信息前段与具体机制后段融合；消除重复概念、冒号两侧同义反复与过长修饰；产生 4–6 个融合稿并重新评分，记录改动理由。
4. **第 4 轮（定稿检查，可选但推荐）**：留下 2–3 个，检查与摘要首句一致、问句/缩写是否符合目标刊习惯、running head 限制；确定 1 个主标题 + 1 个备选，写入 L2。摘要或贡献改动后重跑评分表的准确性维度。

**Prompt Template · Title Workshop**

```text
ROLE: Title workshop facilitator for a [JOURNAL / ARTICLE TYPE] manuscript.
TASK: Run a 3-4 round title workshop producing 8-12 candidates across 5 archetypes,
score them on a 6-dimension scorecard, prune, fuse, and recommend one primary and one backup title.
WRITE ONLY: drafts/title_candidates.md

INPUTS (read-only):
- L2 journal skeleton, target journal and article type, title length/format rules
- L3 contribution map (C1-C4) and method name; Abstract draft if available
- 5-10 recent titles from the target journal (past 3 years) as style reference
- Terminology table from L4 and banned-word list from L5

ARCHETYPES (cover all 5; at least 1 and at most 3 candidates each):
A. Object-Mechanism: [Task/System]: [Mechanism] for [Property]
B. Problem-Solution: [Specific Problem]: [Method] with [Key Mechanism]
C. Mechanism-Outcome: [Mechanism]-Driven [Task] under [Constraint]
D. System/Framework: [Name/Acronym]: A [Framework] for [Task]
E. Question (only if target-journal recent titles use questions): [Question]? [Subtitle]

SCORECARD (1-5 each; weight accuracy x2, others x1; max 35):
1 Accuracy (x2): matches C1-C4 and abstract claims; no overclaim
2 Informativeness/searchability: task + mechanism + key qualifier
3 Specificity/distinctiveness: states difference from closest prior family
4 Length/readability: <= target journal limit (about <=18 words unless journal allows more); no undefined acronyms
5 Venue fit: terms and structure match recent target-journal titles
6 Distinctiveness/hook without hype, metaphor, pun, or slogan

ROUNDS:
Round 1 Diverge: output 8-12 candidates with ID, text, archetype, word count, term source. Do not score or prune.
Round 2 Score and prune: score every candidate; drop the bottom half; keep 4-6. Reject any title with an unsupported claim, undefined acronym, exaggeration, or metaphor.
Round 3 Fuse and mutate: fuse strong informative openings with specific mechanism clauses; remove colon redundancy and stacked modifiers; produce 4-6 fused candidates; rescore and record what changed.
Round 4 Final check: keep 2-3; check consistency with the abstract's first sentence, journal title habits, and running-head limits; recommend 1 primary and 1 backup with a one-paragraph rationale.

RULES:
- Every claim word in a title (for example "adaptive", "optimal", "real-time", "robust") must be supported by L3 or the frozen results; otherwise delete it.
- No "A Study of", "Toward", "Novel", "Revolutionary", or unexplained acronyms.
- Use only terminology from L4.
DELIVERABLE: drafts/title_candidates.md with Round 1-4 tables (ID, candidate, archetype, word count, six scores, weighted total), elimination reasons, final recommendation and backup.
```

**Prompt Template · Stage 1 Journal & Skeleton Lock**

```text
ROLE: Submission strategist and outline architect.
TASK: Lock the target journal, article type, budget, section skeleton, and contribution spine.

INPUTS (read-only):
- EVIDENCE_INVENTORY.md and numbers.json
- 01_JOURNAL_STANDARDS_MATRIX.md (sections 2, 10, 12)
- 02_SECTION_BLUEPRINTS.md (sections 5, 13, 14)
- Draft title and method name: [TITLE / METHOD]

RULES:
1. Answer the five questions of the 01 section 10.1 decision flow explicitly. State the chosen journal and article type, the rejected alternatives, and the reason for each rejection.
2. Record only verified limits from 01 section 2. If a limit is not verified, write "check current Guide for Authors". Never invent impact factors, acceptance rates, or fees.
3. Select prototype A, B, or C from 02 section 14. Allocate word/page budgets and figure/table counts per section so the total fits the chosen article type.
4. Build the contribution spine table: C1 (formulation), C2 (method), C3 (theory, optional), C4 (evidence); each row maps to section, theorem/table/figure, and evidence ID. Every artifact must map back to a contribution.
5. Build the information-ownership table: for each fact, name the single home section and pointer-only sections.
6. Build the venue compliance sheet: template/class, abstract limit, keywords, highlights, nomenclature, citation style, endmatter, blinding, figure DPI, GenAI disclosure location.
7. Mark the Introduction as "DRAFT LAST". Do not draft prose in this stage.

DELIVERABLES:
- L2_journal_skeleton.md (journal decision, budgets, skeleton, figure/table plan, compliance sheet)
- L3_contribution_map.md (contribution spine + information ownership)
- A 10-line decision summary for the coordinator
```

---

## 3. Stage 2：记号、假设与定理架构锁定

**目标**：在写正文前解决符号冲突、假设缺失、定理依赖混乱与理论到实践缺口（L4）。这一阶段由 Coordinator 与领域作者主笔，Theory Auditor 复核。

**任务清单**

1. **符号台账**：列出每个符号、含义、类型/维数、单位、首次出现节与 LaTeX 宏；逐项排查高风险冲突（`K`、`N`、`T`、`\gamma`、`\beta`、`\epsilon`、`\delta`、`d`、`p`、`M`、`Q`、`V`、`t` 与 `\tau`、`\pi`、`\mathcal{S}` 与 `s`、`\mathcal{A}` 与 `a`）。确定阈值、时滞、时间常数、步长等相近量的不同记号（如 gate 阈值 `\tau_g`、EMA 时间常数 `\tau_{\mathrm{em}}`、决策步长 `\Delta t`）。
2. **排版约定**：向量/矩阵粗体（`\mathbf{x}`、`\mathbf{A}` 或 `\boldsymbol{x}` 二选一贯穿全文）；转置 `\top`；范数写清类型；实数空间 `\mathbb{R}^n`；SI 单位正体与 `~`；`Fig.~` 与 `Figure~` 分工。
3. **假设清单 A1–An**：3–6 条；每条写“可检验陈述、工程依据、若不成立的后果、被哪些定理使用”。所有证明中使用的假设必须在此出现；不允许证明中临时追加。
4. **定理依赖 DAG**：Assumption → Lemma → Theorem → Corollary → Remark；每个节点的证明位置（正文/附录节号）、证明是否完整、是否引用外部定理及其条件。
5. **自包含定理草稿**：每条定理只写前提、对象、量词、结论；把所有“不是启发式”“不声称紧”“已验证于附录”等移到独立 `Remark` 草稿。
6. **Gap Table 初稿（内部）**：按 [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md) §5.3 的 G1–G14 逐项判断是否适用；级别 E/A/V/U；写明影响与论文表述义务；写入 `internal_audit/GAP_TABLE_INTERNAL.md`（v2.1：Gap Table 不进 Method 正文，L4 只保留指向与索引；正文只在 Method 末尾写 2–3 句中性 `Scope of analysis` 指针）。
7. **范围声明与禁用词**：写 “Scope of theoretical claims” 段（03 §5.6，内部）；正文 Method 末尾的 `Scope of analysis` 限 2–3 句、中性、只指向假设与附录，不复述缺口；列出未证明前禁止出现在正文的词汇：`Lyapunov`、`closed-loop stability`、`guaranteed convergence`、`guaranteed safety`、`global optimality`、`converges`（指神经网络训练或实现）。
8. **术语唯一化表**：按 02 §15.5 的格式列出核心术语的唯一英文写法与禁用同义词（query / hold / gate / composite policy / query-hold gap / audit query / deployment 等）；符号表同时是图内标签的唯一口径（如 `\sigma_k` 不得在图中写成 `\sigma_t`）。
9. **风格与数值配置 L5**：折行宽度（80–100 列）、引用格式、禁用词、时态、`Fig.~/Figure~` 规则，以及**每个指标族的显示位数与舍入规则**（half-to-even 或 half-up，见 04 §2.5.1）写入 `locks/L5_style_config.md`；写明 SI 单位唯一写法（`\mathrm{N\cdot m}`、`\mathrm{N\cdot m\cdot s}`）。
10. **定理非平凡性与 DAG 核查（v2.1）**：对每条候选 Theorem 执行 03 §4.7 三测试并写入 `reports/theorem_nontriviality.md`：
    - **依赖调用**：证明是否真正调用了所列假设与引理？只用到假设本身、不调用任何非平凡引理/构造的命题是候选 Remark。
    - **恒真性**：结论是否在任何可行点恒真（如“最优解满足一阶条件”“约束满足则约束满足”）？恒真命题不得称 Theorem（含 “Proposition” 包装），降级为定义/Remark/说明。
    - **定义域匹配**：定理的假设集合是否与正文实际使用该定理处（算法、复杂度、实验解释）一致？不一致则改写为“在假设 A1–An 下”的限定，或删除该定理。
    - **DAG 环检查**：Assumption → Lemma → Theorem → Corollary → Remark 必须无环且有向；移除任何结论不依赖的装饰性引理。

**门禁（Draft-Ready 默认）**

- [ ] 符号台账无重复含义；所有拟用符号有类型/维数与单位。
- [ ] 每条假设编号连续、陈述可检验、有依据与失效后果，并至少被一条定理使用。
- [ ] 每条定理的假设均来自编号假设；DAG 无环；证明位置明确。
- [ ] 每条定理有独立 Remark 草稿承接解释与边界。
- [ ] `internal_audit/GAP_TABLE_INTERNAL.md` 覆盖全部适用 G 项；`Scope of analysis` 段已写入 L4（2–3 句，中性）。
- [ ] 术语表已冻结并写入 L4；`locks/L5_style_config.md` 已建并含显示精度/舍入与 SI 单位写法。
- [ ] `reports/theorem_nontriviality.md`：每条 Theorem 的三测试结论为 PASS；FAIL 者已降级为 Remark 或删除（v2.1）。

**Submission-Ready 附加**

- [ ] 每条定理的证明完整可核验，或 `GAP_TABLE_INTERNAL.md` 给出对应的限定措辞；未证词（Lyapunov、closed-loop stability 等）全文检索为 0 或均有定理支撑。
- [ ] 恒真命题、纯重述假设的“定理”数为 0（03 §4.7）。

**Prompt Template · Stage 2 Notation & Theorem Architecture**

```text
ROLE: Mathematical notation and theorem architect.
TASK: Lock notation, assumptions, theorem dependencies, and the internal theory-to-practice gap table before drafting.
NOTE (v2.1): The Gap Table is an internal audit artifact, not manuscript text. Do not draft a gap table or caveat list for the Method section.

INPUTS: evidence inventory, numbers.json, theorem/proof notes, 03_THEOREM_PROOF_GUIDE.md (including section 4.7), target-journal math requirements (01 section 3.1).
WRITE ONLY: L4_notation_theorems.md, internal_audit/GAP_TABLE_INTERNAL.md, reports/theorem_nontriviality.md

RULES:
1. Build a symbol ledger with columns: symbol, meaning, type/dimension, unit, first section, LaTeX macro. Flag every symbol with two meanings. Check at least K, N, T, gamma, beta, epsilon, delta, d, p, M, Q, V, t, tau, pi, S, A.
2. Fix conventions: bold vectors/matrices, transpose with \top, norm types, upright SI units with one dot format throughout (\mathrm{N\cdot m}, \mathrm{N\cdot m\cdot s}), Fig.~/Figure~ usage.
3. List numbered Assumptions A1-An (3-6). For each: testable statement, engineering basis, consequence if violated, used by which theorem. Every assumption used in a proof must appear here; no hidden assumptions inside proofs.
4. Build the dependency DAG: Assumption -> Lemma -> Theorem -> Corollary -> Remark, with proof location (main text or appendix) and completeness status.
5. Draft each theorem so that it contains only premises, objects, quantifiers, and conclusion. Move all defenses, literature comparisons, and implementation notes to a separate Remark draft.
6. Fill the Assumption-vs-Implementation Gap Table for the applicable G1-G14 items with level E (exact), A (approximation), V (violation or unverified in implementation), or U (unmeasurable), impact, and wording obligation. Write it to internal_audit/GAP_TABLE_INTERNAL.md; L4 keeps only a pointer and index.
7. Draft the internal "Scope of theoretical claims" paragraph, and a 2-3 sentence neutral "Scope of analysis" pointer for the end of the Method (points to assumptions, theorem, and appendix; no gap admissions, no disclaimers). List words forbidden unless proven.
8. Build the terminology table (one English term per concept; banned synonyms). The symbol ledger is the single source for figure labels (e.g., \sigma_k, never \sigma_t).
9. Do not invent theorems, bounds, constants, or proofs. If a proof step is missing, mark GAP and state what is required.
10. Non-triviality test (03 section 4.7) for every candidate Theorem; record PASS/FAIL and the test that decided it in reports/theorem_nontriviality.md:
    (a) Dependency call: does the proof actually invoke the listed assumptions/lemmas? A proof that uses only the assumption itself is a candidate Remark.
    (b) Tautology: is the conclusion true at every feasible point? Tautologies must not be labeled Theorem or Proposition; demote to Remark or definition.
    (c) Domain match: does the assumption set match how the result is used in the algorithm and experiments? If not, restate under the stated assumptions or remove it.
    (d) DAG cycle check: Assumption -> Lemma -> Theorem -> Corollary -> Remark is acyclic; remove decorative lemmas whose conclusion nothing uses.

DELIVERABLE: L4_notation_theorems.md, internal_audit/GAP_TABLE_INTERNAL.md, reports/theorem_nontriviality.md, plus a list of blocking gaps and requested decisions.
```

---

## 4. Stage 3：模块化起草（C-C-C；引言最后写）

**目标**：在 L1–L5 锁定后，按节契约起草；每段遵循 Context–Content–Conclusion；结果冻结后再写摘要与引言，避免引言提前承诺未定数字或未定结论。

### 4.1 段落引擎：C-C-C

| 位置 | 功能 | 要求 |
|---|---|---|
| 首句（Context） | 主题句，承接上文（given-new） | 一段只讲一个判断，判断写在首句 |
| 中间 2–4 句（Content） | 机制、推导、证据、对比 | 每句一个新信息；不使用未定义符号；引用支持具体主张 |
| 末句（Conclusion） | 含义、边界或指向下一节 | 段长 3–6 句、约 80–150 words；超过 8 句拆分 |

**段落五条硬规则**（[02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md) §0.1）：一段一个判断；判断在首句；段长 3–6 句；承接前段再给新信息；末句落到“所以呢”。相邻段落不得逻辑折返（先优、再劣、再回头说优）。

**写作顺序（硬约束）**

```
§2 Problem Formulation → §3 Method → §4 Experiments（结果、表格、图冻结）
→ §5 Discussion → §6 Conclusions → Research Highlights / Keywords
→ Abstract → §1 Introduction（最后写）→ §7 Appendix 与 Endmatter 补齐
→ 合并 → Stage 4 / Stage 5 / Stage 6
```

- **Introduction 最后写**：引言是唯一会被每位审稿人完整读完的章节；贡献、缺口、头条数字必须与已冻结的结果完全一致。结果未冻结时，引言最多保留骨架与占位。
- **Abstract 在 Results 与 Conclusions 冻结后写**：保证五句公式与数字和主表一致。
- **Related Work**：若独立成节，可在结果起草前完成主题综合；但缺口论证只在一处展开（由 L3 指定）。若并入引言，随引言最后写。

### 4.2 各节契约速查

| 节 | 必须包含 | 禁止 | 预算/依据 |
|---|---|---|---|
| Title | 对象 + 方法/机制 +（可选）定量线索；可检索术语 | 隐喻、双关、夸张形容词、“A Study of ...”空壳 | 02 §1 |
| Abstract | 五功能：瓶颈、缺口、方法名与机制、理论边界（如有）、定量结果；最多一条具体范围限定，**非防御性**（§4.6，禁止 `leaving ... open`、`unmeasured`、`no ... claimed`、仓库占位 URL）；150–250 words（JGCD 100–200；TNNLS <250）；无引文、无未定义缩写、无编号公式、无图表引用；**引用效率收益时须同句给出实测代价（成对核心取舍，02 §2；实测代价不算防御）** | 空泛背景、无数字的“significant improvement”、与方法章逐字重复、防御性免责与占位链接、只报收益后接无限定免责 | 02 §2；`audit_paper.py` 摘要指标；§4.6 |
| Highlights | 3–5 条、每条 ≤85 字符；覆盖问题、方法、机制、定量结果、边界 | 留 `\begin{highlights}` 在 `.tex` 中；写“This paper proposes...” | 01 §5；02 §3；`check_highlights.py` |
| Introduction | 900–1,400 words；七段 CARS；缺口与贡献/实验对应；3–4 条贡献含差异句与节号；1–2 句范围 + 路线图；**P3 超 220 词、>12 个引文或 >3 类方法族时拆分/移入 Related Work 并在 `INTRO_LAB_LOG.md` 记录决策（02 §5.2.1）；C1–C4 每条单句 ≤45 词；全文被引 30–50 篇 `[写作建议]`、近 5 年 ≥45%** | 公式、结果表、超参数、引用墙、首创声明、>2 头条数字、贡献与摘要逐字重复、90–105 词定理复述式贡献句 | 02 §5；`audit_paper.py` 引言门禁；§4.5 |
| Related Work | 3–5 主题；每主题：主题句、代表工作机制、未解决问题、落点句；1 张无数值概念表 | “A did X. B did Y.”流水账；排名或胜率表；把缺口再写一遍 | 02 §6 |
| Problem Formulation | 场景与范围、坐标系、动力学、传感器/观测、动作空间（query 与 hold 语义）、代价/奖励/约束、POMDP/MDP/ODE 形式化、编号假设 A1–An | 未定义符号、与实验设置不一致的参数、假设散落 | 02 §7；03 §2 |
| Method | **闭环信号流框图**（控制/RL/航空类强制；Draft-Ready 可 `\figplaceholder`）+ 5 步散文、组件（目的句 → 形式化 → 设计选择 → 与前作差异）、算法、复杂度、理论（Assumption → Lemma → Theorem → Proof → Remark）、通用无参数方程（不补造更新律）、末尾 2–3 句中性 `Scope of analysis` | 功能清单代替机制、伪代码堆散文、定理内辩护括号、Gap Table/caveat 清单进正文、框图只是装饰性流程箭头 | 02 §8.3、§8.6；03 §4 |
| Experiments | 设置（可复现）、协议与公平、主对比、扩展基线、消融、敏感性与鲁棒性、机制/可靠性诊断、定性案例；**反直觉 delta 先走机制解释预写门（04 §3.0）；主结果表含控制代价列（04 §5.1.7）；图件过视觉-文本评审（04 §5.7）** | 点估计、CI 重叠仍称显著、隐藏截断、用 transition 当独立样本、把案例当统计证据、在 p50 轴放摊销均值、静默 4:1 降采样脉冲、未解释的图上尖峰 | 02 §9；04 §1–§3、§5.6–§5.7 |
| Discussion | 定性主发现、机制解释、与预期关系、具体失效模式（条件 + 现象 + 原因）、sim-to-real 差距、实践含义 | 新结果、新图表、新定理、future work 长清单、空泛“仍有局限” | 02 §10 |
| Conclusions | 恰好两段、目标 200–300 words；第 1 段方法 + 定性结论（≤1 个带 CI 数字）；第 2 段根本局限 + 对应未来工作 | 数据倾倒、逐定理复述、贡献复读、新引文、新数字、空洞结尾 | 02 §11；`audit_paper.py` 结论门禁 |
| Appendix | 长证明、辅助推导、完整超参数表、扩展实验、仿真细节；每节在正文被引用 | 核心理论保证只放附录；附录引入新贡献方向；与正文符号/编号不一致 | 02 §12；03 §4.2 |
| Endmatter | CRediT、Data Availability、Competing Interests、Funding、GenAI 披露（按出版商位置） | 自创模板未定义环境；把声明堆成第二篇论文 | 01 §6、§8；02 §12.2 |

### 4.3 并行分派协议

并行分派遵循 [00_MASTER_CHARTER.md](00_MASTER_CHARTER.md) §3 的治理规则，这里给出落地版本：

0. **审计–写作解耦（v2.1，先于一切起草）**：同一轮中，**Compliance Auditor（Prompt E）先于主稿写作者完成**，产出三件套：`internal_audit/GAP_TABLE_INTERNAL.md`（缺口/越界风险内部表）、`EXPERIMENT_DATA_REQUESTS.md`（补数请求）、`drafts/ALLOWED_CLAIMS.md`（允许主张边界：每条主张的强度上限、可写数值、禁止的因果词与未测声明）。主稿写作者（Prompt A–C）的读入清单只含 L1–L5、`ALLOWED_CLAIMS.md`、文献池/`refs.bib` 已核验条目、02 蓝图与 04/05 相应节，**不读** `internal_audit/`、审计备忘或批评 memo。审计者与写作者不得为同一角色在同一轮同时担任。理由：让写作者看着 “Gap Table 5/5 行缺口” 起草，会把方法章写成 caveat 清单（试用稿 §3 正文 Table 2 五行缺口、§4 九处防御句）；解耦后写作者只看见“可写什么、写到什么强度、缺的数用什么占位”。
1. **准备**：L1–L5 冻结并带版本号；建立 `drafts/`、`reports/`、`internal_audit/`；Compliance Auditor 完成第 0 条三件套并签发 `ALLOWED_CLAIMS.md` 版本号；Coordinator 在 `paper.tex` 中只放骨架与 `\input{drafts/...}` 占位，或合并前不建 `paper.tex`。
2. **可并行任务（文件互不重叠）**：
   - Problem Formulation（`drafts/sec_problem.tex`）与 Method（`drafts/sec_method.tex`）：Method 只能用 L4 已登记符号；新符号向 Coordinator 申请。
   - Experiments（`drafts/sec_experiments.tex`）与 Discussion（`drafts/sec_discussion.tex`）：前提是 L1 数字与表格冻结。
   - 只读审计（`reports/*.md`、`internal_audit/*.md`）：Compliance Auditor、Theory Auditor、Stats/Figure Auditor、Citation Auditor 可在草案形成后并行。
3. **不可并行**：
   - Introduction 与 Experiments 不得并行定稿；Introduction 在结果冻结后由一名 Drafter 写。
   - Introduction 与 Related Work 如共享缺口论证，按 L3 归属只在一处写；另一处只写指针。
   - 任何两个智能体不得写同一文件。
   - Style Unifier 不得与任何写正文的智能体并行。
   - 同一轮内 Compliance Auditor 与主稿写作者不得交换草稿级批注；写作者只能拿到 `ALLOWED_CLAIMS.md` 与 `EXPERIMENT_DATA_REQUESTS.md` 中的 `REQ-XX` 清单。
4. **交接单**（每个 Drafter 必须返回）：写入文件与字数；读取的 L1–L5 版本与 `ALLOWED_CLAIMS.md` 版本；使用的数字 ID；新增符号（须已登记）；使用的引用及其核验层级；未决问题；自检结果；确认未改其他文件；确认未读取 `internal_audit/`。
5. **合并**：Coordinator 按 L2 顺序合并；统一定义与标签前缀；删除重复过渡句与重复事实；核对数字、符号、术语；然后才把合并稿交给 Stage 4/5。
6. **冲突处理**：Drafter 发现锁定件冲突时停止写作并升级；Coordinator 更新锁定件版本后只重派受影响的任务。
7. **合规复核**：Stage 4/5 之后 Compliance Auditor 以 `internal_audit/GAP_TABLE_INTERNAL.md` 对照终稿，越出 `ALLOWED_CLAIMS.md` 的句子由 Coordinator 回退给 Drafter 改为限定陈述或 `\datareq`；审计表本身不进入正文，终稿只在 Method 末尾保留 2–3 句 `Scope of analysis`。

### 4.4 Prompt Templates · Stage 3

**Prompt A · Generic Section Drafter**

```text
ROLE: Section drafter for [SECTION NAME] of a [JOURNAL / ARTICLE TYPE] manuscript.
TASK: Draft [SECTION NAME] in LaTeX into a separate staging file. Do not edit paper.tex or any other file.

READ FIRST (read-only):
- L1 numbers ledger (numbers.json) and EVIDENCE_INVENTORY.md
- L2 journal skeleton and word budget
- L3 contribution map and information ownership
- drafts/ALLOWED_CLAIMS.md (version [vX]) -- the audited claim boundary: what may be claimed, at what strength, with which numbers and forbidden causal words
- EXPERIMENT_DATA_REQUESTS.md REQ-XX index only (IDs and one-line descriptions for \datareq insertion)
- L4 notation/theorem lock and terminology table
- L5 style config
- 02_SECTION_BLUEPRINTS.md section [SECTION NUMBER]
- 05_ANTI_AI_STYLE_GUIDE.md sections 2-3

DO NOT READ: internal_audit/, audit memos, critique reports, reviewer-style red-flag notes. Write constructive engineering prose from ALLOWED_CLAIMS.md; if a claim is not in ALLOWED_CLAIMS.md, do not write it -- report it to the coordinator instead.

WRITE ONLY: drafts/sec_[name].tex

CONTRACT:
- Word budget: [N] words (+/- 10%). Required content: [LIST]. Required evidence IDs: [LIST]. Required pointers: [Table X / Theorem Y / Fig. Z].
- Every paragraph follows Context-Content-Conclusion: topic sentence first (one claim per paragraph), 3-6 sentences, given-new flow, final sentence states implication or a plain pointer. No zigzag within or across paragraphs.
- Every sentence <=65 words; each contribution bullet C1-C4 is one sentence <=45 words (no theorem recitation, no premise list). Sentences over the cap must be split.
- Claim strength follows ALLOWED_CLAIMS.md exactly: every claim stays within its allowed strength (no causal verbs for correlational evidence; no "guarantees" without a theorem; no efficiency gain without its measured cost in the same sentence, e.g., "cut median step time by [measured percentage] (p95 [tail latency] and p99 [tail latency] ms)").
- Use only numbers from numbers.json, cited by ID in your internal notes. Never compute, re-round, or invent values.
- Use only symbols registered in L4. If a new symbol is required, stop and request it.
- Use exactly the terminology in L4. Do not introduce synonyms.
- Cite only references marked VERIFIED. If a claim needs a source, write [CITATION NEEDED: claim] and report it; never add a reference from memory.
- Forbidden: [fill from the 02 section blueprint, e.g., display equations in the Introduction; results tables; hyperparameters; defensive disclaimers; paired em dashes; "not X, but Y"; metaphors; cross-section copy-paste; meta-sentences about importance].
- Missing data: never invent a number, baseline, or figure. Insert \datareq{REQ-XX}{concise description} at the exact table cell or sentence and list the request in your handoff so it can be added to EXPERIMENT_DATA_REQUESTS.md. Do not use TBD, XX, or blank cells.
- Figures in the draft: where a figure belongs, write a 4-argument \figplaceholder{FIG-XX}{width}{caption_spec}{details} inside the correct figure/figure* float, a complete self-contained \caption, \label{fig:...}, and at least one prose \ref{fig:...} sentence carrying the figure's claim (see 04 section 5.5.1).
- Method section (v2.1): open with a closed-loop signal-flow block diagram (figure or, in Draft-Ready, a complete 4-argument \figplaceholder per 02 section 8.3: forward path, feedback path, labeled signals, train-vs-deploy line style, no decorative icons). Give generic parameter-free equations for the framework; never invent update laws, gradients, or learning rules that are not in the source notes. End the Method with a 2-3 sentence neutral "Scope of analysis" pointer (assumptions, theorem, appendix); no gap table, no caveat list, no "limitations" paragraph.
- Contributions: 3-4 bullets, each one sentence <=45 words with what / how / difference from which family / section pointer; do not restate theorem premises inside a contribution.
- Do not write cross-section transitions beyond one pointer sentence; the coordinator owns transitions.
- Self-check a fragment with: python tools/audit_paper.py drafts/sec_[name].tex --allow-fragment --format md --out reports/audit_fragment
  (fragment audit is advisory and only audit_paper.py accepts --allow-fragment; the merged main source must pass without it).

DELIVERABLE: the staging file plus a handoff summary with: file path, word count, evidence IDs used, ALLOWED_CLAIMS.md version read, symbols used or requested, citations used with verification tier, open issues, self-check results, requests inserted (\datareq / \figplaceholder IDs), and confirmation that no other file was modified and that internal_audit/ was not read.
```

**Prompt B · Introduction Drafter (run LAST, after results are frozen)**

```text
ROLE: Introduction drafter for a [JOURNAL / ARTICLE TYPE] manuscript. This task runs only after results and tables are frozen.
PRECONDITIONS: L1/L3 final; Method and Experiments drafts frozen; Abstract and Conclusions wording available for overlap checking.

TASK: Write the Introduction in LaTeX into drafts/sec_intro.tex following the seven-paragraph CARS blueprint in 02_SECTION_BLUEPRINTS.md section 5.2.

REQUIREMENTS:
1. Length 900-1,400 words (600-900 for Brief Paper / Technical Note).
2. P1: territory (specific task, 2-4 landmark references). P2: concrete bottleneck with verifiable mechanism. P3: thematic review of existing routes (3-5 categories, mechanisms not a list). P3 limit (v2.1): at most 220 words and at most 12 cited keys; if the survey needs more, split P3 into two crisp paragraphs or move it to Related Work with a pointer plus at most one number-free concept table, as recorded in research_notes/INTRO_LAB_LOG.md. P4: the gap, mapped one-to-one to the method and experiment questions. P5: the proposed idea in one sentence. P6: 3-4 numbered contributions, each ONE sentence of at most 45 words with what, how, difference from which family, and section pointer; no theorem premises inside a contribution. P7: 1-2 sentences of scope, then a 2-3 sentence roadmap.
3. Zero display equations. Zero tables with percentages or \pm; at most one conceptual classification table with no numbers, win rates, or rankings (optional; use when more than three method families are compared).
4. At most two headline numbers, pointing to the Results section. Zero hyperparameters. Zero undefined abbreviations (define each at first use; the Abstract defines separately). Every sentence <=65 words.
5. Citations: 1-3 per sentence; never 8 or more unique keys in one sentence. Full-text cited bibliography target 30-50 references (full Elsevier/AST article), recent-5-year share >=45% (>=50% target). No "to the best of our knowledge, this is the first". Use verifiable difference statements instead.
6. Contributions do not repeat the Abstract verbatim; no sentence-level overlap longer than 8 words with the Abstract or Conclusions.
7. Forbidden: paired em dashes, "not X, but Y", "what matters is", defensive disclaimers, metaphors, generic openings ("In recent years, deep reinforcement learning has achieved remarkable success...").
8. Use only numbers and artifacts from L1. Report anything missing instead of filling it in. Cite only references marked VERIFIED.
9. Start from the fused output of the 5-Step Multi-Worker Funnel Introduction Lab (section 4.5) when available: keep its citation-evidence map, do not add claims outside it, and do not paste critique memos into the manuscript. If the fused draft has no explicit P3 decision in INTRO_LAB_LOG.md, report it to the coordinator instead of silently exceeding the P3 limit.

DELIVERABLE: drafts/sec_intro.tex plus a handoff summary (word count, headline numbers used with section pointers, citations added with tier, overlap check with Abstract/Conclusions, and the funnel-lab version used).
```

**Prompt C · Abstract and Conclusions Drafter (run LAST)**

```text
ROLE: Abstract and Conclusions drafter. Run only after results, tables, and Introduction are frozen.
TASK: Write the Abstract (150-250 words; 100-200 for JGCD; <250 for TNNLS) and the Conclusions (exactly two paragraphs, target 200-300 words) into drafts/sec_abstract.tex and drafts/sec_conclusions.tex.

ABSTRACT RULES (02 section 2.2):
- Five functions in order: (S1) context and verifiable bottleneck; (S2) what existing methods do and what they miss; (S3) formulation + method name + core mechanism in one sentence; (S4) what is proved under the stated assumptions, stated positively; (S5) main quantitative result with CI, seed count, matched baseline, and at most one concrete scope boundary.
- Paired tradeoff (v2.1): if S5 quotes a latency or efficiency gain, give its measured cost in the same sentence (e.g., median step time cut by [measured percentage] with p95 [tail latency] and p99 [tail latency] ms) or omit the efficiency pitch; measured costs are not defensive. Never write an unmeasured cost as if it were a measured one.
- Non-defensive Abstract (v2.0): never write "leaving ... open", "unmeasured", "no ... is claimed", "remains open", "not addressed", "future work", placeholders such as [REPO URL] / "code will be released", or any list of disclaimers. Limitations belong in Discussion and Conclusions, not in the Abstract. State what the method does and what the evidence shows.
- No citations, no numbered equations, no figure/table references, no undefined abbreviations (define in the Abstract and again at first use in the body).
- Each number must match the main table and the numbers ledger exactly.
- No \datareq, \figplaceholder, or [PLACEHOLDER:...] may appear in the Abstract in any mode; if a headline number is missing, report it instead of writing the sentence.

CONCLUSIONS RULES (02 section 11):
- Paragraph 1: what was examined, method name and mechanism in one clause, qualitative main conclusion (at most one number with CI).
- Paragraph 2: 1-2 root limitations (mechanism level), then 2-3 future directions mapped to those limitations.
- No tables, no new citations, no new numbers, no theorem restatement, no contribution list, no "first/novel", no "paves the way" or "great potential".
- Do not reuse sentences longer than 8 words from the Abstract or Introduction.

DELIVERABLE: both staging files plus a handoff summary with word counts, numbers used, overlap check results, and any missing evidence.
```

**Prompt D · Coordinator Multi-Agent Parallel Dispatch (collision-free)**

```text
ROLE: Coordinator agent for a multi-agent manuscript build.
GOAL: Dispatch section drafting and auditing in parallel with zero file-write collisions and zero cross-section seams.

PRECONDITION CHECK (hard stop if any item is missing):
- L1 numbers ledger, L2 journal skeleton/budget, L3 contribution map and information ownership, L4 notation/theorem/terminology lock, L5 style config are frozen and versioned.
- paper.tex is not open for writing by any worker.
If any lock is missing, build it first; do not dispatch drafting.

DISPATCH RULES:
1. One worker, one staging file. Write paths: Worker A -> drafts/sec_problem.tex; Worker B -> drafts/sec_method.tex; Worker C -> drafts/sec_experiments.tex; Worker D -> drafts/sec_discussion.tex. Every other path is read-only. Workers are forbidden to edit paper.tex, refs.bib, locks/, reports/, or each other's files.
2. Dispatch only disjoint files in parallel. Do not dispatch the Introduction until Experiments and results are frozen. Do not dispatch Related Work and Introduction in parallel if they share the gap argument; check L3 ownership first.
3. Every task brief must contain: the five lock files (read-only), drafts/ALLOWED_CLAIMS.md (with version), the exact blueprint section reference, word budget, required evidence IDs, allowed symbols, forbidden content, the sentence caps (body <=65 words; C1-C4 <=45 words), and the handoff format. Never pass internal_audit/, gap tables, audit memos, or critique reports to drafting workers.
4. Require each worker to return: file path, word count, evidence IDs used, symbols used or requested, citations with verification tier, open issues, self-check results, and confirmation that no other file was modified and that internal_audit/ was not read. Reject deliverables without the handoff.
5. Merge sequentially yourself in one place: apply L2 order, unify labels and references, delete duplicated transitions and duplicated facts, verify every number against L1 and every symbol against L4.
6. Before drafting, dispatch the Compliance Auditor (Prompt E) alone; it writes internal_audit/GAP_TABLE_INTERNAL.md, EXPERIMENT_DATA_REQUESTS.md, and drafts/ALLOWED_CLAIMS.md. After merge, run the other read-only auditors in parallel: theory, statistics/figures, citations, style, plus the multimodal vision-text critic (section 6.5) on rendered PNGs. Auditors write only reports/<audit>.md or internal_audit/ and must not edit the manuscript.
7. Assign exactly one Style Unifier to normalize voice across the merged text. No other agent may edit style concurrently. After unification, rerun:
   python tools/audit_paper.py <tex> --strict --format both --out reports/audit
   python tools/check_tex_hygiene.py <tex> --strict --format both --out reports/hygiene
8. If a worker reports a lock conflict, halt dependent tasks, update the lock with a new version, and re-dispatch only the affected sections.
9. Never allow a worker to change numbers, equations, theorem conditions, citations, or result interpretation under the label of polishing.

OUTPUT: a dispatch table (worker, write path, section, budget, evidence IDs, dependencies), a merge checklist, and a gate log with command exit codes.
```

**Prompt E · Compliance Auditor（v2.1，审计–写作解耦；只读稿件与证据）**

```text
ROLE: Compliance auditor (read-only) for a [JOURNAL / ARTICLE TYPE] manuscript in the Stage 3 drafting round.
TASK: Before any main-draft writer runs, audit the locks, evidence inventory, and planned claims; emit the internal gap table, the data-request list, and the allowed-claim boundary that the main-draft writers will read. You are the ONLY role that reads and writes internal gap tables.
WRITE ONLY: internal_audit/GAP_TABLE_INTERNAL.md, EXPERIMENT_DATA_REQUESTS.md (update status/priority), drafts/ALLOWED_CLAIMS.md
DO NOT EDIT: paper.tex, drafts/sec_*.tex, locks/, refs.bib, figures/, tables/.

INPUTS (read-only):
- L1 numbers.json and EVIDENCE_INVENTORY.md; L2/L3/L4/L5; refs.bib
- 03_THEOREM_PROOF_GUIDE.md section 5.3 (G1-G14); 04_EXPERIMENTS_STATS_FIGURES.md section 1.4 and 3.0
- 08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md
- theorem/proof notes, results, logs, code/config

PROCEDURE:
1. Fill internal_audit/GAP_TABLE_INTERNAL.md: every applicable G1-G14 item, level E/A/V/U, evidence, impact, the exact wording obligation for the manuscript, and where the limitation must live (Limitations paragraph, Appendix, or reply letter only). This table is internal: it must never be pasted into the Method section.
2. Update EXPERIMENT_DATA_REQUESTS.md: P0/P1/P2, minimal viable configuration, existing data reusable or not, estimated cost, where it would be inserted (\datareq REQ-XX location), and the downgrade path if the data cannot be obtained.
3. Emit drafts/ALLOWED_CLAIMS.md with one row per claim the writers may make:
   CLAIM-ID | claim statement (positive, constructive engineering wording) | allowed strength (proved / measured / correlational / illustrative) | exact numbers from numbers.json | required qualifier (e.g., "in simulation", "under A1-An") | forbidden words (e.g., "causes", "guarantees", "real-time") | supporting evidence ID (table/figure/theorem/ablation) | paired cost to state in the same sentence (if an efficiency or latency gain is claimed) | fallback wording if evidence is missing.
4. For every counterintuitive or unexplained result (e.g., lower trigger rate with higher success rate; frozen trigger matching always-trigger), write a three-part mechanism note: (a) what the data descriptively rules out, (b) candidate hypotheses explicitly labeled [HYPOTHESIS], (c) the exact factorial ablation or log needed as a data request. Do not let a causal mechanism enter ALLOWED_CLAIMS.md without (c) satisfied.
5. Classify inherent gaps per 08: closable by experiment / limitation only / reply-letter only. Mark any claim that would require synthesis of missing data as BLOCKED (e.g., a constrained-state trajectory absent from raw logs).
6. Do NOT write manuscript prose. Do NOT send gap tables, caveat lists, or reviewer-style warnings to writers; writers receive only ALLOWED_CLAIMS.md and the REQ-XX index.

OUTPUT FORMAT for ALLOWED_CLAIMS.md rows (one per line):
CLAIM-ID | positive claim | allowed strength | numbers | qualifier | forbidden words | evidence ID | paired cost | fallback

DELIVERABLE: the three files plus a handoff summary: count of claims per strength, P0/P1/P2 counts, BLOCKED claims, and the ALLOWED_CLAIMS.md version hash for writer handoffs.
```

**Stage 3 门禁（Draft-Ready 默认）**

- [ ] `drafts/sec_*.tex` 全部存在且每节有 `HANDOFF_<SEC>.md`；`paper.tex` 为唯一可编译主源或明确的 `\input` 骨架。
- [ ] 每节在 L2 预算 ±10% 内；C-C-C 段落；无未登记符号、数字或引用；结果冻结后才写摘要/结论/引言。
- [ ] 分节片段用 `audit_paper.py --allow-fragment` 自检并在交接单记录结果（片段结果不替代主稿门禁）。
- [ ] 缺数处使用 `\datareq{REQ-XX}{...}`，缺图处使用 4 参数 `\figplaceholder` 完整规格 + 图注 + 正文 `\ref`；无裸 `TBD`。
- [ ] 标题来自 §2.1 工作坊定稿；引言来自 §4.5 漏斗实验室的融合稿并保留引用-证据映射；摘要按 §4.6 非防御性规则。
- [ ] `research_notes/INTRO_LAB_LOG.md` 与 `drafts/title_candidates.md` 已归档。
- [ ] **审计–写作解耦（v2.1）**：`drafts/ALLOWED_CLAIMS.md` 已签发（带版本号）；每份 `HANDOFF_<SEC>.md` 声明读取了该版本且未读 `internal_audit/`；正文无 Gap Table、无 caveat 清单。
- [ ] **C1–C4 单句 ≤45 词**；**Intro P3** 超 220 词 / >12 引文 / >3 方法族时已拆分或移入 Related Work，并在 `INTRO_LAB_LOG.md` 记录决策（02 §5.2.1）。
- [ ] **成对核心取舍（v2.1）**：摘要与正文每处效率/延迟收益句同句给出实测代价（如 `p95 [tail latency] and p99 [tail latency] ms`）；无“未测代价”伪装成代价。
- [ ] **Method 结构（v2.1）**：闭环信号流框图（或 4 参数 `\figplaceholder`）在位；框架方程无参数、未补造更新律；末尾 `Scope of analysis` 2–3 句中性指针。
- [ ] **文献口径**：文献池 45–70 篇、全文被引 30–50 篇 `[写作建议]`、近 5 年 ≥45%（02 §5.3）；引用计数口径已在 `research_notes/INTRO_LAB_LOG.md` 或 `reports/citations.md` 记录。

**Submission-Ready 附加**

- [ ] 分节副本与 `paper.tex` 同步（无展开版/分节版漂移）；所有 `\datareq`、`[PLACEHOLDER:` 清零或转为针对性限制说明。
- [ ] 摘要无防御性措辞与仓库占位 URL；引言无超过 8 词的摘要/结论重复句。
- [ ] 每条正文主张均在 `ALLOWED_CLAIMS.md` 的允许强度内；越界句为 0（合规复核，§4.3 第 7 条）。

### 4.5 五步多智能体漏斗引言实验（5-Step Multi-Worker Funnel Introduction Lab）

**目的**：引言最后写，但不能由一个智能体一次成稿。用多个只读角色并行审查、一个融合编辑收敛，把“宽领域 → 具体瓶颈 → 已有什么 → 缺什么 → 本文做什么 → 贡献与证据”的漏斗压实到每一段都有引文与证据支撑。实验在标题冻结（§2.1）、结果与表格冻结之后运行，输出融合稿 `drafts/funnel_draft_v2.tex` 与证据映射；最终 `drafts/sec_intro.tex` 由 Introduction Drafter 在融合稿基础上完成，不得另起炉灶。流程与记录模板见 [examples/title_and_intro_lab_template.md](examples/title_and_intro_lab_template.md)。

**角色与写权限**

| 角色 | 职责 | 只读输入 | 唯一可写文件 | 通过标准 |
|---|---|---|---|---|
| Literature Retriever | 建立并核验文献池：池 45–70 篇，优先近 5 年（锚定年份对齐 `verify_citations.py --reference-year`）、Q2 及以上期刊或高被引经典，必含直接基线与目标刊近 3 年论文；逐篇联网核对 DOI/出版社页 | L2/L3、方法名、主题词、已有 `refs.bib` | `research_notes/funnel_lit_pool.md` | 每篇有完整元数据、URL/DOI、核验日期、一句话结论、支撑句摘录（原文位置）、核验状态；无凭记忆条目；全文被引目标 30–50 篇 `[写作建议]`、近 5 年 ≥45% 在设计阶段已核算 |
| Funnel Drafter | 按 7 段 CARS 写初稿 v1，构建缺口-贡献对应表；每个引用位置标 `[CITE: claim]` 并绑定文献池 ID；C1–C4 每条单句 ≤45 词 | L1、L3、文献池、L4 术语、`ALLOWED_CLAIMS.md` | `drafts/funnel_draft_v1.tex` | 每段有主题句；无未绑定引用；无数字超出 `numbers.json`；缺口与方法/实验一一对应；贡献句 ≤45 词 |
| Editor Critic | 逐段问 “So what?”：该段的判断是什么、为读者提供什么新信息、与下一段的逻辑关系是否成立；P3 是否超 220 词、>12 引文或 >3 方法族 | v1、02 §5 蓝图 | `reports/funnel_critique_editor.md` | 每段至少一条“So what?”结论；列出可删段、空转句、重复贡献；给出 P3 拆分/移入 Related Work/概念表建议 |
| Control/Theory Skeptic | 审查理论声明范围：假设、定理、保证措辞、理论贡献是否与 03 Gap Table 一致；是否把经验结果写成定理 | v1、L4、`internal_audit/GAP_TABLE_INTERNAL.md` | `reports/funnel_critique_theory.md` | 逐条标出越界断言、缺假设、与定理不一致的措辞；给出替代表述 |
| Practitioner/AI Critic | 审查工程相关性：场景与指标是否被领域读者关心、是否漏掉关键基线/消融/数据请求、部署/计算声明是否越界 | v1、04 §1.4、`EXPERIMENT_DATA_REQUESTS.md` | `reports/funnel_critique_practitioner.md` | 列出缺失实验/基线并映射到 `REQ-XX` 或新增请求；标出不成立的部署暗示 |
| Fusion Editor | 逐条处理三份批评：采纳/拒绝并记录理由；只允许使用文献池条目与 `numbers.json`；产出 v2 与缺口-贡献-证据矩阵；在 `INTRO_LAB_LOG.md` 记录 P3 与概念表决策（拆分/移入 Related Work/是否需要纯概念无数值表） | v1、三份批评、文献池、L1/L3、`drafts/ALLOWED_CLAIMS.md` | `drafts/funnel_draft_v2.tex`、`research_notes/INTRO_LAB_LOG.md` | 每条批评有处理结论；无新增未核验引用；无新增数字；日志可追溯；P3 决策已记录 |
| Narrative Rigor Stress-Tester | 压力测试 v2：逐句核对“主张 → 引文 ID/数字 ID → 表/图/定理”链；检查与摘要/结论重复（>8 词）、引用墙（单句 ≥8 key）、近期文献占比、未解决批评、贡献句词数、P3 词数/引文数；最后跑 `audit_paper.py --allow-fragment` | v2、L1、L3、报告 | `reports/funnel_stress_test.md` | 每条高风险句给出证据位置或标为 UNSUPPORTED；给出 PASS/FAIL 与回退建议；贡献句 >45 词、P3 超限均为 BLOCKER |

**五步流程**

1. **第 1 步 · 文献检索与核验（Literature Retriever）**：按 §4.5 池规则检索并联网核验，目标 45–70 篇（含 3–5 篇目标刊近 3 年论文；全文被引目标 30–50 篇 `[写作建议]`，近 5 年 ≥50%，以经典理论为主的领域不低于 45%）；每篇记录：`cite_key`、题名、作者、年份、期刊/会议、卷期页/DOI、URL、核验日期、来源分级（Q2+/高被引/经典）、一句话主张、可支撑的引言句子、原文摘录与位置、核验状态（`VERIFIED` / `UNVERIFIED`）。近 5 年与经典文献计数写入池头部，供 `--reference-year` 报告对照。输出 `funnel_lit_pool.md`。**未核验条目不得进入后续步骤的引用位置**。
2. **第 2 步 · 漏斗起草（Funnel Drafter）**：按 02 §5.2 的七段写 v1：领域与具体任务 → 可验证瓶颈 → 三条路线主题综述 → 缺口（一一映射到方法与实验问题）→ 本文思路一句 → 3–4 条贡献（做什么/怎么做/与谁不同/节号，每条单句 ≤45 词）→ 范围与路线图。**P3 若写不进 220 词、12 个引文或 3 类方法族以内，按 02 §5.2.1 拆成两段或把主题综述移入 Related Work**，并在 v1 附注中给出建议与理由，供 Fusion Editor 记录决策。每段遵守 C-C-C；每个引用位置绑定池中 ID 与支撑句；输出缺口-贡献-证据映射表。禁止公式、结果表、超参数与形容词堆叠。
3. **第 3 步 · 三方并行批评（Editor Critic、Control/Theory Skeptic、Practitioner/AI Critic 同时运行，均为只读）**：三份 memo 均按“位置（段/句）→ 严重度（BLOCKER / MAJOR / MINOR）→ 问题 → 具体修改建议 → 需要的证据或引文 ID”组织。Editor Critic 的 “So what?” 必须落到每段；Theory Skeptic 对照 Gap Table 与假设标签；Practitioner Critic 把缺失实验写成请求并同步到 `EXPERIMENT_DATA_REQUESTS.md`（由 Coordinator 合并，批评者本人不直接改请求文件）。
4. **第 4 步 · 融合（Fusion Editor）**：处理全部批评并写 `INTRO_LAB_LOG.md`：每条批评的采纳/拒绝、理由、修改段落；只用文献池条目替换或新增引用，只用 `numbers.json` 数值；不得引入新的未核验文献、数字或定理声明；产出 `funnel_draft_v2.tex` 与更新后的缺口-贡献-证据矩阵；在 `INTRO_LAB_LOG.md` 记录 P3 决策（拆段 / 移入 Related Work + 概念表 / 无操作）、是否使用 1 张无数值概念表（>3 方法族时建议）。
5. **第 5 步 · 叙事严谨性压力测试与冻结（Narrative Rigor Stress-Tester）**：逐句建立证据链（主张 → 引文 ID + 核验层级 → 数值 ID/表/图/定理）；检查：未绑定引用的断言、引用与支撑句不匹配、单句 ≥8 个唯一 cite key、近 5 年文献占比与经典文献用途、贡献与摘要/结论 >8 词重复、依赖未获数据的贡献、遗留的 BLOCKER/MAJOR 批评、C1–C4 单句 >45 词、P3 超 220 词或 >12 引文且无拆分记录。运行 `python tools/audit_paper.py drafts/funnel_draft_v2.tex --allow-fragment --format md` 记录结果。PASS 后由 Coordinator 冻结为引言基线；FAIL 则回到第 2 或第 4 步，仅重跑受影响部分。

**Prompt Template · 5-Step Multi-Worker Funnel Introduction Lab**

```text
ROLE: Coordinator of a 5-step, multi-worker Funnel Introduction Lab for a [JOURNAL / ARTICLE TYPE] manuscript.
GOAL: Produce a fused, evidence-bound Introduction (drafts/funnel_draft_v2.tex) and an auditable log before the final Introduction Drafter runs.
PRECONDITION: Title frozen (drafts/title_candidates.md), results and tables frozen, L1-L5 available. If results are not frozen, stop.

READ FIRST (all roles, read-only): L1 numbers.json, L2, L3 contribution map, L4 terminology, 02_SECTION_BLUEPRINTS.md section 5, 04_EXPERIMENTS_STATS_FIGURES.md section 1.4, EXPERIMENT_DATA_REQUESTS.md.

STEP 1 - Literature Retriever (write only research_notes/funnel_lit_pool.md):
- Build a pool of 45-70 references. Prefer recent works (last 5 years, anchored to --reference-year YYYY) in Q2-or-above venues or highly cited classics; include direct baselines and 3-5 papers from the target journal in the last 3 years. Design the pool so that the cited bibliography can land at 30-50 references for a full Elsevier/AST article; target recent-5-year share >=50% (>=45% floor for theory-heavy fields).
- Web-verify every entry (DOI or publisher page) and record: cite_key, title, authors, year, venue, volume/pages, DOI, URL, verification date, tier (recent Q2+/high-cite/classic), one-line finding, the specific Introduction claim it can support, a short quoted sentence and its location, and status VERIFIED or UNVERIFIED.
- Never add a reference from memory. Report recent_5yr count and classic count at the top of the pool file.
- Stop and report if a needed claim has no verifiable source.

STEP 2 - Funnel Drafter (write only drafts/funnel_draft_v1.tex):
- Write the seven-paragraph CARS funnel (territory -> verifiable bottleneck -> thematic routes -> gap mapped one-to-one to method and experiments -> proposed idea in one sentence -> 3-4 contributions with what/how/difference/section pointer -> scope and roadmap).
- P3 rule (v2.1): if the thematic review would exceed 220 words, 12 cited keys, or 3 method families, split it into two crisp paragraphs or move the survey into Related Work and keep a pointer plus at most one number-free concept table. State your recommended option in a comment; the Fusion Editor records the final decision in INTRO_LAB_LOG.md.
- Contributions C1-C4: each bullet is ONE sentence of at most 45 words (what / how / difference from which family / section pointer). Do not recite theorem premises or list assumptions inside a contribution.
- Every sentence <=65 words. Every paragraph follows Context-Content-Conclusion. Zero display equations, zero results tables, zero hyperparameters.
- Mark every citation slot as [CITE: claim] bound to a pool ID. Use only numbers from numbers.json; insert \datareq{REQ-XX}{...} if a headline number is missing.
- Output a gap-contribution-evidence table.

STEP 3 - Parallel critique (read-only; run the three roles in parallel, one report each):
(a) Editor Critic -> reports/funnel_critique_editor.md: for every paragraph answer "So what?"; list empty sentences, missing claims, and paragraphs to merge or delete.
(b) Control/Theory Skeptic -> reports/funnel_critique_theory.md: check every theoretical claim against L4 assumptions and the Gap Table; flag guarantee words, missing assumptions, and empirical results worded as theorems; give replacement wording.
(c) Practitioner/AI Critic -> reports/funnel_critique_practitioner.md: check relevance, missing baselines/ablations/data requests, deployment and compute claims; map every missing experiment to an existing REQ-XX or a proposed new request (the Coordinator updates EXPERIMENT_DATA_REQUESTS.md).
- Format every finding as: location (paragraph/sentence) | severity BLOCKER/MAJOR/MINOR | problem | concrete fix | evidence or citation ID needed.

STEP 4 - Fusion Editor (write only drafts/funnel_draft_v2.tex and research_notes/INTRO_LAB_LOG.md):
- Resolve every critique item; record accept/reject and reason in the log.
- Record the P3 decision in INTRO_LAB_LOG.md: split into two paragraphs / move survey into Related Work and keep a pointer / optional one number-free concept table. The decision must be explicit, with the word count and cited-key count that triggered it.
- Use only pool references and numbers.json values. Do not introduce new claims.
- Update the gap-contribution-evidence matrix.

STEP 5 - Narrative Rigor Stress-Tester (write only reports/funnel_stress_test.md):
- For each sentence with a claim, build the chain claim -> citation ID + verification tier -> number ID/table/figure/theorem. Mark UNSUPPORTED claims.
- Check: citation walls (>=8 unique keys in one sentence), recent_5yr share, >8-word overlap with Abstract/Conclusions, open BLOCKER/MAJOR critiques, contributions that depend on missing data.
- Check v2.1 caps: every sentence <=65 words; every C1-C4 bullet one sentence <=45 words; P3 <=220 words and <=12 cited keys, or an explicit split/move decision recorded in INTRO_LAB_LOG.md; cited count 30-50 planned (report cited/.bbl/.bib counts separately).
- Run: python tools/audit_paper.py drafts/funnel_draft_v2.tex --allow-fragment --format md
- Verdict PASS or FAIL with the exact rework step.

RULES: One worker, one write path. Critics never edit the draft. No fabricated citations, numbers, or experimental claims. Do not paste critique language into the manuscript.
DELIVERABLE: the files above plus a coordinator summary: pool size and recency counts, open REQ-XX, critique resolution counts, stress-test verdict, and readiness for the Introduction Drafter.
```

### 4.6 非防御性摘要提示词（Non-Defensive Abstract Prompt）

摘要只报告“问题、做法、结果”。局限、未测项与未来工作属于 Discussion/Conclusions，不进入摘要。`audit_paper.py --mode submit` 对摘要中的防御性措辞与仓库占位 URL 直接失败；`--mode draft` 给出 warn，同样应尽早清除。

**禁止进入摘要的内容**

| 类别 | 禁止示例 | 处理 |
|---|---|---|
| 开放性/未测自白 | `leaving ... open`、`remains open`、`unmeasured`、`not measured`、`untested`、`left for future work` | 删除；若影响主结论，改为一条具体范围限定，或移到 Conclusions |
| 免责式否定 | `no ... is claimed`、`we do not claim`、`without claiming`、`no guarantee`、`caveat`、`limitation` | 删除；用正向陈述说明已验证的范围 |
| 占位与待补信息 | `[REPO URL]`、`github.com/...` 占位、`code will be released`、`to be added`、`TBD`、`\datareq`、`[PLACEHOLDER:` | 删除；仓库与数据可用性写 Endmatter，不写摘要 |
| 防御性括号 | `(though only in simulation)`、`(a limitation of this study)`、连续嵌套括号 | 最多保留一条事实性范围限定，如 `in simulation`，且不加评价词 |
| 空泛口号 | `paves the way`、`great potential`、`promising direction` | 删除或改写为具体结果 |

**成对核心取舍不属禁区（v2.1，02 §2）**：实测代价可以与收益写在同一句，这是科学诚实而非防御。两种合法写法：

- 给效率收益时同句给出实测代价：`The triggered policy cut median step time by [measured percentage] (p95 [tail latency] and p99 [tail latency] ms) with all five ensemble members still running every tick.`（若 p95/p99 上升，就照写；不得只报 p50 收益后接一句 `the onboard timing remains unmeasured`。）
- 或者完全不写效率卖点，只报有效性结果。
- 未测的代价（如 STM32 时序、HIL）不写进摘要，也不写成代价；它们属于 Conclusions/Limitations 或内部 Gap Table 的限定措辞。判据：`measured` 的同句配对 = 合法；`unmeasured / not claimed / remains open` = 禁止。

**简洁四段配比与克制数字（v2.2，非防御版）**

1. **研究背景与核心瓶颈（1–2 句）**：交代场景与可验证的关键难题，不写空背景。
2. **本文方法及其原理、作用、功能（2–5 句）**：写清方法名、核心机制、作用与功能；如有核心理论，用 1 句正面陈述已证性质（不写“未证明”）。
3. **实验与核心结果（1–2 句）**：简洁概括验证设置与最关键结果，不把所有基线、消融与统计明细塞进摘要。
4. **方法意义（0–1 句，可选）**：克制说明工程/学术意义或适用范围，不写空泛口号。
5. **数字克制（0–3 个）**：全摘要数字总数控制在 **0–3 个**（0 个数字完全合法）；有数字时只保留最关键的 1–3 个头条数，其余统计量留给 Results。

**Prompt Template · Non-Defensive Concise Abstract**

```text
ROLE: Abstract writer for a [JOURNAL / ARTICLE TYPE] manuscript. Run only after results, tables, and the Introduction are frozen.
TASK: Write a concise Abstract (target 120-220 words, max 250; JGCD 100-200; TNNLS <250) into drafts/sec_abstract.tex following 02_SECTION_BLUEPRINTS.md section 2.2.

STRUCTURE & BUDGET:
1. Research background and bottleneck: 1-2 sentences.
2. Proposed method, its principle, role, and functionality (plus 1 positive sentence on core theory if applicable): 2-5 sentences.
3. Experiments and key results: 1-2 sentences (do not dump full tables, ablations, or secondary metrics).
4. Broader significance or neutral scope (optional): 0-1 sentence.
5. Numeric restraint: use 0-3 key numbers total across the entire Abstract (0 numbers is acceptable; if numbers are used, show only the 1-3 most important headline figures).
6. Paired tradeoff (allowed, not a defense): if a measured efficiency/latency gain is quoted, state its measured cost in the same sentence, or omit the efficiency pitch entirely.

HARD BANS (any occurrence is a failure):
- "leaving ... open", "remains open", "unmeasured", "not measured", "untested", "left for future work".
- "no ... is claimed", "we do not claim", "without claiming", "no guarantee", "limitation", "caveat".
- Repository placeholders or links: "[REPO URL]", "github.com/...", "code will be released", "data available upon request", "to be added", "TBD".
- \datareq, \figplaceholder, [PLACEHOLDER:...], citations, numbered equations, figure/table references, undefined abbreviations.
- Defensive parentheticals such as "(though only in simulation)" or stacked parentheses; hype such as "paves the way", "great potential", "revolutionary".
- Sentences longer than 8 words shared with the Introduction or Conclusions.

RULES:
- Every number used must match numbers.json and the main table exactly, with the same display precision and rounding rule from L5.
- Define each abbreviation at first use in the Abstract and again at first use in the body.
- Keep the tone factual and concise: what problem is addressed, how the method works, and what the main verification shows.

DELIVERABLE: drafts/sec_abstract.tex plus a handoff note listing: word count, sentence-by-sentence allocation (background / method / results / significance), numeric token count (0-3), banned-pattern self-check, and overlap check with Introduction/Conclusions.
```

---

## 5. Stage 4：实验、统计与可视化核验

**目标**：先主动发现数据缺口，再确保实验协议可复现、对照公平、统计措辞诚实、图表可核验、计算声明有测量支撑。该阶段由 Stats/Figure Auditor 只读审计，作者或 Coordinator 负责修改与补数。

### 5.1 必查清单（对应 [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §6 第 1–15 项、§6.1 第 16–22 项与 §6.2 第 23–29 项）

1. **协议披露**：仿真器与版本、物理模型、步长、时域、初始条件分布、对手、传感器、观测/动作/奖励、终止、软件版本、硬件、训练与评估协议。
2. **预算匹配**：训练预算与部署预算分开；交互步数、查询次数、PPO 更新、Q 更新、墙钟分别报告；截断基线用 `\approx` 标记并在脚注说明；调参预算匹配；网络规模与参数量差异披露。
3. **种子与功效**：报告种子数、种子列表或规则、种子级聚合；5–10 个种子写明功效限制；评估回合不当训练重复；冻结策略分析用回合级 bootstrap。
4. **主结果不确定性**：每个主指标 `mean ± 95% CI`、`n`、区间方法；无点估计单独出现；报告 SD 或 IQR（`stats_check.py` v2 的 `iqr.q1/q3/iqr_width`）；零方差比较 `welch_t=null` 标为未定义。
5. **分布性指标**：至少一项 IQM、最优性差距、性能剖面、改进概率；分层 bootstrap；写明运行数与分层。
6. **假设检验**：检验名称、统计量、自由度、`p` 值、效应量、差值 CI；多重比较 Holm/Bonferroni 或明确 FDR；配对检验仅用于已核实对齐种子（`--paired`）；无“接近显著”。
7. **CI 重叠措辞**：按 04 §2.6；不写“等价”“无差异”“显著优于”“趋势”；报告差值 CI 或预定义检验。
8. **有界指标裁剪**：检索/计算区间时不裁剪；显示裁剪须在表注写明；同时给出原始上下界；边界 0/100 特殊说明。
9. **消融**：一次一个因素；匹配交互步数、查询比例、更新次数、网络规模；阈值在独立校准集重新校准；报告全部变体；冻结诊断与重训消融区分。
10. **可靠性/诊断**：留出回合；回合级 bootstrap；MAE/RMSE/Spearman 与常数基线；等频分箱与每箱样本数；已执行动作的局限说明。
11. **案例研究**：预定义选择规则；标注种子、回合与面板来源；不同面板来自不同回合时逐一标注；同时展示失败案例或说明；使用 “illustrates / is consistent with / shows one possible behavior”。
12. **计算与实时性**：区分查询减少与计算减少；报告训练/推理墙钟、GPU 小时、FLOPs、延迟分位数（p50/p95/p99）、硬件；未测嵌入式硬件不写 onboard real-time；用 Amdahl 上限说明。
13. **数值一致性**：摘要、正文、表、图、结论同源同精度；百分点差按原始值精确计算；无“约 52”与 `52.41` 并存；表格由统计脚本从原始结果生成。
14. **表面板与口径列**：多面板 `table*` 表体印 `Panel A/B`；分母、工作负载、证据来源列齐全；二值率与分母粒度相容（200 回合 → 0.5 个百分点）；求解率/成功率、评估/profiling 口径分开。
15. **图件双模式**：Draft-Ready 每图交付完整 4 参数 `\figplaceholder` 规格、自包含图注、正文 `\ref`；Submission-Ready 另核矢量 PDF、MediaBox、`pdffonts`、dpi 与最终字号（`tight=False`）。
16. **实验数据缺口**：`EXPERIMENT_DATA_REQUESTS.md` 按 §5.2 主动生成；P0/P1/P2 有序；每条 `REQ-XX` 有状态；`\datareq` 与请求一一对应。
17. **显示精度统一**：全精度计算，统一显示位数与舍入规则；统计产物与图表产物四位小数比对一致；无 `[proposed metric]` 与 `[proposed metric]5` 并存。
18. **工具 v2 口径**：标量汇总值被拒绝或标 `n/a`；`--paired` 仅用于等长索引对齐种子；`--reference-year` 仅作近期文献报告指标。
19. **机制解释预写（v2.1）**：表格冻结后、§4 散文动笔前，对反直觉 delta 执行 §5.5 / 04 §3.0 三段式：描述性比较（数据排除什么）→ 标 `[HYPOTHESIS]` 的候选机制 → 所需精确 `\datareq`（如 2×2 析因消融/日志）；未补数据前不得用因果动词。
20. **多模态视觉-文本评审（v2.1）**：图件/页面 150–300 dpi PNG + §4 文本过 §6.5 / 04 §5.7 七检（未解释尖峰、p50 轴摊销均值、符号一致、SI 单位统一、二值脉冲降采样、缺失受约束状态、`pdftotext` 假象）；输出 `reports/vision_text_audit.md`。
21. **百分位轴纯度（v2.1）**：`p50/p95/p99` 轴只放同口径分位数；摊销均值另列或标注（如 [amortized mean] amortized mean vs 全拍中位数 [all-tick median]）；触发条件分布与全拍分布分开报告。
22. **二值脉冲/触发序列降采样（v2.1）**：20 Hz 触发序列不得静默 4:1 降采样为 5 Hz 条带；用 max-pooled/事件计数分箱或图注明确警告“事件间隔/连续触发长度不可读”；写明 flag 语义、分母口径（40.3% vs [trigger rate]）与审计/评估开关。
23. **符号、单位与缺失状态（v2.1）**：图内标签与正文符号逐字一致（`\sigma_k` 非 `\sigma_t`）；SI 单位全稿统一 `\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`；原始日志中不存在的受约束状态（如角动量 $h_k$）不得合成，写 Limitation 或 `\datareq`。
24. **文本层与目视复核（v2.1）**：不据 `pdftotext` 判断缺字/截断（数学斜体丢失致 `Student-t` 假象）；关键页 150–300 dpi PNG 目视 + `pdffonts`；主结果表含控制代价列（`Saturation / Effort`），或正文引用处写 `(not tabulated; see Section 4.2)`。

### 5.2 主动实验数据请求智能体（Proactive Experiment Data Requests Agent）

**何时运行**：Stage 4 一开始、统计审计之前；读完方法草案、代码/配置、已有结果日志与贡献 C1–C4 后运行。输出 `EXPERIMENT_DATA_REQUESTS.md`，并在草稿表/正文中插入 `\datareq{REQ-XX}{...}`。随后在每轮补数据后更新状态。完整规则见 04 §1.4，模板见 [examples/experiment_data_requests_template.md](examples/experiment_data_requests_template.md)。

**必须覆盖的十类扫描**（第 1–9 类与 04 §1.4.2 一致；第 10 类为 v2.1 机制归因数据）：

1. 缺失基线（最强同类、同预算、随机/周期/退化基线）。
2. 匹配预算的消融（步数、查询比例、更新次数、网络规模、调参；阈值重校准；2×2 缺项）。
3. 统计功效与种子（种子数、配对可行性 `--paired`、评估回合、区间宽度）。
4. OOD 与鲁棒性扫描（初始条件、噪声、模型失配、通信、对手）。
5. 超参数敏感性（阈值、保持上限、集成大小、EMA 时间常数、审计概率）。
6. 失败模式分解（类型、方法、条件；分母）。
7. 计算与 HIL 剖析（查询率、更新数、墙钟、GPU 小时、FLOPs、p50/p95/p99、内存、嵌入式/半实物）。
8. 二值率分母与粒度（200 回合 → 0.5 个百分点；`66.233%` 性质追问；1 Hz/20 Hz 触发率 5% vs 25%；无 RG 的 100% 不是求解率）。
9. 证据来源与口径（[trigger rate] 评估均值 vs [timed-workload rate] 桌面 profile；标量 nominal 不进种子数组）。
10. **机制归因所需数据（v2.1，第十类）**：对反直觉 delta（如更低触发率得到更高成功率、Frozen-Trigger 与 Always 几乎相等）登记精确的析因消融/日志请求（2×2 触发 × 执行、逐步触发与保持序列、受约束状态逐拍序列如 $h_k$、`rw_momentum_limit_nms` 是否进入日志）；未补数前正文只能写描述性比较与 `[HYPOTHESIS]` 级候选机制。见 04 §3.0、§5.5。

**优先级纪律**：`P0` 必须在 `--mode submit` 前关闭或转为明确 Limitation 并下调措辞；`P1` 尽量补齐；`P2` 可留待扩展。请求不是愿望清单：每条要给出最小可行配置、已有数据可否复用、预计成本与写入位置。

**Prompt Template · Proactive Experiment Data Requests Agent**

```text
ROLE: Proactive experiment-gap analyst for a [JOURNAL / ARTICLE TYPE] manuscript.
TASK: After reading the proposed method and its experimental pipeline, identify missing, obtainable, high-leverage experiments, prioritize them P0/P1/P2, write EXPERIMENT_DATA_REQUESTS.md, and insert \datareq{REQ-XX}{...} placeholders into the draft.

READ FIRST (read-only):
- Method draft (sec_method.tex), contribution map L3 (C1-C4), experiment plan and section budget L2
- Existing results, logs, configs, profiling outputs, figure/table scripts, numbers.json
- EVIDENCE_INVENTORY.md, 04_EXPERIMENTS_STATS_FIGURES.md section 1.4
- Template: examples/experiment_data_requests_template.md

WRITE ONLY:
- EXPERIMENT_DATA_REQUESTS.md
- \datareq{REQ-XX}{...} insertions at missing cells/sentences in the assigned draft file(s) [LIST THE ALLOWED .tex FILES]

SCAN ALL TEN CLASSES:
1. Missing baselines (strongest related method, matched-budget baseline, random/periodic/degenerate controls).
2. Matched-budget ablations (steps, query ratio, update counts, model size, tuning; recalibrated thresholds; missing 2x2 cell).
3. Statistical power and seeds (seed count, feasibility of index-aligned paired analysis, evaluation episodes, CI width).
4. OOD and robustness sweeps (initial conditions, sensor noise, model mismatch, communication, opponent).
5. Hyperparameter sensitivity (threshold, hold cap, ensemble size, EMA time constant, audit probability).
6. Failure-mode breakdown (type by method and condition, with denominators).
7. Compute and HIL profiling (query rate, updates, wall-clock, GPU hours, FLOPs, p50/p95/p99 latency, memory, embedded/HIL).
8. Binary-rate denominators and granularity: with N equal-weight binary episodes the granularity is 100/N percentage points (200 episodes -> 0.5 pp). Flag any value that is not an integer multiple (for example 66.233%) and ask whether the criterion is weighted or continuous; check periodic 1 Hz at 20 Hz (= 5%, not 25%); do not read a no-RG baseline's 100% as a solve rate.
9. Evidence provenance and definitions: evaluation mean versus desktop profile (for example [trigger rate] vs [timed-workload rate]); rounded scalars (OOD nominal) are not seed arrays; sources, versions, denominators.
10. Mechanism attribution data (v2.1): for every counterintuitive delta (lower trigger rate with higher success; a diagnostic ablation matching the full method; one percentile improved while another worsened), request the minimal factorial ablation or log: a 2x2 crossing trigger policy with execution policy, identical audit/eval switch, per-tick trigger/hold flags, and per-tick constrained-state series (e.g., angular momentum h_k, and whether its limit is logged at all). Until filled, the prose may only describe, not explain.

FILE FORMAT (one row per request):
REQ-ID | Priority P0/P1/P2 | Linked claim (C#/table/figure/section or reviewer risk) | Missing item | Why now (error or challenge if absent) | How to obtain and cost (reuse logs vs new runs; minimal N, budget) | Expected metric, unit, denominator, statistical unit, CI method, pairing | Minimal viable configuration and script entry | Write location (tex file/table row/figure ID) | Status OPEN/IN PROGRESS/DONE/DECLINED-WITH-LIMITATION

PRIORITY RULES:
- P0: absence undermines a core claim or makes a denominator/definition unverifiable. Must be filled, or the claim must be downgraded and written as a limitation before submission.
- P1: materially strengthens credibility or answers a predictable reviewer objection.
- P2: optional extension if budget allows.

PLACEHOLDER RULES:
- Use the two-argument macro \datareq{REQ-XX}{concise description}. Every REQ-XX must exist in EXPERIMENT_DATA_REQUESTS.md.
- Put placeholders in the exact table cell or sentence; never write TBD, XX, ?? or a fabricated value.
- Do not edit numbers that already have verified sources.

DELIVERABLE: EXPERIMENT_DATA_REQUESTS.md, the list of \datareq insertions (file:line, REQ-ID), counts by priority, and the top three P0 requests with estimated cost.
```

### 5.3 工具与图表生产

```bash
# 统计汇总（v2.0）：均值、SD、IQR、Student-t CI、bootstrap CI、IQM、Welch t、CI 重叠提示
python tools/stats_check.py --scores-json results/seed_scores.json --clip 0,100 --resamples 10000 --seed 0

# 配对种子分析（仅在核实同种子、同检查点、等长 n>=2 时）：配对差值 CI、配对 t、Holm-Bonferroni
python tools/stats_check.py --scores-json results/seed_scores.json --paired --clip 0,100 --resamples 10000 --seed 0

# 演示输出格式
python tools/stats_check.py --demo
```

`stats_check.py` v2.0 输出 JSON，包含 `summaries`（`n`、`mean`、`sd`、`median`、`iqr`（`q1`、`q3`、`iqr_width`）、`iqm`、`student_t_halfwidth_95`、`student_t_ci_95_raw`、`bootstrap_ci_95`、`iqm_bootstrap_ci_95`，裁剪时另有 `student_t_ci_95_clipped` 与 `was_clipped` 提示）与 `pairwise`（`delta_mean`、`welch_t`、`welch_df`、`student_t_95_ci_overlap`、`warning`）。v2.0 口径：零方差常数数组的 `welch_t`/`welch_df` 为 `null`（不返回 inf）；`--paired` 追加配对差值均值、配对 Student `t` 95% CI、配对 `t` 及 Holm-Bonferroni；输入 JSON 中的标量（非列表）直接报错并非零退出，不得把汇总标量包装成单元素样本。`stats_check.py` 是表格数值的唯一计算源；不得手工抄改数字。

图表生产使用 [examples/pub_style_matplotlib.py](examples/pub_style_matplotlib.py)（Okabe-Ito 调色板、Elsevier 90/140/190 mm 宽度、7–8 pt 字号、矢量 PDF 与高 DPI PNG 导出；v2.0 默认 `tight=False`，导出后核对 MediaBox 与 `pdffonts`）与 [examples/latex_blocks.tex](examples/latex_blocks.tex)（`booktabs` 表、双栏图、`\datareq` 与 4 参数 `\figplaceholder` 宏、伪代码）。每张图必须能从原始数据脚本重新生成；禁止使用生成式 AI 生成或改写科学图件与数据可视化，**作者编写的确定性 Matplotlib/PGFPlots 脚本对真实数据绘图允许且受鼓励**（04 §4.3、§5.2.5）。Draft-Ready 阶段按 04 §5.5.1 交付 `\figplaceholder` 规格；Submission-Ready 按 04 §5.5.2 核验真实图件。最小可编译模板见 `examples/minimal_ast_cas_dc/main.tex`（配套 `refs_min.bib`、`highlights.txt`）。

### 5.4 门禁

**Draft-Ready（默认，`--mode draft`）**

- [ ] 04 §6 第 1–12 项与 §6.1 第 16/18/19/21/22 项通过（第 13–15 项在 Stage 6 编译后复核；第 17/20 项在提交模式复核）。
- [ ] `EXPERIMENT_DATA_REQUESTS.md` 已完成十类扫描（1–9 类 + v2.1 第 10 类机制归因数据），P0/P1/P2 排序且有状态；每处 `\datareq` 对应真实 `REQ-XX`。
- [ ] `stats_check.py`（或等价脚本）对每个主结果产出可复核的 CI 与 `iqr`；表中数字由脚本生成；零方差比较标为未定义。
- [ ] 所有 CI 重叠处的措辞符合 04 §2.6；差值 CI 或预定义检验已报告；配对使用 `--paired` 并记录配对依据。
- [ ] 消融预算匹配与阈值重校准有记录；冻结诊断与重训消融已区分。
- [ ] 计算声明三层分离；未测项写入 Limitations。
- [ ] Draft-Ready 图件：每图 4 参数 `\figplaceholder` 规格 + 完整自包含图注 + 正文 `\ref`；表内 Panel A/B、分母、工作负载、证据来源列齐全。
- [ ] `check_tex_hygiene.py --mode draft --strict` 对 `\figplaceholder`/`\datareq` 仅计 inventory；`audit_paper.py --mode draft` 通过。
- [ ] **机制解释预写（v2.1）**：`reports/mechanism_notes.md` 已产出（04 §3.0 / §5.5）；每条反直觉 delta 有三段式；正文未用未获数据支持的因果词。
- [ ] **主结果表控制代价列（v2.1）**：正文头条引用的饱和/effort/求解次数/内存在主表中有一列，或显式 `(not tabulated; see Section 4.2)`。
- [ ] **百分位轴与脉冲图（v2.1）**：图中 `p50` 行无摊销均值；触发脉冲图未静默降采样或已按 04 §5.2.7 加警告。
- [ ] **视觉-文本评审（v2.1）**：`reports/vision_text_audit.md` 已产出；第 1–6 项 FINDING 关闭或转 Limitation/`\datareq`。

**Submission-Ready 附加（`--mode submit`）**

- [ ] 所有 P0 请求状态为 `DONE` 或 `DECLINED-WITH-LIMITATION`（后者已改写正文措辞并写入 Limitations）。
- [ ] 所有 `\datareq`、`\figplaceholder`、`[PLACEHOLDER:` 已替换；`check_tex_hygiene.py --mode submit --strict` 为 0 high finding。
- [ ] 图件完成 04 §5.5.2 全部核验：矢量 PDF、MediaBox、`pdffonts`、1000/500/300 dpi、最终字号、灰度、数据溯源与四位小数比对。
- [ ] 统计产物与图件产物同源同舍入；表格与正文声称的指标齐全（饱和、控制量、重校准标记、求解率、RAM 等按需出现）。
- [ ] 04 §6.2 第 24/28/29 项通过：视觉-文本 FINDING 全闭合；关键页 150–300 dpi PNG 已目视核对并看 `pdffonts`；主结果表含控制代价列。
- [ ] 符号一致（`\sigma_k` 全稿与图内一致）、SI 单位统一（`\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`）、无合成缺失状态曲线（$h_k$ 等）。

### 5.5 机制解释预写门提示词（Mechanism-Why Pre-Write Gate，v2.1）

**何时运行**：Stage 4 统计与表格冻结后、§4 正文动笔前；由 Stats/Figure Auditor 或领域作者只读执行，写 `reports/mechanism_notes.md`。规则见 04 §3.0。

**触发条件（任一命中即执行）**：
- 反直觉的排序或差值：更低触发率得到更高成功率（试用稿 [trigger rate] 触发 → `[proposed metric] ± 4.96%`，对比 100% 触发 → `[baseline metric] ± 5.09%`，差 +6.13 pp 而边际 CI 重叠）；
- 诊断消融与完整方法几乎相等：Frozen-Trigger `[diagnostic metric]%`（+0.12 pp），Full−Frozen = +6.01 pp；
- 一项指标改善而另一项未改善或变差：p50 −[measured percentage]（[baseline latency]→[proposed latency] ms）而 p95 2.14→[tail latency]、p99 2.86→[tail latency] ms、RAM 142→[peak memory]；
- 正文想写 “because / due to / leads to / thanks to / by skipping the QP”。

**输出格式（每条反直觉 delta 三段）**：

| 段 | 写什么 | 禁止 |
|---|---|---|
| (a) 描述性比较 | 数据直接显示什么、排除什么（如“两臂触发率不同，因此差异不能只归因于触发阈值；CI 重叠说明样本量不足以定论”） | 解释原因 |
| (b) 候选机制 | 2–3 条候选，每条以 `[HYPOTHESIS]` 开头、写明所需证据；对比 “触发越少越不激进” 与 “轮饱和预算节省” 等候选 | 把任一候选写成结论 |
| (c) 精确数据请求 | 最小可行的析因消融/日志：如 2（触发策略：Always vs Triggered）× 2（执行策略：全执行 vs 冻结保持）四格；审计/评估开关一致；受约束状态逐拍序列 $h_k$；写入 `EXPERIMENT_DATA_REQUESTS.md` 为 `REQ-XX` | 只写 “more analysis is needed” |

**落稿规则**：正文只可先写 (a)；数据补齐后可把 (b) 中被支持的一条升级为事实并删除 `[HYPOTHESIS]`；未补齐时保持 “consistent with / one possible explanation is”；不得在正文出现未登记的因果连接词。

```text
ROLE: Mechanism auditor (read-only) for the experiments section of a [JOURNAL / ARTICLE TYPE] manuscript.
TASK: Before any Section 4 prose is drafted, scan the frozen tables and key numbers for counterintuitive or unexplained deltas and write reports/mechanism_notes.md.

INPUTS: numbers.json, tables/*.tex, stats_check.py JSON, raw logs (if any), draft Section 4 outline, EXPERIMENT_DATA_REQUESTS.md, ALLOWED_CLAIMS.md.
WRITE ONLY: reports/mechanism_notes.md (and append REQ candidates to EXPERIMENT_DATA_REQUESTS.md only if the coordinator asks).

FOR EACH TRIGGER (lower trigger rate but higher success; diagnostic ablation matching the full method; one percentile improved while another worsened; any planned causal verb):
1. (a) Descriptive comparison: what the data directly show and what they rule out. State CI overlap or non-overlap exactly. No causal words.
2. (b) Candidate hypotheses: 2-3 mechanisms, each labeled [HYPOTHESIS], each with the evidence that would support or refute it. Never present a hypothesis as a finding.
3. (c) Exact data request: the minimal factorial ablation or log needed (for example a 2x2 design crossing trigger policy with execution policy, same audit/eval switch, per-tick constrained-state series such as angular momentum h_k). Give the REQ-ID, minimal configuration, and where it would be reported.
4. Also check the figures for visible anomalies outside the shaded/annotated windows (spikes, jumps, second peaks) and list any value in the text not visible or contradicted in the figure (e.g., a peak quoted in text smaller than a later spike).

OUTPUT FORMAT (per item):
ITEM-ID | table/figure/number | observation | (a) descriptive comparison | (b) [HYPOTHESIS] candidates with required evidence | (c) REQ-XX + minimal design | allowed prose wording now | forbidden wording until data arrive

DELIVERABLE: reports/mechanism_notes.md plus a list of unresolved items that block causal wording in Section 4.
```

### 5.6 视觉-文本评审门交接（v2.1）

图件定稿后按 04 §5.6 渲染 PNG、按 04 §5.7 执行七项评审，提示词见 §6.5。Stage 4 负责人把以下内容交给评审者（只读）：渲染 PNG 路径（`reports/pages/figN_*.png`，150–300 dpi）、§4 正文对应段落、全部图注/表注、`numbers.json` 关键值、`locks/L4_notation_theorems.md` 符号表、`locks/L5_style_config.md` 单位写法。评审者输出 `reports/vision_text_audit.md`；Stage 4 负责人只修 TeX/图脚本，不争论评审意见；每修一条即刻重渲染 PNG 复检。Stage 5 只复核 `vision_text_audit.md` 是否闭合与终稿是否仍一致，不重复全套评审（除非 Stage 5 修改了图注或 §4 文字）。

**Prompt Template · Stage 4 Stats & Figure Audit (read-only)**

```text
ROLE: Read-only statistics and figure auditor (v2.1, mode-aware).
TASK: Audit the experimental reporting in [manuscript/tex] against 04_EXPERIMENTS_STATS_FIGURES.md. Do not edit the manuscript. State the operating mode: draft or submit.

INPUTS: paper.tex or drafts, numbers.json, EXPERIMENT_DATA_REQUESTS.md, raw seed scores, figure scripts, existing tables/figures, reports/stats results, reports/mechanism_notes.md, reports/vision_text_audit.md.
TOOLS:
- python tools/stats_check.py --scores-json [path] --clip 0,100 --resamples 10000 --seed 0
- python tools/stats_check.py --scores-json [path] --paired --clip 0,100 --resamples 10000 --seed 0   (only if pairing is verified)
- python tools/check_tex_hygiene.py [tex] --mode draft --strict ...   (or --mode submit for submission readiness)
- pdftoppm -f [page] -l [page] -r 150 -png paper.pdf reports/pages/p[page]   (rendered pages for visual checks)
- pdftotext -layout paper.pdf out.txt   (locate strings only; math italics may be dropped)
- pdffonts paper.pdf

CHECK EACH ITEM (04 section 6 items 1-15, section 6.1 items 16-22, and section 6.2 items 23-29):
1. Protocol disclosure completeness (simulator, version, physics, step, horizon, initial conditions, opponent, sensor, observation, action, reward, termination, software, hardware).
2. Budget parity table and truncation disclosure; training vs deployment budgets separated.
3. Seeds, seed rules, seed-level aggregation, power limitation for 5-10 seeds, episode-level bootstrap for frozen-policy analysis.
4. Main results: mean +/- 95% CI, n, CI method, dispersion (SD or IQR); no point estimate alone; zero-variance comparisons report welch_t=null as undefined, never inf.
5. Distributional metrics: IQM / optimality gap / performance profiles / probability of improvement with stratified bootstrap.
6. Hypothesis tests: name, statistic, df, p, effect size, difference CI; multiple-comparison correction; paired tests only with verified index-aligned equal-length seeds and recorded Holm family; scalar summary values are not passed as seed arrays.
7. CI-overlap wording per 04 section 2.6. Flag any "equivalent", "no difference", "significantly better", or "trend" claim not supported by a difference CI or test.
8. Bounded-metric clipping transparency; raw bounds reported.
9. Ablations: one factor at a time, matched budgets and query ratio, recalibrated thresholds, all variants, frozen vs retrained distinction.
10. Reliability diagnostics: held-out episodes, episode-level bootstrap, baselines, bin counts, executed-action limitation.
11. Case study: selection rule, seed/episode labels, separate panels labeled, failure case included, no statistical/causal claims.
12. Compute accounting: query reduction vs compute reduction, wall-clock/GPU hours/FLOPs/latency percentiles/hardware; no onboard real-time without embedded evidence; Amdahl bound.
13. Numeric consistency across Abstract, text, tables, figures, Conclusions; exact percentage-point arithmetic; one display precision and rounding rule; no [proposed metric] vs [proposed metric]5 mismatch.
14. Tables: multi-panel table* bodies print Panel A / Panel B; denominator, workload, and evidence-source columns present; binary-rate granularity consistent with N (200 episodes -> 0.5 pp); solve rate vs success rate and eval vs profiling definitions kept apart.
15. Two-mode figures: in draft, every figure has a complete 4-argument \figplaceholder spec (ID, width, panel layout, axes+units, curves/error bars, Okabe-Ito plan, data ID), a self-contained caption, and a prose \ref; in submit, also verify rendered vector PDF, exact MediaBox, pdffonts embedding, 1000/500/300 dpi, and final-size fonts.
16. EXPERIMENT_DATA_REQUESTS.md: nine-class scan present, P0/P1/P2 prioritized, REQ-XX statuses current, every \datareq maps to a real request, no bare TBD/XX or fabricated values.
17. Display precision: single high-precision artifact; stats and figure artifacts agree to at least four decimals; L5 declares display digits and rounding rule.
18. Tools v2 semantics: scalar inputs rejected or n/a; --paired only on aligned equal-length seeds; --reference-year used only as a recency reporting anchor.
19. Mechanism-Why pre-write (v2.1): reports/mechanism_notes.md exists; every counterintuitive delta has (a) descriptive comparison, (b) [HYPOTHESIS] candidates, (c) exact REQ-XX factorial/log request; Section 4 prose uses no causal verb for a delta whose mechanism is untested.
20. Multimodal vision-text audit (v2.1): reports/vision_text_audit.md exists and covers 04 section 5.7 items 1-7 with PNG evidence; items 1-6 closed or converted to Limitation/\datareq.
21. Percentile-axis purity (v2.1): no amortized mean on a median/p50 axis (e.g., [amortized mean] amortized vs [all-tick median] all-tick median); conditional and all-tick distributions reported separately.
22. Binary-pulse downsampling (v2.1): trigger sequences at 20 Hz are not silently downsampled 4:1; max-pooled/event-count bins or an explicit caption warning; flag semantics, denominators (40.3% sampled vs [trigger rate] per-tick eval) and audit/eval switch stated.
23. Symbol/unit and missing-state parity (v2.1): figure labels match main-text symbols (\sigma_k, not \sigma_t); one SI unit format (\mathrm{N\cdot m}, \mathrm{N\cdot m\cdot s}); constrained states absent from raw logs (e.g., h_k) are never synthesized.
24. Text layer vs visual check (v2.1): never diagnose missing glyphs from pdftotext (math italics drop, Student-t artifact); verify key pages on 150-300 dpi PNG plus pdffonts; main results table has a control-cost (Saturation/Effort) column or the prose carries an explicit "(not tabulated; see Section 4.2)" pointer.

FIGURE/TABLE CHECKS (04 section 5):
- Tables: booktabs three-line, no vertical rules, units in header, aligned decimals, self-contained captions, bold only with statistical basis; semantic missing markers (--, n/a, dagger), no --- for missing.
- Figures (submit): vector PDF/EPS preferred; Elsevier 1000/500/300 dpi; 90/140/190 mm widths with exact MediaBox check; 7-8 pt fonts at final print scale; Okabe-Ito palette; error bands defined; regenerable from data by deterministic author scripts (allowed); no generative-AI generated or altered figures.
- Draft placeholders: inventory all \datareq, \figplaceholder, [PLACEHOLDER: in check_tex_hygiene.py --mode draft; do not fail strict for them in draft mode, but list each one.
- Floats: [tbp], figure* 0.9\textwidth, \dblfloatpagefraction 0.95, \floatpagefraction 0.90; no blank float pages, pile-ups, or orphans past Conclusions.

RULES: Do not edit the manuscript. Do not recompute and silently replace numbers. Quote file:line or table/figure numbers. Mark any item that could not be checked as NOT CHECKED with the reason.

DELIVERABLE: reports/stats_audit.md with a table: item, mode (draft/submit), status PASS/FAIL/WARN/NOT CHECKED, evidence (file:line or table/figure), required fix, severity.
```

---

## 6. Stage 5：去 AI 风格与单一声音统一

**目标**：在不改变科学内容的前提下，清除词汇层与结构层的 AI 指纹，把多节合并稿统一成一位作者的声音。该阶段只能由唯一一名 Style Unifier 写正文。

### 6.1 审计命令与报告阅读

```bash
# 第一次（Draft-Ready 默认）：查看完整报告与优先修复清单
python tools/audit_paper.py <tex> --mode draft --format both --out reports/audit

# 按报告修复后：过严格门禁（draft 模式下占位计 info，摘要防御性措辞为 warn）
python tools/audit_paper.py <tex> --strict --mode draft --format both --out reports/audit

# Submission-Ready：残留占位、摘要防御性措辞/仓库占位与其余门禁全部阻断
python tools/audit_paper.py <tex> --strict --mode submit --format both --out reports/audit_submit
```

报告重点章节与处理顺序：

1. **Compliance Gate Summary 与 Strict Failures**：先清零所有 `fail` 门禁（引言公式/表/数值、Highlights、CJK 与编辑注释、em dash 预算、AI 总分、接缝、跨节重复句；submit 模式另有 `\datareq`/`\figplaceholder`/`[PLACEHOLDER:` 与摘要防御性措辞/仓库占位）。`source_coverage` gate 为 fail 表示没有受审正文（例如对片段误用整稿方式）；片段审计需加 `--allow-fragment`，整稿门禁不得使用。
2. **Section Scorecard（3.1 文字指标 + 3.2 AI 指纹评分卡）**：检查各节词数、`\pm`、百分数、`\emph{}`、`---`、句长、引用密度与 AI 指纹分；占位宏参数体已被剥离，不污染词频分。
3. **Introduction Compliance Gate 与 Conclusions Compliance Gate**：逐项核对门禁阈值（词数、段数、公式、表、`\pm`、引用墙、em dash、数值饱和度）。
4. **Highlights Check**：`\begin{highlights}` 是否被注释；条数与长度。
5. **Seam Discontinuity Analysis**：相邻章节 `---`、`\emph{}` 与句长密度突变。
6. **Cross-Section Duplicate Phrases**：≥12 词重复句（high 为 fail；12–15 词为 warn）。
7. **Comment Hygiene**：CJK 注释、`% <--`/`TODO`/`FIXME` 等编辑注释。
8. **占位清单（draft 模式）**：`\datareq`、`\figplaceholder`、`[PLACEHOLDER:` 的数量与位置；与 `EXPERIMENT_DATA_REQUESTS.md` 对照，不得在 draft 阶段静默删除占位来“过门禁”。
9. **Prioritized Hit List**：按严重度与家族处理命中项；对 `false_positive_exclusions` 已豁免的条目不重复处理。
10. **句长门（v2.1）**：`audit_paper.py` 的 `*_sentence_length`（Abstract / Introduction / Conclusions）：最长句 >65 词 warn、>80 词 `fail`（阻断 `--strict`）；报告给出超限句行号、词数与前 12 词。正文其余节按 ≤65 词人工核对；贡献句 C1–C4 >45 词、P3 >220 词或 >12 引文为人工硬规则 fail（02 §5.2.1、§5.6）。长句拆成两句、一句一义，不删证据。
11. **正文防御密度（v2.1）**：`audit_paper.py` `body_defensiveness` 统计主文正文（排除 `\datareq`/`\figplaceholder` 参数体、Abstract、Appendix、Conclusions 与 Limitations/Conclusions 小节）中 10 个防御/免责词：`unverified`、`unresolved`、`leaves open`、`remains open`、`unrecorded`、`unavailable`、`omits`、`does not assert`、`cannot verify`、`pending`；总数 ≥8 为 warn（不阻断 `--strict`，目标 <8 且逐条有理由）。人工加严：Method 正文出现 Gap Table / caveat 清单为 fail；同一局限在两处以上重复为 warn（集中到 Limitations/Conclusions）。摘要与 §5 的实测代价配对句不计入防御密度（§0.6）。
12. **母题重复（v2.1）**：`audit_paper.py` `recurring_motifs` 报归一化 4 词内容短语在 ≥4 个不同非附录章节重复出现（advisory info/warn，不阻断）；人工硬规则：核心机制说明全稿 ≤5 次、不在摘要与引言各写两遍。优先保留方法节一处完整说明，其余改指针或删除（试用稿 “K=[ensemble size] ensemble every tick / only QP skipped” 在摘要+§1 5 次、全稿 8–9 次）。
13. **视觉-文本评审状态（v2.1）**：`reports/vision_text_audit.md` 是否存在、第 1–6 项 FINDING 是否闭合；Stage 5 若改动图注或 §4 文字，重跑 `pdftoppm` 渲染并复核对应条目。

### 6.2 修复顺序（十步，依据 [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md) §5.1）

1. **冻结科学与数字**：只改表达，不改数值、公式、引用与术语含义。
2. **跑自动审计**：保存报告与快照。
3. **处理词汇层**：对 `excess_vocab` 命中，先问“删掉是否损失信息？”；多数删除或换成具体技术动词与数字；不要用另一批同义词反复替换。
4. **处理结构层 P0**：家族 1 成对 em dash、家族 2 否定平行/伪强调句、家族 4 防御性免责声明与嵌套括号、家族 5 文学隐喻、家族 8 语域接缝。
5. **处理结构层 P1**：家族 3 三元组过载、家族 6 段末单调/双层情态对冲/连接词开头、家族 7 跨节逐字复制。
6. **跨节查重与改写**：按 02 §13.3 的单一归属，把重复事实改写成各节自己的功能：摘要写问题/方法/结果数值；引言写动机/缺口/贡献；方法写定义/公式；结论写发现/边界/未来工作。任一 >12 词原句直接改写或改成指针。
7. **定理与 Remark 复核**：定理只留假设与结论；Remark 只解释技术含义；删除嵌在定理、证明、案例中的防御括号。
8. **语域与格式归一化**：统一折行（80–100 列）；删除 `% <--`、TODO、FIXME、中文注释、孤立字符行；修正 `(a),` 图注、Unicode 破折号；统一 `Fig.~`/`Figure~`、`\emph{}`、`\%`、单位正体与 `~`。
9. **人工回读与审稿人模拟**：出声朗读；每个结论能回答“我信吗？证据是哪张表/哪条定理？边界写在哪？”；按 [examples/reviewer_red_flags_quickcard.md](examples/reviewer_red_flags_quickcard.md) 扫一遍。
10. **视觉-文本复核与图注同步（v2.1）**：若本阶段改了图注、§4 文字或任何图内可见数值，重渲染 PNG（150–300 dpi）并按 §6.5 / 04 §5.7 复检 7 项；`reports/vision_text_audit.md` 状态更新为 CLOSED 或列出残余条目。

### 6.3 单一声音归一化清单

- [ ] 术语表逐项唯一（query / hold / gate / composite policy / query-hold gap / audit query / deployment 等）；无同义混用。
- [ ] 时态按 05 §3.3 矩阵；同一小节不在过去时、现在时、现在完成时之间来回跳。
- [ ] 方法名、算法名、图/表/算法编号在摘要、引言、方法、算法、结论、附录中完全一致。
- [ ] 折行宽度统一（80–100 列），无 >1,000 字符单行巨段；表格行与命令行除外。
- [ ] `---` 在 Abstract / Introduction / Conclusions 为 0，全篇 ≤4，且无成对插入语。
- [ ] `\emph{}` 密度：Abstract 0；Introduction / Conclusions ≤2.0/千词；general ≤2.5/千词；`\emph{et al.}`、`\emph{i.e.}`、`\emph{e.g.}` 豁免。
- [ ] 句长：全文平均 10–32 words，最长 ≤65 words；长短句交替；连续 3 句不得都 >40 words。
- [ ] 连续 3 段不采用同一收束模板（如 `..., suggesting/indicating/consistent with ...`）。
- [ ] 跨节 8 词 shingle 重叠 ≤8%；无 >12 词重复原句。
- [ ] 所有限制集中在一处（Assumption / Discussion / Limitations）；正文其他位置不再出现 `without claiming`、`no ... metric is claimed`、`we make no claim`、`not a heuristic`。
- [ ] 图注、表注、脚注标点一致；`(a) Label` 无多余逗号；`Fig.~1` 句中、`Figure~1` 句首。
- [ ] 无残留 `% <--`、`TODO`、`FIXME`、`XXX`、中文注释、孤立字符行、模板占位注释。
- [ ] 摘要非防御性（§4.6）：无 `leaving ... open`、`unmeasured`、`no ... claimed`、仓库占位 URL；`--mode submit` 下无相关 finding。
- [ ] 占位宏（`\datareq`、4 参数 `\figplaceholder`）格式规范，参数体未被计为正文风格词。
- [ ] 修改日志按类别记录（词汇、结构、格式、查重）；确认无科学内容变更。
- [ ] **句长门（v2.1）**：正文单句 ≤65 词；C1–C4 每条单句 ≤45 词；长句已拆而非删证据。
- [ ] **正文防御密度（v2.1）**：§1–§5 无 Gap Table、无 caveat 清单；Method 末尾 `Scope of analysis` 为 2–3 句中性指针；同一局限只在 Limitations/Conclusions 一处展开。
- [ ] **母题重复（v2.1）**：核心机制说明（如 “K=[ensemble size] ensemble every tick / only QP skipped”）全稿 ≤5 次；摘要与引言不各写两遍。
- [ ] **成对核心取舍保留（v2.1）**：统一风格时未把同句实测代价删成防御句；效率收益句仍带 `p95/p99` 或 RAM/饱和代价。
- [ ] **符号与单位（v2.1）**：图内标签与正文符号一致（`\sigma_k`）；SI 单位单一写法（`\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`）。
- [ ] **图注与图一致性（v2.1）**：可见尖峰/跳变（如 Fig. 3 t=35 s）已在正文或图注解释；二值脉冲降采样警告在位；缺失受约束状态（$h_k$）如实说明。

### 6.4 门禁

**Draft-Ready（默认，`--mode draft`）**

- [ ] `python tools/audit_paper.py <tex> --strict --mode draft` 退出码 0；占位仅计 info，摘要防御性措辞为 warn。
- [ ] AI 总分低于默认阈值 45（≥45 为 fail，≥27 为 warn）；任一分节不超过 Critical 带（>70 为 fail）；无 high 级 finding。
- [ ] 上述单一声音清单全部通过，或残余警告有书面理由。
- [ ] 修改日志确认未改数字、公式、定理条件、引用与结果解释；占位数量与 `EXPERIMENT_DATA_REQUESTS.md` 一致。
- [ ] **v2.1 报告项**：`audit_paper.py` 的 `*_sentence_length` 无 fail（Abstract/Intro/Conclusions 最长句 ≤80 词，目标 ≤65 词）；`body_defensiveness` <8（或逐条有理由）；`recurring_motifs` 为 0 或逐条有理由；人工核对贡献句 ≤45 词、母题 ≤5 次。
- [ ] **视觉-文本**：`reports/vision_text_audit.md` 第 1–6 项 FINDING 已闭合；Stage 5 改图注/§4 文字后已重渲染复检。

**Submission-Ready 附加（`--mode submit`）**

- [ ] `python tools/audit_paper.py <tex> --strict --mode submit` 退出码 0：无 `\datareq`、`\figplaceholder`、`[PLACEHOLDER:`；摘要无防御性措辞与仓库占位 URL。
- [ ] 摘要、正文、图表、结论中的数值与最终 `numbers.json` 同源同精度（含舍入规则）。
- [ ] v2.1 各项达 §0.6 通过口径：`*_sentence_length` 无 fail；`body_defensiveness` <8；`recurring_motifs` 清零或有理由；`mixed_unit_formats`、`mixed_time_subscripts`、`unprotected_title_case` 为 0；`missing_field` 无 high；`reports/vision_text_audit.md` 状态 CLOSED。

**Prompt Template · Stage 5 Single Style Unifier**

```text
ROLE: Single Style Unifier. You are the only agent allowed to edit the merged manuscript in this stage.
TASK: Remove AI-writing fingerprints and unify the manuscript to one authorial voice without changing scientific content.

PRECONDITIONS: Results, numbers, equations, theorem statements, and citations are frozen. If any scientific change is needed, stop and report it instead of making it.

READ: merged paper.tex; L4 terminology table; L5 style config; 05_ANTI_AI_STYLE_GUIDE.md; current reports/audit.md; EXPERIMENT_DATA_REQUESTS.md.
MODE: default Draft-Ready uses --mode draft; switch to --mode submit only when the coordinator declares submission preparation.
RUN: python tools/audit_paper.py paper.tex --mode draft --format both --out reports/audit

FIX ORDER:
1. Science freeze: never change values, equations, theorem conditions, citations, or claims.
2. Layer 1 vocabulary: replace or delete excess style words with concrete technical verbs and numbers. Do not swap in a new set of synonyms.
3. Layer 2 P0 families: paired em dashes; negative parallelism and pseudo-clefts; defensive disclaimers and nested parentheses; literary metaphors; register/format seams.
4. Layer 2 P1 families: triad overload; monotone paragraph endings, double modal hedging, connector openers; cross-section verbatim duplication.
5. Rewrite paragraphs for Context-Content-Conclusion and sentence rhythm (average 10-32 words, max 65, varied lengths).
6. Normalize terminology, tense, line wrapping (80-100 columns), Fig.~/Figure~ usage, emphasis density, units, caption punctuation, and comment hygiene.
7. Delete all editing comments, CJK comments, stray single-letter lines, Unicode dashes, and template residue.
8. Keep every \datareq{REQ-XX}{...} and 4-argument \figplaceholder intact in draft mode; do not delete placeholders to pass a gate. In submit mode, report remaining placeholders to the coordinator instead of inventing replacements.
9. Rerun python tools/audit_paper.py paper.tex --strict --mode draft --format both --out reports/audit until exit code 0. For submission readiness also run --strict --mode submit.

FORBIDDEN:
- Changing numbers, equations, theorem conditions, citations, or claims.
- Synonym-swap "humanizing" or paraphrase-tool rewriting.
- Adding new caveats or disclaimers in the body; limitations stay in their single home. The Abstract must remain non-defensive: no "leaving ... open", "unmeasured", "no ... claimed", or repository placeholder URLs.
- Deleting or softening a paired-tradeoff sentence: a measured cost stated in the same sentence as an efficiency/latency gain (e.g., "cut median step time by [measured percentage] (p95 [tail latency] and p99 [tail latency] ms)") is scientific honesty, not defensiveness; keep it intact.
- Re-introducing gap tables or caveat lists into the Method body; the Method ends with the 2-3 sentence neutral "Scope of analysis" pointer only.
- Splitting text to game a sentence-length counter without removing real content; split by making one sentence per claim.
- Introducing new metaphors, slogans, or rhetorical contrasts.
- Editing content owned by another section beyond a pointer sentence.
- Deleting or rewriting placeholders, \datareq entries, or citation IDs to make a gate pass.

DELIVERABLE: edited paper.tex; final reports/audit.md and reports/audit.json (draft and, when requested, submit report); a change log grouped by category (vocabulary, structure, duplication, formatting) confirming zero scientific changes; a list of residual warnings with justification; placeholder inventory count unchanged or reconciled with EXPERIMENT_DATA_REQUESTS.md.
```

### 6.5 Prompt Template · Stage 5 Multimodal Vision-Text Critic（只读）

**何时运行**：图件与表格定稿后、签署 Submission-Ready 前（Stage 4 图件核验后一次，Stage 5 改动图注或 §4 文字后复核一次）。需要能读图的模型或人工审阅者；输出 `reports/vision_text_audit.md`，不改 TeX。规则与七检依据见 [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md) §5.6–§5.7。**不要把 `pdftotext` 输出当作图件真值**；评审必须同时看 PNG 与文本。

```text
ROLE: Multimodal vision-text critic (read-only) for a [JOURNAL / ARTICLE TYPE] manuscript.
TASK: Compare rendered figures/pages (PNG, 150-300 dpi) against the Section 4 text, captions, and numbers ledger; report every mismatch. Do not edit any file except reports/vision_text_audit.md.

INPUTS:
- PNG files: reports/pages/*.png (each figure and its table page rendered with pdftoppm at 150 dpi; 300 dpi for dense panels). Record page/image paths you actually viewed.
- Section 4 text (drafts/sec_experiments.tex or paper.tex), all figure captions, table notes, numbers.json key values.
- L4 symbol ledger; L5 unit convention; EXPERIMENT_DATA_REQUESTS.md.
- Optional (locating only): output of pdftotext -layout paper.pdf. Remember math italics may be dropped; never diagnose missing glyphs, truncation, or typos from the text layer alone.

CHECK THESE SEVEN ITEMS FOR EVERY FIGURE AND TABLE (04 section 5.7):
1. Unexplained visible features: every spike, jump, second peak, or anomaly outside the shaded/annotated window must be explained in the caption or text, or explicitly labeled on the plot. Quote the coordinate/value you read from the PNG. Example failure: a late transient reaching [peak value] exceeds the [window peak] gust-window peak quoted in the text, and the transient is never mentioned.
2. No amortized mean on a median/p50 axis: a value on a "p50" row must be the all-tick median, not solve_rate x conditional median. Example failure: [amortized mean] amortized mean plotted where the all-tick solver median is [all-tick median]. Require an "amortized mean over all ticks" label and the share of ticks that skip the solver.
3. Symbol parity: axis labels, legends, and annotations use exactly the symbols of the main text and L4 (e.g., \sigma_k, not \sigma_t).
4. Unit parity: one SI format throughout text, tables, axes (\mathrm{N\cdot m}, \mathrm{N\cdot m\cdot s}); flag mixed dotless forms or Unicode middots in figures.
5. Binary-pulse downsampling: if a trigger/flag trace was sampled more coarsely than the controller rate (e.g., 300 samples at 5 Hz vs 20 Hz control = 4:1), require max-pooled/event-count bins or an explicit caption warning that event spacing and consecutive-trigger runs cannot be read from the strip; check denominators and flag semantics (trigger flag vs post-trigger hold-execution flag).
6. Missing constrained-state curves: if a state constrained by the model (e.g., angular momentum h_k) has no per-tick series in the raw logs or the figure, say so; never assume or synthesize it. Recommend a caption sentence or a \datareq REQ-XX.
7. Text-layer extractability: verify visually on the PNG and with pdffonts that math-italic tokens and +- values render (e.g., Student-t, 100.00 +- 0.00); if pdftotext drops them, report it as a text-layer limitation, not a manuscript defect.

FOR EACH FINDING:
FIG/TABLE + page | region (panel, axis, or approximate pixel/coordinate) | item # | severity BLOCKER/MAJOR/MINOR | what the PNG shows (value read) | what the text/caption says | required fix (text, caption, or figure script) | evidence path

ALSO CHECK: every number quoted in Section 4 prose for a figure/table is visible in or derivable from that figure/table; caption units and axis units match; shaded windows and vertical markers are defined in the caption; any data source/seed/episode label in the caption matches numbers.json.

RULES: Do not edit the manuscript or figure scripts. Do not accept "the caption says it" if the PNG does not show it. Mark an item NOT CHECKED with the reason (e.g., no PNG at sufficient dpi) rather than passing it.

DELIVERABLE: reports/vision_text_audit.md with the finding table, a status per item 1-7 (CLOSED / OPEN / NOT CHECKED), and a final verdict PASS or FAIL (FAIL if any BLOCKER/MAJOR item 1-6 is open).
```

---

## 7. Stage 6：LaTeX 卫生、引用与主张核验、干净编译

**目标**：把稿件推进到可提交状态：标签与引用闭合、图件完整、注释干净、编译日志健康、PDF 无空白浮动页与孤儿图、引文真实且支持句意、投稿包齐全。

### 7.1 执行顺序

```bash
# 1) 引用与 BibTeX 完整性（可先离线，再在线核验 DOI）
# --reference-year 是近 5 年文献占比与经典文献计数的锚定年份（默认当前年），属报告指标
python tools/verify_citations.py <tex> --strict --reference-year <YYYY> --format both --out reports/citations
python tools/verify_citations.py <tex> --strict --check-crossref --reference-year <YYYY> --max-online 20 --timeout 8.0 --format both --out reports/citations

# 2) 干净重编（任选其一）
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
bibtex paper
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex

# 或 latexmk -pdf -interaction=nonstopmode paper.tex

# 3) LaTeX 卫生（编译后运行，以便使用 .log 与 .pdf）
# Draft-Ready：占位计 info/inventory，不阻断 strict
python tools/check_tex_hygiene.py <tex> --bib refs.bib --log paper.log --pdf paper.pdf --strict --mode draft --format both --out reports/hygiene
# Submission-Ready：残留 \datareq / \figplaceholder / [PLACEHOLDER: 为 high finding，阻断 strict
python tools/check_tex_hygiene.py <tex> --bib refs.bib --log paper.log --pdf paper.pdf --strict --mode submit --format both --out reports/hygiene_submit

# 4) 篇幅与预算复核
python tools/estimate_length.py <tex> --journal all

# 5) Highlights（Elsevier）
python tools/check_highlights.py submission/highlights.txt --strict

# 6) 终检
python tools/selftest.py

# 7) v2.1：PDF 视觉复核（PNG 为准）与字体/文本层检查
pdftoppm -f 6 -l 6 -r 150 -png paper.pdf reports/pages/p6
pdftoppm -f 8 -l 8 -r 300 -png paper.pdf reports/pages/p8
pdffonts paper.pdf
pdftotext -layout paper.pdf reports/pdf_text_layer.txt   # 只作检索/定位，不判缺字
# 8) v2.1：BibTeX 大括号保护与单位口径检查（以 verify_citations / check_tex_hygiene 实际报告为准）
grep -nE 'Hamilton-jacobi|\bmpc\b' paper.bbl       # 大小写被改坏专名应为 0；专名须写 {Hamilton--Jacobi}、{MPC}
grep -nE '\\mathrm\{N\\,m\}|N·m' paper.tex         # 无点 SI 与 Unicode 中点应为 0；目标 \mathrm{N\cdot m}
```

说明：`check_tex_hygiene.py` 省略 `--bib/--log/--pdf` 时自动按 `\bibliography{...}` 探测 `.bib`，按同名 `.log` 与 `.pdf` 探测；PDF Page Scan 依赖 `pdfinfo`/`pdftotext`（Poppler）；若系统未安装，报告会注明无法提取页面文本，此时必须人工逐页检查空白浮动页、孤儿图与 `Page X of Y`，并用 `pdftoppm -png` 生成页面图像。**`pdftotext` 丢数学斜体**：`Student-t`、`\sigma_k`、`t=2.4399` 等可能被抽出为 `Student-`/缺字，这是 STIX Type 1 字体下文本层的限制，不是版面缺陷；判断渲染是否完整以 150–300 dpi PNG 目视 + `pdffonts` 为准（04 §5.6）。**BibTeX 大括号**：`cas-model2-names.bst` 的 `change.case$` 会把未保护的 `Hamilton-Jacobi` 改成 `Hamilton-jacobi`、`MPC` 改成 `mpc`；在 `refs.bib` 中用 `{Hamilton--Jacobi}`、`{MPC}` 保护；`Nonparameteric`（已发表拼写，Crossref/OpenAlex 一致）列入 allowlist，不得“纠正”。**混合 SI 单位**：目标全稿只用 `\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`；`\mathrm{N\,m}`（无点）与图内 `N·m` 须清零。分节片段不做卫生门禁；`audit_paper.py --allow-fragment` 仅用于片段自检，合并稿仍以唯一主源 `paper.tex` 跑全部严格命令。模板基线可用 `examples/minimal_ast_cas_dc/main.tex` 验证。

### 7.2 编译后人工检查

1. 打开 PDF 逐页检查：目录、图表目录、公式编号、附录编号连续；每个 `Theorem` 后紧跟证明或附录指针；每个 `Assumption` 至少被一条证明引用；每个 `Remark` 不含未经证明的新断言。
2. 检查最后几页：无孤儿图越过 Conclusions 或 References；无空白或近空白浮动页；无尾部浮动体堆积；`Page X of Y` 与页数一致。
3. 核对摘要、正文、表、图、结论中的每个数字与 L1 一致；检查所有 `\ref` 指向正确图号、表号、节号。
4. 逐条核对引文第三层：读摘要或全文确认文献支持该句主张；特别检查审阅过程中新增或改写的引用。
5. 确认声明与披露：CRediT、Competing Interests、Funding、Data Availability、Ethics（如适用）；Elsevier GenAI 披露位于 References 之前；IEEE 位于 Acknowledgments 内；AI 使用日志与披露一致。
6. 确认投稿包：正文 PDF、`.tex` 源文件、`.bib`、图件源文件、独立 Highlights（Elsevier）、Cover Letter、Graphical Abstract（EAAI）、复现包说明；若双盲，按 01 §11.3 完成匿名化。
7. **v2.1 视觉-文本终检**：按 04 §5.6 渲染每张图/表所在页 150–300 dpi PNG，对照 §4 文本与图注逐项复核 04 §5.7 七检；`reports/vision_text_audit.md` 状态为 CLOSED；任何图上可见尖峰、跳变或超出正文峰值的数值要么解释、要么修图/改注。
8. **v2.1 符号、单位与 BibTeX**：图内标签与正文符号一致（`\sigma_k` 非 `\sigma_t`）；SI 单位全稿 `\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`；`.bbl` 中 `Hamilton-jacobi`/`mpc` 小写为 0（`.bib` 专名加 `{}`）；`wie2008space` 补 publisher、`henderson2018deep` 补 pages（以出版社页为准）；`Nonparameteric` 不改。
9. **v2.1 句长与防御密度终读**：正文无 >65 词长句、C1–C4 无 >45 词句、Method 正文无 Gap Table/caveat 清单；摘要与正文的效率收益均带同句实测代价；不存在“`pdftotext` 显示 Student-r 所以斜体 t 丢了”的误判修复。

### 7.3 门禁

**Draft-Ready（默认，`--mode draft`）**

- [ ] `verify_citations.py --strict --reference-year <YYYY>` 退出码 0：未定义引用 0、重复 bib key 0；报告中给出 `recent_5yr_count`/`recent_5yr_pct` 与经典文献计数。
- [ ] `check_tex_hygiene.py --strict --mode draft` 退出码 0：无 critical/high finding；未定义引用与标签 0；无缺图；无残留注释与图注标点错误；无严重 overfull；PDF Page Scan 无空白浮动页；`\datareq`/`\figplaceholder`/`[PLACEHOLDER:` 以 info/inventory 列出。
- [ ] `check_highlights.py --strict` 退出码 0（Elsevier）。
- [ ] `estimate_length.py` 输出的摘要词数、各节词数、JGCD word-equivalent 在目标刊范围内。
- [ ] 干净重编后 0 TeX 错误、0 未定义 ref/cite、0 multiply defined；overfull hbox >20pt 已逐项处理。
- [ ] 人工逐页检查、第三层引文核验、声明与投稿包检查（draft 阶段可标注待补项）。
- [ ] **v2.1**：`verify_citations.py` 报告的 BibTeX 大括号/专名大小写与缺元数据项已处理（`Hamilton-jacobi`/`mpc` 为 0，`wie2008space`、`henderson2018deep` 已补，`Nonparameteric` allowlist）；`check_tex_hygiene.py` 的混合 SI 单位与符号一致项为 0；`reports/vision_text_audit.md` 已产出且第 1–6 项闭合。

**Submission-Ready 附加（`--mode submit`）**

- [ ] `verify_citations.py --strict --check-crossref` 退出码 0：未定义引用 0、重复 bib key 0、high issues 0；近 5 年文献占比已核对；所有 `UNVERIFIED` 引用清零。
- [ ] `check_tex_hygiene.py --strict --mode submit` 退出码 0：0 个 `\datareq`、`\figplaceholder`、`[PLACEHOLDER:`；无 critical/high finding。
- [ ] `audit_paper.py --strict --mode submit` 退出码 0；真实图件 MediaBox/`pdffonts`/dpi/最终字号核验记录齐全。
- [ ] 第三层引文核验、声明、盲审匿名化、CRediT 与投稿包全部有作者签核。
- [ ] **S19–S24**：句长门、正文防御密度、母题重复、BibTeX `{}` 保护与元数据、混合 SI 单位与符号一致、数据来源与固有缺口全部通过（§8.2）。

**Prompt Template · Stage 6 Hygiene & Citation Auditor (read-only)**

```text
ROLE: Read-only submission auditor (mode-aware: draft or submit).
TASK: Run the final deterministic checks, verify citation-claim support, and produce a prioritized fix list. Do not edit the manuscript. State the mode you audited.

COMMANDS TO RUN (record exit codes):
1. python tools/verify_citations.py <tex> --strict --reference-year <YYYY> --format both --out reports/citations
2. python tools/verify_citations.py <tex> --strict --check-crossref --reference-year <YYYY> --max-online 20 --format both --out reports/citations
3. python tools/check_tex_hygiene.py <tex> --strict --mode draft --format both --out reports/hygiene
   (for submission readiness) python tools/check_tex_hygiene.py <tex> --strict --mode submit --format both --out reports/hygiene_submit
4. python tools/audit_paper.py <tex> --strict --mode draft --format both --out reports/audit
   (for submission readiness) python tools/audit_paper.py <tex> --strict --mode submit --format both --out reports/audit_submit
5. python tools/estimate_length.py <tex> --journal all
6. python tools/check_highlights.py submission/highlights.txt --strict   (Elsevier only)

CHECKS:
- Exit codes: 0 pass; 1 strict gate failed; 2 input or usage error (missing file, missing bib, bad path). Report each command's exit code.
- Hygiene findings: undefined refs/labels, duplicate labels, undefined cites, unused bib keys, missing graphics, CJK comments, editing comments, Unicode dashes, caption glitches, overfull boxes, blank float pages, orphan floats.
- Mode-specific: in draft mode list every \datareq, \figplaceholder, and [PLACEHOLDER: as inventory (not a failure); in submit mode any remaining placeholder is a blocking high finding. Flag any \datareq whose REQ-ID is missing from EXPERIMENT_DATA_REQUESTS.md.
- PDF: page count, float placement, figure/table numbering order, Page X of Y consistency; figure MediaBox (90/140/190 mm), pdffonts embedding, dpi, final-size fonts when in submit mode.
- Citations: every reference exists and matches the DOI/publisher record; near-duplicate titles (preprint vs venue) resolved; every citation supports the specific sentence claim (Tier 3); flag any citation added during revision and re-check it; report recent_5yr_pct and classic count from --reference-year (reporting metric, not a hard threshold).
- Claims: every number in the Abstract, body, tables, figures, and Conclusions matches the numbers ledger with one display precision and rounding rule; every theorem statement matches the locked version; Abstract contains no defensive phrases or placeholder URLs.
- v2.1 gates (report each separately): sentence-length cap (body <=65 words; C1-C4 <=45 words); body defensiveness density (no gap table or caveat list in Method; limitations in one home); motif repetition (core mechanism stated <=5 times); BibTeX brace protection (no lowercased proper names in the .bbl; {Hamilton--Jacobi}, {MPC}; allowlist spelling Nonparameteric); mixed SI units (one format: \mathrm{N\cdot m}, \mathrm{N\cdot m\cdot s}); symbol parity between figures and text (\sigma_k); pdftotext math-italic loss noted and key pages verified on 150-300 dpi PNG with pdffonts; vision_text_audit.md status CLOSED; inherent gaps listed per 08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md (no synthesized missing-state curves).
- Submission package: declarations, GenAI disclosure location (Elsevier: before References; IEEE: in Acknowledgments), blind-review anonymization if required, highlights file separate, reproducibility README.

RULES: Do not edit the manuscript or bib file. Report file:line for every finding. Do not silently fix citation metadata by inventing fields; mark missing metadata for manual verification. Mark checks you could not run as NOT CHECKED with the reason.

DELIVERABLE: reports/final_gate.md with command table (command, mode, exit code, key counts), prioritized fix list (severity, file:line, fix), placeholder and P0 request status, and separate PASS/FAIL recommendations against the Draft-Ready Gate and the Submission-Ready Addendum (section 8).
```

**Prompt Template · Stage 6 Clean Compile Loop (coordinator)**

```text
ROLE: Build coordinator.
TASK: Reach a clean compile after all text and citation fixes are merged. Build from the single main source paper.tex; section fragments are not compiled separately as the final source.
STEPS:
1. Run: pdflatex -interaction=nonstopmode -halt-on-error paper.tex
2. Run: bibtex paper
3. Run: pdflatex -interaction=nonstopmode -halt-on-error paper.tex (twice)
4. Inspect the .log: zero TeX errors, zero undefined references/citations, zero multiply-defined labels; review every overfull hbox larger than 20 pt.
5. Run: python tools/check_tex_hygiene.py paper.tex --strict --mode draft --format both --out reports/hygiene
   For submission readiness also run: python tools/check_tex_hygiene.py paper.tex --strict --mode submit --format both --out reports/hygiene_submit
6. If a figure, table, or citation changed, rerun audit_paper.py (--strict --mode draft; and --mode submit when requested) and verify_citations.py (--strict --reference-year YYYY) as well.
STOP CONDITION: Stop only when all strict commands exit 0 and the compiled PDF has no blank float pages, no orphan floats past Conclusions, and consistent Page X of Y. In submit mode, also confirm zero \datareq, \figplaceholder, and [PLACEHOLDER: remain.
If the page or word budget is exceeded, reduce redundant prose, merge or shrink figures, and move auxiliary tables to the appendix; never delete required evidence or weaken claims to fit.
```

---

## 8. 50 项投稿总门禁清单（Printable Master Gate · v2.1 双模式）

**使用方式**：本清单拆为三层，逐层打勾；不得用 Draft-Ready 通过替代 Submission-Ready。
- **8.1 Draft-Ready Gate（第 1–50 项）**：默认日常门禁。用于“整稿结构完整、可编译、可评审”的草稿冻结；`audit_paper.py` 与 `check_tex_hygiene.py` 在 `--mode draft` 下运行，`\datareq`、`\figplaceholder`、`[PLACEHOLDER:` 记 inventory，不阻断 strict。片段自检仅用 `audit_paper.py --allow-fragment`，不能替代主源门禁。v2.1 增补口径（句长门、正文防御密度、母题重复、BibTeX `{}` 保护、混合 SI 单位、固有缺口）见 §0.6，已并入相应 8.1 条目与 8.2 S19–S24。
- **8.2 Submission-Ready Addendum（S1–S24）**：显式进入投稿准备后追加。`--mode submit` 下残留占位、摘要防御性措辞、仓库占位 URL 与其余严格门禁一并阻断；v2.1 增补 S19–S24。
- **8.3 投稿状态流程（准备 / 整合 / PDF核对 / 批准 / 上传）**：五种状态分开记录；“准备”含完整素材不等于“上传”。

**退出码约定**：`0` = 通过或完成；`1` = 严格门禁失败（存在 fail finding 或 strict 违规）；`2` = 输入/用法错误（文件不存在、无法定位 `.bib`、lexicon 无法解析等）。不加 `--strict` 时审计工具发现问题仍返回 0，因此下表所有审计类命令一律带 `--strict`；表中 `audit_paper.py --strict` 与 `check_tex_hygiene.py --strict` 在 8.1 中默认带 `--mode draft`，在 8.2 中带 `--mode submit`。标注“人工”的条目由领域作者或 Coordinator 签字，任何一项为“否”不得进入对应状态。

### 8.1 Draft-Ready Gate（第 1–50 项，`--mode draft`）

#### A. 选刊、篇幅与投稿合规（1–9）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 1 | 目标期刊与文章类型 | 按 01 §10.1 决策流完成选刊；贡献类型与期刊范围一致；记录首选、次选与拒绝理由 | L2、选刊决策记录 | 人工 |
| 2 | 篇幅在预算内 | 摘要、正文、图表、参考文献合计不超目标刊标准/硬上限（TAC 12/16、Note 6/8；Automatica Brief ≤8；TAES ≤10 免费；TNNLS 10/15、6/9、15/21、3；JGCD Full 10,000–12,000 words；AST 常规约 10–14 印刷页 / 18–26 页稿件） | `estimate_length.py <tex> --journal all`；编译后 PDF 页数 | `estimate_length.py` rc=0；页数人工 |
| 3 | 摘要合规 | 目标 120–220 words（上限 250；JGCD 100–200；TNNLS <250）；四段精炼配比（背景 1–2 句、方法原理/作用/功能 2–5 句、实验与结果 1–2 句、意义 0–1 句）；仅 0–3 个关键数字（0 个合法）；无引文、无未定义缩写、无编号公式、无图表引用；所用数字与主表一致；非防御性（§4.6，draft 为 warn，submit 见 S2） | `audit_paper.py` 摘要指标（含 `abstract_conciseness_and_numbers`）；人工核对 | `audit_paper.py --strict --mode draft` rc=0；人工 |
| 4 | Highlights（Elsevier） | 3–5 条，每条 ≤85 字符（含空格）；独立可编辑文件；`.tex` 中 `\begin{highlights}` 已注释 | `check_highlights.py submission/highlights.txt --strict`；`audit_paper.py` Highlights 门禁 | `check_highlights.py --strict` rc=0；`audit_paper.py --strict` rc=0 |
| 5 | 关键词与 Nomenclature | 关键词/Index Terms 4–7 个（TNNLS 4–5，按字母序）；JGCD Nomenclature 置于 Abstract 与 Introduction 之间、仅符号与 SI 单位、不含缩写、按规定顺序；公式全稿顺序编号 | 正文与模板；人工核对 | 人工 |
| 6 | 模板与模板残留 | 正确文档类与模式（`cas-dc.cls`/`cas-sc.cls`；`IEEEtran.cls` journal mode 等）；`\nocite{*}` 类占位、模板 `\clearpage` 等已删除；`\dblfloatpagefraction` 未被改为极端值；`examples/minimal_ast_cas_dc/main.tex` 模板基线可编译；`\datareq`/`\figplaceholder` 在 draft 仅计 inventory（submit 见 S1） | `check_tex_hygiene.py --mode draft`；人工核对导言区 | `check_tex_hygiene.py --strict --mode draft` rc=0；人工 |
| 7 | 声明齐全 | 按目标刊提供 CRediT、Competing Interests、Funding/Acknowledgements、Data Availability、Ethics（如适用）；EAAI 另需 Graphical Abstract、CRediT、Data Availability；CJA 必需 Data Availability、Competing Interests、Funding | 正文或投稿系统；`journal_checklists_printable.md` | 人工 |
| 8 | 盲审匿名化 | 按当次 Guide for Authors 确认单盲/双盲；双盲时删除作者、单位、致谢、基金号、第一人称自引、PDF 元数据、注释中的姓名 | 匿名稿 PDF 与源码；01 §11.3 清单 | 人工 |
| 9 | GenAI 披露与 AI 使用日志 | 超出基础拼写/语法检查的使用按出版商位置披露（Elsevier：References 之前；IEEE：Acknowledgments 内；AIAA：按说明）；写明系统名与版本、受影响章节、参与程度；`AI_USE_LOG` 完整；未用生成式 AI 生成或改写科学图（作者编写的确定性 Matplotlib/PGFPlots 脚本对真实数据作图合规） | `examples/ai_use_log_template.md`；正文声明段 | 人工 |

#### B. 结构、分节与信息分配（10–19）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 10 | 贡献主线 | 贡献主线表 C1–C4 ↔ 节 ↔ 定理/表/图 双向可追溯；无孤儿贡献、无孤儿证据 | L3 贡献主线表 | 人工 |
| 11 | 章节骨架与预算 | 采用 02 §14 原型 A/B/C；各节词数/页数与图表数量符合 L2；主文词数落在目标刊预算 3,500–15,000（audit general 指标供参考，按目标刊调整） | `audit_paper.py` Section Scorecard；L2 | 人工核对（audit general 指标非 strict 门禁） |
| 12 | 引言字数与结构 | 900–1,400 words（Brief/Note 600–900）；七段 CARS 齐全；缺口与方法、实验一一对应；贡献 2–5 条（严格仅限本文独有，绝不宣称前人框架为本文贡献，落入六大合法类别，客观谨慎、少符号少数字、章节引用可选、**每条单句 ≤45 词**）；P7 有 1–2 句范围与路线图；**P3 ≤220 词且 ≤12 个被引 key（否则按 02 §5.2.1 拆两段或移入 Related Work，并在 `INTRO_LAB_LOG.md` 记录决策）**；全文被引 30–50 篇 `[写作建议]`、近 5 年 ≥45% | L3、`audit_paper.py` Introduction Gate、句长报告、`INTRO_LAB_LOG.md`、`reports/citations.md` | `audit_paper.py --strict` rc=0；人工核 P3/贡献原创归属 |
| 13 | 引言无行间公式与少行内符号 | 0 个 display equation；尽量避免行内数学符号与公式（`intro_inline_math` >3 处触发 warn） | `audit_paper.py`：`intro_display_equations`、`intro_inline_math` | `audit_paper.py --strict` rc=0（行间公式即 fail） |
| 14 | 引言图表约束 | 优先 0 张表（任意表 warn，含 `%`/`\pm` 统计表 fail）；插图最多 1 张且须为示意图、不含后文细节（`>1` 张 fail） | `audit_paper.py`：`intro_tables`、`intro_figures` | `audit_paper.py --strict` rc=0（统计表或 >1 图即 fail） |
| 15 | 引言数值与措辞纪律 | 目标 `\pm` 0、百分数 ≤2（门禁：`\pm` >0 warn、>2 fail；百分数 >6 warn）；头条数字 0–2 个并指向 Results；无超参数、无“first/best”、无贡献复述 | `audit_paper.py` Introduction Gate；人工 | `audit_paper.py --strict` rc=0；人工 |
| 16 | 引用墙 | 单句 <8 个唯一 cite key（8 warn，15 fail）；cites/sentence ≤1.5（general 与 Introduction）；无 20 篇堆叠目录 | `audit_paper.py`：`intro_citation_walls`、`max_cites_per_sentence` | `audit_paper.py --strict` rc=0（≥15 fail）；人工无 ≥8 |
| 17 | 相关工作 | 3–5 主题综合；每主题有主题句、代表工作机制、未解决问题、落点句；概念对比表无实验数值、胜率、排名；缺口只在引言或 §2 之一展开 | 正文 §2；人工 | 人工 |
| 18 | 结论两段式 | 恰好 2 段，目标 200–300 words（audit：180–350 为最佳区间；<180 或 >400 warn；>550 fail）；第 1 段方法 + 定性结论（≤1 个带 CI 数字）；第 2 段根本局限 + 对应未来工作；无新数字、新引文、表、贡献复读、空洞结尾 | `audit_paper.py` Conclusions Gate（`concl_word_count`、`concl_paragraphs`、`concl_numeric`、`concl_em_dash`） | `audit_paper.py --strict` rc=0；人工 |
| 19 | 讨论、附录与跨节重复 | Discussion 至少 2 条具体失效模式（条件 + 现象 + 原因），无新结果/新定理/future-work 长清单；附录每节在正文至少被引用一次；无 >12 词跨节原句重复（high fail）；8 词 shingle 章节对重叠 ≤8% | `audit_paper.py`：`duplicate_phrases`、`seam_alerts`；正文 | `audit_paper.py --strict` rc=0；人工 |

#### C. 数学、定理与理论诚实（20–26）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 20 | 符号台账 | 一符一义；首次使用前定义；无高风险重载（K、N、T、`\gamma`、`\beta`、`\epsilon`、`\delta`、d、p、M、Q、V、t 与 `\tau`、`\pi`）；图表/算法/附录同记号 | L4 符号台账；全文检索 | 人工（03 §1） |
| 21 | 数学排版与单位 | 转置用 `\top`；向量/矩阵粗体一致；维数与空间显式（`\mathbb{R}^n`、`\mathcal{L}_2`）；SI 单位正体 + `~`，**全稿单一 SI 写法 `\mathrm{N\cdot m}` / `\mathrm{N\cdot m\cdot s}`，无 `\mathrm{N\,m}` 无点形式与图内 Unicode `N·m`**；公式是句子成分（后接 `where` 用逗号、句末句号、公式前无冒号）；只编号被引用公式 | 03 附录 A 检索命令；`check_tex_hygiene.py`：`mixed_unit_formats`、`mixed_time_subscripts`；人工抽查 | 人工；报告项清零（low/info 不阻断 `--strict`，§0.6） |
| 22 | 假设完备且最小 | 3–6 条编号假设集中在 Problem Formulation；每条含可检验陈述、工程依据、失效后果、被哪些定理使用；证明中无临时假设；无未用假设 | L4 假设表；03 §2 | 人工 |
| 23 | 定理自包含 | 只含前提、对象、量词、结论；无辩护括号、文献比较、实现旁注；这些内容在紧随其后的 `Remark`；逐点界与一致界区分；高概率界写清随机性与同时性 | 逐条朗读对照 03 §4.1 | 人工 |
| 24 | 证明可核验 | 正文短证明或附录完整证明 + 正文证明思路；极限/期望/求和交换写明条件；收敛与随机逼近条件逐条列；无 clearly/obviously/trivially/standard arguments；无双重 QED | `check_tex_hygiene.py`；人工 03 §7 | `check_tex_hygiene.py --strict` rc=0；人工 |
| 25 | 缺口表与范围声明 | Gap Table 覆盖适用 G1–G14，每项有级别 E/A/V/U、影响与论文表述义务，**存于 `internal_audit/GAP_TABLE_INTERNAL.md`，不进 Method 正文**；L4 保留内部 “Scope of theoretical claims” 段，Method 末尾只写 2–3 句中性 `Scope of analysis` 指针；实验只写 consistent with，不写 validate/prove；**每条 Theorem 通过 03 §4.7 非平凡性三测试（`reports/theorem_nontriviality.md`），恒真命题已降级为 Remark** | `internal_audit/GAP_TABLE_INTERNAL.md`；L4；Method 末尾；`reports/theorem_nontriviality.md` | 人工（03 §4.7、§5） |
| 26 | 无未证明的强声明 | 全文检索 Lyapunov、closed-loop stability、guaranteed convergence、guaranteed safety、optimal，每处均有对应定理与条件；未证时改为经验表述 | 全文检索；03 §5.5；04 §3.4 | 人工 |

#### D. 实验、统计、计算与复现（27–38）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 27 | 实验协议披露 | 仿真器与版本、物理模型、步长、时域、初始条件分布、对手、传感器、观测/动作/奖励、终止条件、软件版本、硬件、训练与评估协议齐全 | 实验设置节与附录；L1 | 人工 |
| 28 | 预算匹配与截断披露 | 交互步数、查询次数、PPO 更新、Q 更新、墙钟分别报告；训练与部署预算分开；截断基线用 `\approx ...` 标记并在脚注说明；调参预算匹配；网络规模差异披露 | 主表表注；训练配置表 | 人工 |
| 29 | 种子与统计功效 | 报告种子数 n、种子列表或生成规则、种子级聚合；5–10 个种子写明功效限制；评估回合不当训练重复；冻结策略分析采用回合级 bootstrap | 实验设置节；统计脚本；L1 | 人工 |
| 30 | 主结果不确定性 | 每个主指标 `mean ± 95% CI` + n + 区间方法；无点估计单独出现；报告 SD 或 IQR（`iqr.q1/q3/iqr_width`）；零方差比较 `welch_t=null` 标为未定义；标量汇总值不进种子数组；表格数值由统计脚本生成 | `stats_check.py --scores-json results/seed_scores.json --clip 0,100 --resamples 10000 --seed 0`（配对时加 `--paired`）；主表 | `stats_check.py` rc=0；人工 |
| 31 | 分布性指标 | 至少一项 IQM、最优性差距、性能剖面、改进概率；分层 bootstrap 95% CI；写明运行数与分层；与均值/中位数一致 | 主表、分布图或附录（04 §2.3） | 人工 |
| 32 | 假设检验规范 | 报告检验名称、统计量、自由度、p 值、效应量、差值 CI；多重比较采用 Holm/Bonferroni 或明确 FDR；无“接近显著” | 正文与统计表（04 §2.4） | 人工 |
| 33 | CI 重叠措辞 | 按 04 §2.6：CI 重叠且差值 CI 含 0 时写“当前样本量不足以分辨差异”；不写等价、无差异、显著优于、趋势；报告差值 CI 或预定义检验 | 正文相关段落；逐句核对 | 人工 |
| 34 | 有界指标裁剪透明 | 区间在未裁剪尺度计算；显示裁剪在表注写明；同时给出原始上下界；边界 0/100 情况说明 | 主表表注；图注 | 人工 |
| 35 | 消融受控 | 单因素变化；匹配交互步数、查询比例、更新次数、网络规模；阈值在独立校准集重新校准；报告全部变体；冻结诊断与重训消融区分 | 消融表；配置表（04 §3.1） | 人工 |
| 36 | 案例研究边界 | 预定义选择规则；标注种子与回合；不同面板来自不同回合时逐一标注；同时展示失败案例或说明；使用 illustrates / is consistent with / shows one possible behavior；不作统计或因果证据 | 案例图、图注与正文（04 §3.3） | 人工 |
| 37 | 计算与查询核算 | 明确区分查询减少与计算减少；报告训练/推理墙钟、GPU 小时、FLOPs、延迟 p50/p95/p99、硬件；未测嵌入式硬件不写 onboard real-time；给出 Amdahl 上限或可加速部分占比 | 计算表、附录；04 §4.1.4 审查表 | 人工 |
| 38 | 数值一致性 | 摘要、正文、表、图、结论同源同精度；百分点差按原始值精确计算（如 `57.83 - 5.42 = 52.41`）；无“约 52”与 `52.41` 并存 | `numbers.json`；逐页比对 | 人工 + 脚本 |

#### E. 图表与浮动体（39–43）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 39 | 表格规范 | `booktabs` 三线表，无竖线与 `\hline`；单位在表头；小数位对齐；缺失值 `--`/`n/a`/`\dagger` 语义化并解释（不用 `---`）；加粗仅用于有统计依据的差异并在表注说明；多面板 `table*` 表体印 `Panel A/B`；分母、工作负载、证据来源列齐全；二值率与分母粒度相容；**主结果表含控制代价列（`Saturation / Effort`，均值 ± 离散度），或正文引用处显式 `(not tabulated; see Section 4.2)`**；列数不宜超过 8；表注自包含（CI 方法、种子数、裁剪、截断） | 表格源文件；04 §5.1、§5.1.7 | 人工；v2.1 第 29 项 |
| 40 | 图件制作（双模式） | Draft-Ready：每图 4 参数 `\figplaceholder` 完整规格（ID、栏宽、面板、坐标轴+单位、曲线/误差带、Okabe-Ito、数据 ID）+ 自包含图注 + 正文 `\ref`。Submit（S4）：真实矢量 PDF/EPS；1000/500/300 dpi；90/140/190 mm 精确 MediaBox；`tight=False`；`pdffonts` 全嵌入；最终字号 ≥7 pt；线宽 0.5–1.0 pt；Okabe-Ito；误差带含义入图注；脚本可重生成；无生成式 AI 生成或改写图件。**v2.1 视觉-文本七检（04 §5.7）：图上可见尖峰/跳变有解释；p50 轴无摊销均值；图内符号与正文一致（`\sigma_k`）；SI 单位统一；二值脉冲未静默降采样或已警告；缺失受约束状态（$h_k$）未合成；`pdftotext` 假象不作缺陷** | 正文 `\figplaceholder`；图件源文件与脚本；`examples/pub_style_matplotlib.py`；`reports/vision_text_audit.md`；04 §5.5–§5.7 | 人工；`--mode submit` 见 S4、S23、S24 |
| 41 | 图表编号与图注 | 每个图/表正文至少引用一次；编号按首次引用顺序；图注 2–4 句自包含；`(a) Label` 无多余逗号；不同回合的面板分别标注；`Fig.~`/`Figure~` 一致 | `check_tex_hygiene.py`；逐图核对 | `check_tex_hygiene.py --strict` rc=0；人工 |
| 42 | 浮动体布局 | `[tbp]`；`figure*` 宽度 0.9`\textwidth`；`\dblfloatpagefraction` 0.95、`\floatpagefraction` 0.90；无近空白浮动页、无尾部堆积、无编号乱序、无越过 Conclusions 的孤儿图 | `check_tex_hygiene.py` PDF Page Scan；逐页 PDF 检查 | `check_tex_hygiene.py --strict` rc=0；人工 |
| 43 | 编译与日志健康 | 干净重编（pdflatex → bibtex → pdflatex ×2 或 latexmk）；0 TeX 错误、0 未定义 ref/cite、0 multiply defined；overfull hbox >20pt 逐项处理；`Page X of Y` 一致 | `check_tex_hygiene.py` Build Log Summary；`.log`；PDF | `check_tex_hygiene.py --strict` rc=0；人工 |

#### F. 引用、主张支持与复现包（44–46）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 44 | 引用与 BibTeX 完整性 | 未定义引用 0、重复 bib key 0、未使用条目已清理、必需字段齐全、近重复标题已复核；DOI 至少完成程序抽检（默认最多 20 个）；`--reference-year <YYYY>` 报告 `recent_5yr_count`/`recent_5yr_pct` 与经典文献计数（报告指标）；**v2.1：专名用 `{}` 保护，`.bbl` 无 `Hamilton-jacobi`/`mpc` 等被 `change.case$` 改坏的大小写，`unprotected_title_case` 为 0；`missing_field` 无 high（`wie2008space` 补 publisher、`henderson2018deep` 补 pages，以出版社页为准）；`Nonparameteric` 为已发表拼写列入 allowlist；cited/`.bbl`/`.bib` 计数分列（被引 30–50 篇目标）** | `verify_citations.py <tex> --strict --reference-year <YYYY> --check-crossref --format both --out reports/citations`；`reports/citations.md`（`unprotected_title_case` low、`missing_field` high）；`.bbl` 检索 | `verify_citations.py --strict --check-crossref --reference-year <YYYY>` rc=0；人工读 `unprotected_title_case` |
| 45 | 主张支持核验（第三层） | 逐条读摘要或全文确认每条引文支持对应句子的主张；无凑数引用；无纯幻觉、DOI 与文章错配、拼接条目；修订中新增或改写的引用已重新核验 | `reports/citations.*`；`reports/citation_audit.md`；原文核对 | 人工（编辑标准 §4） |
| 46 | 复现包 | 仓库/匿名链接、许可证、提交哈希、依赖与环境版本、硬件、种子列表与确定性设置、超参数全表与搜索范围、一键训练/评估/统计/绘图命令、原始与处理后结果、统计与绘图脚本、评估协议、计算核算；README 8 项齐全 | 仓库 README；04 §4.2 清单 | 人工 |

#### G. 语言风格、AI 指纹与最终门禁（47–50）

| # | 检查项 | 通过标准 | 证据 / 命令 | 退出码 / 方式 |
|---:|---|---|---|---|
| 47 | 自动审计总门禁 | `audit_paper.py --strict` 通过；总 AI 指纹分 <45（≥45 fail，≥27 warn）；无分节 >70；无 high/critical finding；**v2.1：`*_sentence_length` 无 `fail`（Abstract/Intro/Conclusions 最长句 ≤80 词；>65 为 warn）；`body_defensiveness` <8；`recurring_motifs` 清零或有书面理由；warn/low/info 项按 §0.6 读报告并记入 `final_gate.md`** | `audit_paper.py <tex> --strict --format both --out reports/audit`；加载 `tools/ai_lexicon.json`；§0.6 | `audit_paper.py --strict` rc=0；人工 |
| 48 | 词汇层与结构家族 1–6 | 超额风格词在 Abstract/Intro/Conclusions 清零；成对 `---` 0（前三节 `---` 0，全篇 ≤4）；否定平行/伪强调句前三节 0、全篇 ≤1；防御声明与嵌套括号 0；high/medium 隐喻前三节 0；每句 ≤1 情态词；连续 3 段不同收束；三元组不堆叠；**v2.1：`body_defensiveness` <8 且逐条有理由；人工：Method 正文无 Gap Table/caveat 清单；同一局限只在一处；摘要/正文的实测代价配对句不计防御** | `audit_paper.py` Prioritized Hit List 与 Section Scorecard（`body_defensiveness`）；人工 05 §2；§0.6 | `audit_paper.py --strict` rc=0；人工 |
| 49 | 结构家族 7–8 与格式卫生 | 章节对 8 词 shingle 重叠 ≤8%、无 >12 词跨节原句；相邻章节 `---`/`\emph{}` 密度差 ≤2.0/千词；`\emph{}` 密度符合阈值；80–100 列统一折行、无 >1,000 字符巨段；0 中文注释、0 编辑注释（`% <--`/TODO/FIXME）、无孤立字符行、无 Unicode 破折号；`Fig.~/Figure~` 一致；**v2.1：`recurring_motifs` 清零或有理由（4 词短语跨 ≥4 节）；`*_sentence_length` 无 fail；贡献句 ≤45 词（人工）** | `audit_paper.py --strict`：`seam_alerts`、`duplicate_phrases`、`cjk_comments`、`editing_comments`、`recurring_motifs`、`*_sentence_length`；人工 | `audit_paper.py --strict` rc=0；人工 |
| 50 | 人工终读与签署 | 出声通读全文；每个结论能回答“证据是哪张表/哪条定理/边界写在哪”；按 25 条红旗速查模拟审稿人；术语表与时态一致；本清单 50 项 + §8.2 S1–S24 逐项打勾；投稿状态按 §8.3 记录；最后一次修改后重跑全部严格命令并归档退出码；**v2.1：`reports/vision_text_audit.md` 已闭合；`08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md` 逐条有处置；读报告确认 warn/low/info 项清零或有理由（§0.6）** | 本表签署栏；`examples/reviewer_red_flags_quickcard.md`；`reports/final_gate.md` | 人工签核 |

### 8.2 Submission-Ready Addendum（S1–S24，`--mode submit`）

进入投稿准备（对应 8.3 的“PDF核对→批准”）时，在 8.1 已通过的基础上逐项完成。任一项未过，投稿状态不得进入“批准”或“上传”。

| ID | 检查项（对应 8.1 项） | 通过标准 | 证据 / 命令 |
|---|---|---|---|
| S1 | 占位清零（6、17、19、40） | 0 个 `\datareq`、`\figplaceholder`、`[PLACEHOLDER:`；全部替换为真实数值/图件；`EXPERIMENT_DATA_REQUESTS.md` 不再有 OPEN 的 P0 | `check_tex_hygiene.py <tex> --strict --mode submit --format both --out reports/hygiene_submit` rc=0 |
| S2 | 摘要精炼与非防御（3） | 无 `leaving ... open`、`unmeasured`、`no ... claimed`、仓库占位 URL 与防御性括号；四段精炼配比（背景 1–2 句、方法 2–5 句、结果 1–2 句、意义 0–1 句）；仅 0–3 个关键数字且与主表一致 | `audit_paper.py <tex> --strict --mode submit --format both --out reports/audit_submit` rc=0；人工 |
| S3 | 数据请求关闭（16、27–38） | 所有 P0 为 `DONE` 或 `DECLINED-WITH-LIMITATION`；后者已下调正文措辞并在 Limitations 写明范围；P1 未补者已在 Discussion/Limitation 交代 | `EXPERIMENT_DATA_REQUESTS.md` 最终状态表；正文对照 |
| S4 | 真实图件导出核验（40） | 全部图件由脚本从真实数据生成；矢量 PDF/EPS；MediaBox 等于目标宽度（190 mm ≈ 538.58 pt）；`tight=False` 或 `bbox_inches=None`；1000/500/300 dpi；`pdffonts` 全部嵌入；最终印刷字号 ≥7 pt；Windows `ft2font` 处理已记录 | `pdfinfo`、`pdffonts`、`figures/` 脚本与哈希；04 §5.5.2 |
| S5 | 表完整性与口径（39） | 多面板 `table*` 表体印 `Panel A/B`；分母、工作负载、证据来源列齐全；缺失值用 `--`/`n/a`/`\dagger` 而非 `---`；正文提到的指标均在表中出现；二值率与分母粒度相容 | 表源文件、表注；04 §5.1.6–§5.1.7 |
| S6 | 数字单一来源与舍入（30、38） | `numbers.json` 为最终版（从原始日志复算）；统计产物与图件产物在 `mean`/CI/`n` 上至少四位小数一致；L5 声明的显示位数与舍入规则全稿统一；无 `[proposed metric]` 与 `[proposed metric]5` 并存 | `numbers.json`；同源比对报告；人工抽查 |
| S7 | 统计方法定稿（30–34） | `stats_check.py` v2 最终运行；`--paired` 仅用于已核实索引对齐且等长的种子并记录 Holm 族；零方差 `welch_t=null` 未作显著性解读；标量汇总值未入种子数组（标 `n/a` 或复用主实验种子）；裁剪区间原始上下界已写 | `reports/stats_audit.md`；统计 JSON；主表表注 |
| S8 | 引文元数据与近期分布（44） | 未定义引用 0、重复 key 0、high issues 0；`--reference-year` 的 `recent_5yr_pct` 与经典文献计数已核对；所有条目元数据经出版社页/DOI 核验；无 `UNVERIFIED`；BibTeX `.blg` 的缺页/缺出版社提示已解决或说明 | `verify_citations.py <tex> --strict --check-crossref --reference-year <YYYY> --format both --out reports/citations` rc=0；`.blg` |
| S9 | 第三层主张支持（45） | 每条引文已读摘要/全文确认支持对应句；审阅修订中新增或改写的引用已复核；无凑数引用与错配 DOI | `reports/citation_audit.md`；原文核对；人工签字 |
| S10 | Highlights 独立文件（4） | Elsevier：3–5 条、每条 ≤85 字符；独立文件；`.tex` 中 `\begin{highlights}` 已注释；非 Elsevier 目标刊跳过 | `check_highlights.py submission/highlights.txt --strict` rc=0 |
| S11 | 作者信息、声明与 AI 披露（7、9） | 作者顺序/姓名/单位/通讯邮箱齐备；CRediT、Competing Interests、Funding、Data Availability、Ethics（如适用）；GenAI 披露在出版商指定位置（Elsevier：References 前；IEEE：Acknowledgments）；AI 使用日志完整；说明确定性绘图脚本与生成式图像的区别 | 正文/Endmatter；`examples/ai_use_log_template.md`；作者核准 |
| S12 | 盲审与元数据（8） | 按当次 Guide 确认单/双盲；双盲时删除作者、单位、致谢、基金号、第一人称自引、PDF 元数据与注释中姓名 | 匿名稿源码、`pdfinfo` 元数据；01 §11.3 |
| S13 | 模板与干净编译基线（6、43） | 唯一主源 `paper.tex`；干净重编（清辅助文件）0 TeX 错误、0 未定义 ref/cite、0 multiply defined；overfull >20 pt 已处理；显式 A4 或目标纸幅；`examples/minimal_ast_cas_dc/main.tex` 作为模板回归可编译 | 编译日志；`final_exit_codes.txt`；模板回归记录 |
| S14 | 最终 PDF 版式（41–43） | 无空白/近空白浮动页、尾部堆积、编号乱序、越过 Conclusions 的孤儿图；`Page X of Y` 正确；图注表格与正文引用一致；双栏宽度正确 | 逐页 PDF 检查；`check_tex_hygiene.py --mode submit` PDF Page Scan |
| S15 | 篇幅与当期刊规（1、2、5） | 当次 Guide for Authors 已带日期、网址与核验人复核；页数/字数在预算内；关键词/Nomenclature 完整；格式与模板匹配 | L2 复核记录；`estimate_length.py --journal all`；编译页数 |
| S16 | 复现包（46） | 仓库/匿名链接与许可证、提交哈希、依赖与环境版本、硬件、种子与确定性、超参数全表与搜索范围、一键训练/评估/统计/绘图命令、原始与处理后结果、统计与绘图脚本、README 8 项 | 仓库 README；04 §4.2 清单 |
| S17 | 作者终审与签核（50） | 出声通读；每个结论可回答“证据是哪张表/哪条定理/边界写在哪”；50 项 + S1–S24 逐项打勾并签字；最后一次修改后重跑全部严格命令并归档退出码 | 本表签署栏；`reports/final_gate.md`；退出码记录 |
| S18 | 投稿包与状态（9、46） | 投稿系统所需文件齐全：正文 PDF、`.tex` 源、`.bib`、图件、独立 Highlights、Cover Letter、声明、Graphical Abstract（EAAI）、数据可用性；投稿状态记录到 `submission/status.md` | 投稿包清单；`journal_checklists_printable.md`；8.3 状态表 |
| S19 | 句长门与贡献句上限（12、48、49） | Abstract / Introduction / Conclusions 最长单句 ≤80 词（`*_sentence_length` 无 `fail`；>65 词为 warn，目标清零）；正文其余节 ≤65 词（人工）；C1–C4 每条单句 ≤45 词；P3 ≤220 词且 ≤12 被引 key，否则拆分/移入 Related Work 且 `INTRO_LAB_LOG.md` 有决策记录；长句已拆为一句一义，未删证据 | `audit_paper.py --strict --mode submit`：`*_sentence_length`；人工清单（正文/贡献句/P3）；`INTRO_LAB_LOG.md` |
| S20 | 正文防御密度与单一归属（25、48） | `body_defensiveness` <8（工具 warn 阈值；报告 10 词、排除 Abstract/Appendix/Conclusions 与 Limitations 小节及占位参数体）；人工：Method 正文无 Gap Table/caveat 清单，`internal_audit/GAP_TABLE_INTERNAL.md` 未进入正文；Method 末尾为 2–3 句 `Scope of analysis`；同一局限只在 Limitations/Conclusions 一处；实测代价配对句保留 | `audit_paper.py --strict --mode submit`：`body_defensiveness`；正文人工核对；`internal_audit/GAP_TABLE_INTERNAL.md` |
| S21 | 母题重复（48、49） | `recurring_motifs` 为 0 或逐条书面理由；核心机制说明（如 “K=[ensemble size] ensemble every tick / only QP skipped”）全稿 ≤5 次；摘要与引言未各写两遍；重复处已改指针或删除 | `audit_paper.py`：`recurring_motifs`（≥4 个非附录章节的 4 词短语）；人工逐节计数 |
| S22 | BibTeX `{}` 保护与条目元数据（44） | `.bbl` 中 `Hamilton-jacobi`、`mpc` 等大小写被改坏为 0（源 `.bib` 专名写 `{Hamilton--Jacobi}`、`{MPC}` 等）；`unprotected_title_case` 为 0；`missing_field` 无 high（`@book` publisher、`@inproceedings` pages 齐全；`wie2008space`、`henderson2018deep` 以出版社页为准补齐，不编造）；`Nonparameteric` 按已发表拼写保留并列入 allowlist；cited/`.bbl`/`.bib` 计数分列、被引 30–50 篇 `[写作建议]`、近 5 年 ≥45% | `verify_citations.py --strict --check-crossref --reference-year <YYYY>` rc=0；`reports/citations.md` 中 `unprotected_title_case`、`missing_field`；`.bbl`/`.bib` 检索 |
| S23 | 混合 SI 单位与符号一致（21、40） | `mixed_unit_formats` 为 0：文本/表/图统一 `\mathrm{N\cdot m}`、`\mathrm{N\cdot m\cdot s}`（带点），`\mathrm{N\,m}`、`\mathrm{N\,m\,s}`、图内 `N·m` 清零；`mixed_time_subscripts` 为 0：图内标签与正文符号逐字一致（`\sigma_k` 非 `\sigma_t`；Fig. 3 纵轴已统一）；两项均为 low/info 不阻断 `--strict`，必须读报告清零 | `check_tex_hygiene.py --strict --mode submit`：`mixed_unit_formats`、`mixed_time_subscripts`；渲染 PNG；`locks/L4_notation_theorems.md` |
| S24 | 真实数据来源与固有缺口（25、36、40） | 所有图件/数值来自真实日志或已运行实验；缺失受约束状态（如 $h_k$ 无逐拍序列、限值仅在元数据）如实写 Limitation 或 `\datareq`，不合成曲线；`08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md` 逐条处置（可补实验已补 / 只能 Limitation 已写 / 回复信处理）；无未解释的图上尖峰或超正文峰值数值；二值脉冲图已重绘或加降采样警告；`reports/vision_text_audit.md` 状态 CLOSED | `reports/vision_text_audit.md`；`08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md`；`EXPERIMENT_DATA_REQUESTS.md`；原始日志核对 |

### 8.3 投稿状态流程（准备 / 整合 / PDF核对 / 批准 / 上传）

五种状态必须分开记录，禁止把“素材就绪”写成“已上传”。建议在 `submission/status.md` 中为每个状态记录完成日期、执行命令与退出码、责任人与下一步阻塞。

| 状态 | 进入条件 | 必须通过 / 产出 | 责任角色 | 禁止与常见误区 |
|---|---|---|---|---|
| 1 准备 | 研究材料、代码、日志、定理草稿、文献清单到手 | 8.1 Draft-Ready Gate（第 1–50 项）在草稿上通过；`EVIDENCE_INVENTORY.md`、`numbers.json`、`locks/L2–L5`、`EXPERIMENT_DATA_REQUESTS.md`；`reports/audit` 与 `stats_audit` 已出 | 领域作者 + Coordinator | 把占位稿称为“可提交”；把示例/试用数据写成实测；跳过 04 §1.4 数据缺口扫描 |
| 2 整合 | 分节稿、表、图/图位规格齐备；结果冻结 | 唯一主源 `paper.tex`；分节副本与其同步（标签、数字、术语一致）；合并按 L2 顺序；`audit_paper.py --strict --mode draft`、`check_tex_hygiene.py --strict --mode draft`、`verify_citations.py --strict --reference-year <YYYY>` 退出码 0；`INTRO_LAB_LOG.md` 与标题评分归档 | Coordinator + Style Unifier（单一写者） | 分节版与展开版漂移；片段 `--allow-fragment` 结果当作整稿通过；使用非主源编译 |
| 3 PDF核对 | 整合稿冻结；投稿模式切换前 | 从清理辅助文件后干净重编；0 错误/0 未定义；逐页核对空白浮动页、孤儿图、编号与 `Page X of Y`；按 S4/S5/S6/S7 核对图件 MediaBox/`pdffonts`/dpi/字号、表面板/分母列、数字同源与舍入；`check_tex_hygiene.py --strict --mode submit` 与 `audit_paper.py --strict --mode submit` 退出码 0 | Coordinator + Stats/Figure Auditor | 只看 `.tex` 不看最终 PDF；把 `tight` 裁边后的 MediaBox 当作目标宽度；忽略 0.80 倍插入后的字号缩小 |
| 4 批准 | 状态 3 完成；作者信息与声明可填 | 作者填写姓名/单位/通讯/CRediT/Competing Interests/Funding/Data Availability/GenAI 与 AI 日志；逐条完成 S1–S24；作者签核原创性、一稿一投、数据真实性；签署栏完整 | 全体作者 + 通信作者 | 占位未替换、P0 数据请求未关闭、来源未核验即签字；把“模板已填”当作“作者已批准” |
| 5 上传 | 状态 4 签核完成；目标刊投稿系统开放 | 按 `journal_checklists_printable.md` 上传正文 PDF、源文件、`.bib`、图件、独立 Highlights、Cover Letter、Graphical Abstract（如需）、声明；记录稿件号、提交时间与回执；上传后存档版本哈希 | 通信作者 | 素材已就绪但未实际提交却标“已上传”；上传后继续改稿未同步版本记录 |

### 签署栏

| 角色 | 姓名 / 智能体 ID | 日期 | 已完成最高状态（准备 / 整合 / PDF核对 / 批准 / 上传） | 结论（通过 / 有条件通过 / 不通过） |
|---|---|---|---|---|
| 领域作者（科学内容与引用负责） |  |  |  |  |
| Coordinator（合并与门禁负责） |  |  |  |  |
| Style Unifier（语域统一负责） |  |  |  |  |
| 通信作者（投稿包与披露负责） |  |  |  |  |

---

## 9. 常见阻塞与回退

| 现象 | 处理 | 回退到 |
|---|---|---|
| Stage 0 发现关键数字缺失或互相矛盾 | 停止起草；锁定唯一数据源或补做实验；未测项写入 Limitations | Stage 0 |
| 选刊后发现贡献类型与期刊范围不符 | 按 01 §10.4 区分拒稿原因；换刊重设 L2 与原型，不“格式伪装” | Stage 1 |
| 起草时发现新符号或符号冲突 | 停止该节；向 Coordinator 申请更新 L4；重派受影响小节 | Stage 2 |
| 结果变更导致摘要/引言/结论数字不一致 | 更新 L1 与所有引用该数字的文本；重跑数值一致性检查 | Stage 0/3 |
| 50 项清单中第 13–15 项（引言禁入）失败 | 删除公式/数值表/超参数，把内容移到 Problem/Method/Results；保留纯概念表并确认无数值 | Stage 3/5 |
| CI 重叠但正文写了“显著优于/等价” | 按 04 §2.6 重写为差值 CI + 检验结论；必要时补配对检验或 bootstrap | Stage 4 |
| 页数或字数超限 | 压缩重复叙述、合并/缩小图、把辅助表移入附录；不得删除必要证据或弱化声明；重跑 `audit_paper.py`（接缝与重复句可能变化） | Stage 5/6 |
| `audit_paper.py --strict` 反复失败 | 按 Prioritized Hit List 逐条修复；若为误报，核对 `ai_lexicon.json` 的 `false_positive_exclusions` 并在修改日志说明，不改脚本绕过门禁 | Stage 5 |
| `check_tex_hygiene.py` 报告空白浮动页或孤儿图 | 按 04 §5.3 的四个陷阱处理：恢复 `\dblfloatpagefraction=0.95`、用 `[tbp]`、图块靠近首次引用、必要时用 `\FloatBarrier` | Stage 6 |
| 引用 DOI 在线核验失败 | 人工打开 DOI 或出版社页面确认；若为错误条目，回原文修正或删除；不得用 AI 补元数据 | Stage 6 |
| 无法提取 PDF 页面文本 | 安装 Poppler（`pdfinfo`/`pdftotext`）或人工逐页检查空白浮动页、孤儿图与页码 | Stage 6 |
| `check_tex_hygiene.py --mode submit` 报告残留 `\datareq`/`\figplaceholder`/`[PLACEHOLDER:` | 用真实数据或真实图件替换；若数据无法获得且属 P0，降级主张并在 Limitations 写明；`EXPERIMENT_DATA_REQUESTS.md` 记 `DECLINED-WITH-LIMITATION`；不得删宏掩盖 | Stage 4/6 |
| `audit_paper.py` 报 `source_coverage` gate=fail 或审查 0 词、0 节 | 确认是否把分节片段当作整稿审计；片段自检加 `--allow-fragment`（仅 `audit_paper.py`），合并后必须对唯一主源 `paper.tex` 不加该参数重跑 | Stage 3/5 |
| `stats_check.py` 对 JSON 标量退出非零（如 OOD nominal 的舍入标量） | 不把标量包成单元素列表；名义行复用主实验种子数组，或标 `n/a` 并在表注说明是单值/名义配置 | Stage 4 |
| `welch_t` 与 `welch_df` 输出 `null` | 常数数组零方差，统计量未定义；正文与表注写 “not defined (zero variance)” 或 `--`，不作显著性解读 | Stage 4 |
| `--paired` 报错或配对可疑 | 检查各方法是否等长 `n>=2` 且索引对齐同一种子顺序；配对来源未核实则改用独立 Welch 检验并写明探索性 | Stage 4 |
| 摘要被 `audit_paper.py --mode submit` 判为防御性/含仓库占位 | 按 §4.6 改写为正向陈述；局限移到 Discussion/Conclusions；仓库与数据可用性写 Endmatter | Stage 3/5 |
| 导出 PDF 实际宽度小于目标（如标称 190 mm 实测 154.68 mm） | 关闭自动紧裁边：`pub_style_matplotlib.py` `tight=False` 或 `savefig(..., bbox_inches=None)`；重新导出并用 `pdfinfo` 核对 MediaBox 与 90/140/190 mm 对应值 | Stage 4/6 |
| Windows 首次 `import matplotlib.pyplot` 报 `DLL load failed ... ft2font` | 未激活 Anaconda 环境或 DLL 路径缺失；激活环境，或在导入 pyplot 前将 `sys.prefix\Library\bin` 加入 PATH / `os.add_dll_directory`，并记入复现说明 | Stage 4 |
| 表缺 `Panel A/B`、分母/工作负载/证据来源列，或成功率出现 `66.233%` 这类非 0.5 个百分点整数倍 | 在 `table*` 表体印面板名并补列；二值成功率按 `100/N` 粒度核对，追问判据是等权二值、加权还是连续分数，给分子/分母定义 | Stage 4 |
| 同一数值出现 `[proposed metric]` 与 `[proposed metric]5`，或统计/图件产物四位小数不一致 | 以同一高精度产物重新导出；在 L5 固定显示位数与舍入规则（取偶或四舍五入），比对至少四位小数 | Stage 4 |
| `verify_citations.py` 缺页/缺出版社告警或 `.blg` 元数据缺失 | 查出版社页面或 DOI 记录补齐；无法核实则删除该条目或换有来源文献；不得编造字段 | Stage 6 |
| 句长门 fail（Abstract/Intro/Conclusions 单句 >80 词）或人工发现 >65 词长句 / C1–C4 >45 词贡献句（如 88–97 词含 6 个前提的定理复述句） | `*_sentence_length` 报告给出行号、词数与前 12 词；按一句一义拆分：贡献句只留 what/how/difference/section pointer，定理前提移回 Theorem；拆后复核与摘要/结论 >8 词重复；正文其余节与贡献句工具不自动判，人工逐句核对并记入 `final_gate.md` | Stage 3/5 |
| 正文防御密度高（§3/§4 多处 `without claiming`/`unmeasured`/`for completeness`；Method 出现 Gap Table） | 执行审计–写作解耦：Gap Table 移入 `internal_audit/GAP_TABLE_INTERNAL.md`，正文只留 2–3 句 `Scope of analysis`；把已测代价改写为同句配对取舍，把未测项收进 Limitations/Conclusions 一处；重派该节并只给写作者 `ALLOWED_CLAIMS.md` | Stage 2/3/5 |
| 母题重复（如同一机制句在摘要与引言各两遍、全稿 8–9 次） | 保留方法节一处完整说明；摘要一句、引言贡献一句；其余改指针或删；复核跨节重复句 | Stage 3/5 |
| 图上有未解释尖峰/跳变，或图中数值超过正文引用的峰值（如 35 s 处 [peak value] N·m > 阵风窗 [window peak] N·m） | 先跑 §5.5 机制预写（`mechanism_notes.md`）；图上标注或正文/图注解释该瞬态；把正文峰值限定到阴影窗内；必要时请求对应日志 | Stage 4 |
| 图中 p50 行画了摊销均值（[amortized mean]），或触发脉冲图被 4:1 静默降采样 | 改标签为 amortized mean 并给全拍中位数（[all-tick median]），或另列一行；脉冲图用 max-pooled/事件计数分箱重绘或加“事件间隔不可读”警告；写明分母（40.3% vs [trigger rate]） | Stage 4 |
| 图内符号/单位与正文不一致（`\sigma_t` vs `\sigma_k`；`\mathrm{N\,m}` vs `\mathrm{N\cdot m}`） | 以 L4 符号表与 L5 单位写法为唯一口径重导图与全稿替换；重渲染 PNG 复核 | Stage 2/4/6 |
| `pdftotext` 抽出 “Student-r” 或缺 `t`、`00.00 ± 0.00`，怀疑渲染缺字 | 这是数学斜体在文本层的丢失，不是版面缺陷；用 `pdftoppm -png`（150–300 dpi）目视 + `pdffonts` 核对；不得据此改公式或改字体掩盖 | Stage 6 |
| `.bbl` 出现 `Hamilton-jacobi`、`mpc` 小写，或 BibTeX 元数据待补 | 在 `refs.bib` 用 `{Hamilton--Jacobi}`、`{MPC}` 保护大小写后重编；补 publisher/pages 以出版社页为准；`Nonparameteric` 是已发表拼写，列入 allowlist 不改 | Stage 6 |
| 全稿混用 `\mathrm{N\cdot m}` 与 `\mathrm{N\,m}`、`\mathrm{N\cdot m\cdot s}` 与 `\mathrm{N\,m\,s}` | 统一为带点写法；图内用 mathtext 同字形；`grep`/检查脚本复核，链接表注与摘要 | Stage 6 |
| 反直觉 delta 需解释但无数据（如触发更少却成功率更高、Frozen 与 Always 几乎相等） | 不得写因果句；写描述性比较 + `[HYPOTHESIS]` 级候选（如需），并登记 2×2 析因消融/日志 `\datareq{REQ-XX}`；数据补齐前保持 “consistent with” | Stage 4 |
| 缺失受约束状态曲线（如角动量 $h_k$ 无逐拍日志），或只有元数据限值 | 不合成曲线；图注/正文写明 “bounded by the model constraint, but no per-tick series is available”；需要时 `\datareq`；列入 `08_INHERENT_GAPS_AND_REVIEW_PLAYBOOK.md` | Stage 4 |
| 主表无控制代价列而正文引用饱和/effort/内存 | 在主结果表加 `Saturation / Effort` 列（均值 ± 离散度），或正文引用处写 `(not tabulated; see Section 4.2)` | Stage 4 |
| `--strict` 退出码 0，但报告仍有 `body_defensiveness` ≥8、`recurring_motifs` 非零、`mixed_unit_formats`/`mixed_time_subscripts` 非零或 `unprotected_title_case` 未清 | 这些是 warn/low/info，不改变退出码（§0.6）；必须读 `reports/*.md`/`.json` 逐项清零，或在 `final_gate.md` 写明书面理由；不得以 rc=0 宣告干净 | Stage 5/6 |
