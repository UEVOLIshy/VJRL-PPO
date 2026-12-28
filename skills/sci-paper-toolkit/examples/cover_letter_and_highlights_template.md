# 投稿辅助模板：Cover Letter、Highlights 与 GenAI 声明模板（v2.0）

本文件为 `SCI_Paper_Toolkit` 附带的实用投稿附件模板，依据 *Elsevier / IEEE / AIAA* 官方规范整理（详见 `01_JOURNAL_STANDARDS_MATRIX.md`）。

> **v2.0 铁律：模板中不再预填任何作者声明。** 所有“原创、未一稿多投、全体作者已审阅同意、无利益冲突、会议扩展比例”等句子均写成 **`[CONFIRM: ...]` 条件性断言**。**智能体不得替作者假设或编造任何 sign-off**；只有当通讯作者/全体作者逐项确认后，才把 `[CONFIRM: ...]` 替换为正式陈述并保留确认记录（邮件/批注/签字）。未确认前，保持 `[CONFIRM: ...]` 原样或删除该句。

---

## 1. Cover Letter 模板（防 Desk Reject 标准结构）

> 要点：称呼具体到 Editor-in-Chief；3–4 段、不超过 1 页；明确说明“为何契合本刊近期读者群”、“与现有工作的核心差异”。若由会议论文扩展，**新增比例阈值必须引用目标期刊当次 Guide for Authors 的原文规则**，不得套用其他刊的“≥40%/50%”经验值。

```text
Dear Editor-in-Chief [Name, if known, or Dear Editors],

We are pleased to submit our manuscript entitled "[Full Title]" for consideration
as a [Regular Paper / Full-Length Paper / Technical Note] in [Journal Name].

[Paragraph 1: Core problem & aerospace/control/AI significance — 2 sentences.]
[Specific operational or theoretical problem] presents a persistent challenge in
[target domain]. Existing approaches typically [brief limitation of prior work],
leaving [exact gap] unresolved.

[Paragraph 2: What this paper does & headline verified findings — 2–3 sentences.]
In this paper, we propose [Method Name], which [1-sentence core mechanism].
[If applicable: Under explicit assumptions, we establish <verified properties>.]
In [benchmark/simulation/physical testbed description], [Method Name] achieves
[1–2 headline verified numbers with baseline comparison and scope qualifier].

[Paragraph 3: Journal fit & originality — 2 sentences.]
This work aligns directly with [Journal Name]'s scope on [specific journal focus,
e.g., autonomous flight guidance, learning-based control, aerospace AI], building
on recent discussions in this venue [optionally cite 1–2 genuinely relevant
recent papers from the target journal].
[CONFIRM (corresponding author, in writing): "This manuscript is original, has
not been published elsewhere, and is not currently under consideration by any
other journal." Do NOT assert this until the authors have confirmed it.]

[Paragraph 4 — REQUIRED only if extended from a conference paper.]
[CONFIRM: confirm with the target journal's current Guide for Authors the exact
extension rule before writing this paragraph. Cite the rule explicitly, e.g.,
"Journal Name's Guide for Authors (Section [X], accessed [YYYY-MM-DD]) requires
that a journal version contain substantial new material beyond the conference
paper [exact threshold/definition stated by that journal, if any]." Do not reuse
another journal's 40%/50% number, and do not claim a percentage until it has
been computed and agreed by the authors.]
A preliminary version of this work appeared in [Conference, Year, Ref]. The
present manuscript expands upon it by [NEW: new proofs / new baselines /
new ablations / new validation / new analysis], as summarized in
[Section/Table] of the manuscript. [CONFIRM: authors agree with the claimed
extension scope and have checked it against the journal rule cited above.]

[CONFIRM (all authors): "All authors have read and approved the submitted
version and agree to its submission to [Journal Name]." Do not fabricate.]

[CONFIRM (all authors): competing-interest statement — confirm "none" or list
actual declarations; do not assert "no conflict of interest" by default.]

[CONFIRM (corresponding author): data/code availability statement and repository
URL (anonymized if double-blind) are accurate and accessible.]

[Optional Paragraph 5: suggested non-conflicting reviewers, if requested by portal.]
[CONFIRM: each suggested reviewer has no known conflict of interest and has not
co-authored with any author in the past [journal-specified] years.]

[CONFIRM: if generative AI was used beyond basic spelling/grammar correction,
state the tool, version, and purpose here or in the manuscript disclosure.]

Thank you for your time and consideration.

Sincerely,
[CONFIRM: Corresponding Author Name], [Title]
[Affiliation, City, Postal Code, Country]
Email: [email]
```

**Desk-reject 自检（发送前逐项确认）**：

- [ ] `[CONFIRM: ...]` 已由作者逐项确认；**没有任何一条是智能体代填或推测的**
- [ ] 文章类型与目标刊范围匹配（见 `01_JOURNAL_STANDARDS_MATRIX.md`）
- [ ] 会议扩展段落：已引用**目标期刊自己的**扩展比例/新增材料规则（含 Guide for Authors 章节与访问日期），或作者已书面确认无需该段
- [ ] 所有头条数字均来自 `numbers.json` / 证据盘点表，且与稿件正文一致
- [ ] 双盲期刊：信中不含作者姓名、单位、致谢基金号、可识别仓库链接
- [ ] 收信人称呼正确、长度 ≤1 页、无 AI 腔模板套话

---

## 2. Elsevier Highlights 模板（单独上传文件，勿留在 `cas-dc.cls` 正文中）

> 硬性规范（Elsevier 官方）：**3–5 条要点**；每条 **≤ 85 个字符（含空格！）**；不堆砌未定义缩写与冗余置信区间；突出新方法、核心结果与关键结论。

```text
- [Action verb + core method + problem solved]              (<= 85 chars)
- [Headline result vs. primary baseline + key condition]    (<= 85 chars)
- [Second distinct technical mechanism or component]        (<= 85 chars)
- [Key ablation / robustness / reliability finding]         (<= 85 chars)
- [Scope / theoretical boundary in plain terms]             (<= 85 chars)
```

### 2.1 校验命令（唯一推荐方式）

将 5 条要点保存为独立文件 `highlights.txt` 后运行仓库自带脚本（Python 3.7+，仅标准库；替代旧版内联 `python -c` 计数片段）：

```bash
# 独立 highlights.txt：3–5 条、每条 <= 85 字符；--strict 违规即退出码 1
python tools/check_highlights.py highlights.txt --strict

# 同时检查正文 .tex：若 \begin{highlights} 仍处于激活状态会报警并判失败
python tools/check_highlights.py path/to/main.tex --strict
```

- 退出码 `0` = 通过；`1` = 条数/长度违规、无条目，或 `.tex` 中仍存在活动 `\begin{highlights}`。
- 正文 `.tex` 中的 `highlights` 环境必须**整块注释掉**（与 `examples/minimal_ast_cas_dc/main.tex` 的写法一致），真正上传的是独立可编辑的 `highlights.txt`。
- IEEE / AIAA 目标刊不需要 Elsevier Highlights；勿把该格式套用到其他出版商。

---

## 3. 各出版社 Generative AI 使用披露模板（仅在真实使用超出拼写/语法检查时填写）

> 填写依据：`examples/ai_use_log_template.md` 的真实使用记录。工具名称、版本、受影响章节与用途必须与实际一致；未使用则**不写**该节，而不是写“未使用 AI”的套话。

### A. Elsevier（AST / CJA / Automatica / EAAI — 置于 References 正上方）

```latex
\section*{Declaration of generative AI and AI-assisted technologies in the writing process}
During the preparation of this work the author(s) used [CONFIRM: exact TOOL NAME / VERSION]
in order to [CONFIRM: actual REASON, e.g., improve readability and language clarity
of selected sections; list affected sections if known]. After using this tool/service,
the author(s) reviewed and edited the content as needed and take(s) full responsibility
for the content of the published article.
```

> `[CONFIRM: ...]` 说明：句中“the author(s) reviewed and edited ... take(s) full responsibility”是**责任声明**，必须由作者本人确认确实审阅并修改过相关文本后才能保留；智能体不得默认勾选。Elsevier 严禁使用生成式 AI 生成或大幅修改科学图表、数据可视化与核心结果图；AI 不得署名为作者。

### B. IEEE（TAC / TAES / TNNLS / TCYB — 置于 Acknowledgments 内）

```latex
Content in [CONFIRM: Section(s) X, Y] was edited/assisted using [CONFIRM: AI SYSTEM NAME AND VERSION]
for [CONFIRM: PURPOSE AND LEVEL OF INVOLVEMENT]. The authors verified all technical claims,
mathematical derivations, citations, and numerical results and assume full
responsibility for the manuscript.
```

> `[CONFIRM: ...]` 说明：最后一句同样属于作者签核；确认前保持占位并标注待作者批准。

### C. AIAA（JGCD — 按期刊伦理政策披露，并确保人类作者承担全部准确性与引用真实性责任）

```text
[CONFIRM with the current AIAA submission portal disclosure prompt: record the
exact tool name, version, affected sections, purpose, and the verification
performed by the human authors before submitting.]
```

---

## 4. 投稿前“声明类内容”核对原则

**原则：按目标期刊模板与投稿系统实际要求提供，切忌盲目堆砌多余文末区块；一切作者声明必须真实、可追溯、经作者确认。**

- `CRediT authorship contribution statement`：Elsevier 鼓励/支持（若在 `cas-dc.cls` 中仅按系统表单提交，可不在初稿 PDF 中强行占位）；**每位作者的贡献分工须由作者本人确认**，不得由智能体分配。
- `Declaration of competing interest`、`Data availability`、`Funding / Acknowledgements`：确认是否属目标期刊初审必填项或可留至系统表单 / 录用后校样补充；事实信息未知时写 `[CONFIRM: ...]`，不写“无”。
- 匿名双盲审稿阶段：必须彻底移除作者姓名、单位、致谢基金号、个人邮箱及可识别 GitHub 仓库身份的信息（除非使用匿名托管链接）。
- **会议扩展稿**：新增比例阈值只认**目标期刊自己的** Guide for Authors 规则（不同刊的阈值、定义和是否需要说明均不同）；未查到规则时写 `[CONFIRM: verify target journal conference-extension rule]`，不得默认引用 40%/50%。
