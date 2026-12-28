# Editorial Triage, Visual Standards, and Citation Integrity Notes

Compiled from live web searches on 2026-12-28 (complementing `web_sources_digest.md` and `exemplar_papers_anatomy.md`).

## 1. Desk-Reject Reasons & Editor-in-Chief Triage (*AST*, *Automatica*, *IEEE Transactions*)
- Typical desk-rejection rate at tier-one archival journals: **30% to over 50%** (initial EiC / Handling Editor scan lasts ~5–10 minutes).
- Top 5 desk-reject triggers:
  1. **Scope mismatch**: e.g., *Automatica* rejects pure hardware/vision/power papers lacking control-theoretic core; *AST* rejects pure math or pure mechanical work lacking aerospace systems relevance; *IEEE Trans.* rejects incremental setups lacking algorithmic/theoretical/field consequence.
  2. **Incremental novelty / weak extension**: minor parameter tweaks of a prior conference paper, or off-the-shelf ML (standard LSTM/CNN/PPO) applied to a slightly different system without algorithmic advance or rigorous analysis.
  3. **Rigor mismatch**: *Automatica* / *TAC* reject papers lacking proofs/stability analysis; *AST* rejects all-math papers lacking realistic physical constraints or high-fidelity validation.
  4. **Poor presentation / administrative non-compliance**: broken English, illegible plots, missing line numbers, violated page limits.
  5. **Similarity / undisclosed AI / hallucinated references**: high self-plagiarism overlap (>conference overlap thresholds) or unchecked AI text with fabricated citations.
- Editor-in-Chief survival rules:
  - EiC reads **Title → Abstract → Introduction → Conclusions** first: state the exact gap & contribution clearly inside the first 3 minutes.
  - **Conference-to-journal expansion**: ≥40–50% substantial new technical content (new proofs, experiments, ablations, physical validation); cite the prior conference paper transparently and list deltas in the Cover Letter.
  - **Tailored Cover Letter**: address the EiC, explain fit to *that* journal's recent readership/articles.
  - **Journal conversation**: cite relevant recent papers published in the *target journal* (past 2–3 years) — genuinely relevant only, never gratuitous citation stuffing.

## 2. Okabe-Ito Colorblind-Safe Palette (Exact Hex Codes)
| Color | Hex | RGB | Recommended Use |
|---|---|---|---|
| Orange | `#E69F00` | `230, 159, 0` | Fills, markers, bold lines |
| Sky Blue | `#56B4E9` | `86, 180, 233` | High-contrast areas; avoid very thin lines on white |
| Bluish Green | `#009E73` | `0, 158, 115` | Robust across green-blindness |
| Yellow | `#F0E442` | `240, 228, 66` | **Fills/thick shapes only** (poor contrast on white) |
| Blue | `#0072B2` | `0, 114, 178` | Primary lines & text |
| Vermilion | `#D55E00` | `213, 94, 0` | Red substitute (safe vs. green) |
| Reddish Purple | `#CC79A7` | `204, 121, 167` | Multi-category contrast |
| Black | `#000000` | `0, 0, 0` | Baseline, axes, primary reference |
| Neutral Gray (companion) | `#999999` | `153, 153, 153` | Background/secondary curves |

## 3. Printed Figure Dimensions & Typography (Elsevier vs. Nature Benchmark)
- **Elsevier**: single-column **90 mm** (~85 mm on some titles), 1.5-column **140 mm**, double-column **190 mm** (~174 mm); sans-serif Arial/Helvetica **6–8 pt** at printed scale; line strokes **0.5–1.0 pt**; raster minimums **1000 DPI line art / 500 DPI combination / 300 DPI halftone** (prefer vector PDF/EPS).
- **Nature benchmark** (for reference): 89 mm / 120–136 mm / 183 mm; Arial/Helvetica 5–7 pt; panel labels 8 pt bold lowercase (`a`, `b`, `c`); strokes ≥0.25–1.0 pt.

## 4. Citation Hallucination Taxonomy & 3-Tier Verification Protocol
- **4 LLM citation failure modes**:
  1. Pure hallucination (plausible fake paper).
  2. Real DOI / wrong article mismatch.
  3. Frankenstein reference (mixed real authors + real title + wrong venue/year).
  4. Silent insertion during prose polishing/rewriting!
- **3-Tier deterministic verification (NEVER rely on circular AI self-checking!)**:
  - **Tier 1 (Existence)**: Verify every DOI via `https://doi.org/{DOI}` or Crossref REST API (`https://api.crossref.org/works/{DOI}`, expect HTTP `200 OK` + matching title/authors/year); check arXiv IDs / IEEE Xplore / OpenAlex.
  - **Tier 2 (Metadata accuracy)**: Independent title search + author/venue legitimacy check + year/volume/pages consistency (guard against Crossref vs. arXiv preprint duplicates and malformed `author` fields such as duplicated names!).
  - **Tier 3 (Claim support)**: Read abstract/full text and verify the cited paper *actually supports the specific sentence-level claim* — never cite an unrelated paper to pad authority.
