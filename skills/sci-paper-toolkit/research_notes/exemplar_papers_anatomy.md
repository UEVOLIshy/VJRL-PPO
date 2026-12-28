# Exemplar Top-Tier SCI Paper Anatomy Across AI Applications, Aerospace, and Automatic Control

Compiled from live searches on 2026-12-28 (complementing `web_sources_digest.md`).

## 1. *Aerospace Science and Technology* (AST) — Applied DRL / BVR Autonomy Archetype
- Typical flow: Title → Abstract (200–250 words, 4-part: context, problem, method, quantitative findings) → Nomenclature (strongly recommended for dynamics/guidance papers) → 1. Introduction (4-part funnel: operational context → literature & limitations → specific technical gaps → proposed approach & crisp contributions) → 2. Environment & Problem Formulation (6-DOF dynamics, sensors, NEZ / Aspect Angle / Antenna Train Angle / Specific Excess Power $P_s$, MDP/POMDP) → 3. DRL Framework (architecture diagram favored by AST editors, algorithm, training schedule) → 4. Results & Discussion (convergence, fair comparisons, ablations, generalization) → 5. Conclusions & Future Work → Declarations (only as required by submission system) → References.
- Key AST expectation: bridge ML jargon directly with aerospace domain terminology and realistic physics fidelity; system architecture diagram early in Methodology is strongly valued.

## 2. *Journal of Guidance, Control, and Dynamics* (JGCD, AIAA) — Nomenclature & Math Conventions
- **Nomenclature** (between Abstract and Introduction) for symbol-heavy papers:
  - Must include ALL mathematical symbols and physical units used in the paper (avoid needlessly redefining them in text).
  - Strictly for symbols + units; **DO NOT** put acronyms/abbreviations (MDP, RL, NN) in Nomenclature — define acronyms on first text use instead.
  - Strict alphabetical order: (1) Capital letters (regular, then Greek), (2) Lowercase letters (regular, then Greek), (3) Numerals and special symbols; optional subheadings for subscripts/superscripts.
- **Abstract**: single paragraph, **100–200 words**, **NO references, NO undefined acronyms**!
- **Equation numbering**: sequential across the entire paper (`Eq. (1)`, `Eq. (2)`), NOT section-based (`Eq. (3.2)`). Native LaTeX/MathType equations only (never embedded images).
- **References**: AIAA numerical bracketed style (`[1]`).

## 3. *IEEE Transactions on Automatic Control* (TAC) — Event-Triggered / Learning Control Archetype
- Typical flow: Title & Abstract → I. Introduction (networked/resource context → gap between model-based ETC and model-free RL → contributions) → II. Problem Formulation & Preliminaries (plant ODE/discrete dynamics, cost/HJB, ETM & error) → III. RL / ADP Design (actor-critic or Bellman error, data collection, weight update laws) → IV. Main Results (Assumptions 1–3 → Theorem 1 UUB/stability → Theorem 2 Zeno-free lower bound $\tau_{\min}>0$ → Theorem 3 optimality/convergence) → V. Numerical Examples (explicit gains/NN sizes/cost + communication reduction % + comparisons) → VI. Conclusion.
- Strict assumption discipline: Lipschitzness on compact sets, controllability/stabilizability, bounded approximation error, explicit triggering bounds; never hide assumptions inside proofs.
- Proof hygiene: composite Lyapunov candidate $V(t) = V_{\text{sys}} + V_{\text{est}}$, explicit derivative/difference steps, Young's inequality / ISS bounds, explicit Zeno exclusion ($\tau_{k+1}-t_k \ge \tau_{\min} > 0$).

## 4. *Automatica* (Elsevier / IFAC) — Formal Environment Rhythm
- Class: `autart.cls` or `elsarticle`; `\begin{pf}...\end{pf}` or `\begin{proof}...\end{proof}` ending with Halmos tombstone ($\blacksquare$).
- Clean environment alternation: `Assumption` → `Lemma` (reconstruction/error bounds) → `Theorem` (stability / optimality / inter-event lower bound) → `Remark` (design insight, parameter tradeoff, comparison with prior art, honest limitations).
- Note: **Remarks belong in dedicated `Remark` blocks**, NOT jammed inside nested parentheses within Theorem statements or glued awkwardly right before `"This completes the proof."`!

## 5. Cross-Disciplinary Exemplar Landmarks
- **Kaufmann et al. (*Nature*, 2023, Swift drone racing)**: crisp real-world benchmark framing, clean separation of method architecture vs. physical validation vs. explicit failure/sim-to-real boundaries.
- **Wurman et al. (*Nature*, 2022, GT Sophy)**: rigorous problem definition, multi-scenario training clarity, fair expert/baseline comparisons, explicit analysis of emergent/norm-respecting behavior.
- **Recht (2019, *Annual Review of Control, Robotics, and Autonomous Systems*)**: model-based control rigor applied to RL claims; honest comparison against classical LQR baselines.
- **Kiumarsi et al. (2018, *IEEE TNNLS*)**: canonical survey organization separating continuous-time vs. discrete-time, online vs. offline, regulation vs. tracking.
