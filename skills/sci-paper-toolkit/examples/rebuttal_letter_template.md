# 审稿意见回复与修回管理模板（Response to Reviewers）

> **核心纪律**：**“把辩护留在回复信里，不要把防御括号塞进论文正文里。”**  
> 本工具包实证审查发现，高水平期刊稿件中最突兀的 AI 味与语体断层，很大一部分来自修回阶段将 rebuttal 措辞直接粘贴进定理括号、摘要尾句或案例分析段。正确做法是：在回复信里完整回应审稿人，在正文中只做精炼、平实、与上下文语体一致的事实修正。

---

## 1. 修回总原则

1. **逐条编号、无遗漏**：按 `R1.1, R1.2, ..., R2.1` 编号，先复述审稿意见原意（可用斜体或引用块），再作答。
2. **先结论后证据**：每条回复开头先用 1 句明确表态（`We agree and have revised...` / `Thank you for this observation. We clarified...` / `We respectfully disagree because...`），随后给出具体分析、新实验数字与修改后的精确页码/行号。
3. **只改需要改的地方**：不要因为一条质疑就在 Abstract、Intro、Method、Experiments、Conclusions 五处重复堆砌同一个免责声明；选最恰当的 1–2 个位置准确说明，其余处交叉引用即可。
4. **保持论文正文语体统一**：新增段落必须与原稿语域一致（禁用 `---...---` 插入式自辩、禁用在 Theorem 句内嵌套长括号、禁用 `strictly qualitative` + `no metric is claimed` 连环叠加），改完后务必重跑 `tools/audit_paper.py`！
5. **用数据说话，不靠口号**：面对“是否显著”“是否公平”“是否有计算节省”等质疑，直接补充置信区间、匹配条件说明或局限承认，不写空洞辩解（如 `deliberately`、`not merely a heuristic`）。
6. **区分“已验证改动”与“超出本文范围”**：无法补做的实验诚实说明原因，并写入 Limitations / Future work，而不是含糊承诺或夸大现有证据。

---

## 2. 回复信标准骨架（LaTeX / Markdown 通用）

```text
Dear Editor and Reviewers,

Thank you for the constructive evaluation of our manuscript "[Title]"
(Manuscript ID: [ID]). We have carefully addressed all comments and revised
the manuscript accordingly. Major changes are summarized below, followed by
a point-by-point response. All changes are highlighted in [blue / red / tracked
changes] in the marked-up copy.

Summary of Major Revisions:
1. [Revision theme 1, with affected Section/Table/Figure references.]
2. [Revision theme 2, with affected Section/Table/Figure references.]
3. [Revision theme 3, with affected Section/Table/Figure references.]

---------------------------------------------------------------------
Response to Reviewer 1
---------------------------------------------------------------------

Comment R1.1:
> [Verbatim reviewer comment.]

Response:
We thank the reviewer for raising this point. [Direct answer in 1–2 sentences.]
[Quantitative evidence / derivation / concrete comparison.]

Change in manuscript (Section X.Y, p. P, lines L1–L2):
"[Paste exact concise revised text — verify it passes audit_paper.py!]"

---------------------------------------------------------------------
Comment R1.2 (when politely declining or scoping out):
> [Verbatim reviewer comment.]

Response:
We agree this is an important question. In the current study, we did not
evaluate [X] because [concrete technical/budget reason]. Rather than
overstating our scope, we have stated this boundary explicitly in
Section [X] and identified [X] as priority future work in Section 5.

Change in manuscript (Section 5, p. P, lines L1–L2):
"[Exact concise sentence.]"
```

---

## 3. 修回后回归检查清单（防止“越改越像 AI / 越改越长”）

- [ ] 新增段落未超过原稿预期页数预算（跑 `tools/estimate_length.py`）
- [ ] 没有把回复信里的防御句重复复制进 Abstract + Intro + Theorems + Case Study + Conclusions
- [ ] 新增的数学条件已写成正式 `Assumption` 或独立 `Remark.`，而非嵌套括号插在 Theorem 正文里
- [ ] 重跑 `python tools/audit_paper.py revised.tex`：检查 AI 分数与 **seam 断层告警**是否上升！
- [ ] 重跑 `python tools/check_tex_hygiene.py revised.tex --bib refs.bib --log paper.log --pdf paper.pdf`：0 断链、0 中文批注、0 浮动页回归
- [ ] 重跑 `python tools/verify_citations.py revised.tex --bib refs.bib`：确认修回新增的每一篇参考文献都真实存在且元数据完整
