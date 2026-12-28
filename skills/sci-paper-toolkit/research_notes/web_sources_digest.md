# Verified Research Digest: High-Level SCI Journal Standards, Rigor & Anti-AI Writing Studies

All facts below were gathered via live web search on 2026-12-28 (plus empirical data verified in the AST manuscript workspace). Workers MUST ground claims in these verified sources and MUST NOT invent unverified page charges, impact factors, or quotes.

## 1. Journal Author Guidelines (Aerospace, Automatic Control, AI Applications)

### A. *Aerospace Science and Technology* (AST, Elsevier)
- Template: Elsevier CAS double-column (`cas-dc.cls`) or single-column (`cas-sc.cls`) under "Your Paper Your Way" (flexible formatting at initial submission, strict formatting at acceptance).
- Length: No rigid punitive ceiling at initial submission for standard research articles; concise, readable engineering length expected (typically ~10–14 published double-column pages / ~18–26 manuscript pages depending on figures/appendices).
- Highlights: Elsevier standard = 3–5 bullet points, max **85 characters per bullet including spaces**, submitted as a **separate editable file** (if placed inside `\begin{highlights}` in `cas-dc.cls`, it renders as a standalone unnumbered page 1).
- Contributions: CRediT (Contributor Roles Taxonomy) supported/encouraged via Editorial Manager.
- Figures: Elsevier artwork policy — **line art ≥ 1000 dpi**, **combination art ≥ 500 dpi**, **halftones/photographs ≥ 300 dpi**.
- Generative AI policy (Elsevier): Allowed only to improve readability/language with human oversight (NOT as author, NOT for scientific figures/data visualizations/code outputs). **Mandatory disclosure** right before References if used beyond basic spell/grammar checks.

### B. *Chinese Journal of Aeronautics* (CJA, Elsevier + Beihang University / CSAA)
- Portal: Editorial Manager (Elsevier guidelines).
- Structure: Clear abstract, structured sections, consecutive figure/table embedding and citations.
- Mandatory declarations: competing interests, funding sources, ethics approval (where applicable), data availability.

### C. *Journal of Guidance, Control, and Dynamics* (JGCD, AIAA)
- Word-count guidelines (includes abstract, main text, equations, tables, figures, references; equation-heavy papers add ~10% word equivalent):
  - **Full-Length Paper**: ~10,000–12,000 words (~10–14 published pages, ~20–26 double-spaced review pages).
  - **Technical / Engineering Note**: ~2,500–3,500 words (~1–3 published pages).
  - **Survey Paper**: ~18,000–20,000 words.
- Formatting: Review copies typically 12-pt, double-spaced, 1-inch margins.
- AIAA GenAI policy: Full human accountability for accuracy, integrity, citations, plagiarism avoidance; AI cannot be an author; transparent disclosure aligned with ethical guidelines.

### D. *IEEE Transactions on Aerospace and Electronic Systems* (TAES, IEEE)
- Format: IEEE two-column single-spaced (`IEEEtran.cls`).
- Length/fees: Regular papers free up to **10 printed pages**; over-length charge typically **$200/page** beyond 10 pages; Correspondence items much shorter. Unnecessarily long papers penalized in review.

### E. *IEEE Transactions on Automatic Control* (TAC, IEEE CSS)
- Format: IEEE two-column 10-pt Times Roman (`IEEEtran.cls`).
- **Full Paper**: Standard **12 pages** (including author bios & photos), hard max **16 pages**; over-length fee **$125/page** beyond 12 pages.
- **Technical Note**: Standard **6 pages**, hard max **8 pages** (NO author photos/bios); over-length fee **$125/page** beyond 6 pages.
- Theorem/proof expectations: Numbered Assumptions, Definitions, Lemmas, Theorems; complete, verifiable proofs; boldface vectors/matrices consistently or uniform convention; explicit spaces/dimensions (`\mathbb{R}^n`, `\mathcal{L}_2`); `\top` for transpose (not `'`); define acronyms in both abstract and first body appearance.

### F. *Automatica* (Elsevier / IFAC)
- **Regular Paper**: Typically ~6–8 published pages (flexible initial submission under "Your Paper Your Way"; commonly ~10–12 max at final layout depending on content).
- **Brief Paper**: Strict max **8 pages**.
- Biographies/photos generally not required for regular/brief papers. Core theoretical guarantees must remain self-contained; tedious auxiliary lemmas may go in an appendix/online supplement.

### G. *Engineering Applications of Artificial Intelligence* (EAAI, Elsevier)
- Requires **Graphical Abstract**, **Highlights**, **CRediT**, and **Data Availability Statement**.
- Emphasizes clearly separating the **AI methodological contribution** from the **concrete engineering application**.
- Explicitly cautions against purely "new metaphor-based metaheuristics" lacking rigorous validation and substantive engineering advancement.

### H. *IEEE Transactions on Neural Networks and Learning Systems* (TNNLS, IEEE CIS)
- Format: `IEEEtran.cls` journal mode; abstract **< 250 words**, 4–5 index terms (keywords), ORCID iDs.
- **Full/Regular Paper**: Standard **10 pages**, hard max **15 pages** ($200/page over-length fee beyond 10).
- **Brief Paper**: Standard **6 pages**, hard max **9 pages**.
- **Survey Paper**: Standard **15 pages**, hard max **21 pages**.
- **Comments Paper**: **3 pages**.

### I. *IEEE Transactions on Cybernetics* (TCYB, IEEE SMC)
- Strict formatting under IEEE SMC Society guidelines; typical regular/correspondence caps enforced with over-length surcharges.

### J. IEEE Generative AI Policy (across TAC, TAES, TNNLS, TCYB)
- Mandatory disclosure in **Acknowledgments** naming the AI system (name & version), affected sections, and level of involvement for AI-generated text, figures, images, or code.
- Basic spelling/grammar checking generally exempt (disclosure still recommended).
- AI cannot be listed as an author; reviewers prohibited from uploading confidential manuscripts to public AI tools.

## 2. Foundational Writing, Structure & Mathematical Exposition Frameworks
- **Swales' CARS Model** (*Create a Research Space*, 1990/2004): Move 1 Establishing a Territory → Move 2 Establishing a Niche (gap/limitation) → Move 3 Occupying the Niche (purpose, approach, headline findings, organization).
- **Mensh & Kording (2017)**, *"Ten simple rules for structuring papers"*, *PLOS Computational Biology*: Rule 2 (write for flesh-and-blood humans who do not know your work), Rule 3 (**Context–Content–Conclusion**, C-C-C at paper/section/paragraph scale), Rule 4 (logical flow, avoid zig-zag, use parallelism).
- **Paul Halmos** (*How to Write Mathematics*) & **Donald Knuth** (*Mathematical Writing*) & **IEEE Editorial Style Manual**:
  - Displayed equations are grammatically part of sentences — punctuate with `,` (if followed by `where...`) or `.` (if ending sentence).
  - Avoid gratuitous colons before equations (`"We have: $y=mx+c$"` is wrong; write `"We have $y=mx+c$"`).
  - Number only referenced equations (or key milestones referenced later/in appendix).
  - SI units in upright roman font with non-breaking space (`5~\mathrm{m/s}`, `0.2~\mathrm{s}`), never italic units; numerals with units.
  - `Fig.~1` mid-sentence, `Figure~1` at sentence start (IEEE style; be consistent across the paper).
  - Define every symbol before/at first use; avoid symbol overloading and notation bloat.
- **IEEE CSS Reviewer Guidelines**: Check necessity/plausibility of assumptions, completeness/verifiability of proofs, novelty vs. prior art, notation consistency.
- **Exemplar high-impact AI-in-aerospace / RL-control papers**:
  - Kaufmann et al. (*Nature*, 2023), *"Champion-level drone racing using deep reinforcement learning"* (Swift) — crisp physical benchmark framing, clean separation of method vs. real-world evaluation vs. limitations.
  - Wurman et al. (*Nature*, 2022), *"Outracing champion Gran Turismo drivers with deep reinforcement learning"* (GT Sophy) — explicit problem formulation, training architecture, fair human/baseline benchmarks, nuanced sportsmanship/rule analysis.
  - Recht (2019), *"A Tour of Reinforcement Learning: The View from Continuous Control"*, *Annual Review of Control, Robotics, and Autonomous Systems* — bridges RL and LQR/control rigor, honest sample-complexity/model-free critiques.
  - Kiumarsi et al. (2018), *"Optimal and Autonomous Control Using Reinforcement Learning: A Survey"*, *IEEE TNNLS* — standard control/ADP survey framing.

## 3. Experimental Rigor, Statistical Reporting & Reproducibility
- **Henderson et al. (AAAI 2018)**, *"Deep Reinforcement Learning that Matters"*: seed sensitivity, codebase/implementation variance, significance tests (Welch's t-test, Mann-Whitney U, bootstrap), open-source code & full hyperparameter reporting, fairly tuned baselines.
- **Colas, Sigaud & Oudeyer (2018)**, *"How Many Random Seeds?"*: statistical power analysis; small seed counts inflate Type-I/II errors; combine bootstrapped CIs with Welch's t-test; 20+ seeds often needed for strong claims under heavy variance (when limited to 5 seeds by heavy physics simulation, authors MUST report CIs honestly and avoid claiming statistical separation when CIs overlap!).
- **Agarwal et al. (NeurIPS 2021 Outstanding Paper)**, *"Deep Reinforcement Learning at the Edge of the Statistical Precipice"* (`rliable`):
  - Never report point estimates alone; report **stratified bootstrap 95% CIs**.
  - Prefer robust aggregates: **Interquartile Mean (IQM)**, **Optimality Gap**.
  - Show full distributions via **Performance Profiles** (CDFs) and **Probability of Improvement**.
- **Pineau et al. (JMLR 2021)** & **NeurIPS Paper Checklist**: complete mathematical settings/pseudocode/proofs, dataset/simulator specs & splits, code/dependency specs/README, exact number of runs, hyperparameter ranges, central tendency + dispersion, computing infrastructure & wall-clock/compute accounting.

## 4. Empirical Studies on Generative-AI Fingerprints in Scholarly Writing

The sources in this section motivate the lexical and structural checks in `tools/ai_lexicon.json`. They are literature notes, not a validation report for a particular manuscript. Re-check the cited studies and the target journal's current policy before submission.
