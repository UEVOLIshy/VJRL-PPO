# 08 · Inherent Gaps and Review Response Playbook

- **Version:** v2.1 rules, public package 2.2.0
- **Purpose:** Separate problems that can be fixed by writing, structure, or deterministic checks from gaps that require new evidence, a weaker claim, or an explicit author decision.
- **Companion modules:** [00_MASTER_CHARTER.md](00_MASTER_CHARTER.md), [02_SECTION_BLUEPRINTS.md](02_SECTION_BLUEPRINTS.md), [03_THEOREM_PROOF_GUIDE.md](03_THEOREM_PROOF_GUIDE.md), [04_EXPERIMENTS_STATS_FIGURES.md](04_EXPERIMENTS_STATS_FIGURES.md), [05_ANTI_AI_STYLE_GUIDE.md](05_ANTI_AI_STYLE_GUIDE.md), and [06_AGENT_WORKFLOW_AND_PROMPTS.md](06_AGENT_WORKFLOW_AND_PROMPTS.md).

This playbook is intentionally generic. It contains no manuscript, reviewer, author, repository, grant, or experiment-specific data.

## 0. Three-step use

1. **Classify the statement.** Mark it `TRUE`, `PARTIAL`, or `FALSE` against the evidence inventory and source files.
2. **Route the work.** A wording, placement, notation, citation, or gate problem follows §2. A missing measurement, implementation record, proof condition, or raw artifact follows §3.
3. **Control what the writer sees.** The compliance auditor emits allowed-claim boundaries and keeps the internal gap log separate from the manuscript writer's prompt.

## 1. Decision rule

Ask two questions for every requested claim:

```text
Can we prove, measure, or trace it?
├─ Yes → write the strongest wording supported by the evidence.
└─ No → Is it central to the paper?
    ├─ No → omit it from the manuscript; record it in internal_audit/.
    └─ Yes → downgrade it to a Hypothesis, Remark, or conditional statement,
             add \datareq{REQ-XX}{...}, and tell the author what evidence is needed.
```

A reviewer statement can be factually correct while still prescribing the wrong fix. Separate the factual observation from the requested remedy, then test the remedy against the evidence inventory, theorem dependencies, and target journal rules.

## 2. Avoidable problems

| Problem class | Corrective action | Acceptance evidence |
|---|---|---|
| Gap table or caveat list is embedded in Method | Move the detailed table to `internal_audit/GAP_TABLE_INTERNAL.md` or an approved compact appendix. Keep a short neutral scope pointer in Method. | Method contains no inventory of internal risks; each limitation has one canonical home. |
| Same limitation is repeated across Abstract, Introduction, Method, Results, and Conclusions | Assign one owner section; replace other instances with a pointer or a different function. | `audit_paper.py` report is reviewed; no repeated caveat cluster remains. |
| A theorem restates an assumption or a unit conversion | Run dependency, tautology, domain-match, and DAG checks. Downgrade the statement to Remark or Design Guideline when needed. | `reports/theorem_nontriviality.md` records the decision. |
| A proof lists assumptions or lemmas that it never calls | Remove unused assumptions or add the missing proof step only when supported by the source material. | Every listed dependency is cited in the proof body. |
| Method lacks a closed-loop signal-flow diagram or generic symbol skeleton | Add the diagram, define the information flow, and use parameter-free equations when implementation details are not available. | Diagram, labels, and equations agree with the algorithm and notation lock. |
| A mechanism explanation is stronger than the experiment design | Pre-write an observation, an alternative explanation, and the strongest supported wording. | Results use `consistent with` or a declared hypothesis when identification is incomplete. |
| A measured efficiency gain is reported without its measured cost | Put the paired measured cost in the same sentence or remove the efficiency headline. | Abstract and Introduction match the numbers ledger. |
| Amortized mean is labeled as p50 or median | Label it as an amortized mean over all ticks; report conditional and all-tick distributions separately. | Figure axis, table row, caption, and text use the same statistic. |
| Figure and text disagree on units, symbols, peaks, or sampling | Render the figure and perform a vision-text pass. State windows and sampling rules explicitly. | `reports/vision_text_audit.md` has no unresolved finding. |
| Long contribution sentence or citation wall | Split the sentence, keep each contribution within the configured cap, and move thematic review to a separate paragraph or section. | Introduction audit and manual contribution check pass. |
| BibTeX case loss or missing required field | Protect names/acronyms with braces and verify missing metadata from the source record. | `verify_citations.py --strict` passes and the `.bbl` is inspected. |

## 3. Inherent gaps

These gaps cannot be closed by prose alone. Use one of three actions:

- **Omit:** remove a nonessential claim and record the omission internally.
- **Downgrade:** use `Hypothesis`, `Remark`, `consistent with`, or a finite-scope statement.
- **Neutral assumption plus request:** state the minimum condition symbolically, add a `\datareq`, and list the artifact required from the author.

### 3.1 Common situations

| Situation | Do not write | Safer handling | Evidence request |
|---|---|---|---|
| Mechanism is not identified by the experiment | `causes`, `proves`, `synergy`, or a causal explanation inferred from one ablation | Report the observed contrast and label the mechanism as a hypothesis. | Factorial comparison, diagnostic logs, or process-level measurements. |
| Implementation update law is absent | A specific update equation, weight matrix, fallback rule, or reward that is not in the source | Give a generic symbol skeleton and state the design choice without invented parameters. | Versioned implementation, configuration, and algorithm trace. |
| Theorem conditions are weaker than the use in the paper | `guarantees`, `stable`, `safe`, `optimal`, or a universal probability claim | Make the missing condition explicit; downgrade the result or withdraw it. | Complete proof, calibration evidence, or a narrower theorem statement. |
| Only desktop timing is measured | `onboard real-time`, `embedded-feasible`, or a deadline guarantee | Report the measured workload, hardware, p50, p95, p99, and memory; keep deployment scope bounded. | Target-hardware timing, memory, power, and deadline-miss logs. |
| Event or state trace is downsampled or missing | `all events`, persistence duration, worst-case behavior, or a constraint verified from an absent state trace | Mark the plot as a qualitative illustration and state the sampling interval. | Full-rate trace and per-step state sequence. |
| Evidence is synthetic, preliminary, or metadata-only | `measured`, `trained`, `validated`, or a full-text literature claim | Label provenance and restrict the sentence to what was actually observed or read. | Source data, experiment protocol, or full paper review. |

### 3.2 Author prompt

```text
[INHERENT GAP · situation #n]
Do not write: <unsupported claim>.
Current evidence: <missing artifact and known evidence>.
Recommended handling: <omit / downgrade / neutral assumption + \datareq{REQ-XX}{...}>.
Author action required: <data, log, proof, or source text>.
The manuscript must not use <strong wording> until this is supplied.
```

## 4. Writer intake checklist

- [ ] Every headline number links to `numbers.json` or a source artifact.
- [ ] Synthetic or preliminary data is marked as such and never written in measured-result voice.
- [ ] Every theorem passes dependency, tautology, domain-match, and DAG checks.
- [ ] Every mechanism sentence has an observation or is explicitly labeled a hypothesis.
- [ ] Every peak, maximum, or “all” statement includes a window and data source.
- [ ] Missing implementation detail is represented by a symbol skeleton and a `REQ-XX`, never by an invented equation or parameter.
- [ ] Each limitation has one canonical location.
- [ ] Measured tradeoffs are paired in the same result statement.
- [ ] The writer receives `drafts/ALLOWED_CLAIMS.md`, not the internal gap table or reviewer notes.

## 5. Five-minute post-draft review

| Check | Pass condition | Tool or source |
|---|---|---|
| Sentence length | Body sentences follow the configured cap; Abstract, Introduction, and Conclusions have no sentence over the hard cap. | `audit_paper.py --strict` plus manual review. |
| Motif repetition | A mechanism or limitation has one owner section and only pointer sentences elsewhere. | `05` §6.7 and the audit report. |
| Defensiveness | Abstract and Conclusions contain no unrequested disclaimer list; body budget is respected. | `audit_paper.py` and `05` §6.6. |
| Theorem DAG | No unused assumptions or tautological theorem wrappers. | `03` §4.7 and the nontriviality report. |
| Figure-text agreement | Axes, units, symbols, sampling, peaks, and summary statistics agree. | Vision-text critic and `04` §5.7. |
| Citations | Required fields and capitalization are correct; claim support is manually checked. | `verify_citations.py --strict` plus source review. |

If this playbook conflicts with the target journal's current Guide for Authors, follow the journal guide and record the exception with a date and source URL.
