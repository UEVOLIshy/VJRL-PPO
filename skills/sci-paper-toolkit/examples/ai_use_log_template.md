# AI 使用审计日志模板（`AI_USE_LOG.md`）

> **用途**：配合 `01_JOURNAL_STANDARDS_MATRIX.md §8` 与 `05_ANTI_AI_STYLE_GUIDE.md` 使用。  
> 在论文撰写、语言润色与代码调试期间如实记录每一次生成式 AI 使用，便于投稿时按 **Elsevier / IEEE / AIAA** 要求准确生成披露声明，并防止“AI 直接生成科学图表或未经核验的引用/数字”。

---

## 使用原则

1. **禁止事项**：不得将 AI 列为作者；不得使用生成式 AI 生成或大幅修改科学图表、实验曲线与数据可视化（Elsevier 明令禁止）；不得直接采纳 AI 输出的参考文献而不经 Crossref/DOI 与原文核验。
2. **必须人工复核**：所有经 AI 辅助改写的段落、推导、代码与数值表述，均须由人类作者逐句核对准确性、一致性和逻辑完整性。
3. **仅按需披露**：基础拼写/语法检查一般无需单独披露（IEEE 仍建议披露）；超出基础语言润色的使用必须按目标出版商规定位置（Elsevier: References 前；IEEE: Acknowledgments 内）如实披露。

---

## 使用记录表

| 日期 | 工具与版本 | 受影响章节 / 文件 | 用途分类（语言润色/结构建议/代码辅助/审稿核查） | 人工核验方式 | 复核人 | 是否需写入披露声明 |
|---|---|---|---|---|---|---|
| `2026-12-28` | `[如 Model Name vX.Y]` | `[如 Sec. 1, Sec. 4]` | `[语言润色与可读性]` | `[逐句核对数字、公式、引用及事实边界]` | `[姓名]` | `[是/否]` |
| | | | | | | |

---

## 由本表生成的投稿披露草稿

- **Elsevier（置于 References 正上方）**：参见 `examples/cover_letter_and_highlights_template.md §3.A`
- **IEEE（置于 Acknowledgments 内）**：参见 `examples/cover_letter_and_highlights_template.md §3.B`
- **AIAA（按当次投稿系统提示填写）**：参见 `examples/cover_letter_and_highlights_template.md §3.C`
