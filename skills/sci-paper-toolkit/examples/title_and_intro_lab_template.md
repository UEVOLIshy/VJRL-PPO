# 题目与引言多智能体实验室模板（Title & Introduction Lab, v2.0）

> **定位**：题目与引言**最后写**（证据、数字、贡献锁定之后）。本模板把“起标题/写引言”从单人灵感改成**多轮、多角色、可审计的工作台**：
> - **Part 1**：多轮题目工作坊（5 种原型 × 3–4 轮 × 8–12 个候选 × 6 维评分卡）
> - **Part 2**：5 步多 Worker 漏斗式引言实验室（漏斗层 × 声称 × 已核验文献表 + 对抗性批评矩阵 + 严谨性压力测试清单）
>
> **前置输入**：`evidence_inventory` 已填完、`numbers.json` 已锁定、核心文献已通过 `tools/verify_citations.py` + 人工核验。**未锁定证据前不得进入 Part 1/Part 2 的终评。**
>
> **铁律**：任何“first / novel / optimal / real-time / significantly better / general”类措辞必须删除或由证据/文献核验支撑；所有数字必须带 `numbers.json` ID；任何文献必须真实存在、读过年份与结论。

---

# Part 1：多轮题目工作坊（Multi-Round Title Workshop）

## 1.1 五种题目原型（5 Archetypes）

每轮至少覆盖 5 种原型各 1–2 个候选，避免所有候选都是同一种句式。

| 编号 | 原型 | 句式模板 | 适合场景 | 典型风险 |
|---|---|---|---|---|
| A1 | **Method-Centric（方法中心）** | `[Method Name]: [Mechanism] for [Task] in [Domain]` | 方法名已稳定、机制清晰 | 方法名堆砌缩写；读者不知解决什么问题 |
| A2 | **Problem–Gap（问题/缺口中心）** | `[Hard Problem]: [Key Insight] via [Mechanism]` | 问题本身比方法名更有传播力 | 问题过宽或缺范围限定 |
| A3 | **Mechanism–Insight（机制/洞见中心）** | `[How it works] for [What it achieves]` | 核心洞见可一句话说清 | 洞见未经验证或过度简化 |
| A4 | **Task–Scope（任务+边界中心）** | `[Task] under [Constraint/Scope]: [Approach]` | 边界条件是贡献的一部分（如仅仿真、仅单智能体） | 边界写太长；显得自我设限 |
| A5 | **Framework–Property（框架/性质中心）** | `A [Framework/Architecture] for [Task] with [Verified Property]` | 有定理/保证或系统级贡献 | 声称的性质超出已证明假设 |

> 示例（AST 方向，仅示句式）：A1 `[Method]: [Mechanism] for [Task]`；A2 `When to Decide: Adaptive Query Timing for Beyond-Visual-Range Air Combat`；A3 `Querying Only When It Matters for Beyond-Visual-Range Air Combat`；A4 `Adaptive Decision Timing under Bounded Query Budgets in Beyond-Visual-Range Air Combat`；A5 `A Composite Value Framework with Bounded-Error Timing Guarantees for Beyond-Visual-Range Air Combat`（最后一条若定理未覆盖则必须删掉 `Guarantees`）。

## 1.2 多轮流程（3–4 Rounds）

| 轮次 | 名称 | 参与角色 | 输入 | 产出 | 通过门禁 |
|---|---|---|---|---|---|
| **Round 1** | **发散（Diverge）** | 3 个独立 Worker（互不可见对方输出） | 摘要草稿、C1–C4、`numbers.json` 头条数字、目标刊近 2 年题目样本 5–10 条 | 每人 8–12 个候选，覆盖 A1–A5 五原型；标原型编号；不做自我审查 | 候选数 8–12；至少覆盖 4/5 原型；无重复 |
| **Round 2** | **淘汰与合并（Kill & Merge）** | 整合 Worker + 记录员 | Round 1 全部候选 | 删除违反红线者（见 1.4）；合并近义候选；保留 6–10 个进入评分 | 每条淘汰都写原因代码（K1–K8） |
| **Round 3** | **六维评分（Score）** | 2–3 名评分员独立打分（背靠背） | 6–10 个候选 | 六维 1–5 分 + 加权总分 + 保留意见 | 评分员分歧 >1 分的维度需讨论并记录理由 |
| **Round 4** | **对抗与锁定（Stress & Lock）** | Editor 视角 + 搜索/索引检查 + 通讯作者批准 | 前 2–3 名候选 | 最终题目 + 副题/短标题（running head）+ 锁定记录 | 通过 1.5 全部红线与压力测试；作者确认 |

## 1.3 六维评分卡（6-Dimension Scorecard，每维 1–5 分）

| 维度 | 权重 | 1 分（差） | 3 分（中） | 5 分（优） | 评分锚点问题 |
|---|---:|---|---|---|---|
| **Editor Hook**（编辑吸引力） | 25% | 看不出问题/贡献，编辑无法判断送审方向 | 能看出主题但无记忆点 | 一句话抓住领域内核心张力与贡献 | 编辑扫 10 秒能否说出“这篇解决什么？” |
| **Precision**（精确性） | 25% | 指代含糊、范围过宽、与方法不符 | 基本准确但有余量 | 每个名词都与稿件内容严格对应，无歧义 | 标题里的每个词在正文中是否有对应物？ |
| **Keywords**（检索关键词） | 15% | 核心关键词缺失或全是生造缩写 | 有主题词但缺方法/任务词 | 覆盖领域词 + 任务词 + 方法词，利于检索 | 领域读者会用哪些词搜索到它？ |
| **Brevity**（简洁度） | 10% | 冗长从句、>20 词或含副标题堆砌 | 略长但可读 | 12–16 词左右，无冗余词 | 删掉任何词会丢信息吗？ |
| **Zero Overclaim**（零夸大） | 15% | 含未证实的 “optimal/first/real-time/general” 等 | 有轻微强措辞但可解释 | 严格限定在已验证范围内，含必要范围词 | 审稿人能否拿标题里的词来攻击你？ |
| **Journal Fit**（期刊契合度） | 10% | 像另一领域/另一刊的题 | 主题相关但未体现本刊读者关心点 | 与目标刊范围、近期读者关切高度契合 | 目标刊编辑/读者会认为“这是我们的文章”吗？ |

**加权总分**（满分 5.00）：`0.25×Hook + 0.25×Precision + 0.15×Keywords + 0.10×Brevity + 0.15×ZeroOverclaim + 0.10×JournalFit`。
**晋级线建议**：均分 ≥4.0 且 **Zero Overclaim ≥4** 且 **Precision ≥4**；任一红线项（1.4）得 1 分直接淘汰。

## 1.4 题目红线（Kill Rules，Round 2 直接淘汰）

| 代码 | 红线 | 例子 |
|---|---|---|
| K1 | 未证实的最优/第一/唯一/实时/通用声称 | `Optimal ...`、`The First ...`、`Real-Time ...`（未测硬件/延迟） |
| K2 | 未定义或生造缩写出现在标题 | `A CPV-ADT Framework ...`（缩写未在领域通用） |
| K3 | 标题承诺超出摘要/实验范围 | 标题写 `with Guarantees` 但定理有未覆盖假设且未限定 |
| K4 | 范围过宽无边界 | `... for Autonomous Air Combat`（只测了单机仿真） |
| K5 | 太长/从句堆叠（>20 词） | 多层 `for ... with ... via ... in ...` |
| K6 | 与目标刊范围不符 | 投控制刊却只强调界面/工程实现 |
| K7 | 含未验证的因果或比较级 | `... Outperforms All Baselines` |
| K8 | 与近期同刊题目高度撞车/误导性近似 | 只换一个形容词的“换皮题” |

## 1.5 候选评分表（填写模板）

> 行数按 8–12 个候选用；`R` = 淘汰轮次，`Kill` = 原因代码。示例行仅示格式，请按真实稿件重填。

| ID | 原型 | 候选题目 | 词数 | Hook /5 | Precision /5 | Keywords /5 | Brevity /5 | Zero Overclaim /5 | Journal Fit /5 | 加权总分 | 决定（保留/淘汰）与理由 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| T01 | A1 | `[Method Name]: ...` | `[12]` | `[5]` | `[4]` | `[5]` | `[4]` | `[4]` | `[5]` | `[4.50]` | `[保留进 Round 4]` |
| T02 | A2 | `[Hard Problem]: ...` | `[10]` | `[4]` | `[3]` | `[4]` | `[5]` | `[4]` | `[4]` | `[3.85]` | `[淘汰：Precision < 4]` |
| T03 | A3 | `...` | `[11]` | `[3]` | `[4]` | `[3]` | `[5]` | `[5]` | `[4]` | `[3.80]` | `[备选]` |
| T04 | A4 | `...` | `[14]` | `[3]` | `[5]` | `[4]` | `[4]` | `[5]` | `[4]` | `[4.05]` | `[保留]` |
| T05 | A5 | `...` | `[15]` | `[4]` | `[3]` | `[4]` | `[3]` | `[2]` | `[4]` | `[3.35]` | `[淘汰：K3 overclaim]` |
| T06 | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| T07 | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| T08 | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |

## 1.6 Round 4 锁定前压力测试（Title Stress-Test）

- [ ] **题—摘—贡献一致**：标题每个实词都能在摘要与 C1–C4 中找到对应；无摘要未支撑的承诺
- [ ] **数字/性质核对**：标题若含性质（Guarantees / Bounded / Adaptive / Composite 等），正文有精确定义或定理；若含结果，数字来自 `numbers.json`
- [ ] **零夸大词扫描**：`optimal / first / novel / real-time / general / universal / significantly / outperforms` 等逐词有证据或删除
- [ ] **缩写检查**：标题中无未定义/非通用缩写；必须使用的通用缩写全称在摘要首次出现处给出
- [ ] **长度与短标题**：主标题 `≤ [目标刊上限，须查 Guide for Authors]` 词/字符；running head / short title（`cas-dc` 的 `\shorttitle{}`）已备且不含未定义缩写
- [ ] **检索词**：覆盖领域词 + 任务词 + 方法词；与目标刊近 2 年题目风格对照（不照抄）
- [ ] **范围诚实**：标题不暗示未测的平台/场景（如仅仿真则不写 onboard/flight-tested）
- [ ] **唯一性**：在 Google Scholar / 目标刊站内搜索，无高度撞车题目
- [ ] **作者确认**：全体作者对最终题目无异议（记录日期）

**锁定记录**：最终题目 = `[填入]`；短标题 = `[填入]`；锁定日期 = `[YYYY-MM-DD]`；批准人 = `[ ]`。

---

# Part 2：5 步多 Worker 漏斗式引言实验室（5-Step Multi-Worker Funnel Introduction Lab）

## 2.1 五步漏斗与 Worker 分工

引言总长度建议 **900–1,400 词**（按 `SKILL.md` / `audit_paper.py` 门禁：≥1,800 词 fail；引言不得含行间公式、结果表、`%`/`\pm` 数值表、引用墙、`---`）。每个 Worker 只写一层，禁止越层塞结果或公式。

| 步骤 | 漏斗层（Funnel Layer） | 该层唯一任务 | 建议词数 | Worker | 交付物 | 禁止事项 |
|---|---|---|---:|---|---|---|
| **Step 1** | **L1 领域与利害（Field & Stakes）** | 用可核验事实说明问题在领域中的重要性 | 140–220 | W1 | 2–3 句 + 支撑文献 | 空泛口号（“随着…飞速发展”）、未核验统计数字 |
| **Step 2** | **L2 现状与张力（State of the Art & Tension）** | 现有方法做到什么、在哪个具体条件下不够 | 250–350 | W2 | 3–5 句 + 近 5 年文献 | 文献罗列/引用墙、把“没人做过”当 gap |
| **Step 3** | **L3 精确缺口（Gap / Question）** | 把缺口收敛为一个可检验的问题或要求 | 220–320 | W3 | 2–3 句 + 1 个显式 gap 句 | 缺口过宽、与后文方法不对应 |
| **Step 4** | **L4 本文方法与机制（This Work & Insight）** | 说明方法名称、核心机制、为何针对该缺口 | 220–320 | W4 | 3–4 句（可含 C1–C4 前身） | 提前堆结果数字/公式/表格、防御性括号 |
| **Step 5** | **L5 已验证证据与贡献边界（Evidence, Contributions & Scope）** | 1–2 组头条数字（`numbers.json` ID）+ C1–C4 贡献 + 范围句 | 200–300 | W5 | 1–2 条有来源的数字 + C1–C4 + 范围边界 | 未核验数字、夸张结论、超出实验范围的泛化 |

**协作协议（Multi-Worker Protocol）**：

1. **并行起草**：W1–W5 各自只基于 `evidence_inventory`、`numbers.json` 与已核验文献表写作；W1/W2 不读 W4 的方法细节以防倒推。
2. **证据核验 Worker（V）**：独立核对每个引文（是否真实、年份/期刊、是否支持该句、是否 ≤5 年 Q2+/高被引），填 2.2 表；未通过标 `MISSING/OVERSTATED` 并退回。
3. **对抗性批评（Adversarial Critique）**：Editor / Theory / Practitioner / Benchmark 四个角色分别攻击每条声称（见 2.3 矩阵），每条攻击必须给出“修改动作”而不是泛泛批评。
4. **整合 Worker（I）**：合并五层、消接缝、统一术语与缩写、核对字数；不得在未记录的层间插入新声称。
5. **门禁**：运行 `python tools/audit_paper.py main.tex --strict --format both`，通过引言门禁（无公式/表/引用墙/`---`、词数在范围内、接缝与重复句检查通过）后才允许送入 Part 1 题目终评（题目与引言互为校验）。

## 2.2 漏斗层 × 声称 × 已核验文献表（Funnel Layer × Claim × Verified Literature）

> **文献准入**：近 5 年（SOTA/现状声称必须 ≤5 年，经典奠基理论除外）；Q2 及以上或高被引（给出可核验依据）；必须真实存在且读过摘要/正文；运行 `python tools/verify_citations.py` + 人工复核。每句引用不超过 2–3 篇，禁止 ≥15 篇“引用墙”。

| 层 | 声称（一句完整陈述） | 声称类型 | 锚定文献（cite key） | 年份 | 期刊/来源与分区或引用数（已核验） | 该文实际表明 / 未表明 | 支撑状态 | `numbers.json` ID | 核验人 / 日期 |
|---|---|---|---|---|---|---|---|---|---|
| L1 | `[如：超视距空战的决策延迟会显著影响拦截结果]` | 背景事实 | `[@key1]` | `[2022]` | `[Q1, 120+ cites]` | `[表明 A；未表明 B]` | `[SUPPORTED / PARTIAL / OVERSTATED / MISSING]` | `[无 / ID]` | `[V / 日期]` |
| L2 | `[如：现有事件触发方法主要针对低维控制，未处理离散战术动作]` | 现状+限制 | `[@key2; @key3]` | `[2021–2024]` | `[Q1/Q2]` | `[仅证明连续系统；未涉及离散动作]` | `[SUPPORTED]` | `[无]` | `[V / 日期]` |
| L3 | `[如：缺口 = 在查询预算受限时如何同时决定"何时查询"与"查什么"]` | 缺口 | `[由 L2 推出，可引 0–1 篇综述]` | — | — | — | `[SUPPORTED]` | `[无]` | `[V / 日期]` |
| L4 | `[如：本文用复合策略-动作价值统一门控与动作选择]` | 方法机制 | `[方法基础文献 @key4]` | `[2017/2020]` | `[经典/高被引]` | `[提供工具；未做本文组合]` | `[SUPPORTED]` | `[无]` | `[V / 日期]` |
| L5 | `[如：在 X 查询率下，Y 达到 Z%（95% CI ...），对比同频随机门控 W%]` | 证据 | `[自引可省]` | — | — | — | `[SUPPORTED 仅当源于 numbers.json]` | `[如 main_methods_success_rate_pct]` | `[V / 日期]` |
| L5 | `[如：定理在假设 A1–A3 下成立，不覆盖非平稳训练过程]` | 范围边界 | `[无]` | — | — | — | `[SUPPORTED]` | `[无]` | `[V / 日期]` |

**支撑状态定义**：
- `SUPPORTED`：文献原文/数据确实支持该句，措辞不超出原文范围。
- `PARTIAL`：支持一半或需加限定词；必须改写并降低断言强度。
- `OVERSTATED`：文献不支持或仅相邻领域支持；必须删除/替换文献或改写声称。
- `MISSING`：无文献或找不到可核验来源；该句不得保留（除非删去引文改写成作者自己的前提并明确说明）。

## 2.3 对抗性批评矩阵（Adversarial Critique Matrix）

四类批评者分别从**编辑 / 理论 / 实践 / 基准**视角攻击每一层的声称。每条攻击必须回答：“审稿人会怎么问？我们在正文哪一句/哪张表堵住它？若堵不住，删哪句？”

| 声称 ID（层-序号） | Editor（编辑视角：范围/契合/新颖性/可读性） | Theory（理论视角：假设/定义/证明覆盖/边界） | Practitioner（实践视角：价值/可部署性/代价/公平性） | Benchmark（基准视角：基线/数据/统计/可复现） | 严重度（高/中/低） | 修改动作与落点（句子/表/图/Limitations） | 状态（OPEN/FIXED/ACCEPTED） |
|---|---|---|---|---|---|---|---|
| `L1-1` | `[攻击：问题是否过度宏大？]` → `[堵点：限定到超视距拦截场景]` | `[攻击：背景陈述是否需要定理？]` → `[无需，注明范围]` | `[攻击：与真实作战差距？]` → `[承认仅仿真并限定]` | `[攻击：有无数据支持该背景？]` → `[换为可核验综述/删除]` | `[中]` | `[改写 L1 第 2 句为可核验范围]` | `[FIXED]` |
| `L2-1` | `[攻击：与已有方法差异是否清楚？]` | `[攻击：是否误述已有方法的假设？]` | `[攻击：对比是否公平（同预算）？]` | `[攻击：引用的是否最新且真实？]` | `[高]` | `[...]` | `[OPEN]` |
| `L3-1` | `[攻击：gap 是否真实存在？]` | `[攻击：gap 能否形式化为可检验问题？]` | `[攻击：解决它有什么实际收益？]` | `[攻击：如何证明不是调参收益？]` | `[高]` | `[...]` | `[OPEN]` |
| `L4-1` | `[攻击：方法是否只是 A+B？]` | `[攻击：关键假设是否写清？]` | `[攻击：额外开销多少？]` | `[攻击：消融是否隔离了机制？]` | `[高]` | `[...]` | `[OPEN]` |
| `L5-1` | `[攻击：结论是否超出数据？]` | `[攻击：定理是否覆盖实验设置？]` | `[攻击：硬件未测为何谈部署？]` | `[攻击：CI 重叠为何称更优？种子数/分母？]` | `[高]` | `[...]` | `[OPEN]` |

**矩阵使用规则**：
- 每个 `高` 严重度 OPEN 项必须解决为 `FIXED`（修改正文/补表）或 `ACCEPTED`（明确写入 Limitations 的范围限定句，并同步弱化摘要/标题）。
- Editor 列发现“范围/契合”问题 → 回传 Part 1 检查题目；Theory 列问题 → 对照 `03_THEOREM_PROOF_GUIDE.md`；Benchmark 列问题 → 对照 `numbers.json`、`sample_unit` 与 CI 规则。

## 2.4 引言严谨性压力测试清单（Rigor Stress-Test Checklist）

**证据与数字**
- [ ] 引言中每个数字都有 `numbers.json` ID 或在证据盘点表中可回溯；不出现未登记的计算值或约数
- [ ] 头条数字不超过 1–2 组；与摘要/表/图一致（同精度、同口径）
- [ ] 统计措辞与 `sample_unit` 一致（种子级推断，不把 200 回合当独立样本）；CI 重叠时不写“显著优于”（如 `p` 值为探索性，明确标注）
- [ ] 范围限定（仿真/硬件未测/单一扰动水平/固定策略假设）与 Limitations、摘要一致

**文献与声称**
- [ ] 每条引用真实存在（`verify_citations.py` + 人工读摘要/正文），年份、期刊、作者无误
- [ ] SOTA/现状声称引用 ≤5 年 Q2+/高被引文献（经典理论除外）；无过时“最新”表述
- [ ] 无引用墙（单句 ≤2–3 篇；无 ≥15 条连续引用块）；无“无人研究/首次提出”而未做穷尽检索的声称
- [ ] `OVERSTATED / MISSING` 状态的声称已全部改写或删除（引用文献确实支持该句）
- [ ] 使用“现有方法通常…”时已给出代表性文献，而非以偏概全

**结构与文风**
- [ ] 五层漏斗顺序完整：L1 领域 → L2 现状张力 → L3 缺口 → L4 方法机制 → L5 证据/贡献/边界
- [ ] 无行间公式、无结果表格、无 `%`/`\pm` 数值表、无 `---`（满足 `audit_paper.py` 引言门禁）
- [ ] 词数 900–1,400 词（不 ≥1,800）；段落数与长度均衡，无单句成段
- [ ] 无防御性括号（如 “(though we do not claim...)”；范围限定写成正面陈述或 Limitations 句）
- [ ] 无 AI 腔套话/空泛夸张（`novel`, `revolutionary`, `crucial role`, `significantly`）；已跑 `audit_paper.py`
- [ ] 缩写首次出现处定义；术语与摘要、题目、正文一致
- [ ] C1–C4 贡献各自对应真实章节/附录，且能指到证据（定理/表/图/`numbers.json` ID）
- [ ] 层间接缝自然（无新声称突兀出现、无重复句）；`audit_paper.py` 接缝与跨节重复检查通过
- [ ] 多 Worker 协议留痕：每个 `MISSING/OVERSTATED` 有处理记录；每条 `高` 严重度攻击已 FIXED/ACCEPTED

**提交前最终复核**
- [ ] `python tools/audit_paper.py main.tex --strict --format both` 通过引言门禁
- [ ] `python tools/verify_citations.py` 通过；文献表无 `MISSING`
- [ ] 通讯作者/导师确认题目与引言的声称范围（记录日期）

---

## 附：Worker 简报模板（可直接分派）

```text
ROLE: Intro Funnel Worker W{1..5} / Title Round {1..4} Worker
INPUT: evidence_inventory, numbers.json, verified literature table (2.2), C1-C4 outline
TASK: Produce only Layer {L1..L5} (target 140-350 words) following the layer rules in
      examples/title_and_intro_lab_template.md.
CONSTRAINTS:
  - No formulas, no result tables, no defensive parentheses in the introduction.
  - Every citation must already be verified (<=5 years old, Q2+/high-cite, or classic);
    mark any unsupported claim as [NEEDS-EVIDENCE] instead of inventing support.
  - Every number must cite its numbers.json ID; never compute or re-round numbers.
  - Do not write outside your layer; return 2-3 candidate sentences per claim plus a
    completed row for Table 2.2.
OUTPUT: {layer}.md + Table 2.2 rows + open questions for the adversarial critics.
```
