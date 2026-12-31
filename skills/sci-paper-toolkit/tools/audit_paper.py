#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_paper.py -- zero-dependency LaTeX manuscript audit (Python 3.7+).

Part of the SCI Paper Authoring Toolkit.  Audits a LaTeX manuscript for:

  * per-section prose metrics (stripped word/sentence counts, mega-lines,
    em-dashes, ``\\emph{}`` density, ``\\%`` / ``\\pm``, inline math,
    rhetorical questions, citation walls, "rather than" constructions);
  * lexical and structural AI-fingerprint hits driven by ``ai_lexicon.json``
    (with a graceful built-in fallback if the lexicon file is absent);
  * Introduction and Conclusions compliance gates (AST/SCI standards);
  * Abstract defensiveness gate (unrequested self-sabotage phrases and
    draft repository placeholders; ``--mode draft|submit``);
  * source-coverage gate (never silently PASS a 0-word / 0-section file;
    ``--allow-fragment`` opts in to intentional fragment inspection);
  * recursive ``\\input{}`` / ``\\include{}`` expansion (comment-aware,
    cycle-safe; missing files become warnings, never crashes);
  * Elsevier ``highlights`` environment / 85-character bullet checks;
  * adjacent-section register/seam discontinuity alerts;
  * cross-section verbatim repetition (>= 12 consecutive normalised words);
  * leftover CJK / editing comments (``% <--``, TODO, FIXME, ...).

Design notes
------------
* Python 3.7.3 compatible (standard library only; no walrus, no PEP 585).
* LaTeX ``%`` comments are stripped while escaped ``\\%`` is preserved.
* Display math (``equation``, ``align``, ``gather``, ``multline``,
  ``flalign``, ``eqnarray``, ``\\[...\\]``, ``$$...$$``), ``figure`` bodies,
  ``tabular`` bodies and ``algorithm`` bodies are masked out (length
  preserving, so every offset still maps to the original 1-indexed line)
  when computing *prose* metrics; they are counted separately per section.
* ``false_positive_exclusions`` from the lexicon are honoured with the
  three actions defined by the lexicon schema: ``strip_before_scan``,
  ``exempt_term`` and ``suppress_match`` (same sentence / overlapping span).
* In ``--mode draft`` the bodies of ``\\datareq{...}`` and
  ``\\figplaceholder{...}`` are blanked before prose/AI scoring so draft
  placeholders do not inflate word counts or AI-trace hits.

Usage
-----
    python audit_paper.py paper.tex
    python audit_paper.py paper.tex --lexicon ai_lexicon.json --format both \
        --out audit_report --strict
    python audit_paper.py paper.tex --format json --out report.json
    python audit_paper.py paper.tex --json report.json   # compatibility alias
    python audit_paper.py paper.tex --mode submit --strict
    python audit_paper.py drafts/sec2.tex --allow-fragment

Exit codes: 0 = completed (strict gate passed or strict not requested);
1 = strict mode requested and at least one High/Critical gate failed;
2 = input/usage error (missing input file, unreadable lexicon, ...).
"""

import argparse
import bisect
import io
import json
import math
import os
import re
import sys
from collections import OrderedDict, defaultdict

VERSION = "2.2.0"

# ---------------------------------------------------------------------------
# Generic constants
# ---------------------------------------------------------------------------

SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}
SEVERITY_LABEL = {
    "critical": "Critical",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
    "info": "Info",
}

CJK_RE = re.compile(
    u"[\u2e80-\u2fdf\u3000-\u303f\u3040-\u30ff\u3100-\u312f"
    u"\u3200-\u32ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
    u"\ufe30-\ufe4f\uff00-\uffef]"
)

EDITING_MARKER_RE = re.compile(
    r"<--|-->|(?i:\b(?:TODO|FIXME|CHECKME)\b)|\bXXX\b"
)

MEGA_LINE_CHARS = 400
MEGA_LINE_MIN_WORDS = 30

MAJOR_KINDS = (
    "abstract",
    "introduction",
    "related_work",
    "problem_formulation",
    "methodology",
    "experiments",
    "discussion",
    "conclusions",
)

# Rating bands (AI-trace score, 0-100)
AI_RATING_BANDS = (
    (10.0, "Clean"),
    (25.0, "Low"),
    (45.0, "Medium"),
    (70.0, "High"),
)

DEFAULT_AI_SCORE_THRESHOLD = 45.0

# ---------------------------------------------------------------------------
# v2.0 additions: \input/\include expansion, fragment coverage, draft mode
# ---------------------------------------------------------------------------

INPUT_INCLUDE_RE = re.compile(r"\\(?:input|include)\s*\{([^{}]+)\}")
DOC_BEGIN_RE = re.compile(r"\\begin\s*\{document\}")
PLACEHOLDER_MACRO_RE = re.compile(r"\\(?:datareq|figplaceholder)\b\*?")

# Abstract defensiveness rules: (id, regex, kind, severe)
#   kind == "hard"  -> defensive self-sabotage phrase
#   kind == "warn"  -> trade-off phrase that belongs in the body/limitations
ABSTRACT_DEFENSIVE_RULES = [
    ("leaving_open", r"leaving\s+[^.,;]{1,60}\s+open", "hard", True),
    ("unmeasured", r"\bunmeasured\b", "hard", True),
    ("not_measured", r"\bnot\s+measured\b", "hard", True),
    ("not_profiled", r"\bnot\s+profiled\b", "hard", True),
    ("unprofiled", r"\bunprofiled\b", "hard", True),
    ("higher_tail_latency", r"\bhigher\s+tail\s+latency\b", "warn", False),
    ("no_claimed", r"\bno\s+[^.,;]{1,40}\s+(?:savings?\s+)?claimed\b", "hard", False),
    ("without_claiming", r"\bwithout\s+claiming\b", "hard", True),
    ("claim_neither", r"\bclaim\s+neither\b", "hard", True),
    ("remains_open",
     r"\bremains?\s+(?:open|unverified|unvalidated|untested)\b", "hard", False),
]
ABSTRACT_DEFENSIVE_COMPILED = [
    (rid, re.compile(pat, re.I), kind, severe)
    for (rid, pat, kind, severe) in ABSTRACT_DEFENSIVE_RULES
]
REPOSITORY_PLACEHOLDER_RE = re.compile(
    r"\[PLACEHOLDER:[^\]]*repository[^\]]*\]", re.I
)
UNAUDITED_DETAIL = (
    "UNAUDITED: 0 words or 0 sections; pass --allow-fragment only for "
    "intentional fragment inspection"
)

# ---------------------------------------------------------------------------
# v2.1 additions: sentence-length gate, body defensiveness, recurring motifs
# ---------------------------------------------------------------------------

SENTENCE_WARN_WORDS_DEFAULT = 65
SENTENCE_FAIL_WORDS_DEFAULT = 80
SENTENCE_DETAIL_MIN_WORDS = 40

# Defensive admissions counted in main body prose (v2.1 body-density warning).
BODY_DEFENSIVE_TERMS = [
    ("unverified", r"\bunverified\b"),
    ("unresolved", r"\bunresolved\b"),
    ("leaves open", r"\bleaves\s+open\b"),
    ("remains open", r"\bremains\s+open\b"),
    ("unrecorded", r"\bunrecorded\b"),
    ("unavailable", r"\bunavailable\b"),
    ("omits", r"\bomits\b"),
    ("does not assert", r"\bdoes\s+not\s+assert\b"),
    ("cannot verify", r"\bcannot\s+verify\b"),
    ("pending", r"\bpending\b"),
]
BODY_DEFENSIVE_COMPILED = [
    (label, re.compile(pat, re.I)) for (label, pat) in BODY_DEFENSIVE_TERMS
]
BODY_DEFENSIVE_WARN_COUNT = 8

# Advisory cross-section motif repetition (normalised 4-grams).
MOTIF_NGRAM = 4
MOTIF_MIN_SECTIONS = 4
MOTIF_MAX_ROWS = 10
MOTIF_STOPWORDS = frozenset(
    "a about above after again against all also am an and any are as at be "
    "because been before being below between both but by can could did do "
    "does doing down during each few for from further had has have having he "
    "her here hers herself him himself his how i if in into is it its itself "
    "just me more most my myself no nor not now of off on once only or other "
    "our ours ourselves out over own same she should so some such than that "
    "the their theirs them themselves then there these they this those "
    "through to too under until up very was we were what when where which "
    "while who whom why will with would you your yours yourself yourselves "
    "may might must shall via per within without across among upon toward "
    "towards however moreover therefore thus hence else etc figure figures "
    "fig figs table tables section sections equation equations eq eqs shown "
    "show shows given give gives using used use based respectively although "
    "though whereas".split()
)

# ---------------------------------------------------------------------------
# Lexicon threshold defaults (mirrors ai_lexicon.json section_thresholds)
# ---------------------------------------------------------------------------

LEXICON_THRESHOLD_DEFAULTS = {
    "abstract": {
        "min_words": 150,
        "max_words": 260,
        "max_emdash": 0,
        "max_emph_per_1k": 0.0,
        "max_pct_in_intro": 3,
        "max_pm_in_intro": 1,
        "max_cites_per_sentence": 0.5,
        "max_display_eq_in_intro": 0,
        "max_tables_in_intro": 0,
        "mega_line_chars": 1000,
        "seam_emdash_jump": 2.0,
    },
    "introduction": {
        "min_words": 600,
        "max_words": 1800,
        "max_emdash": 0,
        "max_emph_per_1k": 2.0,
        "max_pct_in_intro": 2,
        "max_pm_in_intro": 0,
        "max_cites_per_sentence": 1.5,
        "max_display_eq_in_intro": 1,
        "max_tables_in_intro": 1,
        "mega_line_chars": 1000,
        "seam_emdash_jump": 2.0,
    },
    "conclusions": {
        "min_words": 180,
        "max_words": 600,
        "max_emdash": 0,
        "max_emph_per_1k": 2.0,
        "max_pct_in_intro": 2,
        "max_pm_in_intro": 0,
        "max_cites_per_sentence": 0.5,
        "max_display_eq_in_intro": 0,
        "max_tables_in_intro": 0,
        "mega_line_chars": 1000,
        "seam_emdash_jump": 2.0,
    },
    "general": {
        "min_words": 3500,
        "max_words": 15000,
        "max_emdash": 4,
        "max_emph_per_1k": 2.5,
        "max_pct_in_intro": 3,
        "max_pm_in_intro": 1,
        "max_cites_per_sentence": 1.5,
        "max_display_eq_in_intro": 1,
        "max_tables_in_intro": 1,
        "mega_line_chars": 1000,
        "seam_emdash_jump": 2.0,
        "max_sentence_words": 65,
        "min_avg_sentence_words": 10,
        "max_avg_sentence_words": 32,
        "seam_emph_jump": 2.0,
    },
}

THRESHOLD_ALIASES = {
    "min_words": ["words_min", "minimum_words", "min_word_count", "optimal_min", "min"],
    "max_words": ["words_max", "maximum_words", "max_word_count", "optimal_max", "fail_above", "max"],
    "max_emdash": ["max_em_dashes", "max_em_dash", "em_dash_max", "emdash_max"],
    "max_emph_per_1k": ["max_emph", "emph_per_1k_max"],
    "max_pct_in_intro": ["max_percent", "max_pct", "percent_max"],
    "max_pm_in_intro": ["max_pm", "pm_max"],
    "max_cites_per_sentence": ["max_cites_per_sent", "cites_per_sentence_max"],
    "max_display_eq_in_intro": ["max_display_eq", "max_display_equations", "display_eq_max"],
    "max_tables_in_intro": ["max_tables", "tables_max"],
    "mega_line_chars": ["max_line_chars", "mega_line_max_chars"],
    "seam_emdash_jump": ["seam_em_dash_jump", "max_seam_emdash_jump"],
    "seam_emph_jump": ["max_seam_emph_jump"],
    "max_sentence_words": ["max_sentence_length_words"],
    "min_avg_sentence_words": ["min_avg_sentence_length"],
    "max_avg_sentence_words": ["max_avg_sentence_length"],
}

# ---------------------------------------------------------------------------
# Built-in minimal fallback lexicon (used only when ai_lexicon.json is absent
# or malformed).  It is intentionally small but aligned with the toolkit.
# ---------------------------------------------------------------------------

_FALLBACK_STRIP_PATTERNS = [
    ("fp_latex_cite_strip", r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{[^}]*\}", "i",
     "Citation keys/titles are not prose."),
    ("fp_latex_ref_strip", r"\\(?:label|ref|eqref|autoref|cref|Cref|pageref)\{[^}]*\}", "i",
     "Reference labels are not prose."),
    ("fp_latex_path_strip",
     r"\\(?:includegraphics|url|href|bibitem|input|include|bibliography|bibliographystyle)(?:\[[^\]]*\])?\{[^}]*\}",
     "i", "File paths, URLs and bib keys are not prose."),
    ("fp_latex_comment_strip", r"(?<!\\)%[^\n]*", "",
     "Comments are stripped; escaped percent is kept."),
    ("fp_math_inline_strip", r"(?<!\\)\$[^$\n]*\$", "", "Inline math is not prose."),
    ("fp_math_display_strip",
     r"\\begin\{(?:equation|align|gather|multline|eqnarray)\*?\}.*?\\end\{(?:equation|align|gather|multline|eqnarray)\*?\}",
     "s", "Display math is not prose."),
    ("fp_bibliography_strip",
     r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}|\\bibliography\{[^}]*\}", "s",
     "Bibliography is not prose."),
    ("fp_frontmatter_strip",
     r"\\(?:author|address|affiliation|email|orcid|thanks|tblfootnote|keywords)\{[^}]*\}", "i",
     "Front-matter metadata is not prose."),
    ("fp_code_identifiers", r"\\texttt\{[^}]*\}|\b[a-zA-Z]+_[a-zA-Z0-9_]+\b", "i",
     "Code identifiers are not prose."),
]

_FALLBACK_EXEMPT_PATTERNS = [
    ("fp_emph_latin", r"\\emph\{(?:et\s+al\.?|i\.e\.|e\.g\.|vs\.?|cf\.?|ad\s+hoc)\}", "i"),
    ("fp_robust_control", r"\brobust(?:ness|ly)?\b", "i"),
    ("fp_optimal_control",
     r"\boptimi[sz](?:e|es|ed|ing|ation)\b|\boptimal(?:ly)?\b|\bsuboptimal(?:ly)?\b", "i"),
    ("fp_stable_control",
     r"\bstab(?:le|ly|ility|ilize|ilizes|ilized|ilizing|ilization)\b", "i"),
    ("fp_standard_domain_terms",
     r"\bstate[- ]of[- ]the[- ]art\b|\bnext[- ]generation\b|\bautonomous\b|"
     r"\bdeep\s+reinforcement\s+learning\b|\bmodel[- ]predictive\s+control\b", "i"),
    ("fp_vocab_no_duplicate_penalty", r"\b(?:et\s+al\.|i\.e\.|e\.g\.)\b", "i"),
]

_FALLBACK_SUPPRESS_PATTERNS = [
    ("fp_comprehensive_survey", r"\bcomprehensive\s+(?:survey|review|overview|assessment|evaluation|benchmark|comparison)\b",
     "i", ["comprehensive(?:ly)?"]),
    ("fp_landscape_ml",
     r"\b(?:loss|fitness|optimization|objective|energy|reward|policy|hyperparameter|parameter)\s+landscape\b",
     "i", ["landscape(?:s)?"]),
    ("fp_landscape_layout", r"\blandscape\s+(?:orientation|format|page|figure|mode)\b", "i",
     ["landscape(?:s)?"]),
    ("fp_pivot_matrix",
     r"\bpivot(?:s|ed|ing)?\b|\bpartial\s+pivot(?:ing)?\b|\bpivot\s+(?:element|row|column|point|selection)\b",
     "i", ["pivotal"]),
    ("fp_leverage_stats",
     r"\bleverage\s+(?:score|scores|values?|sampling|estimator|function|distribution)\b|\bhigh[- ]leverage\b",
     "i", ["leverag(?:e|es|ed|ing)"]),
    ("fp_beacon_avionics",
     r"\b(?:radar|IFF|TACAN|transponder|navigation|homing|landing)\s+beacons?\b|"
     r"\bbeacon\s+(?:code|signal|transponder|track|mode)\b",
     "i", ["beacon"]),
    ("fp_arbitration_bus",
     r"\b(?:bus|channel|memory|medium|media|packet|cache)\s+arbitrat(?:ion|e)\b|\barbiter\b",
     "i", ["arbitrate(?:s|d|ing)?"]),
    ("fp_harness_hardware",
     r"\b(?:wiring|umbilical|electrical|cable|sensor|test)\s+harness(?:es)?\b", "i",
     ["harness(?:es|ed|ing)?"]),
    ("fp_saliency_vision",
     r"\bsaliency\b|\bsalient\s+(?:features?|regions?|cues?|maps?|points?|detection|object)\b",
     "i", ["salient"]),
    ("fp_radar_echo",
     r"\b(?:radar|target|strong|weak|ground|sea|surface)\s+echo(?:es)?\b", "i",
     [r"echo(?:ing|es|ed)\s+(?:the|this|that|earlier|prior)\b"]),
    ("fp_aircraft_brake",
     r"\b(?:air|speed|dive|wheel|landing|emergency|aerodynamic)\s+brake\b", "i",
     ["hard_brake"]),
    ("fp_error_budget_gnc",
     r"\b(?:navigation|pointing|attitude|tracking|control|timing|sensor|angular|line-of-sight)\s+error\s+budget\b",
     "i", ["explicit_error_budget"]),
]

FALLBACK_LEXICON_RAW = {
    "meta": {"name": "builtin-minimal-fallback", "version": VERSION},
    "excess_vocab": {
        "delve(?:s|d|ing)?": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback",
            "replacement_hint": "Replace with study/analyze/examine/investigate, or delete.",
        },
        "underscore(?:s|d|ing)?": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback",
            "replacement_hint": "Use show/confirm/quantify, or state the finding directly.",
        },
        "showcase(?:s|d|ing)?": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback",
            "replacement_hint": "Use demonstrate/evaluate/report, or give the measured result.",
        },
        "intricate(?:ly)?": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback",
            "replacement_hint": "Describe the actual mechanism or complexity.",
        },
        "pivotal": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback",
            "replacement_hint": "Name the specific effect or quantity.",
        },
        "testament": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback", "replacement_hint": "State the evidence directly.",
        },
        "meticulous(?:ly)?": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback", "replacement_hint": "Describe the procedure or delete.",
        },
        "tapestry": {
            "category": "style_word", "severity": "high", "weight": 1.0,
            "source": "fallback", "replacement_hint": "Replace with the concrete set of items.",
        },
        "foster(?:s|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use enable/support/promote or be specific.",
        },
        "garner(?:s|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use obtain/attract/receive.",
        },
        "surpass(?:es|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Report the comparison and numbers.",
        },
        "encompass(?:es|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use include/cover/consist of.",
        },
        "comprehensive(?:ly)?": {
            "category": "style_word", "severity": "medium", "weight": 0.7,
            "source": "fallback", "replacement_hint": "State what was compared or evaluated.",
        },
        "crucial(?:ly)?": {
            "category": "style_word", "severity": "medium", "weight": 0.7,
            "source": "fallback", "replacement_hint": "Explain why it matters, or delete.",
        },
        "realm(?:s)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use field/domain/area.",
        },
        "landscape(?:s)?": {
            "category": "style_word", "severity": "medium", "weight": 0.7,
            "source": "fallback", "replacement_hint": "Use field/area or a specific noun.",
        },
        "bolster(?:s|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use strengthen/support or give the evidence.",
        },
        "elevate(?:s|d|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use increase/raise or be specific.",
        },
        "unveil(?:s|ed|ing)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use present/propose/introduce.",
        },
        "paramount": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "State the priority or delete.",
        },
        "unprecedented": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Quantify the improvement instead.",
        },
        "unparalleled": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Quantify the improvement instead.",
        },
        "seamless(?:ly)?": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Describe the actual integration.",
        },
        "holistic(?:ally)?": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Name the components or delete.",
        },
        "transformative": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "State the measured effect.",
        },
        "groundbreaking": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "State the contribution plainly.",
        },
        "revolutioniz(?:e|es|ed|ing)": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "State the contribution plainly.",
        },
        "paradigm shift(?:s|ed|ing)?": {
            "category": "promotional_puffery", "severity": "medium", "weight": 1.0,
            "source": "fallback", "replacement_hint": "State the change in method plainly.",
        },
        "pav(?:e|es|ed|ing) the way": {
            "category": "metaphor", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Use enables/supports, or delete.",
        },
        "shed(?:s|ding)? light": {
            "category": "metaphor", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Use clarify/explain.",
        },
        "play(?:s|ed|ing)?\\s+a\\s+(?:crucial|pivotal|vital|key|central)\\s+role": {
            "category": "metaphor", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "State the mechanism directly.",
        },
        "it\\s+is\\s+worth\\s+noting\\s+that": {
            "category": "rhetorical_filler", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Delete the opener and state the fact.",
        },
        "a\\s+myriad\\s+of": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use many or a number, or list them.",
        },
        "a\\s+plethora\\s+of": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use many or list them.",
        },
        "in\\s+the\\s+realm\\s+of": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use in.",
        },
        "ever[-\\s]evolving": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "State the specific change or delete.",
        },
        "rapidly evolving": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Cite the specific development or delete.",
        },
        "bridge?s? the gap": {
            "category": "metaphor", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "State what is addressed.",
        },
        "bridg(?:e|es|ed|ing) the gap": {
            "category": "metaphor", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "State what is addressed.",
        },
        "game[-\\s]chang(?:er|ers|ing)": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "State the measured effect.",
        },
        "cutting[-\\s]edge": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Use state-of-the-art or a specific method.",
        },
        "at the forefront": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Delete or state the specific advance.",
        },
        "unleash(?:es|ed|ing)?": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Use enable/allow or delete.",
        },
        "unlock(?:s|ed|ing)?": {
            "category": "promotional_puffery", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Use enable/allow or delete.",
        },
        "interplay": {
            "category": "style_word", "severity": "medium", "weight": 0.8,
            "source": "fallback", "replacement_hint": "Name the interacting quantities.",
        },
        "deep dive": {
            "category": "metaphor", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Use detailed analysis/ablation.",
        },
        "cornerstone": {
            "category": "metaphor", "severity": "medium", "weight": 0.9,
            "source": "fallback", "replacement_hint": "Name the component or delete.",
        },
    },
    "structural_patterns": [
        {
            "id": "em_dash_pair",
            "name": "Dramatic paired em-dash parenthetical",
            "regex": "---[^-\\n]{1,180}---",
            "flags": "i", "severity": "high", "weight": 1.6, "category": "em_dash",
            "hint": "Rewrite as a separate sentence, a comma clause, or parentheses.",
        },
        {
            "id": "em_dash_prose",
            "name": "Any literal triple-hyphen em dash in prose",
            "regex": "---",
            "flags": "i", "severity": "medium", "weight": 0.5, "category": "em_dash",
            "hint": "Use '--' for en dash; avoid em dashes in engineering prose.",
        },
        {
            "id": "negative_parallelism_not_just_but",
            "name": "Negative parallelism (not just ... but)",
            "regex": "\\bnot\\s+(?:just|only|merely)\\b[^.\\n]{1,60}\\bbut\\b",
            "flags": "i", "severity": "high", "weight": 1.2, "category": "negative_parallelism",
            "hint": "State the claim directly without the contrast slogan.",
        },
        {
            "id": "negative_parallelism_not_x_but_y",
            "name": "Negative parallelism (not a X, but a Y)",
            "regex": "\\bnot\\s+(?:a|an|the)\\s+[\\w-]+(?:\\s+[\\w-]+){0,3}\\s*,?\\s+but\\s+(?:a|an|the|to)\\b",
            "flags": "i", "severity": "high", "weight": 1.1, "category": "negative_parallelism",
            "hint": "State what the method is rather than what it is not.",
        },
        {
            "id": "pseudo_cleft_what_is",
            "name": "Pseudo-cleft slogan (What ... is ...)",
            "regex": "\\bwhat\\s+(?:replaces|matters|distinguishes|drives|makes|separates|links|remains)\\b[^.\\n]{1,60}\\bis\\b",
            "flags": "i", "severity": "high", "weight": 1.0, "category": "pseudo_cleft",
            "hint": "Rewrite as a direct declarative sentence.",
        },
        {
            "id": "expletive_it_is_important_to",
            "name": "Expletive discourse opener (It is important/worth ...)",
            "regex": "\\bit\\s+(?:is|should\\s+be)\\s+(?:important|worth|noteworthy|necessary)\\s+(?:to\\s+)?(?:note|distinguish|mention|emphasize|stress)\\b",
            "flags": "i", "severity": "medium", "weight": 0.8, "category": "discourse_opener",
            "hint": "Delete the opener and state the point.",
        },
        {
            "id": "not_a_heuristic",
            "name": "Defensive disclaimer (not a heuristic)",
            "regex": "\\bnot\\s+a\\s+(?:heuristic|rule|trick|gimmick)\\b",
            "flags": "i", "severity": "medium", "weight": 0.8, "category": "defensive_disclaimer",
            "hint": "Replace the denial with the property or assumption that justifies it.",
        },
        {
            "id": "without_claiming",
            "name": "Defensive disclaimer (without claiming)",
            "regex": "\\bwithout\\s+claiming\\b",
            "flags": "i", "severity": "medium", "weight": 0.9, "category": "defensive_disclaimer",
            "hint": "State the scope of the claim once, in the limitations or assumptions.",
        },
        {
            "id": "no_metric_claimed",
            "name": "Defensive disclaimer (no ... is claimed)",
            "regex": "\\bno\\s+[^.\\n]{1,40}?\\s+(?:is|are)\\s+claimed\\b",
            "flags": "i", "severity": "medium", "weight": 0.9, "category": "defensive_disclaimer",
            "hint": "State the scope once rather than adding defensive disclaimers.",
        },
        {
            "id": "hard_brake",
            "name": "Literary metaphor (hard brake)",
            "regex": "\\bhard\\s+brake\\b",
            "flags": "i", "severity": "medium", "weight": 0.8, "category": "metaphor",
            "hint": "Replace with the concrete condition or action.",
        },
        {
            "id": "suggests_that_may",
            "name": "Nested modal hedging (suggests that ... may)",
            "regex": "\\bsuggest(?:s|ing)?\\s+that\\b[^.\\n]{1,80}\\bmay\\b",
            "flags": "i", "severity": "high", "weight": 0.9, "category": "modal_hedging",
            "hint": "Report the estimate and interval; use one modal at most.",
        },
        {
            "id": "overall_opener",
            "name": "Discourse opener (Overall,)",
            "regex": "\\bOverall,\\s",
            "flags": "i", "severity": "medium", "weight": 0.6, "category": "discourse_opener",
            "hint": "Delete the opener; the sentence can stand on its own.",
        },
        {
            "id": "notably_opener",
            "name": "Discourse opener (Notably,)",
            "regex": "\\bNotably,\\s",
            "flags": "i", "severity": "medium", "weight": 0.6, "category": "discourse_opener",
            "hint": "Delete the opener and state the observation.",
        },
        {
            "id": "taken_together_opener",
            "name": "Discourse opener (Taken together,)",
            "regex": "\\bTaken\\s+together,\\s",
            "flags": "i", "severity": "medium", "weight": 0.6, "category": "discourse_opener",
            "hint": "Delete the opener and state what the results show.",
        },
        {
            "id": "in_summary_opener",
            "name": "Discourse opener (In summary / In conclusion)",
            "regex": "\\b(?:In\\s+summary|In\\s+conclusion|To\\s+summarize),\\s",
            "flags": "i", "severity": "medium", "weight": 0.7, "category": "discourse_opener",
            "hint": "Delete the opener.",
        },
        {
            "id": "cjk_comment",
            "name": "CJK characters in a LaTeX comment",
            "regex": "%[^\\n]*[\\u4e00-\\u9fff]",
            "flags": "i", "severity": "medium", "weight": 0.9, "category": "register_seam",
            "hint": "Run on raw source; delete all editing comments before submission.",
        },
        {
            "id": "editing_comment_marker",
            "name": "Editing comment marker (<--, TODO, FIXME, XXX)",
            "regex": "%[^\\n]*(?:<--|-->|TODO|FIXME|XXX)",
            "flags": "i", "severity": "medium", "weight": 0.8, "category": "register_seam",
            "hint": "Run on raw source; delete before submission.",
        },
        {
            "id": "unwrapped_mega_line",
            "name": "Unwrapped mega-line (>800 chars)",
            "regex": "^[^\\n]{801,}$",
            "flags": "m", "severity": "medium", "weight": 0.6, "category": "register_seam",
            "hint": "Normalize wrapping to ~80-100 columns.",
        },
        {
            "id": "stray_single_letter_line",
            "name": "Stray single-letter line",
            "regex": "^[ \\t]*[a-z][ \\t]*$",
            "flags": "m", "severity": "low", "weight": 0.6, "category": "register_seam",
            "hint": "Delete stray characters; check the surrounding paragraph.",
        },
        {
            "id": "caption_label_comma",
            "name": "Caption sub-label comma typo ((a), Label)",
            "regex": "\\([a-h]\\),\\s+[A-Z]",
            "flags": "", "severity": "low", "weight": 0.5, "category": "register_seam",
            "hint": "In captions use '(a) Label' without the comma.",
        },
    ],
    "false_positive_exclusions": (
        [{"id": i, "pattern": p, "flags": f, "applies_to": ["*"],
          "action": "strip_before_scan", "reason": r} for (i, p, f, r) in _FALLBACK_STRIP_PATTERNS]
        + [{"id": i, "pattern": p, "flags": f, "applies_to": ["*"],
            "action": "exempt_term", "reason": "Technical term exempt."}
           for (i, p, f) in _FALLBACK_EXEMPT_PATTERNS]
        + [{"id": i, "pattern": p, "flags": f, "applies_to": a,
            "action": "suppress_match", "reason": "Domain-specific false positive."}
           for (i, p, f, a) in _FALLBACK_SUPPRESS_PATTERNS]
    ),
}


# ---------------------------------------------------------------------------
# Small text utilities
# ---------------------------------------------------------------------------

def ensure_utf8_streams():
    """Best-effort UTF-8 reconfiguration of stdout/stderr (Windows cp1252)."""
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def eprint(*args):
    sys.stderr.write(" ".join(str(a) for a in args) + "\n")


def read_text_file(path):
    with io.open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        raw = fh.read()
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    return raw


def split_doc_lines(raw_text):
    lines = raw_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def split_line_comment(line):
    """Return (clean_line, comment_text_or_None).

    The clean line is padded with spaces to the original length so that every
    character offset still maps to the same column / line.  A ``%`` preceded
    by an even number of backslashes starts a comment; ``\\%`` is preserved.
    """
    n = len(line)
    i = 0
    while i < n:
        if line[i] == "%":
            bs = 0
            j = i - 1
            while j >= 0 and line[j] == "\\":
                bs += 1
                j -= 1
            if bs % 2 == 0:
                return line[:i] + " " * (n - i), line[i:]
        i += 1
    return line, None


# ---------------------------------------------------------------------------
# Recursive \input{} / \include{} expansion
# ---------------------------------------------------------------------------

def _resolve_input_path(name, current_dir, root_dir):
    """Resolve an \input/\include argument to an existing file, or None."""
    target = (name or "").strip().strip('"')
    if not target:
        return None
    target = target.replace("\\", os.sep)
    variants = [target]
    if not target.lower().endswith(".tex"):
        variants.append(target + ".tex")
    for base in (current_dir, root_dir):
        if not base:
            continue
        for variant in variants:
            cand = os.path.normpath(os.path.join(base, variant))
            if os.path.isfile(cand):
                return cand
    return None


def _rel_display_path(abs_path, root_dir):
    try:
        rel = os.path.relpath(abs_path, root_dir)
    except ValueError:
        rel = abs_path
    return rel.replace("\\", "/")


def expand_tex_inputs(path, seen=None, base_dir=None):
    """Recursively expand ``\\input{...}`` / ``\\include{...}`` in *path*.

    The argument may omit the ``.tex`` extension.  Commented-out lines (and
    trailing comments) are never expanded.  Cycles are broken by tracking the
    active include stack in *seen*; a missing target is reported in the
    warning list rather than raising.

    Returns a tuple ``(expanded_text, expanded_files, warnings, missing)``:
    * ``expanded_text`` -- source text with includes spliced inline;
    * ``expanded_files`` -- display paths (relative to *base_dir*) of every
      file read, starting with *path* itself;
    * ``warnings`` -- human-readable warning strings;
    * ``missing`` -- dicts ``{target, referenced_in, line}`` for missing files.

    On a single-file manuscript with no ``\\input``/``\\include`` directives the
    returned text is byte-for-byte the comment/CRLF-normalised input.
    """
    abs_path = os.path.abspath(path)
    current_dir = os.path.dirname(abs_path)
    root_dir = base_dir if base_dir is not None else current_dir
    stack = seen if seen is not None else set()

    key = os.path.normcase(abs_path)
    if key in stack:
        warnings = ["Circular \\input/\\include detected: %s; skipped." % abs_path]
        return "", [], warnings, []
    branch_seen = set(stack)
    branch_seen.add(key)

    raw = read_text_file(abs_path)
    rel_here = _rel_display_path(abs_path, root_dir)
    files = [rel_here]
    warnings = []
    missing = []

    if "\\input" not in raw and "\\include" not in raw:
        return raw, files, warnings, missing

    out_lines = []
    for line_no, line in enumerate(raw.split("\n"), 1):
        clean, comment = split_line_comment(line)
        if "\\input" not in clean and "\\include" not in clean:
            out_lines.append(line)
            continue
        pieces = []
        pos = 0
        for m in INPUT_INCLUDE_RE.finditer(clean):
            pieces.append(clean[pos:m.start()])
            target = m.group(1)
            resolved = _resolve_input_path(target, current_dir, root_dir)
            if resolved is None:
                msg = ("Missing \\input/\\include file '%s' referenced in %s "
                       "line %d; skipped." % (target.strip(), rel_here, line_no))
                warnings.append(msg)
                missing.append({
                    "target": target.strip(),
                    "referenced_in": rel_here,
                    "line": line_no,
                })
            else:
                sub_text, sub_files, sub_warn, sub_missing = expand_tex_inputs(
                    resolved, branch_seen, root_dir
                )
                for sf in sub_files:
                    if sf not in files:
                        files.append(sf)
                warnings.extend(sub_warn)
                missing.extend(sub_missing)
                pieces.append(sub_text)
            pos = m.end()
        pieces.append(clean[pos:])
        expanded_code = "".join(pieces)
        if comment is not None:
            expanded_line = expanded_code.rstrip() + comment
        else:
            expanded_line = expanded_code
        out_lines.append(expanded_line)
    return "\n".join(out_lines), files, warnings, missing


def blank_placeholder_macros_in_lines(clean_lines):
    """Blank ``\\datareq{...}`` / ``\\figplaceholder{...}`` (length-preserving)."""
    out = []
    for line in clean_lines:
        if "\\datareq" not in line and "\\figplaceholder" not in line:
            out.append(line)
            continue
        chars = list(line)
        n = len(line)
        for m in PLACEHOLDER_MACRO_RE.finditer(line):
            start = m.start()
            end = m.end()
            j = end
            while j < n and line[j] in " \t":
                j += 1
            if j < n and line[j] == "{":
                end = braced_end_index(line, j)
            for k in range(start, min(end, n)):
                if chars[k] != "\n":
                    chars[k] = " "
        out.append("".join(chars))
    return out


def prepare_document(raw_text):
    lines = split_doc_lines(raw_text)
    clean_lines = []
    comments = []
    for line in lines:
        clean, comment = split_line_comment(line)
        clean_lines.append(clean)
        comments.append(comment)
    line_starts = []
    pos = 0
    for line in clean_lines:
        line_starts.append(pos)
        pos += len(line) + 1
    clean_text = "\n".join(clean_lines)
    return {
        "lines": lines,
        "clean_lines": clean_lines,
        "comments": comments,
        "line_starts": line_starts,
        "clean_text": clean_text,
    }


def offset_to_line(line_starts, offset):
    if not line_starts:
        return 1
    if offset < 0:
        offset = 0
    return bisect.bisect_right(line_starts, offset)


def extract_braced(text, open_idx):
    """Return the content between the brace at *open_idx* and its match.

    Handles nested braces and backslash-escaped characters.  Returns '' when
    *open_idx* does not point at '{'.  When unbalanced, returns the remainder.
    """
    n = len(text)
    if open_idx < 0 or open_idx >= n or text[open_idx] != "{":
        return ""
    depth = 0
    i = open_idx
    while i < n:
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1:i]
        i += 1
    return text[open_idx + 1:]


def braced_end_index(text, open_idx):
    """Return the index just after the matching '}' (or len(text))."""
    content = extract_braced(text, open_idx)
    close_idx = open_idx + 1 + len(content)
    if close_idx < len(text) and text[close_idx] == "}":
        return close_idx + 1
    return len(text)


def collapse_ws(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def blank_keep_newlines(s, ch=" "):
    return re.sub(r"[^\n]", ch, s)


def blank_pattern(pattern, text, ch=" "):
    return pattern.sub(lambda m: blank_keep_newlines(m.group(0), ch), text)


def blank_spans(text, spans, ch=" "):
    if not spans:
        return text
    out = []
    last = 0
    for a, b in sorted(spans):
        if a < last:
            a = last
        if b <= a:
            continue
        if a > len(text):
            break
        b = min(b, len(text))
        out.append(text[last:a])
        out.append(re.sub(r"[^\n]", ch, text[a:b]))
        last = b
    out.append(text[last:])
    return "".join(out)


def truncate(text, max_len=100):
    s = collapse_ws(text)
    if len(s) <= max_len:
        return s
    return s[: max(0, max_len - 3)] + "..."


def round_to(x, ndigits=3):
    try:
        return round(float(x), ndigits)
    except Exception:
        return x


# ---------------------------------------------------------------------------
# LaTeX masking helpers
# ---------------------------------------------------------------------------

DISPLAY_MATH_ENV_RE = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|flalign\*?|"
    r"eqnarray\*?|displaymath|dmath\*?)\}.*?\\end\{\1\}",
    re.S,
)
BRACKET_DISPLAY_RE = re.compile(r"(?<!\\)\\\[.*?(?<!\\)\\\]", re.S)
DOLLAR_DISPLAY_RE = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$", re.S)
PROSE_ENV_RE = re.compile(
    r"\\begin\{(figure\*?|tabular\*?|tabularx|algorithm\*?|verbatim|lstlisting)\}"
    r".*?\\end\{\1\}",
    re.S,
)
PROSE_ENV_NAMES = ("figure", "tabular", "tabularx", "algorithm", "verbatim", "lstlisting")
DISPLAY_BEGIN_RE = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|flalign\*?|"
    r"eqnarray\*?|displaymath|dmath\*?)\}"
)
TABLE_ENV_RE = re.compile(r"\\begin\{(table\*?)\}.*?\\end\{\1\}", re.S)
TABULAR_ENV_RE = re.compile(r"\\begin\{(tabular\*?|tabularx)\}.*?\\end\{\1\}", re.S)
CAPTION_START_RE = re.compile(
    r"\\(?:caption|subcaption|captionof)\*?\s*(?:\[[^\]]*\])?\s*(?:\{[^{}]*\}\s*)?\{"
)
HEADING_START_RE = re.compile(
    r"\\(?:sub){0,2}section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{"
)
SUBSECTION_START_RE = re.compile(
    r"\\(?:sub){1,2}section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{"
)
ENV_MARKER_RE = re.compile(r"\\(?:begin|end)\s*\{[^{}]*\}")
CITE_RE = re.compile(r"\\cite[a-zA-Z]*\*?\s*(?:\[[^\]]*\]\s*){0,2}\{[^{}]*\}")
REF_LABEL_RE = re.compile(
    r"\\(?:label|ref|eqref|cref|Cref|autoref|pageref|nameref|vref|cpageref|"
    r"subref|labelcref|namecref|lcnamecref)\*?\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}"
)
PATH_CMD_RE = re.compile(
    r"\\(?:url|href|includegraphics|bibliography|bibliographystyle)\*?\s*"
    r"(?:\[[^\]]*\])?\s*\{[^{}]*\}"
)
INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?!\$)(?:\\.|[^$\\])+?(?<!\\)\$(?!\$)")
INLINE_PAREN_MATH_RE = re.compile(r"\\\(.*?\\\)", re.S)

EMPH_START_RE = re.compile(r"\\emph\s*\{")
EMPH_EXEMPT_RE = re.compile(
    r"^(?:et\s+al\.?|i\.e\.?|e\.g\.?|vs\.?|cf\.?|ad\s+hoc)$", re.I
)


def find_heading_spans(text):
    spans = []
    for m in HEADING_START_RE.finditer(text):
        open_idx = m.end() - 1
        end_idx = braced_end_index(text, open_idx)
        spans.append((m.start(), end_idx))
    return spans


def mask_display_math(text):
    t = DISPLAY_MATH_ENV_RE.sub(lambda m: blank_keep_newlines(m.group(0)), text)
    t = BRACKET_DISPLAY_RE.sub(lambda m: blank_keep_newlines(m.group(0)), t)
    t = DOLLAR_DISPLAY_RE.sub(lambda m: blank_keep_newlines(m.group(0)), t)
    return t


def mask_prose(text):
    """Mask display math, figure, tabular and algorithm bodies (length-preserving)."""
    t = mask_display_math(text)
    t = PROSE_ENV_RE.sub(lambda m: blank_keep_newlines(m.group(0)), t)
    return t


def find_caption_spans(text):
    """Return (outer_start, content_start, content_end_exclusive) per caption."""
    spans = []
    for m in CAPTION_START_RE.finditer(text):
        open_idx = m.end() - 1
        content = extract_braced(text, open_idx)
        c_start = open_idx + 1
        c_end = c_start + len(content)
        if c_end > len(text):
            c_end = len(text)
        spans.append((m.start(), c_start, c_end))
    return spans


def extract_caption_text(body):
    m = CAPTION_START_RE.search(body)
    if not m:
        return ""
    return extract_braced(body, m.end() - 1)


# ---------------------------------------------------------------------------
# Word and sentence counting
# ---------------------------------------------------------------------------

_UNWRAP_ARG_RE = re.compile(r"\\[A-Za-z@]+\*?(?:\s*\[[^\]]*\])?\s*\{([^{}]*)\}")
_DROP_WITH_ARG_RE = re.compile(
    r"\\(?:url|includegraphics|bibliography|bibliographystyle|"
    r"vspace|hspace|setlength|renewcommand|newcommand|def|let|"
    r"documentclass|usepackage|label|ref|eqref|cref|Cref|autoref|pageref|"
    r"begin|end)\b\*?(?:\s*\[[^\]]*\])?(?:\s*\{[^{}]*\})?"
)
_DROP_NO_ARG_RE = re.compile(
    r"\\(?:item|appendix|centering|small|footnotesize|normalsize|large|Large|"
    r"noindent|indent|par|newline|linebreak|clearpage|newpage|maketitle|"
    r"caption|subcaption|textbf|textit|textrm|emph|mathrm|mathbf|mathcal|"
    r"operatorname|text|quad|qquad|hfill|vfill|toprule|midrule|bottomrule|hline)\b\*?"
)


def clean_tex_for_word_count(text):
    x = text
    x = CITE_RE.sub(" ", x)
    x = REF_LABEL_RE.sub(" ", x)
    x = PATH_CMD_RE.sub(" ", x)
    x = ENV_MARKER_RE.sub(" ", x)
    heading_spans = find_heading_spans(x)
    if heading_spans:
        x = blank_spans(x, heading_spans)
    for _ in range(5):
        new = _UNWRAP_ARG_RE.sub(r" \1 ", x)
        if new == x:
            break
        x = new
    x = re.sub(r"\\[A-Za-z@]+\*?", " ", x)
    x = re.sub(r"\\[^A-Za-z\s]", " ", x)
    x = x.replace("{", " ").replace("}", " ").replace("$", " ").replace("~", " ")
    return x


def word_tokens(text):
    x = clean_tex_for_word_count(text)
    return [w for w in x.split() if re.search(r"[A-Za-z0-9]", w)]


def count_words(text):
    return len(word_tokens(text))


_ABBREV_RE = re.compile(
    r"(?i)\b(?:e\.g|i\.e|et\s+al|vs|cf|etc|fig|figs|eq|eqs|sec|secs|subsec|"
    r"tab|ref|refs|no|approx|resp|dr|prof|al|thm|lem|def|assum|prop|cor|"
    r"rem|ch|pp|vol|ed|eds|viz)\."
)
_INITIAL_RE = re.compile(r"\b[A-Z]\.")
_SENT_BOUNDARY_RE = re.compile(r"[.!?](?=[\s)\]}\"']|$)")


def build_sentence_mask(prose):
    t = CITE_RE.sub(lambda m: blank_keep_newlines(m.group(0), "C"), prose)
    t = REF_LABEL_RE.sub(lambda m: blank_keep_newlines(m.group(0), "R"), t)
    t = INLINE_MATH_RE.sub(lambda m: blank_keep_newlines(m.group(0), "M"), t)
    t = INLINE_PAREN_MATH_RE.sub(lambda m: blank_keep_newlines(m.group(0), "M"), t)
    heading_spans = find_heading_spans(t)
    if heading_spans:
        t = blank_spans(t, heading_spans, "H")
    t = _ABBREV_RE.sub(lambda m: blank_keep_newlines(m.group(0), "X"), t)
    t = _INITIAL_RE.sub(lambda m: blank_keep_newlines(m.group(0), "X"), t)
    return t


def extract_cite_keys(text):
    keys = []
    seen = set()
    for m in CITE_RE.finditer(text):
        body = m.group(0)
        lb = body.rfind("{")
        rb = body.rfind("}")
        if lb < 0 or rb <= lb:
            continue
        for k in body[lb + 1:rb].split(","):
            k = k.strip()
            if k and k not in seen:
                seen.add(k)
                keys.append(k)
    return keys


ITEM_BOUNDARY_RE = re.compile(r"\\item\b")
PARA_BREAK_RE = re.compile(r"\n[ \t]*\n")


def split_sentences(prose):
    """Return a list of sentence dicts with offsets, word count, cite keys.

    Sentence boundaries are [.!?] followed by whitespace/closing punctuation,
    \\item start positions (enumerate/itemize lists), and paragraph breaks
    (a blank source line always ends a sentence).
    """
    mask = build_sentence_mask(prose)
    boundaries = set()
    for m in _SENT_BOUNDARY_RE.finditer(mask):
        boundaries.add(m.end())
    for m in ITEM_BOUNDARY_RE.finditer(mask):
        boundaries.add(m.start())
    for m in PARA_BREAK_RE.finditer(mask):
        boundaries.add(m.end())
    n = len(mask)
    ordered = sorted(b for b in boundaries if 0 < b < n)
    ordered.append(n)
    spans = []
    start = 0
    for end in ordered:
        if end <= start:
            continue
        if word_tokens(prose[start:end]):
            spans.append((start, end))
        start = end
    sentences = []
    for a, b in spans:
        seg = prose[a:b]
        toks = word_tokens(seg)
        if not toks:
            continue
        sentences.append({
            "start": a,
            "end": b,
            "words": len(toks),
            "cite_keys": extract_cite_keys(seg),
            "cite_count": len(CITE_RE.findall(seg)),
        })
    return sentences


def count_emph(prose):
    """Count \\emph{} excluding Latin abbreviations. Returns (count, total, contents)."""
    non_exempt = 0
    total = 0
    contents = []
    for m in EMPH_START_RE.finditer(prose):
        content = extract_braced(prose, m.end() - 1)
        total += 1
        norm = collapse_ws(content.replace("~", " ")).strip()
        if EMPH_EXEMPT_RE.match(norm):
            continue
        non_exempt += 1
        contents.append(norm)
    return non_exempt, total, contents


def sentence_start_line(prose_text, start_line, start, end):
    """Return the source line of the first word-bearing line in a sentence.

    A section's first sentence starts at offset 0 (before the heading), so
    mapping the raw sentence offset would report the heading line; skip lines
    that contain no prose words (heading, labels) to report the true line.
    """
    seg = prose_text[start:end]
    offset = 0
    for piece in seg.split("\n"):
        if word_tokens(piece):
            return start_line + prose_text.count("\n", 0, start + offset)
        offset += len(piece) + 1
    return start_line + prose_text.count("\n", 0, start)


# ---------------------------------------------------------------------------
# Severity / numeric helpers
# ---------------------------------------------------------------------------

def as_number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        s = value.strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def normalize_severity(value, weight=None, default="medium"):
    if isinstance(value, str):
        v = value.strip().lower()
        mapping = {
            "critical": "critical", "crit": "critical", "fatal": "critical",
            "severe": "critical",
            "high": "high", "major": "high", "error": "high",
            "medium": "medium", "moderate": "medium", "med": "medium",
            "warning": "medium", "warn": "medium",
            "low": "low", "minor": "low",
            "info": "info", "informational": "info", "note": "info",
        }
        if v in mapping:
            return mapping[v]
        if v:
            return default
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        w = float(value)
        if w >= 4:
            return "critical"
        if w >= 3:
            return "high"
        if w >= 2:
            return "medium"
        if w >= 1:
            return "low"
        return "info"
    if weight is not None:
        try:
            w = float(weight)
            if w >= 1.5:
                return "high"
            if w >= 0.7:
                return "medium"
            if w > 0:
                return "low"
        except Exception:
            pass
    return default


def parse_flag_string(flags):
    if flags is None:
        return 0
    if isinstance(flags, int) and not isinstance(flags, bool):
        return flags
    if isinstance(flags, (list, tuple)):
        f = 0
        for item in flags:
            f |= parse_flag_string(item)
        return f
    s = str(flags).strip().lower()
    f = 0
    mapping = {"i": re.I, "m": re.M, "s": re.S, "x": re.X, "u": re.U, "a": re.A}
    for ch in s:
        if ch in mapping:
            f |= mapping[ch]
    return f


def rating_for_score(score):
    for band, label in AI_RATING_BANDS:
        if score < band:
            return label
    return "Critical"


# ---------------------------------------------------------------------------
# Lexicon loading
# ---------------------------------------------------------------------------

class LexiconError(Exception):
    pass


def compile_vocab_term(term):
    t = (term or "").strip()
    if not t:
        return None
    pat = "(?<![A-Za-z0-9_])(?:" + t + ")(?![A-Za-z0-9_])"
    try:
        return re.compile(pat, re.IGNORECASE)
    except re.error:
        try:
            return re.compile(
                "(?<![A-Za-z0-9_])" + re.escape(t) + "(?![A-Za-z0-9_])",
                re.IGNORECASE,
            )
        except re.error:
            return None


def parse_exclusions(raw_exclusions, warnings):
    """Normalise false_positive_exclusions (list or dict) into rule dicts."""
    items = []
    if isinstance(raw_exclusions, list):
        items = list(raw_exclusions)
    elif isinstance(raw_exclusions, dict):
        # Could be a single rule object or a dict id -> rule / list.
        rule_keys = ("pattern", "regex", "match", "text")
        if any(k in raw_exclusions for k in rule_keys) and not any(
            isinstance(v, list) for v in raw_exclusions.values()
        ):
            items = [raw_exclusions]
        else:
            for key, val in raw_exclusions.items():
                if isinstance(val, dict):
                    d = dict(val)
                    if not any(k in d for k in rule_keys) and isinstance(key, str):
                        d["pattern"] = key
                    items.append(d)
                elif isinstance(val, list):
                    for sub in val:
                        if isinstance(sub, dict):
                            items.append(sub)
                        elif isinstance(sub, str):
                            items.append({"pattern": sub, "id": key})
                elif isinstance(val, str):
                    items.append({
                        "id": key,
                        "pattern": key,
                        "reason": val,
                        "action": "strip_before_scan",
                    })
                elif val is True:
                    items.append({"id": key, "pattern": key})
    rules = []
    for idx, item in enumerate(items):
        if isinstance(item, str):
            d = {
                "id": "exclusion_%d" % (idx + 1),
                "pattern": item,
                "flags": "i",
                "applies_to": ["*"],
                "action": "suppress_match",
                "reason": "",
            }
        elif isinstance(item, dict):
            d = dict(item)
        else:
            continue
        pattern = d.get("pattern") or d.get("regex") or d.get("match") or d.get("text")
        if not pattern:
            continue
        eid = str(d.get("id") or d.get("name") or ("exclusion_%d" % (idx + 1)))
        action = str(d.get("action") or "").strip().lower()
        if action not in ("strip_before_scan", "exempt_term", "suppress_match"):
            action = "suppress_match"
        if "flags" in d:
            flags = parse_flag_string(d.get("flags"))
        elif isinstance(item, str):
            flags = re.IGNORECASE
        else:
            flags = 0
        applies_to = d.get("applies_to")
        if applies_to is None:
            applies_to = ["*"]
        if isinstance(applies_to, str):
            applies_to = [applies_to]
        if not isinstance(applies_to, list):
            applies_to = ["*"]
        try:
            rx = re.compile(pattern, flags)
        except re.error as exc:
            warnings.append("Exclusion %s regex failed (%s); treated as literal." % (eid, exc))
            try:
                rx = re.compile(re.escape(pattern), flags | re.IGNORECASE)
            except re.error:
                continue
        rules.append({
            "id": eid,
            "pattern": pattern,
            "flags": flags,
            "applies_to": [str(a) for a in applies_to],
            "action": action,
            "reason": str(d.get("reason") or ""),
            "regex": rx,
        })
    return rules


def _normalise_threshold_section(cfg):
    """Return a dict with canonical threshold keys read from *cfg*."""
    out = {}
    if not isinstance(cfg, dict):
        return out
    for key in LEXICON_THRESHOLD_DEFAULTS["general"].keys():
        if key in cfg:
            num = as_number(cfg.get(key))
            if num is not None:
                out[key] = num
                continue
        for alias in THRESHOLD_ALIASES.get(key, []):
            if alias in cfg:
                num = as_number(cfg.get(alias))
                if num is not None:
                    out[key] = num
                    break
    return out


def merge_lexicon_thresholds(loaded_thresholds):
    merged = {}
    for sec, defaults in LEXICON_THRESHOLD_DEFAULTS.items():
        merged[sec] = dict(defaults)
    if not isinstance(loaded_thresholds, dict):
        return merged
    sec_lookup = {
        "abstract": ("abstract",),
        "introduction": ("introduction", "intro"),
        "conclusions": ("conclusions", "conclusion"),
        "general": ("general", "global", "overall"),
    }
    for sec, names in sec_lookup.items():
        for name in names:
            if name in loaded_thresholds:
                found = _normalise_threshold_section(loaded_thresholds.get(name))
                for k, v in found.items():
                    merged[sec][k] = v
                break
    # General thresholds are also valid fallbacks for section-level keys.
    return merged


def _parse_lexicon_dict(raw, lex):
    """Populate *lex* from a raw lexicon dict (ai_lexicon.json schema)."""
    warnings = lex["warnings"]

    meta = raw.get("meta") if isinstance(raw.get("meta"), dict) else {}
    lex["name"] = str(meta.get("name") or raw.get("name") or "unknown")
    lex["version"] = str(meta.get("version") or raw.get("version") or "")

    # --- excess_vocab -----------------------------------------------------
    vocab_raw = None
    for key in ("excess_vocab", "excess_vocabulary", "vocab", "lexicon"):
        if key in raw:
            vocab_raw = raw.get(key)
            break
    vocab_items = []
    if isinstance(vocab_raw, dict):
        for term, meta_item in vocab_raw.items():
            vocab_items.append((term, meta_item))
    elif isinstance(vocab_raw, list):
        for item in vocab_raw:
            if isinstance(item, dict):
                term = (item.get("term") or item.get("regex") or item.get("pattern")
                        or item.get("phrase") or item.get("text"))
                vocab_items.append((term, item))
            elif isinstance(item, str):
                vocab_items.append((item, {}))
    vocab = []
    for idx, (term, meta_item) in enumerate(vocab_items):
        if not term:
            continue
        if isinstance(meta_item, str):
            meta_item = {"severity": meta_item}
        if not isinstance(meta_item, dict):
            meta_item = {}
        rx = compile_vocab_term(term)
        if rx is None:
            warnings.append("excess_vocab term %r failed to compile; skipped." % (term,))
            continue
        weight_num = as_number(meta_item.get("weight"))
        if weight_num is None:
            weight_num = 1.0
        sev = normalize_severity(meta_item.get("severity"), weight_num, default="medium")
        hint = (meta_item.get("replacement_hint") or meta_item.get("hint")
                or meta_item.get("suggestion") or meta_item.get("advice") or "")
        vocab.append({
            "key": str(term),
            "id": str(term),
            "name": str(meta_item.get("name") or term),
            "category": str(meta_item.get("category") or "vocab"),
            "severity": sev,
            "weight": float(weight_num),
            "source": str(meta_item.get("source") or ""),
            "hint": str(hint),
            "regex": rx,
        })
    lex["vocab"] = vocab

    # --- structural_patterns ---------------------------------------------
    patterns_raw = None
    for key in ("structural_patterns", "patterns", "structural"):
        if key in raw:
            patterns_raw = raw.get(key)
            break
    pattern_items = []
    if isinstance(patterns_raw, list):
        pattern_items = list(patterns_raw)
    elif isinstance(patterns_raw, dict):
        for pid, pmeta in patterns_raw.items():
            if isinstance(pmeta, dict):
                d = dict(pmeta)
                if "id" not in d:
                    d["id"] = pid
                pattern_items.append(d)
    structural = []
    for idx, item in enumerate(pattern_items):
        if not isinstance(item, dict):
            continue
        pid = str(item.get("id") or item.get("name") or ("pattern_%d" % (idx + 1))).strip()
        regex_src = item.get("regex") or item.get("pattern")
        if not regex_src:
            warnings.append("Structural pattern %s has no regex; skipped." % pid)
            continue
        flags = parse_flag_string(item.get("flags", ""))
        try:
            rx = re.compile(regex_src, flags)
        except re.error as exc:
            warnings.append("Structural pattern %s regex failed: %s" % (pid, exc))
            continue
        weight_num = as_number(item.get("weight"))
        if weight_num is None:
            weight_num = 1.0
        sev = normalize_severity(item.get("severity"), weight_num, default="medium")
        hint = (item.get("hint") or item.get("replacement_hint")
                or item.get("message") or item.get("description") or "")
        hint_lower = str(hint).lower()
        raw_source = ("raw source" in hint_lower) or pid in (
            "cjk_comment", "editing_comment_marker",
            "unwrapped_mega_line", "stray_single_letter_line",
        )
        captions_only = pid == "caption_label_comma"
        structural.append({
            "id": pid,
            "name": str(item.get("name") or pid),
            "regex_src": str(regex_src),
            "flags": flags,
            "regex": rx,
            "category": str(item.get("category") or "structural"),
            "severity": sev,
            "weight": float(weight_num),
            "hint": str(hint),
            "raw_source": bool(raw_source),
            "captions_only": bool(captions_only),
        })
    lex["structural"] = structural

    # --- false_positive_exclusions ---------------------------------------
    exclusions_raw = None
    for key in ("false_positive_exclusions", "exclusions", "false_positives"):
        if key in raw:
            exclusions_raw = raw.get(key)
            break
    rules = parse_exclusions(exclusions_raw, warnings)
    lex["exclusions"] = rules
    lex["strip_exclusions"] = [r for r in rules if r["action"] == "strip_before_scan"]
    lex["exempt_exclusions"] = [r for r in rules if r["action"] == "exempt_term"]
    lex["suppress_exclusions"] = [r for r in rules if r["action"] == "suppress_match"]

    # --- section_thresholds ----------------------------------------------
    thresholds_raw = raw.get("section_thresholds") or raw.get("thresholds") or {}
    lex["thresholds"] = merge_lexicon_thresholds(thresholds_raw)

    # --- AI score threshold (optional extension) --------------------------
    ai_thr = None
    candidates = []
    if isinstance(thresholds_raw, dict):
        for name in ("general", "global", "overall", "introduction", "conclusions", "abstract"):
            cfg = thresholds_raw.get(name)
            if isinstance(cfg, dict):
                candidates.append(cfg)
        candidates.append(thresholds_raw)
    candidates.append(raw)
    for cfg in candidates:
        if not isinstance(cfg, dict):
            continue
        for k in ("ai_score_threshold", "ai_threshold", "max_ai_score",
                  "score_threshold", "ai_score_max", "ai_score"):
            if k in cfg:
                num = as_number(cfg.get(k))
                if num is not None and num > 0:
                    ai_thr = num
                    break
        if ai_thr is not None:
            break
    lex["ai_score_threshold"] = ai_thr if ai_thr is not None else DEFAULT_AI_SCORE_THRESHOLD

    # --- emph exemption regex from fp_emph_latin (if present) ------------
    emph_rx = None
    for rule in lex["exempt_exclusions"]:
        if rule["id"] == "fp_emph_latin":
            emph_rx = rule["regex"]
            break
    lex["emph_exempt_rule"] = emph_rx


def load_lexicon(lexicon_arg):
    """Load the lexicon JSON, with graceful minimal fallback.

    *lexicon_arg* is the explicit --lexicon path (or None to use the default
    ``<script_dir>/ai_lexicon.json``).
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    explicit = lexicon_arg is not None
    path = lexicon_arg if explicit else os.path.join(script_dir, "ai_lexicon.json")
    warnings = []
    lex = {
        "path": path,
        "source": "file",
        "warnings": warnings,
        "name": "",
        "version": "",
        "vocab": [],
        "structural": [],
        "exclusions": [],
        "strip_exclusions": [],
        "exempt_exclusions": [],
        "suppress_exclusions": [],
        "thresholds": merge_lexicon_thresholds({}),
        "ai_score_threshold": DEFAULT_AI_SCORE_THRESHOLD,
        "emph_exempt_rule": None,
    }
    raw = None
    if os.path.isfile(path):
        try:
            with io.open(path, "r", encoding="utf-8", errors="replace") as fh:
                raw = json.load(fh)
            if not isinstance(raw, dict):
                raise ValueError("lexicon JSON root is not an object")
        except Exception as exc:
            if explicit:
                raise LexiconError("Could not parse lexicon %s: %s" % (path, exc))
            warnings.append("Lexicon %s could not be parsed (%s); using built-in fallback." % (path, exc))
            raw = None
    else:
        if explicit:
            raise LexiconError("Lexicon file not found: %s" % path)
        warnings.append(
            "Lexicon file not found at %s; using the built-in minimal fallback lexicon. "
            "Create tools/ai_lexicon.json for the full rule set." % path
        )
        raw = None

    if raw is None:
        lex["source"] = "builtin-fallback"
        _parse_lexicon_dict(FALLBACK_LEXICON_RAW, lex)
    else:
        _parse_lexicon_dict(raw, lex)

    # Defensive: ensure at least some vocab/patterns exist.
    if not lex["vocab"] and not lex["structural"]:
        warnings.append("Lexicon contained no usable rules; using built-in minimal fallback.")
        lex["source"] = "builtin-fallback"
        _parse_lexicon_dict(FALLBACK_LEXICON_RAW, lex)

    lex["vocab_count"] = len(lex["vocab"])
    lex["structural_count"] = len(lex["structural"])
    lex["exclusion_count"] = len(lex["exclusions"])
    return lex


# ---------------------------------------------------------------------------
# Section parsing
# ---------------------------------------------------------------------------

SECTION_RULES = [
    ("introduction", [r"\bintroduction\b", r"\bmotivation\b"]),
    ("related_work", [r"\brelated\s+works?\b", r"\bliterature\b", r"\bbackground\b",
                      r"\bpreliminar", r"\bstate\s+of\s+the\s+art\b"]),
    ("problem_formulation", [r"\bproblem\s+(?:formulation|statement|definition|setup|description)\b",
                             r"\bformulation\b", r"\bsystem\s+model\b",
                             r"\bmodel\s+and\s+problem\b", r"\bpreliminaries\s+and\s+problem\b"]),
    ("methodology", [r"\bmethodolog", r"\bmethod\b", r"\bframework\b", r"\bapproach\b",
                     r"\bproposed\b", r"\bdesign\b", r"\barchitecture\b"]),
    ("experiments", [r"\bexperiment", r"\bresults?\b", r"\bevaluation\b", r"\bsimulation",
                     r"\bcase\s+stud", r"\bbenchmark"]),
    ("discussion", [r"\bdiscussion\b"]),
    ("conclusions", [r"\bconclusion", r"\bconcluding", r"\bsummary\s+and\s+future\b"]),
    ("appendix", [r"\bappendix\b", r"\bappendices\b", r"\bproofs?\b"]),
]


def classify_section(title, appendix_mode=False):
    if appendix_mode:
        return "appendix"
    t = (title or "").lower()
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    t = collapse_ws(t)
    for kind, patterns in SECTION_RULES:
        for pat in patterns:
            if re.search(pat, t):
                return kind
    return "other"


EVENT_REGEXES = [
    ("doc_begin", re.compile(r"\\begin\s*\{document\}")),
    ("doc_end", re.compile(r"\\end\s*\{document\}")),
    ("abstract_begin", re.compile(r"\\begin\s*\{abstract\}")),
    ("abstract_end", re.compile(r"\\end\s*\{abstract\}")),
    ("highlights_begin", re.compile(r"\\begin\s*\{highlights\}")),
    ("highlights_end", re.compile(r"\\end\s*\{highlights\}")),
    ("appendix_mark", re.compile(r"\\appendix\b")),
    ("section", re.compile(r"\\section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{")),
    ("bib", re.compile(r"\\(?:bibliography|bibliographystyle|printbibliography)\b|"
                       r"\\begin\s*\{thebibliography\}")),
]
EVENT_PRIORITY = {
    "doc_begin": 0, "abstract_begin": 1, "abstract_end": 1,
    "highlights_begin": 1, "highlights_end": 1, "appendix_mark": 1,
    "section": 2, "bib": 3, "doc_end": 4,
}


def parse_sections(doc):
    clean_text = doc["clean_text"]
    line_starts = doc["line_starts"]
    lines = doc["lines"]
    n_lines = len(lines)

    events = []
    for kind, rx in EVENT_REGEXES:
        for m in rx.finditer(clean_text):
            events.append((m.start(), EVENT_PRIORITY.get(kind, 5), kind, m))
    events.sort(key=lambda e: (e[0], e[1]))

    sections = []
    highlights_raw = None
    current = None
    # A standalone fragment (e.g. a draft sec2_problem.tex beginning directly
    # with \section{...}) has no \begin{document}; parse its sections instead
    # of silently skipping everything.
    has_doc_env = bool(DOC_BEGIN_RE.search(clean_text))
    in_doc = not has_doc_env
    appendix_mode = False

    def close_current(end_line):
        nonlocal current, highlights_raw
        if current is None:
            return
        if end_line < current["start_line"]:
            end_line = current["start_line"]
        if end_line > n_lines:
            end_line = n_lines
        current["end_line"] = end_line
        if current["kind"] == "highlights":
            highlights_raw = current
        else:
            sections.append(current)
        current = None

    for pos, _prio, kind, m in events:
        line = offset_to_line(line_starts, pos)
        if kind == "doc_begin":
            in_doc = True
            continue
        if kind == "doc_end":
            if current is not None:
                close_current(line - 1)
            in_doc = False
            continue
        if kind == "appendix_mark":
            if in_doc:
                appendix_mode = True
            continue
        if kind == "bib":
            if in_doc and current is not None:
                close_current(line - 1)
            continue
        if kind == "abstract_begin":
            if current is not None:
                close_current(line - 1)
            current = {
                "kind": "abstract", "title": "Abstract",
                "start_line": line, "end_line": None, "from_env": True,
            }
            continue
        if kind == "abstract_end":
            if current is not None and current.get("kind") == "abstract":
                close_current(line)
            continue
        if kind == "highlights_begin":
            if current is not None:
                close_current(line - 1)
            current = {
                "kind": "highlights", "title": "Highlights",
                "start_line": line, "end_line": None, "from_env": True,
            }
            continue
        if kind == "highlights_end":
            if current is not None and current.get("kind") == "highlights":
                close_current(line)
            continue
        if kind == "section":
            if not in_doc:
                continue
            if current is not None:
                close_current(line - 1)
            title_raw = extract_braced(clean_text, m.end() - 1)
            title = collapse_ws(re.sub(r"\\[A-Za-z@]+\*?", " ", title_raw))
            skind = classify_section(title, appendix_mode)
            current = {
                "kind": skind, "title": title or "Untitled",
                "start_line": line, "end_line": None, "from_env": False,
            }
            continue

    if current is not None:
        close_current(n_lines)

    return sections, highlights_raw


# ---------------------------------------------------------------------------
# Hit scanning (lexical + structural)
# ---------------------------------------------------------------------------

def build_scan_text(prose_text, strip_exclusions):
    """Apply ``strip_before_scan`` exclusions in listed order (length preserving).

    In addition to the lexicon rules (which strip ``$...$`` inline math), the
    LaTeX ``\\(...\\)`` inline-math delimiters are blanked as well: leaving
    them in place makes parenthesis-oriented structural patterns (e.g. nested
    parentheses) match math delimiters instead of prose.
    """
    t = prose_text
    for rule in strip_exclusions:
        t = rule["regex"].sub(lambda m: blank_keep_newlines(m.group(0)), t)
    t = INLINE_PAREN_MATH_RE.sub(lambda m: blank_keep_newlines(m.group(0)), t)
    return t


def collect_exempt_spans(prose_text, exempt_exclusions):
    """Return list of (rule, spans) for exempt_term rules."""
    out = []
    for rule in exempt_exclusions:
        spans = []
        for m in rule["regex"].finditer(prose_text):
            if m.end() > m.start():
                spans.append((m.start(), m.end()))
        out.append((rule, spans))
    return out


def _applies_to(rule, ident):
    applies = rule.get("applies_to") or ["*"]
    for entry in applies:
        if entry == "*" or entry == ident:
            return True
        if entry and ident:
            try:
                if re.fullmatch(entry, ident):
                    return True
            except re.error:
                pass
    return False


def compute_sentence_index_fn(sentences):
    starts = [s["start"] for s in sentences]

    def sent_index(offset):
        if not starts:
            return -1
        return bisect.bisect_right(starts, offset) - 1

    return sent_index


def build_suppress_context(prose_text, sentences, suppress_rules):
    """Pre-compute suppression match spans and their sentence indices."""
    sent_index = compute_sentence_index_fn(sentences)
    out = []
    for rule in suppress_rules:
        spans = []
        sent_ids = set()
        for m in rule["regex"].finditer(prose_text):
            if m.end() <= m.start():
                continue
            spans.append((m.start(), m.end()))
            sent_ids.add(sent_index(m.start()))
        out.append({
            "rule": rule,
            "spans": spans,
            "sentences": sent_ids,
        })
    return out, sent_index


def scan_section_hits(sec, raw_text, orig_text, prose_text, scan_text, sentences,
                      lexicon, start_line):
    """Scan one section. Returns (structural_hits, vocab_hits, all_hits)."""
    def line_of(offset, text):
        return start_line + text.count("\n", 0, offset)

    def snippet_of(offset_start, offset_end):
        a = max(0, offset_start - 60)
        b = min(len(raw_text), offset_end + 70)
        return truncate(raw_text[a:b], 150)

    def make_hit(kind, ident, name, category, severity, weight, hint, source,
                 line, offset, match_text, snippet):
        return {
            "id": ident,
            "term": ident if kind == "vocab" else None,
            "kind": kind,
            "name": name,
            "category": category,
            "severity": severity,
            "weight": float(weight),
            "hint": hint,
            "source": source,
            "section_id": sec["id"],
            "section_title": sec["title"],
            "section_kind": sec["kind"],
            "line": line,
            "offset": offset,
            "match": match_text,
            "snippet": snippet,
        }

    # Pre-compute exemption and suppression context on scan_text/prose_text.
    exempt_spans = collect_exempt_spans(prose_text, lexicon["exempt_exclusions"])
    global_exempt_spans = []
    targeted_exempt = []
    for rule, spans in exempt_spans:
        if not spans:
            continue
        if (rule.get("applies_to") or ["*"]) == ["*"]:
            global_exempt_spans.extend(spans)
        else:
            targeted_exempt.append((rule, spans))

    suppress_ctx, sent_index = build_suppress_context(
        prose_text, sentences, lexicon["suppress_exclusions"]
    )

    def is_exempt(s, e, ident, contained_only=False):
        # ``exempt_term`` rules protect technical terms from being counted as
        # fingerprints.  For short vocab hits any overlap is enough; for a
        # structural match (which can span a whole clause) the exempt term
        # must cover the whole match, otherwise an ordinary word such as
        # "stability" inside a paired em-dash span would cancel the finding.
        for a, b in global_exempt_spans:
            if contained_only:
                if a <= s and e <= b:
                    return True
            elif s < b and e > a:
                return True
        for rule, spans in targeted_exempt:
            if _applies_to(rule, ident):
                for a, b in spans:
                    if contained_only:
                        if a <= s and e <= b:
                            return True
                    elif s < b and e > a:
                        return True
        return False

    def is_suppressed(s, e, ident):
        if not suppress_ctx:
            return False
        s_idx = sent_index(s)
        for ctx in suppress_ctx:
            rule = ctx["rule"]
            if not _applies_to(rule, ident):
                continue
            if not ctx["spans"]:
                continue
            if s_idx >= 0 and s_idx in ctx["sentences"]:
                return True
            for a, b in ctx["spans"]:
                if s < b and e > a:
                    return True
        return False

    # ---- structural hits -------------------------------------------------
    structural_hits = []
    structural_spans = []

    caption_spans = find_caption_spans(raw_text)
    tabular_line_ranges = []
    for tm in TABULAR_ENV_RE.finditer(raw_text):
        a_line = line_of(tm.start(), raw_text)
        b_line = line_of(tm.end(), raw_text)
        tabular_line_ranges.append((a_line, b_line))

    display_line_ranges = []
    for dm in DISPLAY_MATH_ENV_RE.finditer(raw_text):
        display_line_ranges.append((line_of(dm.start(), raw_text),
                                    line_of(dm.end(), raw_text)))
    for dm in BRACKET_DISPLAY_RE.finditer(raw_text):
        display_line_ranges.append((line_of(dm.start(), raw_text),
                                    line_of(dm.end(), raw_text)))
    for dm in DOLLAR_DISPLAY_RE.finditer(raw_text):
        display_line_ranges.append((line_of(dm.start(), raw_text),
                                    line_of(dm.end(), raw_text)))

    def in_any_range(line_no, ranges):
        for a, b in ranges:
            if a <= line_no <= b:
                return True
        return False

    def in_tabular(line_no):
        return in_any_range(line_no, tabular_line_ranges)

    def in_display_math(line_no):
        return in_any_range(line_no, display_line_ranges)

    for pat in lexicon["structural"]:
        rx = pat["regex"]
        if pat["captions_only"]:
            for _outer, c_start, c_end in caption_spans:
                for m in rx.finditer(raw_text, c_start, c_end):
                    if m.end() <= m.start():
                        continue
                    s, e = m.start(), m.end()
                    if is_exempt(s, e, pat["id"], contained_only=True) or is_suppressed(s, e, pat["id"]):
                        continue
                    hit = make_hit(
                        "structural", pat["id"], pat["name"], pat["category"],
                        pat["severity"], pat["weight"], pat["hint"], "",
                        line_of(s, raw_text), s, truncate(raw_text[s:e], 120),
                        snippet_of(s, e),
                    )
                    structural_hits.append(hit)
                    structural_spans.append((s, e))
            continue

        target_text = orig_text if pat["raw_source"] else scan_text
        for m in rx.finditer(target_text):
            if m.end() <= m.start():
                continue
            s, e = m.start(), m.end()
            line_no = line_of(s, target_text)
            if pat["id"] in ("unwrapped_mega_line", "stray_single_letter_line"):
                # Determine the matched line and skip comment-only, command,
                # tabular and display-math lines (raw source checks).
                ls = target_text.rfind("\n", 0, s) + 1
                le = target_text.find("\n", s)
                if le < 0:
                    le = len(target_text)
                line_text = target_text[ls:le]
                stripped = line_text.strip()
                if stripped.startswith("%") or stripped.startswith("\\"):
                    continue
                if in_tabular(line_no) or in_display_math(line_no):
                    continue
            # Raw-source register checks (comments, wrapping) are structural
            # by nature: lexicon term exemptions / suppression contexts computed
            # on the prose copy must not cancel them.
            if not pat["raw_source"]:
                if is_exempt(s, e, pat["id"], contained_only=True) or is_suppressed(s, e, pat["id"]):
                    continue
            hit = make_hit(
                "structural", pat["id"], pat["name"], pat["category"],
                pat["severity"], pat["weight"], pat["hint"], "",
                line_no, s, truncate(target_text[s:e], 120),
                snippet_of(s, e),
            )
            structural_hits.append(hit)
            if not pat["raw_source"]:
                # Only span-level prose patterns mask overlapping vocab hits;
                # whole-line raw-source findings must not hide vocabulary hits.
                structural_spans.append((s, e))

    # ---- vocab hits (skip overlaps with structural hits) -----------------
    vocab_hits = []
    for entry in lexicon["vocab"]:
        for m in entry["regex"].finditer(scan_text):
            if m.end() <= m.start():
                continue
            s, e = m.start(), m.end()
            # Overlap with a structural finding -> structural finding wins.
            overlaps_struct = False
            for sa, sb in structural_spans:
                if s < sb and e > sa:
                    overlaps_struct = True
                    break
            if overlaps_struct:
                continue
            if is_exempt(s, e, entry["key"]) or is_suppressed(s, e, entry["key"]):
                continue
            vocab_hits.append(make_hit(
                "vocab", entry["key"], entry["name"], entry["category"],
                entry["severity"], entry["weight"], entry["hint"], entry["source"],
                line_of(s, scan_text), s, truncate(scan_text[s:e], 120),
                snippet_of(s, e),
            ))

    all_hits = structural_hits + vocab_hits
    all_hits.sort(key=lambda h: (SEVERITY_ORDER.get(h["severity"], 0), h["weight"],
                                 h["line"], h["id"]), reverse=True)
    return structural_hits, vocab_hits, all_hits


# ---------------------------------------------------------------------------
# Section analysis
# ---------------------------------------------------------------------------

def analyze_section(sec, idx, doc, lexicon):
    lines = doc["lines"]
    clean_lines = doc["clean_lines"]
    start_line = sec["start_line"]
    end_line = sec["end_line"]
    orig_slice = lines[start_line - 1:end_line]
    nc_slice = clean_lines[start_line - 1:end_line]
    orig_text = "\n".join(orig_slice)
    raw_text = "\n".join(nc_slice)
    prose_text = mask_prose(raw_text)
    scan_text = build_scan_text(prose_text, lexicon["strip_exclusions"])

    # ---- basic prose metrics --------------------------------------------
    tokens = word_tokens(prose_text)
    words = len(tokens)
    rate_denom = float(max(1, words))
    score_denom = float(max(words, 60))

    sentences = split_sentences(prose_text)
    sentence_count = len(sentences)
    sent_lens = [s["words"] for s in sentences]
    mean_sentence_len = (sum(sent_lens) / float(sentence_count)) if sentence_count else 0.0
    max_sentence_len = max(sent_lens) if sent_lens else 0

    # v2.1: detailed locations for over-long sentences (used by the gate).
    long_sentences = []
    for s in sentences:
        if s["words"] >= SENTENCE_DETAIL_MIN_WORDS:
            toks = word_tokens(prose_text[s["start"]:s["end"]])
            long_sentences.append({
                "line": sentence_start_line(prose_text, start_line, s["start"], s["end"]),
                "words": s["words"],
                "first_words": " ".join(toks[:12]),
            })
    long_sentences.sort(key=lambda x: (-x["words"], x["line"]))
    long_sentences = long_sentences[:50]

    cite_cmds = len(CITE_RE.findall(prose_text))
    cites_per_sentence = cite_cmds / float(max(1, sentence_count))

    cite_walls = []
    for s in sentences:
        if len(s["cite_keys"]) >= 8:
            line_no = start_line + prose_text.count("\n", 0, s["start"])
            cite_walls.append({
                "line": line_no,
                "keys_count": len(s["cite_keys"]),
                "keys": s["cite_keys"][:20],
                "snippet": truncate(prose_text[s["start"]:s["end"]], 180),
            })

    emph_count, emph_total, emph_contents = count_emph(prose_text)

    percent_count = len(re.findall(r"\\%", prose_text))
    pm_count = len(re.findall(u"\\\\pm(?![A-Za-z])|\u00b1", prose_text))

    inline_math_count = (len(INLINE_MATH_RE.findall(prose_text))
                         + len(INLINE_PAREN_MATH_RE.findall(prose_text)))

    prose_no_math = INLINE_MATH_RE.sub(lambda m: blank_keep_newlines(m.group(0)), prose_text)
    prose_no_math = INLINE_PAREN_MATH_RE.sub(lambda m: blank_keep_newlines(m.group(0)), prose_no_math)
    question_count = len(re.findall(r"(?<!\\)\?", prose_no_math))

    rather_than_count = len(re.findall(r"\brather\s+than\b", prose_text, re.I))

    # mega-lines: single prose lines > 400 chars with >= 30 prose words
    plines = prose_text.split("\n")
    mega_lines = 0
    mega_line_numbers = []
    prose_nonempty_lines = 0
    for i, pl in enumerate(plines):
        if not pl.strip():
            continue
        lw = len(word_tokens(pl))
        if lw > 0:
            prose_nonempty_lines += 1
        if len(pl.rstrip()) > MEGA_LINE_CHARS and lw >= MEGA_LINE_MIN_WORDS:
            mega_lines += 1
            if len(mega_line_numbers) < 25:
                mega_line_numbers.append(start_line + i)

    # longest non-comment source line, ignoring command lines and table rows
    max_source_line_len = 0
    for cl in nc_slice:
        stripped = cl.strip()
        if not stripped:
            continue
        if stripped.startswith("\\") or "&" in stripped:
            continue
        if len(cl.rstrip()) > max_source_line_len:
            max_source_line_len = len(cl.rstrip())

    # em-dashes in non-comment source
    em_dash_count = raw_text.count("---")

    # tables
    tables = []
    for tm in TABLE_ENV_RE.finditer(raw_text):
        body = tm.group(0)
        line_no = start_line + raw_text.count("\n", 0, tm.start())
        cap = extract_caption_text(body)
        label_m = re.search(r"\\label\s*\{([^{}]+)\}", body)
        tables.append({
            "line": line_no,
            "label": label_m.group(1).strip() if label_m else "",
            "caption": truncate(cap, 120),
            "has_percent": bool(re.search(r"\\%", body)),
            "has_pm": bool(re.search(u"\\\\pm(?![A-Za-z])|\u00b1", body)),
        })

    # display equations
    display_eqs = []
    for dm in DISPLAY_BEGIN_RE.finditer(raw_text):
        display_eqs.append({
            "type": dm.group(1),
            "line": start_line + raw_text.count("\n", 0, dm.start()),
        })
    for dm in BRACKET_DISPLAY_RE.finditer(raw_text):
        display_eqs.append({
            "type": r"\[...\]",
            "line": start_line + raw_text.count("\n", 0, dm.start()),
        })
    for dm in DOLLAR_DISPLAY_RE.finditer(raw_text):
        display_eqs.append({
            "type": "$$...$$",
            "line": start_line + raw_text.count("\n", 0, dm.start()),
        })
    display_eqs.sort(key=lambda d: (d["line"], d["type"]))

    figure_count = len(re.findall(r"\\begin\{figure\*?\}", raw_text))

    # paragraphs (blank-line separated blocks with >= 5 prose words)
    blocks = re.split(r"\n[ \t]*\n", prose_text)
    paragraph_count = sum(1 for b in blocks if len(word_tokens(b)) >= 5)

    # subsections
    subsections = []
    for sm in SUBSECTION_START_RE.finditer(raw_text):
        title = extract_braced(raw_text, sm.end() - 1)
        subsections.append({
            "title": collapse_ws(re.sub(r"\\[A-Za-z@]+\*?", " ", title)) or "Untitled",
            "line": start_line + raw_text.count("\n", 0, sm.start()),
        })

    # ---- hits ------------------------------------------------------------
    structural_hits, vocab_hits, all_hits = scan_section_hits(
        sec, raw_text, orig_text, prose_text, scan_text, sentences, lexicon, start_line
    )
    struct_count = len(structural_hits)
    vocab_count = len(vocab_hits)
    weighted_sum = sum(h["weight"] for h in all_hits)
    struct_weight_sum = sum(h["weight"] for h in structural_hits)
    ai_score = min(100.0, 4000.0 * weighted_sum / score_denom)
    rating = rating_for_score(ai_score)

    sec_metrics = {
        "id": sec["id"],
        "title": sec["title"],
        "kind": sec["kind"],
        "start_line": start_line,
        "end_line": end_line,
        "words": words,
        "sentences": sentence_count,
        "mean_sentence_len": round_to(mean_sentence_len, 2),
        "max_sentence_len": max_sentence_len,
        "long_sentences": long_sentences,
        "paragraphs": paragraph_count,
        "subsections": subsections,
        "cite_commands": cite_cmds,
        "cites_per_sentence": round_to(cites_per_sentence, 3),
        "cite_walls": cite_walls,
        "em_dash": em_dash_count,
        "em_dash_per_1k": round_to(1000.0 * em_dash_count / rate_denom, 3),
        "emph": emph_count,
        "emph_total": emph_total,
        "emph_contents": emph_contents[:10],
        "emph_per_1k": round_to(1000.0 * emph_count / rate_denom, 3),
        "percent": percent_count,
        "pm": pm_count,
        "inline_math": inline_math_count,
        "questions": question_count,
        "rather_than": rather_than_count,
        "mega_lines": mega_lines,
        "mega_line_numbers": mega_line_numbers,
        "mega_per_1k": round_to(1000.0 * mega_lines / rate_denom, 3),
        "prose_nonempty_lines": prose_nonempty_lines,
        "mega_line_ratio": round_to(mega_lines / float(max(1, prose_nonempty_lines)), 4),
        "max_source_line_len": max_source_line_len,
        "tables": tables,
        "table_count": len(tables),
        "display_equations": display_eqs,
        "display_eq_count": len(display_eqs),
        "figure_count": figure_count,
        "vocab_hits": vocab_count,
        "structural_hits": struct_count,
        "weighted_hits": round_to(weighted_sum, 4),
        "structural_weight": round_to(struct_weight_sum, 4),
        "weighted_hits_per_1k": round_to(1000.0 * weighted_sum / rate_denom, 3),
        "structural_hits_per_1k": round_to(1000.0 * struct_count / rate_denom, 3),
        "ai_score": round_to(ai_score, 2),
        "rating": rating,
        "hits": all_hits,
    }
    return sec_metrics


# ---------------------------------------------------------------------------
# Gate evaluation helpers
# ---------------------------------------------------------------------------

def make_check(group, cid, label, value, status, threshold, detail="", severity=None):
    if status not in ("ok", "warn", "fail", "info"):
        status = "info"
    return {
        "group": group,
        "id": cid,
        "label": label,
        "value": value,
        "status": status,
        "threshold": threshold,
        "detail": detail or "",
        "severity": severity or ("high" if status == "fail" else
                                 ("medium" if status == "warn" else "info")),
    }


def worst_status(checks):
    statuses = [c["status"] for c in checks]
    if "fail" in statuses:
        return "fail"
    if "warn" in statuses:
        return "warn"
    if all(s == "info" for s in statuses) and statuses:
        return "info"
    return "ok"


def evaluate_intro_gate(sections, lex_thresholds, task_cfg):
    intro = None
    for s in sections:
        if s["kind"] == "introduction":
            intro = s
            break
    if intro is None:
        return {
            "present": False,
            "status": "info",
            "checks": [make_check("Introduction", "intro_section", "Introduction section detected",
                                  "missing", "info", "expected one Introduction",
                                  "No section classified as 'introduction' was found.")],
            "section_id": None,
        }
    checks = []
    w = intro["words"]
    t = task_cfg
    # 1. word count
    if w > t["intro_words_fail_above"]:
        status = "fail"
        detail = "Exceeds hard ceiling (%d words); trim by %d words." % (
            t["intro_words_fail_above"], w - t["intro_words_fail_above"])
    elif w > t["intro_words_warn_above"]:
        status = "warn"
        detail = "Above warning threshold (%d words); target %d-%d." % (
            t["intro_words_warn_above"], t["intro_words_min"], t["intro_words_optimal_max"])
    elif w < t["intro_words_min"]:
        status = "warn"
        detail = "Below recommended minimum (%d words)." % t["intro_words_min"]
    elif w > t["intro_words_optimal_max"]:
        status = "ok"
        detail = "Within tolerance (above %d optimal, below %d warn)." % (
            t["intro_words_optimal_max"], t["intro_words_warn_above"])
    else:
        status = "ok"
        detail = "Within optimal %d-%d words." % (t["intro_words_min"], t["intro_words_optimal_max"])
    checks.append(make_check(
        "Introduction", "intro_word_count", "Stripped prose word count", w, status,
        "%d-%d optimal; warn >%d; fail >%d" % (
            t["intro_words_min"], t["intro_words_optimal_max"],
            t["intro_words_warn_above"], t["intro_words_fail_above"]),
        detail,
    ))

    # 2. tables
    tables = intro["tables"]
    n_tables = len(tables)
    bad_tables = [tb for tb in tables if tb["has_percent"] or tb["has_pm"]]
    if bad_tables:
        status = "fail"
        parts = []
        for tb in bad_tables:
            flags = []
            if tb["has_percent"]:
                flags.append(r"\%")
            if tb["has_pm"]:
                flags.append(r"\pm")
            parts.append("line %d (%s%s)" % (
                tb["line"], "/".join(flags),
                (": " + tb["caption"]) if tb["caption"] else ""))
        detail = "Tables in Introduction contain numeric statistics: " + "; ".join(parts)
    elif n_tables > t["intro_tables_warn_above"]:
        status = "warn"
        detail = "%d tables in Introduction (target <=%d)." % (n_tables, t["intro_tables_warn_above"])
    else:
        status = "ok"
        detail = "No tables with numeric statistics in Introduction." if n_tables == 0 else \
            "Single table without \\%/\\pm statistics."
    checks.append(make_check(
        "Introduction", "intro_tables", "Tables inside Introduction", n_tables, status,
        "warn if >%d; fail if any table contains \\%% or \\pm" % t["intro_tables_warn_above"],
        detail,
    ))

    # 3. display equations
    d_eqs = intro["display_equations"]
    if d_eqs:
        lines_str = ", ".join(str(d["line"]) for d in d_eqs[:10])
        status = "fail"
        detail = "%d display equation(s) in Introduction at line(s): %s" % (len(d_eqs), lines_str)
    else:
        status = "ok"
        detail = "No display equations in Introduction."
    checks.append(make_check(
        "Introduction", "intro_display_equations", "Display equations in Introduction",
        len(d_eqs), status, "0 display equations (flag any)", detail,
    ))

    # 4. \pm count
    pm = intro["pm"]
    if pm > t["intro_pm_fail_above"]:
        status = "fail"
        detail = "%d \\pm occurrences (max %d); move numeric statistics to Results." % (
            pm, t["intro_pm_fail_above"])
    elif pm > 0:
        status = "warn"
        detail = "%d \\pm occurrence(s) in Introduction prose (lexicon guideline: 0)." % pm
    else:
        status = "ok"
        detail = "No \\pm statistics in Introduction."
    checks.append(make_check(
        "Introduction", "intro_pm", "\\pm count", pm, status,
        "fail if >%d (lexicon guideline <=%d)" % (
            t["intro_pm_fail_above"], lex_thresholds["introduction"].get("max_pm_in_intro", 0)),
        detail,
    ))

    # 5. \% count
    pct = intro["percent"]
    if pct > t["intro_percent_warn_above"]:
        status = "warn"
        detail = "%d \\%% occurrences (warn >%d; lexicon guideline <=%s)." % (
            pct, t["intro_percent_warn_above"],
            _fmt_thr(lex_thresholds["introduction"].get("max_pct_in_intro")))
    elif pct > 0:
        status = "ok"
        detail = "%d \\%% occurrence(s); below warning threshold (lexicon guideline <=%s)." % (
            pct, _fmt_thr(lex_thresholds["introduction"].get("max_pct_in_intro")))
    else:
        status = "ok"
        detail = "No \\% occurrences in Introduction."
    checks.append(make_check(
        "Introduction", "intro_percent", "\\% count", pct, status,
        "warn if >%d (lexicon guideline <=%s)" % (
            t["intro_percent_warn_above"],
            _fmt_thr(lex_thresholds["introduction"].get("max_pct_in_intro"))),
        detail,
    ))

    # 6. citation walls
    walls = intro["cite_walls"]
    wall_min = t["intro_cite_wall_keys"]
    wall_fail = t["intro_cite_wall_fail_keys"]
    severe = [wl for wl in walls if wl["keys_count"] >= wall_fail]
    if severe:
        status = "fail"
        detail = "Severe citation wall(s): " + "; ".join(
            "line %d (%d unique keys)" % (wl["line"], wl["keys_count"]) for wl in severe)
    elif walls:
        status = "warn"
        detail = "Citation wall(s) (>=%d unique keys in one sentence): " % wall_min + "; ".join(
            "line %d (%d keys)" % (wl["line"], wl["keys_count"]) for wl in walls[:10])
    else:
        status = "ok"
        detail = "No sentence contains >=%d unique cite keys." % wall_min
    checks.append(make_check(
        "Introduction", "intro_citation_walls", "Citation-wall sentences",
        len(walls), status,
        "0 sentences with >=%d unique cite keys (warn); fail >=%d" % (wall_min, wall_fail),
        detail,
    ))

    # 7. \emph count
    emph = intro["emph"]
    if emph > t["intro_emph_fail_above"]:
        status = "fail"
        detail = "%d \\emph{} (excluding et al./i.e./e.g./vs.): %s" % (
            emph, "; ".join(intro["emph_contents"][:5]))
    elif emph > t["intro_emph_warn_above"]:
        status = "warn"
        detail = "%d \\emph{} (excluding Latin abbreviations)." % emph
    else:
        status = "ok"
        detail = "0 non-exempt \\emph{}." if emph == 0 else "%d non-exempt \\emph{}." % emph
    checks.append(make_check(
        "Introduction", "intro_emph", "\\emph{} count (non-exempt)", emph, status,
        "warn >%d; fail >%d" % (t["intro_emph_warn_above"], t["intro_emph_fail_above"]),
        detail,
    ))

    # 8. em-dash budget for the Introduction (lexicon max_emdash)
    max_em = lex_thresholds["introduction"].get("max_emdash", 0)
    em = intro["em_dash"]
    if em > max_em:
        status = "fail"
        detail = "%d literal '---' in Introduction source (max %s)." % (em, _fmt_thr(max_em))
    else:
        status = "ok"
        detail = "0 literal '---' in Introduction." if em == 0 else \
            "%d literal '---' (<= %s)." % (em, _fmt_thr(max_em))
    checks.append(make_check(
        "Introduction", "intro_em_dash", "Em-dashes (literal '---')", em, status,
        "<=%s (lexicon max_emdash)" % _fmt_thr(max_em), detail,
    ))

    # 9. em-dash density summary (lexicon general limit)
    max_emph_density = lex_thresholds["introduction"].get("max_emph_per_1k", 2.0)
    emph_per_1k = intro["emph_per_1k"]
    if emph_per_1k > max_emph_density:
        status = "warn"
        detail = "\\emph{} density %.2f /1k words exceeds lexicon guideline %.1f." % (
            emph_per_1k, max_emph_density)
    else:
        status = "ok"
        detail = "\\emph{} density %.2f /1k words (guideline <= %.1f)." % (
            emph_per_1k, max_emph_density)
    checks.append(make_check(
        "Introduction", "intro_emph_density", "\\emph{} per 1k words", round_to(emph_per_1k, 2),
        status, "<=%.1f (lexicon max_emph_per_1k)" % max_emph_density, detail,
    ))

    # 10. figures in Introduction (v2.2: 0 preferred; 1 schematic-only; >1 fail)
    n_figs = intro["figure_count"]
    fig_fail = t["intro_figures_fail_above"]
    if n_figs > fig_fail:
        fig_status = "fail"
        fig_detail = (
            "%d figures in Introduction (max %d schematic-only figure allowed; "
            "move detailed diagrams and result plots to Method/Experiments)." % (n_figs, fig_fail))
    elif n_figs == 1:
        fig_status = "info"
        fig_detail = (
            "1 figure in Introduction. Confirm it is purely schematic/conceptual "
            "without downstream equations, parameters, or quantitative results.")
    else:
        fig_status = "ok"
        fig_detail = "No figures in Introduction."
    checks.append(make_check(
        "Introduction", "intro_figures", "Figures inside Introduction", n_figs,
        fig_status, "0 preferred; 1 schematic-only info; fail if >%d" % fig_fail,
        fig_detail,
    ))

    # 11. inline math / symbols in Introduction (v2.2: avoid symbol clutter)
    n_imath = intro["inline_math"]
    imath_warn = t["intro_inline_math_warn_above"]
    if n_imath > imath_warn:
        im_status = "warn"
        im_detail = (
            "%d inline math span(s) in Introduction (warn >%d). Avoid defining "
            "or piling up notation symbols in Introduction; move them to "
            "Problem formulation or Method." % (n_imath, imath_warn))
    else:
        im_status = "ok"
        im_detail = "%d inline math span(s) in Introduction (guideline <=%d)." % (
            n_imath, imath_warn)
    checks.append(make_check(
        "Introduction", "intro_inline_math", "Inline math/symbols in Introduction",
        n_imath, im_status, "warn if >%d (avoid symbols/equations in Introduction)" % imath_warn,
        im_detail,
    ))

    return {
        "present": True,
        "status": worst_status(checks),
        "checks": checks,
        "section_id": intro["id"],
        "metrics": {
            "words": intro["words"],
            "tables": intro["table_count"],
            "figures": intro["figure_count"],
            "inline_math": intro["inline_math"],
            "display_equations": intro["display_eq_count"],
            "pm": intro["pm"],
            "percent": intro["percent"],
            "cite_walls": intro["cite_walls"],
            "emph": intro["emph"],
            "em_dash": intro["em_dash"],
            "emph_per_1k": intro["emph_per_1k"],
        },
    }


def evaluate_v22_structure_checks(sections, orig_clean_lines, task_cfg):
    """v2.2 structural checks: Abstract conciseness/numbers, Intro contributions, and PF."""
    checks = []
    # (0) Abstract conciseness & numeric restraint (0-3 key numbers, 4-10 sentences, <=250 words).
    abstract = None
    for s in sections:
        if s.get("kind") == "abstract":
            abstract = s
            break
    if abstract is not None:
        raw_abs = "\n".join(orig_clean_lines[abstract["start_line"] - 1:abstract["end_line"]])
        abs_plain = re.sub(r"\\(?:cite\w*|ref|eqref|cref|Cref|autoref|label)\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}", " ", raw_abs)
        abs_plain = re.sub(r"\\(?:begin|end)\{abstract\}", " ", abs_plain)
        abs_plain = re.sub(r"\\%", "%", abs_plain)
        abs_plain = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?", " ", abs_plain)
        abs_plain = re.sub(r"[{}]", " ", abs_plain)
        # Count standalone numerical figures (skip hyphenated domain terms like 1-vs-1, 3-DOF).
        abs_nums = re.findall(r"(?<![A-Za-z0-9-])\d+(?:\.\d+)?%?(?![A-Za-z0-9-])", abs_plain)
        n_abs_nums = len(abs_nums)
        abs_words = abstract.get("words", 0)
        # Sentence count on cleaned abstract prose.
        abs_sents = [x.strip() for x in re.split(r"(?<!\d)\.(?!\d)(?:\s+|$)|[!?]+(?:\s+|$)", abs_plain) if len(x.strip().split()) >= 3]
        n_abs_sents = len(abs_sents)
        max_nums = task_cfg.get("abstract_numbers_warn_above", 3)
        max_sents = task_cfg.get("abstract_sentences_warn_above", 10)
        max_words = task_cfg.get("abstract_words_warn_above", 250)
        abs_issues = []
        if n_abs_nums > max_nums:
            abs_issues.append("%d numeric token(s) (recommended 0-%d; 0 is valid, keep only headline figures)" % (n_abs_nums, max_nums))
        if n_abs_sents > max_sents:
            abs_issues.append("%d sentence(s) (recommended 4-%d: background 1-2, method 2-5, results 1-2, significance 0-1)" % (n_abs_sents, max_sents))
        if abs_words > max_words:
            abs_issues.append("%d words (warn >%d; target 120-220)" % (abs_words, max_words))
        if abs_issues:
            a_status = "warn"
            a_detail = (
                "Abstract conciseness/numbers reminder: " + "; ".join(abs_issues)
                + ". Keep experiments/results to 1-2 sentences and avoid dumping secondary metrics into the Abstract.")
        else:
            a_status = "ok"
            a_detail = (
                "Abstract has %d words, %d sentence(s), and %d numeric token(s) "
                "(within <=%d words, <=%d sentences, 0-%d numbers)."
                % (abs_words, n_abs_sents, n_abs_nums, max_words, max_sents, max_nums))
        checks.append(make_check(
            "Abstract", "abstract_conciseness_and_numbers",
            "Abstract conciseness & numeric restraint",
            "%dw / %ds / %d nums" % (abs_words, n_abs_sents, n_abs_nums), a_status,
            "<=%d words, <=%d sentences, 0-%d key numbers" % (max_words, max_sents, max_nums),
            a_detail,
        ))

    # (a) Contributions list in Introduction: 2-5 items, strictly original, low symbols/numbers.
    intro = None
    for s in sections:
        if s["kind"] == "introduction":
            intro = s
            break
    if intro is not None:
        raw_intro = "\n".join(orig_clean_lines[intro["start_line"] - 1:intro["end_line"]])
        list_m = re.search(
            r"\\begin\{(enumerate|itemize)\}(?:\[[^\]]*\])?(.*?)\\end\{\1\}",
            raw_intro, flags=re.S)
        if list_m:
            body = list_m.group(2)
            parts = re.split(r"\\item(?:\[[^\]]*\])?\s*", body)
            items = [p.strip() for p in parts[1:] if p.strip()]
            n_items = len(items)
            c_min = task_cfg["intro_contrib_min"]
            c_max = task_cfg["intro_contrib_max"]
            if n_items < c_min or n_items > c_max:
                cnt_status = "warn"
                cnt_detail = (
                    "%d contribution item(s) in Introduction (recommended %d-%d; "
                    "claim strictly paper-unique work only—never claim prior frameworks, "
                    "only your own improvements; valid categories: methodology/tool, "
                    "theory/proof, new phenomenon, new mechanism, new perspective, or "
                    "feasibility/effectiveness validation)."
                    % (n_items, c_min, c_max))
            else:
                cnt_status = "ok"
                cnt_detail = (
                    "%d contribution item(s) in Introduction (within %d-%d; "
                    "verify every item is uniquely original and does not claim prior frameworks)." % (n_items, c_min, c_max))
            checks.append(make_check(
                "Introduction", "intro_contributions_count",
                "Contribution list item count", n_items, cnt_status,
                "%d-%d items (uniquely original, objective, section refs optional)" % (c_min, c_max),
                cnt_detail,
            ))

            math_spans = 0
            num_tokens = 0
            for it in items:
                math_spans += len(INLINE_MATH_RE.findall(it))
                no_refs = re.sub(r"\\(?:ref|eqref|cref|Cref|autoref|cite\w*)\s*(?:\[[^\]]*\])?\s*\{[^{}]*\}", " ", it)
                no_math = INLINE_MATH_RE.sub(" ", no_refs)
                num_tokens += len(re.findall(r"\b\d+(?:\.\d+)?%?", no_math))
            m_warn = task_cfg["intro_contrib_max_math"]
            n_warn = task_cfg["intro_contrib_max_numbers"]
            if math_spans > m_warn or num_tokens > n_warn:
                d_status = "warn"
                d_detail = (
                    "Contribution list contains %d inline math span(s) (warn >%d) "
                    "and %d number token(s) (warn >%d); keep contributions concise "
                    "and avoid symbol/number clutter." % (math_spans, m_warn, num_tokens, n_warn))
            else:
                d_status = "ok"
                d_detail = (
                    "Contribution list has %d inline math span(s) and %d number "
                    "token(s)." % (math_spans, num_tokens))
            checks.append(make_check(
                "Introduction", "intro_contributions_density",
                "Contribution symbols/numbers density",
                "%d math / %d nums" % (math_spans, num_tokens), d_status,
                "warn if math >%d or numbers >%d" % (m_warn, n_warn),
                d_detail,
            ))

    # (b) Problem formulation: avoid isolating Assumptions as a standalone subsection.
    assump_hits = []
    for s in sections:
        if s["kind"] == "problem_formulation":
            for sub in s.get("subsections", []):
                title = sub.get("title", "")
                if re.search(r"(?i)\bassumptions?\b|\u5047\u8bbe", title):
                    assump_hits.append((s["title"], title, sub.get("line", s["start_line"])))
    if assump_hits:
        pf_detail = (
            "Standalone Assumptions subsection(s) in Problem formulation: "
            + "; ".join("'%s' (L%d)" % (t, ln) for _sec, t, ln in assump_hits)
            + ". Problem formulation should focus on non-original foundations, "
            "modeling, and notation; weave assumptions into modeling prose or "
            "place them inline before the Method/Analysis statements that use them.")
        checks.append(make_check(
            "Structure", "pf_standalone_assumptions",
            "Standalone Assumptions subsection in Problem formulation",
            len(assump_hits), "warn",
            "0 standalone Assumptions subsections in Problem formulation",
            pf_detail,
        ))
    else:
        checks.append(make_check(
            "Structure", "pf_standalone_assumptions",
            "Standalone Assumptions subsection in Problem formulation",
            0, "ok",
            "0 standalone Assumptions subsections in Problem formulation",
            "No standalone Assumptions subsection detected in Problem formulation.",
        ))
    # (c) Core-only / space discipline: warn on standalone symbol/parameter lookup tables
    #     in non-appendix body sections unless explicitly required by the target journal.
    lookup_rx = re.compile(
        r"(?i)(?:\bsymbols?\b|\bnotation\b|\bnomenclature\b|\bparameters?\b|"
        r"\bhyperparameters?\b|\u7b26\u53f7\u8868|\u53c2\u6570\u8868|\u53c2\u6570\u5bf9\u7167)"
    )
    results_rx = re.compile(
        r"(?i)(?:\bresults?\b|\bperformance\b|\bcomparison\b|\bablation\b|"
        r"\bstress\b|\blatency\b|\bsensitivity\b|\bsuccess\b)"
    )
    lookup_hits = []
    for s in sections:
        if s["kind"] == "appendix":
            continue
        for tb in s.get("tables", []):
            hay = "%s %s" % (tb.get("caption", ""), tb.get("label", ""))
            if lookup_rx.search(hay) and not results_rx.search(hay) and not (
                tb.get("has_percent") or tb.get("has_pm")
            ):
                lookup_hits.append((s["title"], tb.get("label", "") or "(unlabeled)", tb.get("line", s["start_line"])))
    if lookup_hits:
        checks.append(make_check(
            "Structure", "body_standalone_lookup_table",
            "Standalone symbol/parameter lookup table in body",
            len(lookup_hits), "warn",
            "0 standalone lookup tables unless journal-required",
            "Standalone symbol/parameter table(s) detected: "
            + "; ".join("%s (L%d in %s)" % (lbl, ln, st) for st, lbl, ln in lookup_hits)
            + ". Main-body space is scarce: unless required by the target journal "
            "(e.g., Nomenclature), define concise symbols/parameters inline or move "
            "exhaustive lookup tables to an appendix or supplementary material.",
        ))
    else:
        checks.append(make_check(
            "Structure", "body_standalone_lookup_table",
            "Standalone symbol/parameter lookup table in body",
            0, "ok",
            "0 standalone lookup tables unless journal-required",
            "No standalone symbol/parameter lookup tables detected in main body.",
        ))
    return checks


def _fmt_thr(value):
    num = as_number(value)
    if num is None:
        return str(value)
    if abs(num - round(num)) < 1e-9:
        return str(int(round(num)))
    return ("%.2f" % num).rstrip("0").rstrip(".")


def evaluate_conclusions_gate(sections, lex_thresholds, task_cfg):
    concl = None
    for s in sections:
        if s["kind"] == "conclusions":
            concl = s
            break
    if concl is None:
        return {
            "present": False,
            "status": "info",
            "checks": [make_check("Conclusions", "concl_section", "Conclusions section detected",
                                  "missing", "info", "expected one Conclusions section",
                                  "No section classified as 'conclusions' was found.")],
            "section_id": None,
        }
    checks = []
    t = task_cfg
    w = concl["words"]
    if w > t["concl_words_fail_above"]:
        status = "fail"
        detail = "Exceeds hard ceiling (%d words); trim by %d words." % (
            t["concl_words_fail_above"], w - t["concl_words_fail_above"])
    elif w > t["concl_words_warn_above"]:
        status = "warn"
        detail = "Above warning threshold (%d words); target %d-%d." % (
            t["concl_words_warn_above"], t["concl_words_min"], t["concl_words_optimal_max"])
    elif w < t["concl_words_min"]:
        status = "warn"
        detail = "Below recommended minimum (%d words)." % t["concl_words_min"]
    elif w > t["concl_words_optimal_max"]:
        status = "ok"
        detail = "Within tolerance (above %d optimal, below %d warn)." % (
            t["concl_words_optimal_max"], t["concl_words_warn_above"])
    else:
        status = "ok"
        detail = "Within optimal %d-%d words." % (t["concl_words_min"], t["concl_words_optimal_max"])
    checks.append(make_check(
        "Conclusions", "concl_word_count", "Stripped prose word count", w, status,
        "%d-%d optimal; warn >%d; fail >%d" % (
            t["concl_words_min"], t["concl_words_optimal_max"],
            t["concl_words_warn_above"], t["concl_words_fail_above"]),
        detail,
    ))

    paras = concl["paragraphs"]
    if t["concl_paragraphs_min"] <= paras <= t["concl_paragraphs_max"]:
        status = "ok"
        detail = "%d paragraph(s) (optimal %d-%d)." % (
            paras, t["concl_paragraphs_min"], t["concl_paragraphs_max"])
    else:
        status = "warn"
        detail = "%d paragraph(s); target %d-%d." % (
            paras, t["concl_paragraphs_min"], t["concl_paragraphs_max"])
    checks.append(make_check(
        "Conclusions", "concl_paragraphs", "Paragraph count", paras, status,
        "%d-%d optimal" % (t["concl_paragraphs_min"], t["concl_paragraphs_max"]), detail,
    ))

    numeric = concl["percent"] + concl["pm"]
    if numeric > t["concl_numeric_fail_above"]:
        status = "fail"
        detail = "%d numeric statistics (\\%%=%d, \\pm=%d); move details to Results." % (
            numeric, concl["percent"], concl["pm"])
    elif numeric > t["concl_numeric_warn_above"]:
        status = "warn"
        detail = "%d numeric statistics (\\%%=%d, \\pm=%d)." % (
            numeric, concl["percent"], concl["pm"])
    else:
        status = "ok"
        detail = "Numeric saturation: \\%%=%d, \\pm=%d." % (concl["percent"], concl["pm"])
    checks.append(make_check(
        "Conclusions", "concl_numeric", "Numeric saturation (\\% + \\pm)", numeric, status,
        "warn >%d; fail >%d" % (t["concl_numeric_warn_above"], t["concl_numeric_fail_above"]),
        detail,
    ))

    max_em = lex_thresholds["conclusions"].get("max_emdash", 0)
    em = concl["em_dash"]
    if em > max_em:
        status = "fail"
        detail = "%d literal '---' in Conclusions source (max %s)." % (em, _fmt_thr(max_em))
    else:
        status = "ok"
        detail = "0 literal '---' in Conclusions." if em == 0 else \
            "%d literal '---' (<= %s)." % (em, _fmt_thr(max_em))
    checks.append(make_check(
        "Conclusions", "concl_em_dash", "Em-dashes (literal '---')", em, status,
        "<=%s (lexicon max_emdash)" % _fmt_thr(max_em), detail,
    ))

    return {
        "present": True,
        "status": worst_status(checks),
        "checks": checks,
        "section_id": concl["id"],
        "metrics": {
            "words": concl["words"],
            "paragraphs": paras,
            "percent": concl["percent"],
            "pm": concl["pm"],
            "numeric": numeric,
            "em_dash": concl["em_dash"],
        },
    }


def _render_latex_text(s):
    t = s or ""
    t = re.sub(r"\\(?:vspace|hspace|label|footnote)\*?\s*\{[^{}]*\}", " ", t)
    for _ in range(4):
        nt = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?\s*\{([^{}]*)\}", r"\1", t)
        if nt == t:
            break
        t = nt
    t = re.sub(r"\\[A-Za-z@]+\*?", "", t)
    t = re.sub(r"\\([%&_#$])", r"\1", t)
    t = t.replace("~", " ").replace("{", "").replace("}", "")
    return collapse_ws(t)


def evaluate_highlights(highlights_raw, doc, task_cfg):
    commented_info = _parse_commented_highlights(doc)
    if highlights_raw is None:
        checks = [make_check(
            "Highlights", "highlights_active", "Active highlights environment", "inactive", "ok",
            "no active \\begin{highlights} in manuscript body",
            "No active highlights environment; submit highlights as a separate editable file.",
        )]
        # If commented-out highlights with bullets exist, check them informationally.
        if commented_info.get("bullets"):
            over = [b for b in commented_info["bullets"]
                    if b["chars"] > task_cfg["highlights_bullet_chars_max"]]
            detail = "Commented-out highlights block at line %s (%d bullet(s), max %d chars)." % (
                commented_info.get("begin_line"), len(commented_info["bullets"]),
                max(b["chars"] for b in commented_info["bullets"]))
            if over:
                detail += " %d commented bullet(s) exceed %d chars." % (
                    len(over), task_cfg["highlights_bullet_chars_max"])
            checks.append(make_check(
                "Highlights", "highlights_commented_info", "Commented-out highlights (informational)",
                "%d bullets" % len(commented_info["bullets"]), "info",
                "3-5 bullets, <=%d chars each" % task_cfg["highlights_bullet_chars_max"],
                detail,
            ))
        return {
            "active": False,
            "status": "ok",
            "checks": checks,
            "bullets": [],
            "commented": commented_info,
        }

    start_line = highlights_raw["start_line"]
    end_line = highlights_raw["end_line"]
    raw_slice = doc["clean_lines"][start_line - 1:end_line]
    raw_text = "\n".join(raw_slice)
    m = re.search(r"\\begin\s*\{highlights\}(.*?)\\end\s*\{highlights\}", raw_text, re.S)
    body = m.group(1) if m else raw_text
    parts = re.split(r"\\item\b", body)
    bullets = []
    for i, part in enumerate(parts[1:], 1):
        txt = collapse_ws(part)
        if not txt:
            continue
        rendered = _render_latex_text(txt)
        chars = len(rendered)
        bullets.append({
            "n": len(bullets) + 1,
            "chars": chars,
            "text": truncate(rendered, 140),
            "raw": truncate(txt, 160),
            "status": "ok" if chars <= task_cfg["highlights_bullet_chars_max"] else "fail",
        })

    checks = []
    checks.append(make_check(
        "Highlights", "highlights_active", "Active highlights environment", "active", "fail",
        "no active \\begin{highlights} in manuscript body",
        "cas-dc.cls renders \\begin{highlights} as a standalone unnumbered page 1; "
        "move the highlights to a separate editable file and remove the environment "
        "(found at line %d)." % start_line,
        severity="high",
    ))
    n_bullets = len(bullets)
    if task_cfg["highlights_bullets_min"] <= n_bullets <= task_cfg["highlights_bullets_max"]:
        status = "ok"
        detail = "%d bullets (target %d-%d)." % (
            n_bullets, task_cfg["highlights_bullets_min"], task_cfg["highlights_bullets_max"])
    else:
        status = "warn"
        detail = "%d bullet(s); target %d-%d for Elsevier highlights." % (
            n_bullets, task_cfg["highlights_bullets_min"], task_cfg["highlights_bullets_max"])
    checks.append(make_check(
        "Highlights", "highlights_bullet_count", "Bullet count", n_bullets, status,
        "%d-%d bullets" % (task_cfg["highlights_bullets_min"], task_cfg["highlights_bullets_max"]),
        detail,
    ))
    limit = task_cfg["highlights_bullet_chars_max"]
    over = [b for b in bullets if b["chars"] > limit]
    if over:
        status = "fail"
        detail = "; ".join("bullet %d: %d chars" % (b["n"], b["chars"]) for b in over)
        detail = "%d bullet(s) exceed %d chars including spaces: %s" % (
            len(over), limit, detail)
    elif bullets:
        status = "ok"
        detail = "All %d bullet(s) within %d chars (max %d)." % (
            n_bullets, limit, max(b["chars"] for b in bullets))
    else:
        status = "warn"
        detail = "No \\item bullets found inside highlights environment."
    checks.append(make_check(
        "Highlights", "highlights_bullet_length", "Character count per bullet",
        max([b["chars"] for b in bullets]) if bullets else 0, status,
        "<=%d chars per bullet incl. spaces" % limit, detail,
    ))

    return {
        "active": True,
        "begin_line": start_line,
        "end_line": end_line,
        "status": worst_status(checks),
        "checks": checks,
        "bullets": bullets,
        "commented": commented_info,
    }


def _parse_commented_highlights(doc):
    """Parse a commented-out \\begin{highlights} ... \\end{highlights} block."""
    comments = doc["comments"]
    begin_idx = None
    end_idx = None
    for i, c in enumerate(comments):
        if c and re.search(r"\\begin\s*\{highlights\}", c):
            begin_idx = i
        elif c and re.search(r"\\end\s*\{highlights\}", c) and begin_idx is not None:
            end_idx = i
            break
    if begin_idx is None:
        return {"present": False, "bullets": []}
    if end_idx is None:
        end_idx = min(len(comments) - 1, begin_idx + 30)
    bullets = []
    for i in range(begin_idx, end_idx + 1):
        c = comments[i]
        if not c:
            continue
        m = re.search(r"\\item\b(.*)$", c)
        if m:
            txt = collapse_ws(m.group(1))
            rendered = _render_latex_text(txt)
            bullets.append({
                "n": len(bullets) + 1,
                "line": i + 1,
                "chars": len(rendered),
                "text": truncate(rendered, 140),
            })
    return {
        "present": True,
        "begin_line": begin_idx + 1,
        "end_line": end_idx + 1,
        "bullets": bullets,
    }


# ---------------------------------------------------------------------------
# Abstract defensiveness gate (v2.0)
# ---------------------------------------------------------------------------

def evaluate_abstract_defensiveness(sections, clean_lines, mode="draft", strict=False):
    """Scan the Abstract for unrequested defensive/self-sabotage phrases.

    The abstract is flowed onto one virtual line (1:1 newline replacement so
    offsets still map to source lines), so phrases wrapped across source lines
    are still caught.  The ``no ... claimed`` rule is line-scoped, matching
    the lexicon's line-bounded defensive rule and avoiding cross-line joins.

    Status policy:
      * draft  (default) -- warn on any finding; becomes fail when --strict is
        active AND (>= 2 hard defensive phrases OR a severe phrase such as
        "leaving ... open", "unmeasured", "without claiming").
      * submit -- fail on any hard phrase or repository placeholder; warn for
        trade-off wording such as "higher tail latency".
    """
    abstract = None
    for s in sections:
        if s.get("kind") == "abstract":
            abstract = s
            break
    if abstract is None:
        check = make_check(
            "Abstract", "abstract_defensiveness", "Abstract defensiveness scan",
            0, "info", "0 defensive phrases; no repository placeholder",
            "No Abstract section detected; defensiveness scan skipped."
        )
        return {
            "present": False, "status": "info", "mode": mode,
            "findings": [], "checks": [check], "section_id": None,
        }

    findings = []
    seen = set()
    start = abstract.get("start_line") or 1
    end = min(abstract.get("end_line") or 0, len(clean_lines))
    orig_abstract = "\n".join(clean_lines[start - 1:end])
    # Length-preserving horizontal flow of the abstract: lets multi-word
    # phrases be caught even when LaTeX source wraps them across lines.
    flowed = orig_abstract.replace("\n", " ").replace("\r", " ").replace("~", " ")

    def _line_at(pos):
        return start + orig_abstract.count("\n", 0, pos)

    def _snippet_at(line_no):
        if 1 <= line_no <= len(clean_lines):
            return truncate(collapse_ws(clean_lines[line_no - 1].replace("~", " ")), 160)
        return ""

    for rid, rx, kind, severe in ABSTRACT_DEFENSIVE_COMPILED:
        if rid == "no_claimed":
            # Line-scoped on purpose: avoids treating a phrase whose "no ..."
            # and "claimed" are split by source line wrapping as one match,
            # matching the lexicon's own line-bounded defensive rule.
            for idx in range(start - 1, end):
                norm = collapse_ws(clean_lines[idx].replace("~", " "))
                if not norm:
                    continue
                for m in rx.finditer(norm):
                    matched = m.group(0)
                    line_no = idx + 1
                    dedup = (rid, line_no, matched.lower())
                    if dedup in seen:
                        continue
                    seen.add(dedup)
                    findings.append({
                        "rule": rid,
                        "kind": kind,
                        "severe": bool(severe),
                        "line": line_no,
                        "match": truncate(matched, 100),
                        "snippet": truncate(norm, 160),
                    })
            continue
        for m in rx.finditer(flowed):
            matched = m.group(0)
            line_no = _line_at(m.start())
            dedup = (rid, line_no, matched.lower())
            if dedup in seen:
                continue
            seen.add(dedup)
            findings.append({
                "rule": rid,
                "kind": kind,
                "severe": bool(severe),
                "line": line_no,
                "match": truncate(collapse_ws(matched), 100),
                "snippet": _snippet_at(line_no),
            })

    for m in REPOSITORY_PLACEHOLDER_RE.finditer(flowed):
        matched = m.group(0)
        line_no = _line_at(m.start())
        dedup = ("repository_placeholder", line_no, matched.lower())
        if dedup in seen:
            continue
        seen.add(dedup)
        findings.append({
            "rule": "repository_placeholder",
            "kind": "placeholder",
            "severe": mode == "submit",
            "line": line_no,
            "match": truncate(matched, 100),
            "snippet": _snippet_at(line_no),
        })

    findings.sort(key=lambda f: (f["line"], f["rule"]))

    hard = [f for f in findings if f["kind"] == "hard"]
    tail = [f for f in findings if f["kind"] == "warn"]
    placeholders = [f for f in findings if f["kind"] == "placeholder"]

    if mode == "submit":
        if hard or placeholders:
            status = "fail"
        elif tail:
            status = "warn"
        else:
            status = "ok"
    else:
        if hard or placeholders or tail:
            if strict and (len(hard) >= 2 or any(f["severe"] for f in hard)):
                status = "fail"
            else:
                status = "warn"
        else:
            status = "ok"

    if findings:
        bits = []
        for f in findings[:12]:
            label = f["rule"]
            if f["kind"] == "warn":
                label += " (trade-off; move to body/limitations)"
            elif f["kind"] == "placeholder":
                label += " (placeholder)"
            bits.append("%s at line %d: '%s'" % (label, f["line"], f["match"]))
        detail = "mode=%s; %d hard, %d trade-off, %d placeholder: %s" % (
            mode, len(hard), len(tail), len(placeholders), "; ".join(bits))
        if len(findings) > 12:
            detail += "; ... (%d more)" % (len(findings) - 12)
        if mode == "draft" and strict and status == "fail":
            detail += ". Strict draft failure: %d hard phrase(s)%s." % (
                len(hard),
                " incl. severe phrase" if any(f["severe"] for f in hard) else "")
        elif mode == "draft":
            detail += ". Draft mode: advisory (use --strict or --mode submit to gate)."
    else:
        detail = "No defensive/self-sabotage phrases detected in the Abstract (mode=%s)." % mode

    check = make_check(
        "Abstract", "abstract_defensiveness", "Abstract defensiveness scan",
        len(findings), status,
        "0 defensive phrases; repository placeholder fails in --mode submit",
        detail,
    )
    return {
        "present": True,
        "status": status,
        "mode": mode,
        "section_id": abstract.get("id"),
        "findings": findings,
        "hard_count": len(hard),
        "warn_count": len(tail),
        "placeholder_count": len(placeholders),
        "checks": [check],
    }


# ---------------------------------------------------------------------------
# v2.1: Sentence-length gate (Abstract / Introduction / Conclusions)
# ---------------------------------------------------------------------------

def build_sentence_length_checks(sections, lex_thresholds):
    """Build sentence-length gate checks for Abstract, Introduction, Conclusions.

    Uses the lexicon's ``max_sentence_words`` (default 65) as the warning
    threshold and 80 words as the failure threshold.  Over-threshold findings
    report the exact source line, word count and first 12 words.
    """
    general = lex_thresholds.get("general", {})
    warn_thr = as_number(general.get("max_sentence_words"))
    if warn_thr is None or warn_thr <= 0:
        warn_thr = float(SENTENCE_WARN_WORDS_DEFAULT)
    fail_thr = max(float(SENTENCE_FAIL_WORDS_DEFAULT), warn_thr)
    targets = (
        ("abstract", "Abstract", "abstract_sentence_length"),
        ("introduction", "Introduction", "intro_sentence_length"),
        ("conclusions", "Conclusions", "concl_sentence_length"),
    )
    checks = []
    for kind, group, cid in targets:
        sec = None
        for s in sections:
            if s.get("kind") == kind:
                sec = s
                break
        if sec is None:
            continue
        max_words = int(sec.get("max_sentence_len") or 0)
        long_sents = sec.get("long_sentences") or []
        over_fail = [x for x in long_sents if x["words"] > fail_thr]
        over_warn = [x for x in long_sents if x["words"] > warn_thr]
        if max_words > fail_thr:
            status = "fail"
            offending = over_fail
        elif max_words > warn_thr:
            status = "warn"
            offending = over_warn
        else:
            status = "ok"
            offending = []
        limit_text = "warn >%s words; fail >%s words" % (
            _fmt_thr(warn_thr), _fmt_thr(fail_thr))
        if status == "ok":
            detail = "Longest sentence: %d words (%s)." % (max_words, limit_text)
        else:
            bits = []
            for x in offending[:5]:
                bits.append('line %d: %d words -- "%s"' % (
                    x["line"], x["words"], x["first_words"]))
            if len(offending) > 5:
                bits.append("... (%d more)" % (len(offending) - 5))
            detail = ("Longest sentence %d words; %d sentence(s) exceed threshold "
                      "(%s): %s" % (
                          max_words, len(offending), limit_text, "; ".join(bits)))
        checks.append(make_check(
            group, cid, "Longest sentence (warn >%s / fail >%s words)" % (
                _fmt_thr(warn_thr), _fmt_thr(fail_thr)),
            max_words, status, limit_text, detail,
        ))
    return checks


# ---------------------------------------------------------------------------
# v2.1: Body-level defensive-admission density warning
# ---------------------------------------------------------------------------

_HEADING_PARSE_RE = re.compile(
    r"\\(section|subsection|subsubsection)(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{"
)


def _blank_placeholder_bodies(text):
    """Blank \\datareq{label}{body} / \\figplaceholder{body} (length-preserving)."""
    specs = (("datareq", 2), ("figplaceholder", 1))
    chars = list(text)
    n = len(text)
    for macro, arg_count in specs:
        rx = re.compile(r"\\%s(?![a-zA-Z])\*?" % macro)
        for m in rx.finditer(text):
            pos = m.end()
            for k in range(m.start(), pos):
                if chars[k] != "\n":
                    chars[k] = " "
            consumed = 0
            while consumed < arg_count:
                j = pos
                while j < n and text[j] in " \t\n":
                    j += 1
                if j < n and text[j] == "[":
                    close = text.find("]", j)
                    if close < 0:
                        break
                    end = close + 1
                elif j < n and text[j] == "{":
                    end = braced_end_index(text, j)
                else:
                    break
                for k in range(pos, end):
                    if chars[k] != "\n":
                        chars[k] = " "
                pos = end
                consumed += 1
    return "".join(chars)


def _excluded_body_ranges(clean_text, line_starts, sections, n_lines):
    """Return 1-indexed excluded flags for non-main-body prose lines."""
    excluded = [False] * (n_lines + 1)

    def mark(a, b):
        if a is None:
            a = 1
        if b is None:
            b = n_lines
        a = max(1, int(a))
        b = min(n_lines, int(b))
        for ln in range(a, b + 1):
            excluded[ln] = True

    # Whole-section exclusions: Abstract, Conclusions, Appendix/highlights.
    for sec in sections or []:
        if sec.get("kind") in ("abstract", "conclusions", "appendix", "highlights"):
            mark(sec.get("start_line"), sec.get("end_line"))

    # Appendix material and bibliography are not main body prose.
    for pat in (r"\\appendix\b", r"\\bibliography\s*\{",
                r"\\begin\s*\{thebibliography\}"):
        m = re.search(pat, clean_text)
        if m:
            mark(offset_to_line(line_starts, m.start()), n_lines)

    # Limitations / Conclusions subsections (any heading level).
    headings = []
    for m in _HEADING_PARSE_RE.finditer(clean_text):
        raw_title = extract_braced(clean_text, m.end() - 1)
        title = collapse_ws(re.sub(r"\\[A-Za-z@]+\*?", " ", raw_title))
        level = {"section": 1, "subsection": 2, "subsubsection": 3}[m.group(1)]
        headings.append({
            "level": level, "title": title,
            "line": offset_to_line(line_starts, m.start()),
        })
    for idx, h in enumerate(headings):
        if not re.search(r"\b(?:limitations?|conclusions?)\b", h["title"], re.I):
            continue
        end_line = n_lines
        for nxt in headings[idx + 1:]:
            if nxt["level"] <= h["level"]:
                end_line = nxt["line"] - 1
                break
        mark(h["line"], end_line)
    return excluded


def evaluate_body_defensiveness(clean_lines, sections):
    """Count defensive admissions in main body prose (warn at >= 8, never fail)."""
    text = "\n".join(clean_lines)
    n_lines = len(clean_lines)
    masked = _blank_placeholder_bodies(text)
    line_starts = []
    pos = 0
    for ln in text.split("\n"):
        line_starts.append(pos)
        pos += len(ln) + 1
    excluded = _excluded_body_ranges(text, line_starts, sections, n_lines)
    masked_lines = masked.split("\n")
    if len(masked_lines) < n_lines:
        masked_lines.extend([""] * (n_lines - len(masked_lines)))
    for idx in range(1, min(n_lines, len(masked_lines)) + 1):
        if excluded[idx]:
            masked_lines[idx - 1] = re.sub(r"[^\n]", "X", masked_lines[idx - 1])
    scan_text = "\n".join(masked_lines[:n_lines])
    raw_lines = scan_text.split("\n")

    counts = OrderedDict((label, 0) for label, _ in BODY_DEFENSIVE_COMPILED)
    samples = []
    total = 0
    for label, rx in BODY_DEFENSIVE_COMPILED:
        for m in rx.finditer(scan_text):
            line_no = scan_text.count("\n", 0, m.start()) + 1
            counts[label] += 1
            total += 1
            if len(samples) < 20:
                snippet = raw_lines[line_no - 1] if 0 < line_no <= len(raw_lines) else ""
                samples.append({
                    "line": line_no,
                    "term": label,
                    "match": m.group(0),
                    "snippet": truncate(collapse_ws(snippet), 140),
                })
    samples.sort(key=lambda x: (x["line"], x["term"]))
    status = "warn" if total >= BODY_DEFENSIVE_WARN_COUNT else "ok"
    return {
        "total": total,
        "threshold": BODY_DEFENSIVE_WARN_COUNT,
        "status": status,
        "counts": dict(counts),
        "samples": samples,
    }


# ---------------------------------------------------------------------------
# Comment hygiene (CJK / editing comments)
# ---------------------------------------------------------------------------

def collect_comment_hygiene(doc):
    comments = doc["comments"]
    cjk_comments = []
    editing_comments = []
    cjk_chars = 0
    comment_line_count = 0
    for i, c in enumerate(comments):
        if not c:
            continue
        comment_line_count += 1
        line_no = i + 1
        cjk_found = CJK_RE.findall(c)
        if cjk_found:
            cjk_chars += len(cjk_found)
            cjk_comments.append({
                "line": line_no,
                "chars": len(cjk_found),
                "text": truncate(c, 160),
            })
        markers = EDITING_MARKER_RE.findall(c)
        if markers:
            uniq = []
            for mk in markers:
                if mk.upper() not in [u.upper() for u in uniq]:
                    uniq.append(mk)
            editing_comments.append({
                "line": line_no,
                "markers": uniq,
                "text": truncate(c, 160),
            })
    return {
        "comment_lines": comment_line_count,
        "cjk_comment_lines": len(cjk_comments),
        "cjk_comment_chars": cjk_chars,
        "cjk_comments": cjk_comments,
        "editing_comment_lines": len(editing_comments),
        "editing_comments": editing_comments,
    }


# ---------------------------------------------------------------------------
# Seam discontinuity detector
# ---------------------------------------------------------------------------

def detect_seams(sections, lex_thresholds):
    major = [s for s in sections
             if s["kind"] in MAJOR_KINDS and s["words"] >= 60]
    general = lex_thresholds.get("general", {})
    em_jump = as_number(general.get("seam_emdash_jump"))
    if em_jump is None:
        em_jump = 2.0
    emph_jump = as_number(general.get("seam_emph_jump"))
    if emph_jump is None:
        emph_jump = 2.0

    metric_specs = [
        {"key": "em_dash_per_1k", "label": "--- /1k words",
         "abs_diff": em_jump, "ratio": 2.5, "floor": 0.25, "base_min": em_jump},
        {"key": "emph_per_1k", "label": "\\emph{} /1k words",
         "abs_diff": emph_jump, "ratio": 2.5, "floor": 0.25, "base_min": emph_jump},
        {"key": "structural_hits_per_1k", "label": "structural hits /1k words",
         "abs_diff": 3.0, "ratio": 2.5, "floor": 0.25, "base_min": 3.0},
        {"key": "mega_per_1k", "label": "mega-lines /1k words",
         "abs_diff": 2.0, "ratio": 3.0, "floor": 0.5, "base_min": 2.0},
    ]

    seams = []
    alerts = []
    for a, b in zip(major, major[1:]):
        entry = {
            "from_id": a["id"], "from_title": a["title"], "from_kind": a["kind"],
            "from_line": a["start_line"], "from_words": a["words"],
            "to_id": b["id"], "to_title": b["title"], "to_kind": b["kind"],
            "to_line": b["start_line"], "to_words": b["words"],
            "metrics": {}, "alerts": [],
        }
        for spec in metric_specs:
            key = spec["key"]
            va = float(a.get(key, 0.0) or 0.0)
            vb = float(b.get(key, 0.0) or 0.0)
            hi = max(va, vb)
            lo = min(va, vb)
            diff = hi - lo
            ratio = (hi / max(lo, spec["floor"])) if hi > 0 else 0.0
            flagged = bool(
                hi > 0 and diff >= spec["abs_diff"] and ratio >= spec["ratio"]
                and hi >= spec["base_min"]
            )
            entry["metrics"][key] = {
                "label": spec["label"],
                "from_value": round_to(va, 3),
                "to_value": round_to(vb, 3),
                "abs_diff": round_to(diff, 3),
                "ratio": round_to(ratio, 2),
                "flagged": flagged,
            }
            if flagged:
                sev = "high" if (ratio >= 4.0 or diff >= 2.0 * spec["abs_diff"]) else "medium"
                direction = "increase" if vb > va else "decrease"
                alert = {
                    "from_id": a["id"], "from_title": a["title"],
                    "from_kind": a["kind"], "from_line": a["start_line"],
                    "to_id": b["id"], "to_title": b["title"],
                    "to_kind": b["kind"], "to_line": b["start_line"],
                    "metric": key, "metric_label": spec["label"],
                    "from_value": round_to(va, 2), "to_value": round_to(vb, 2),
                    "abs_diff": round_to(diff, 2), "ratio": round_to(ratio, 2),
                    "direction": direction,
                    "severity": sev,
                    "note": "Possible partial-rewrite seam between '%s' and '%s': %s jumps from %.2f to %.2f (%.1fx, diff %.2f)." % (
                        a["title"], b["title"], spec["label"], va, vb, ratio, diff),
                }
                alerts.append(alert)
                entry["alerts"].append(alert)
        seams.append(entry)
    return seams, alerts


# ---------------------------------------------------------------------------
# Cross-section verbatim repetition detector
# ---------------------------------------------------------------------------

BOILERPLATE_PATTERNS = [
    r"this completes the proof",
    r"which completes the proof",
    r"this proves the (?:lemma|theorem|proposition|claim|corollary|result)",
    r"the proof is (?:complete|completed|finished)",
    r"this concludes the proof",
    r"as required",
    r"as desired",
    r"without loss of generality",
    r"by the triangle inequality",
    r"by induction on",
    r"which contradicts",
    r"this contradicts",
    r"the desired result follows",
    r"the proof follows",
    r"by the tower property",
    r"by jensen'?s inequality",
    r"by cauchy[- ]schwarz",
    r"taking expectations?",
    r"the claim follows",
    r"by the law of total expectation",
    r"by the martingale",
    r"for all x",
    r"and similarly",
    r"by definition",
    r"the result follows",
    r"this is a contradiction",
    r"the proof is analogous",
]
BOILERPLATE_RE = re.compile(r"(?:%s)" % "|".join(BOILERPLATE_PATTERNS))

_DUP_BLANK_RES = [
    CITE_RE,
    REF_LABEL_RE,
    PATH_CMD_RE,
    ENV_MARKER_RE,
    re.compile(r"\\(?:sub){0,2}section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{[^{}]*\}"),
]


def tokenize_for_duplicates(prose):
    t = prose
    for rx in _DUP_BLANK_RES:
        t = rx.sub(lambda m: blank_keep_newlines(m.group(0)), t)
    heading_spans = find_heading_spans(t)
    if heading_spans:
        t = blank_spans(t, heading_spans)

    def math_repl(m):
        s = m.group(0)
        if len(s) >= 6:
            return " MATH" + " " * (len(s) - 5)
        return " " * len(s)

    t = INLINE_MATH_RE.sub(math_repl, t)
    t = INLINE_PAREN_MATH_RE.sub(math_repl, t)
    t = re.sub(r"\\[A-Za-z@]+\*?", lambda m: " " * len(m.group(0)), t)
    t = t.replace("~", " ")
    t = t.lower()
    tokens = []
    for m in re.finditer(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", t):
        tokens.append((m.group(0), m.start(), m.end()))
    return tokens


def detect_duplicate_phrases(prose_sections, ngram=12):
    eligible = [ps for ps in prose_sections if ps["words"] >= 30 and ps["prose"]]
    if len(eligible) < 2:
        return []
    tok_data = [tokenize_for_duplicates(ps["prose"]) for ps in eligible]
    index = defaultdict(list)
    for si, toks in enumerate(tok_data):
        limit = len(toks) - ngram + 1
        for pos in range(0, max(0, limit)):
            key = tuple(t[0] for t in toks[pos:pos + ngram])
            bucket = index[key]
            if len(bucket) < 120:
                bucket.append((si, pos))

    groups = OrderedDict()
    for key, occs in index.items():
        if len(occs) < 2:
            continue
        if len(set(o[0] for o in occs)) < 2:
            continue
        n_occ = len(occs)
        for i in range(n_occ):
            sa, pa = occs[i]
            ta = tok_data[sa]
            for j in range(i + 1, n_occ):
                sb, pb = occs[j]
                if sa == sb:
                    continue
                tb = tok_data[sb]
                if pa > 0 and pb > 0 and ta[pa - 1][0] == tb[pb - 1][0]:
                    continue
                L = ngram
                max_len = min(len(ta) - pa, len(tb) - pb, 200)
                while L < max_len and ta[pa + L][0] == tb[pb + L][0]:
                    L += 1
                seq = [x[0] for x in ta[pa:pa + L]]
                if len(set(seq)) < 6:
                    continue
                math_count = seq.count("math")
                if math_count > 0.35 * L:
                    continue
                if (L - math_count) < 8:
                    continue
                phrase = " ".join(seq)
                if BOILERPLATE_RE.search(phrase):
                    continue
                rec = groups.get(phrase)
                if rec is None:
                    rec = {
                        "phrase": phrase,
                        "words": L,
                        "locations": [],
                        "_seen": set(),
                    }
                    groups[phrase] = rec
                for (ss, pp) in ((sa, pa), (sb, pb)):
                    toks2 = tok_data[ss]
                    start_off = toks2[pp][1]
                    end_off = toks2[pp + L - 1][2]
                    lkey = (ss, start_off)
                    if lkey in rec["_seen"]:
                        continue
                    rec["_seen"].add(lkey)
                    ps = eligible[ss]
                    line = ps["start_line"] + ps["prose"].count("\n", 0, start_off)
                    end_line = ps["start_line"] + ps["prose"].count(
                        "\n", 0, max(start_off, end_off - 1))
                    rec["locations"].append({
                        "section_id": ps["id"],
                        "section_title": ps["title"],
                        "section_kind": ps["kind"],
                        "line": line,
                        "end_line": end_line,
                        "snippet": truncate(ps["prose"][start_off:end_off], 200),
                    })

    records = []
    for phrase, rec in groups.items():
        if len(rec["locations"]) < 2:
            continue
        L = rec["words"]
        sev = "high" if L >= 16 else ("medium" if L >= 14 else "low")
        kinds = [loc["section_kind"] for loc in rec["locations"]]
        if "appendix" in kinds:
            if sev == "high":
                sev = "medium"
            elif sev == "medium":
                sev = "low"
        records.append({
            "phrase": rec["phrase"][:240],
            "words": L,
            "severity": sev,
            "locations": rec["locations"][:8],
        })
    records.sort(key=lambda r: (-r["words"], SEVERITY_ORDER.get(r["severity"], 0), r["phrase"]))
    return records[:120]


def _motif_content_token(tok):
    if not tok or tok in MOTIF_STOPWORDS or tok == "math":
        return False
    if len(tok) < 3 or tok.isdigit():
        return False
    return re.search(r"[a-z]", tok) is not None


def detect_recurring_motifs(prose_sections, ngram=None, min_sections=None):
    """v2.1: advisory normalised 4-grams recurring across >=4 distinct sections."""
    if ngram is None:
        ngram = MOTIF_NGRAM
    if min_sections is None:
        min_sections = MOTIF_MIN_SECTIONS
    index = {}
    for ps in prose_sections:
        if ps.get("kind") in ("appendix", "highlights"):
            continue
        if ps.get("words", 0) < 30 or not ps.get("prose"):
            continue
        toks = tokenize_for_duplicates(ps["prose"])
        limit = len(toks) - ngram + 1
        for pos in range(0, max(0, limit)):
            gram = [t[0] for t in toks[pos:pos + ngram]]
            if "math" in gram:
                continue
            if sum(1 for g in gram if _motif_content_token(g)) < 2:
                continue
            phrase = " ".join(gram)
            by_sec = index.setdefault(phrase, {})
            locs = by_sec.setdefault(ps["id"], [])
            if len(locs) >= 3:
                continue
            start_off = toks[pos][1]
            end_off = toks[pos + ngram - 1][2]
            locs.append({
                "section_id": ps["id"],
                "section_title": ps.get("title", ""),
                "section_kind": ps.get("kind", ""),
                "line": ps.get("start_line", 1) + ps["prose"].count("\n", 0, start_off),
                "snippet": truncate(ps["prose"][start_off:end_off], 120),
            })

    records = []
    for phrase, by_sec in index.items():
        n_sec = len(by_sec)
        if n_sec < min_sections:
            continue
        locations = []
        for sid in sorted(by_sec.keys()):
            locations.extend(by_sec[sid][:1])
        occurrences = sum(len(v) for v in by_sec.values())
        records.append({
            "phrase": phrase,
            "distinct_sections": n_sec,
            "occurrences": occurrences,
            "severity": "warn" if n_sec >= min_sections + 1 else "info",
            "locations": locations[:12],
        })
    records.sort(key=lambda r: (-r["distinct_sections"], -r["occurrences"], r["phrase"]))
    kept = []
    seen_kernels = set()
    for rec in records:
        toks = rec["phrase"].split()
        kernels = set(tuple(toks[i:i + ngram - 1])
                      for i in range(len(toks) - ngram + 2))
        if kernels & seen_kernels:
            continue
        seen_kernels.update(kernels)
        kept.append(rec)
        if len(kept) >= MOTIF_MAX_ROWS:
            break
    return kept


# ---------------------------------------------------------------------------
# Lexicon guideline checks (advisory)
# ---------------------------------------------------------------------------

def _section_guideline_row(name, section, thr, scope="section"):
    """Compare section metrics against lexicon thresholds; return list of dicts."""
    rows = []
    if section is None:
        return rows
    checks = [
        ("words", section["words"], thr.get("min_words"), thr.get("max_words"),
         "%s-%s words" % (_fmt_thr(thr.get("min_words")), _fmt_thr(thr.get("max_words")))),
        ("max_emdash", section["em_dash"], None, thr.get("max_emdash"),
         "<=%s" % _fmt_thr(thr.get("max_emdash"))),
        ("max_emph_per_1k", section["emph_per_1k"], None, thr.get("max_emph_per_1k"),
         "<=%s /1k" % _fmt_thr(thr.get("max_emph_per_1k"))),
        ("max_pct_in_intro", section["percent"], None, thr.get("max_pct_in_intro"),
         "<=%s" % _fmt_thr(thr.get("max_pct_in_intro"))),
        ("max_pm_in_intro", section["pm"], None, thr.get("max_pm_in_intro"),
         "<=%s" % _fmt_thr(thr.get("max_pm_in_intro"))),
        ("max_cites_per_sentence", section["cites_per_sentence"], None,
         thr.get("max_cites_per_sentence"),
         "<=%s" % _fmt_thr(thr.get("max_cites_per_sentence"))),
        ("max_display_eq_in_intro", section["display_eq_count"], None,
         thr.get("max_display_eq_in_intro"),
         "<=%s" % _fmt_thr(thr.get("max_display_eq_in_intro"))),
        ("max_tables_in_intro", section["table_count"], None,
         thr.get("max_tables_in_intro"),
         "<=%s" % _fmt_thr(thr.get("max_tables_in_intro"))),
        ("mega_line_chars", section["max_source_line_len"], None,
         thr.get("mega_line_chars"),
         "<=%s chars" % _fmt_thr(thr.get("mega_line_chars"))),
    ]
    for metric, value, lo, hi, limit_text in checks:
        ok = True
        detail = "value=%s; limit %s" % (value, limit_text)
        if lo is not None and value < lo:
            ok = False
        if hi is not None and value > hi:
            ok = False
        rows.append({
            "scope": name,
            "metric": metric,
            "value": value,
            "limit": limit_text,
            "exceeded": not ok,
            "status": "ok" if ok else "exceeded",
            "note": detail,
        })
    return rows


def evaluate_lexicon_guidelines(sections, lex_thresholds):
    """Advisory comparison against lexicon section_thresholds (non-gating)."""
    rows = []
    pool = [s for s in sections
            if s["kind"] not in ("appendix", "highlights") and s["words"] > 0]
    by_kind = {}
    for s in sections:
        if s["kind"] in ("abstract", "introduction", "conclusions") and s["kind"] not in by_kind:
            by_kind[s["kind"]] = s
    for kind in ("abstract", "introduction", "conclusions"):
        thr = lex_thresholds.get(kind, {})
        rows.extend(_section_guideline_row(kind, by_kind.get(kind), thr, kind))

    # general (whole main text)
    total_words = sum(s["words"] for s in pool)
    total_em = sum(s["em_dash"] for s in pool)
    total_emph = sum(s["emph"] for s in pool)
    total_pct = sum(s["percent"] for s in pool)
    total_pm = sum(s["pm"] for s in pool)
    total_tables = sum(s["table_count"] for s in pool)
    total_disp_eq = sum(s["display_eq_count"] for s in pool)
    total_cites = sum(s["cite_commands"] for s in pool)
    total_sents = sum(s["sentences"] for s in pool)
    total_cite_walls = sum(len(s["cite_walls"]) for s in pool)
    longest_sent = max([s["max_sentence_len"] for s in pool] or [0])
    avg_sent = (sum(s["mean_sentence_len"] * s["sentences"] for s in pool) /
                float(max(1, total_sents)))
    max_line = max([s["max_source_line_len"] for s in pool] or [0])
    gen = lex_thresholds.get("general", {})
    # Only whole-manuscript metrics are compared at general scope; the
    # *_in_intro / table / display-equation limits are per-section by design
    # and are evaluated in the abstract / introduction / conclusions rows.
    gen_checks = [
        ("min_words", total_words, gen.get("min_words"), None,
         ">=%s" % _fmt_thr(gen.get("min_words"))),
        ("max_words", total_words, None, gen.get("max_words"),
         "<=%s" % _fmt_thr(gen.get("max_words"))),
        ("max_emdash", total_em, None, gen.get("max_emdash"),
         "<=%s" % _fmt_thr(gen.get("max_emdash"))),
        ("max_emph_per_1k", round_to(1000.0 * total_emph / float(max(1, total_words)), 2),
         None, gen.get("max_emph_per_1k"),
         "<=%s /1k" % _fmt_thr(gen.get("max_emph_per_1k"))),
        ("max_cites_per_sentence", round_to(total_cites / float(max(1, total_sents)), 2),
         None, gen.get("max_cites_per_sentence"),
         "<=%s" % _fmt_thr(gen.get("max_cites_per_sentence"))),
        ("max_sentence_words", longest_sent, None, gen.get("max_sentence_words"),
         "<=%s words" % _fmt_thr(gen.get("max_sentence_words"))),
        ("min_avg_sentence_words", round_to(avg_sent, 2), gen.get("min_avg_sentence_words"),
         gen.get("max_avg_sentence_words"),
         "%s-%s words" % (_fmt_thr(gen.get("min_avg_sentence_words")),
                          _fmt_thr(gen.get("max_avg_sentence_words")))),
        ("mega_line_chars", max_line, None, gen.get("mega_line_chars"),
         "<=%s chars" % _fmt_thr(gen.get("mega_line_chars"))),
    ]
    for metric, value, lo, hi, limit_text in gen_checks:
        ok = True
        if lo is not None and value < lo:
            ok = False
        if hi is not None and value > hi:
            ok = False
        rows.append({
            "scope": "general",
            "metric": metric,
            "value": value,
            "limit": limit_text,
            "exceeded": not ok,
            "status": "ok" if ok else "exceeded",
            "note": "value=%s; limit %s" % (value, limit_text),
        })
    return rows


# ---------------------------------------------------------------------------
# Main analysis pipeline
# ---------------------------------------------------------------------------

def default_task_config():
    return {
        "abstract_words_warn_above": 250,
        "abstract_sentences_warn_above": 10,
        "abstract_numbers_warn_above": 3,
        "intro_words_min": 900,
        "intro_words_optimal_max": 1400,
        "intro_words_warn_above": 1500,
        "intro_words_fail_above": 1800,
        "intro_tables_warn_above": 0,
        "intro_figures_fail_above": 1,
        "intro_inline_math_warn_above": 3,
        "intro_contrib_min": 2,
        "intro_contrib_max": 5,
        "intro_contrib_max_math": 4,
        "intro_contrib_max_numbers": 6,
        "intro_pm_fail_above": 2,
        "intro_percent_warn_above": 6,
        "intro_cite_wall_keys": 8,
        "intro_cite_wall_fail_keys": 15,
        "intro_emph_warn_above": 2,
        "intro_emph_fail_above": 5,
        "concl_words_min": 180,
        "concl_words_optimal_max": 350,
        "concl_words_warn_above": 400,
        "concl_words_fail_above": 550,
        "concl_paragraphs_min": 2,
        "concl_paragraphs_max": 3,
        "concl_numeric_warn_above": 6,
        "concl_numeric_fail_above": 12,
        "highlights_bullets_min": 3,
        "highlights_bullets_max": 5,
        "highlights_bullet_chars_max": 85,
    }


def load_task_config(lexicon):
    cfg = default_task_config()
    # Optional override of the AI-score threshold from lexicon.
    thr = lexicon.get("ai_score_threshold")
    if isinstance(thr, (int, float)) and thr > 0:
        cfg["ai_score_threshold"] = float(thr)
    else:
        cfg["ai_score_threshold"] = DEFAULT_AI_SCORE_THRESHOLD
    return cfg


def analyze_document(tex_path, lexicon, max_hits, allow_fragment=False,
                     mode="draft", strict=False):
    raw_text, expanded_files, expansion_warnings, missing_inputs = expand_tex_inputs(tex_path)
    doc = prepare_document(raw_text)
    orig_clean_lines = list(doc["clean_lines"])
    if mode == "draft" and ("\\datareq" in raw_text or "\\figplaceholder" in raw_text):
        blanked = blank_placeholder_macros_in_lines(doc["clean_lines"])
        if blanked != doc["clean_lines"]:
            doc = dict(doc)
            doc["clean_lines"] = blanked
            doc["clean_text"] = "\n".join(blanked)
            # line_starts rely on line lengths, which blanking preserves.
    lines = doc["lines"]
    sections_raw, highlights_raw = parse_sections(doc)
    task_cfg = load_task_config(lexicon)
    lex_thresholds = lexicon["thresholds"]

    # Assign ids and analyze each section.
    sections = []
    prose_sections = []
    for idx, sec in enumerate(sections_raw):
        sec = dict(sec)
        sec["id"] = "sec-%d" % (idx + 1)
        analyzed = analyze_section(sec, idx, doc, lexicon)
        hits = analyzed.pop("hits", [])
        analyzed["_hits"] = hits
        sections.append(analyzed)
        if analyzed["words"] >= 30:
            prose_sections.append({
                "id": analyzed["id"],
                "title": analyzed["title"],
                "kind": analyzed["kind"],
                "start_line": analyzed["start_line"],
                "words": analyzed["words"],
                "prose": mask_prose("\n".join(
                    doc["clean_lines"][analyzed["start_line"] - 1:analyzed["end_line"]])),
            })

    all_hits = []
    for s in sections:
        all_hits.extend(s.pop("_hits"))
    all_hits.sort(key=lambda h: (-SEVERITY_ORDER.get(h["severity"], 0), -h["weight"],
                                 h["line"], h["section_id"], h["id"]))

    # ---- overall AI score (word-weighted, excluding appendix) ------------
    score_pool = [s for s in sections
                  if s["kind"] not in ("appendix", "highlights") and s["words"] > 0]
    total_words_pool = sum(s["words"] for s in score_pool)
    if total_words_pool > 0:
        overall_score = sum(s["ai_score"] * s["words"] for s in score_pool) / float(total_words_pool)
    else:
        overall_score = 0.0
    overall_score = min(100.0, overall_score)
    overall_rating = rating_for_score(overall_score)
    max_section_score = max([s["ai_score"] for s in score_pool] or [0.0])

    # ---- gates -----------------------------------------------------------
    intro_gate = evaluate_intro_gate(sections, lex_thresholds, task_cfg)
    v22_struct_checks = evaluate_v22_structure_checks(sections, orig_clean_lines, task_cfg)
    concl_gate = evaluate_conclusions_gate(sections, lex_thresholds, task_cfg)
    highlights_info = evaluate_highlights(highlights_raw, doc, task_cfg)
    abstract_def = evaluate_abstract_defensiveness(
        sections, orig_clean_lines, mode=mode, strict=bool(strict))
    comment_hygiene = collect_comment_hygiene(doc)
    sentence_checks = build_sentence_length_checks(sections, lex_thresholds)
    body_def = evaluate_body_defensiveness(orig_clean_lines, sections)
    if body_def["total"] >= body_def["threshold"]:
        bd_status = "warn"
        bd_bits = []
        for label, n in body_def["counts"].items():
            if n:
                bd_bits.append("%s x%d" % (label, n))
        bd_detail = (
            "%d defensive admission(s) in main body prose (threshold >=%d): %s. "
            "Consolidate boundary disclosures once in Limitations or an internal "
            "audit note instead of spraying apologies through the body. "
            "Sample lines: %s" % (
                body_def["total"], body_def["threshold"], ", ".join(bd_bits),
                "; ".join("L%d(%s)" % (x["line"], x["term"])
                          for x in body_def["samples"][:10])))
    else:
        bd_status = "ok"
        bd_detail = "%d defensive admission(s) in main body prose (warn at >=%d)." % (
            body_def["total"], body_def["threshold"])
    body_def_check = make_check(
        "Style", "body_defensive_density", "Body defensive-admission density",
        body_def["total"], bd_status,
        "warn if >=%d (excluding \\datareq boxes, Abstract, Appendix, "
        "Conclusions and Limitations subsections)" % body_def["threshold"],
        bd_detail,
    )

    # global em-dash gate
    em_total = sum(s["em_dash"] for s in score_pool)
    em_words = sum(s["words"] for s in score_pool)
    em_per_1k = 1000.0 * em_total / float(max(1, em_words))
    em_pair_hits = [h for h in all_hits
                    if h["kind"] == "structural" and h["id"] == "em_dash_pair"]
    em_pair_count = len(em_pair_hits)
    general_thr = lex_thresholds.get("general", {})
    max_emdash_general = as_number(general_thr.get("max_emdash"))
    if max_emdash_general is None:
        max_emdash_general = 4.0
    em_fail_density = 2.0
    em_total_int = int(em_total)
    if em_total > max_emdash_general or em_per_1k > em_fail_density or em_pair_count > 0:
        em_status = "fail"
        bits = []
        if em_total > max_emdash_general:
            bits.append("total %d > limit %s" % (em_total, _fmt_thr(max_emdash_general)))
        if em_per_1k > em_fail_density:
            bits.append("density %.2f/1k > %.1f" % (em_per_1k, em_fail_density))
        if em_pair_count > 0:
            bits.append("%d paired em-dash parenthetical(s)" % em_pair_count)
        em_detail = "; ".join(bits)
    elif em_total > 0:
        em_status = "warn"
        em_detail = "%d literal '---' in prose sections (limit %s; keep sparse)." % (
            em_total, _fmt_thr(max_emdash_general))
    else:
        em_status = "ok"
        em_detail = "No literal '---' in non-comment prose source."
    em_check = make_check(
        "Style", "em_dash_budget", "Em-dash budget (prose sections)",
        "%d total, %.2f /1k" % (em_total_int, em_per_1k), em_status,
        "fail if total >%s or >2.0/1k or paired em-dash parentheticals >0; warn if >0" % _fmt_thr(max_emdash_general),
        em_detail,
    )

    # comment hygiene checks
    cjk_count = comment_hygiene["cjk_comment_lines"]
    if cjk_count > 0:
        cjk_check = make_check(
            "Hygiene", "cjk_comments", "CJK characters in comments", cjk_count, "fail",
            "0 comment lines with CJK characters",
            "Line(s): " + ", ".join(str(c["line"]) for c in comment_hygiene["cjk_comments"][:15]),
            severity="high",
        )
    else:
        cjk_check = make_check(
            "Hygiene", "cjk_comments", "CJK characters in comments", 0, "ok",
            "0 comment lines with CJK characters", "No CJK characters found in comments.",
        )
    edit_count = comment_hygiene["editing_comment_lines"]
    if edit_count > 0:
        edit_check = make_check(
            "Hygiene", "editing_comments", "Leftover editing comments (% <--, TODO, ...)",
            edit_count, "fail", "0 comment lines with editing markers",
            "Line(s): " + ", ".join(str(c["line"]) for c in comment_hygiene["editing_comments"][:15]),
            severity="high",
        )
    else:
        edit_check = make_check(
            "Hygiene", "editing_comments", "Leftover editing comments (% <--, TODO, ...)",
            0, "ok", "0 comment lines with editing markers",
            "No editing markers found in comments.",
        )

    # AI score checks
    ai_thr = task_cfg["ai_score_threshold"]
    if overall_score >= ai_thr:
        ai_status = "fail"
        ai_detail = "Overall weighted AI-trace score %.1f >= threshold %.1f." % (overall_score, ai_thr)
    elif overall_score >= ai_thr * 0.6:
        ai_status = "warn"
        ai_detail = "Overall weighted AI-trace score %.1f approaches threshold %.1f." % (
            overall_score, ai_thr)
    else:
        ai_status = "ok"
        ai_detail = "Overall weighted AI-trace score %.1f below threshold %.1f." % (
            overall_score, ai_thr)
    ai_check = make_check(
        "AI Fingerprint", "ai_score_overall", "Overall AI-trace score (0-100)",
        round_to(overall_score, 2), ai_status,
        "fail if >=%.1f (rating bands: Clean <10, Low <25, Medium <45, High <=70, Critical >70)" % ai_thr,
        ai_detail + " Rating: %s." % overall_rating,
    )
    if max_section_score > 70.0:
        sec_status = "fail"
        sec_detail = "At least one section is in the Critical band (max %.1f > 70)." % max_section_score
    elif max_section_score >= 45.0:
        sec_status = "warn"
        sec_detail = "Highest section score %.1f (High band 45-70)." % max_section_score
    else:
        sec_status = "ok"
        sec_detail = "Highest section score %.1f." % max_section_score
    ai_sec_check = make_check(
        "AI Fingerprint", "ai_score_sections", "Highest section AI-trace score",
        round_to(max_section_score, 2), sec_status,
        "fail if >70 (Critical); warn if >=45 (High)", sec_detail,
    )

    # ---- seams & duplicates ---------------------------------------------
    seams, seam_alerts = detect_seams(sections, lex_thresholds)
    duplicate_phrases = detect_duplicate_phrases(prose_sections, ngram=12)
    recurring_motifs = detect_recurring_motifs(prose_sections)
    motif_warn = [m for m in recurring_motifs if m["severity"] == "warn"]
    if motif_warn:
        motif_status = "warn"
    elif recurring_motifs:
        motif_status = "info"
    else:
        motif_status = "ok"
    if recurring_motifs:
        motif_detail = (
            "%d four-word motif(s) recur in >=%d distinct sections; inspect whether "
            "the same point is restated 4+ times: %s" % (
                len(recurring_motifs), MOTIF_MIN_SECTIONS,
                "; ".join('"%s" (%d sections)' % (m["phrase"], m["distinct_sections"])
                          for m in recurring_motifs[:6])))
    else:
        motif_detail = (
            "No normalised 4-word phrase recurs across >=%d distinct main sections." % (
                MOTIF_MIN_SECTIONS))
    motif_check = make_check(
        "Style", "recurring_motifs", "Recurring cross-section motifs (advisory)",
        len(recurring_motifs), motif_status,
        "advisory; inspect 4-grams appearing in >=%d distinct sections" % MOTIF_MIN_SECTIONS,
        motif_detail,
    )

    seam_high = [a for a in seam_alerts if a["severity"] == "high"]
    seam_med = [a for a in seam_alerts if a["severity"] == "medium"]
    if seam_high:
        seam_check = make_check(
            "Style", "seam_alerts", "Register/seam discontinuity alerts",
            len(seam_alerts), "fail", "no high-severity seam jumps",
            "High-severity seams: " + "; ".join(
                "%s -> %s (%s)" % (a["from_title"], a["to_title"], a["metric_label"])
                for a in seam_high[:5]),
            severity="high",
        )
    elif seam_med:
        seam_check = make_check(
            "Style", "seam_alerts", "Register/seam discontinuity alerts",
            len(seam_alerts), "warn", "no high-severity seam jumps; review medium alerts",
            "Medium-severity seams: " + "; ".join(
                "%s -> %s (%s)" % (a["from_title"], a["to_title"], a["metric_label"])
                for a in seam_med[:6]),
        )
    else:
        seam_check = make_check(
            "Style", "seam_alerts", "Register/seam discontinuity alerts",
            0, "ok", "no seam jumps above thresholds",
            "No abrupt stylistic jumps detected between adjacent major sections.",
        )

    dup_high = [d for d in duplicate_phrases if d["severity"] == "high"]
    dup_med = [d for d in duplicate_phrases if d["severity"] == "medium"]
    dup_low = [d for d in duplicate_phrases if d["severity"] == "low"]
    if dup_high:
        dup_check = make_check(
            "Style", "duplicate_phrases",
            "Cross-section verbatim repetition (>=12 words)",
            len(duplicate_phrases), "fail", "0 high-severity duplicated passages",
            "%d high-severity duplicate(s), e.g. %r (%d words) in %s" % (
                len(dup_high), truncate(dup_high[0]["phrase"], 60), dup_high[0]["words"],
                ", ".join("%s:%d" % (loc["section_title"], loc["line"])
                          for loc in dup_high[0]["locations"][:3])),
            severity="high",
        )
    elif dup_med or dup_low:
        dup_check = make_check(
            "Style", "duplicate_phrases",
            "Cross-section verbatim repetition (>=12 words)",
            len(duplicate_phrases), "warn", "0 high-severity duplicated passages",
            "%d duplicate passage(s) of 12-15 words across sections." % (
                len(dup_med) + len(dup_low)),
        )
    else:
        dup_check = make_check(
            "Style", "duplicate_phrases",
            "Cross-section verbatim repetition (>=12 words)",
            0, "ok", "no duplicated >=12-word phrases across sections",
            "None found (theorem boilerplate and math macros excluded).",
        )

    # ---- v2.0 source coverage / input expansion gates -------------------
    section_count = len(sections)
    coverage_ok = (total_words_pool > 0) and (section_count > 0)
    coverage_value = "%d words / %d sections" % (total_words_pool, section_count)
    if coverage_ok:
        source_coverage_check = make_check(
            "Source", "source_coverage", "Auditable prose coverage",
            coverage_value, "ok", ">0 audited prose words and >=1 section",
            "Parsed %d section(s) with %d audited prose word(s)." % (
                section_count, total_words_pool))
    elif allow_fragment:
        source_coverage_check = make_check(
            "Source", "source_coverage", "Auditable prose coverage",
            coverage_value, "info", ">0 audited prose words and >=1 section",
            "Fragment inspection allowed via --allow-fragment (%d section(s), "
            "%d audited prose word(s)); results are partial." % (
                section_count, total_words_pool))
    else:
        detail = UNAUDITED_DETAIL + " (sections detected: %d, audited prose words: %d)." % (
            section_count, total_words_pool)
        source_coverage_check = make_check(
            "Source", "source_coverage", "Auditable prose coverage",
            coverage_value, "fail", ">0 audited prose words and >=1 section",
            detail)
        eprint("WARNING: %s (%s)" % (UNAUDITED_DETAIL, tex_path))

    if missing_inputs:
        input_expansion_check = make_check(
            "Source", "input_expansion", "\\input/\\include expansion",
            len(missing_inputs), "warn", "all included files resolved",
            "Missing included file(s): " + "; ".join(
                "%s (from %s line %d)" % (m["target"], m["referenced_in"], m["line"])
                for m in missing_inputs[:10]),
            severity="medium")
    else:
        input_expansion_check = make_check(
            "Source", "input_expansion", "\\input/\\include expansion",
            len(expanded_files), "ok", "all included files resolved",
            "Expanded %d file(s): %s" % (
                len(expanded_files),
                ", ".join(expanded_files[:20]) +
                (" ..." if len(expanded_files) > 20 else "")))

    # ---- assemble all gates ---------------------------------------------
    all_checks = []
    for src in (intro_gate.get("checks", []), v22_struct_checks,
                concl_gate.get("checks", []),
                abstract_def.get("checks", []),
                highlights_info.get("checks", []),
                [input_expansion_check, source_coverage_check]):
        all_checks.extend(src)
    all_checks.extend(sentence_checks)
    all_checks.extend([cjk_check, edit_check, em_check, body_def_check,
                       ai_check, ai_sec_check, seam_check, dup_check, motif_check])

    strict_failures = [c for c in all_checks if c["status"] == "fail"]
    strict_warnings = [c for c in all_checks if c["status"] == "warn"]
    strict_passed = len(strict_failures) == 0

    # ---- hit counts ------------------------------------------------------
    by_severity = OrderedDict((k, 0) for k in ("critical", "high", "medium", "low", "info"))
    by_kind = OrderedDict((("vocab", 0), ("structural", 0)))
    by_category = OrderedDict()
    by_term = OrderedDict()
    for h in all_hits:
        by_severity[h["severity"]] = by_severity.get(h["severity"], 0) + 1
        by_kind[h["kind"]] = by_kind.get(h["kind"], 0) + 1
        by_category[h["category"]] = by_category.get(h["category"], 0) + 1
        key = (h["kind"], h["id"])
        rec = by_term.get(key)
        if rec is None:
            rec = {
                "id": h["id"], "kind": h["kind"], "name": h["name"],
                "category": h["category"], "severity": h["severity"],
                "count": 0, "weighted": 0.0,
            }
            by_term[key] = rec
        rec["count"] += 1
        rec["weighted"] = round_to(rec["weighted"] + h["weight"], 3)
    by_term_list = sorted(by_term.values(),
                          key=lambda r: (-r["weighted"], -r["count"], r["id"]))
    weighted_total = sum(h["weight"] for h in all_hits)
    total_hits = len(all_hits)
    shown = min(max(0, max_hits), total_hits)
    hits_shown = all_hits[:shown]

    hit_counts = {
        "total": total_hits,
        "weighted_sum": round_to(weighted_total, 3),
        "by_severity": by_severity,
        "by_kind": by_kind,
        "by_category": by_category,
        "by_term": by_term_list,
    }

    # ---- lexicon guideline rows -----------------------------------------
    guideline_rows = evaluate_lexicon_guidelines(sections, lex_thresholds)

    # ---- KPI summary -----------------------------------------------------
    pools = {
        "lines": len(lines),
        "sections": [s["title"] for s in sections],
        "section_count": len(sections),
        "prose_words_audited": total_words_pool,
        "total_hits": total_hits,
        "weighted_hits_sum": round_to(weighted_total, 3),
        "overall_ai_score": round_to(overall_score, 2),
        "overall_rating": overall_rating,
        "em_dash_total": em_total_int,
        "em_dash_per_1k": round_to(em_per_1k, 2),
        "emph_total": sum(s["emph"] for s in score_pool),
        "mega_lines_total": sum(s["mega_lines"] for s in score_pool),
        "cite_walls_total": sum(len(s["cite_walls"]) for s in score_pool),
        "cjk_comment_lines": cjk_count,
        "editing_comment_lines": edit_count,
        "duplicate_phrases": len(duplicate_phrases),
        "duplicate_phrases_high": len(dup_high),
        "body_defensive_terms": body_def["total"],
        "body_defensive_status": body_def["status"],
        "recurring_motifs": len(recurring_motifs),
        "seam_alerts": len(seam_alerts),
        "seam_alerts_high": len(seam_high),
        "intro_gate_status": intro_gate.get("status"),
        "conclusions_gate_status": concl_gate.get("status"),
        "abstract_defensiveness_status": abstract_def.get("status"),
        "source_coverage_status": source_coverage_check["status"],
        "expanded_files": list(expanded_files),
        "missing_inputs": len(missing_inputs),
        "mode": mode,
        "allow_fragment": bool(allow_fragment),
        "highlights_active": bool(highlights_info.get("active")),
        "strict_passed": strict_passed,
        "strict_failures": len(strict_failures),
        "strict_warnings": len(strict_warnings),
    }

    # Clean summary of sections for JSON (drop transient keys).
    sections_json = []
    for s in sections:
        sec_copy = dict(s)
        sec_copy.pop("_hits", None)
        sections_json.append(sec_copy)

    result = {
        "tool": "audit_paper",
        "version": VERSION,
        "tex_path": os.path.abspath(tex_path),
        "mode": mode,
        "allow_fragment": bool(allow_fragment),
        "expanded_files": list(expanded_files),
        "expansion_warnings": list(expansion_warnings),
        "missing_inputs": missing_inputs,
        "lexicon": {
            "path": lexicon.get("path"),
            "source": lexicon.get("source"),
            "name": lexicon.get("name"),
            "version": lexicon.get("version"),
            "vocab_terms": lexicon.get("vocab_count", 0),
            "structural_patterns": lexicon.get("structural_count", 0),
            "exclusions": lexicon.get("exclusion_count", 0),
            "warnings": list(lexicon.get("warnings", [])),
            "ai_score_threshold": task_cfg["ai_score_threshold"],
        },
        "summary": pools,
        "overall": {
            "ai_score": round_to(overall_score, 2),
            "rating": overall_rating,
            "weighted_words": total_words_pool,
            "max_section_score": round_to(max_section_score, 2),
            "max_section_score_rating": rating_for_score(max_section_score),
            "em_dash_total": em_total_int,
            "em_dash_per_1k": round_to(em_per_1k, 2),
            "total_hits": total_hits,
            "weighted_hits_sum": round_to(weighted_total, 3),
        },
        "gates": all_checks,
        "intro_gate": intro_gate,
        "conclusions_gate": concl_gate,
        "abstract_defensiveness": abstract_def,
        "highlights": highlights_info,
        "comment_hygiene": comment_hygiene,
        "seams": seams,
        "seam_alerts": seam_alerts,
        "duplicate_phrases": duplicate_phrases,
        "body_defensiveness": body_def,
        "recurring_motifs": recurring_motifs,
        "sections": sections_json,
        "hit_counts": hit_counts,
        "hits": hits_shown,
        "hits_total": total_hits,
        "hits_shown": shown,
        "hits_truncated": shown < total_hits,
        "max_hits": max_hits,
        "guideline_rows": guideline_rows,
        "strict": {
            "enabled": None,  # filled by CLI after parsing --strict
            "passed": strict_passed,
            "failures": [
                {"id": c["id"], "group": c["group"], "label": c["label"],
                 "value": c["value"], "detail": c["detail"]}
                for c in strict_failures
            ],
            "warnings": [
                {"id": c["id"], "group": c["group"], "label": c["label"],
                 "value": c["value"], "detail": c["detail"]}
                for c in strict_warnings
            ],
        },
        "method_notes": {
            "word_count": "Prose words after stripping comments, citations, labels/refs, "
                          "display math, figure/tabular/algorithm bodies and LaTeX commands "
                          "(inline math tokens kept; numbers count as words).",
            "scan_copy": "Fingerprint scanning runs on a length-preserving copy with the "
                         "lexicon's strip_before_scan rules applied, plus \\(...\\) inline "
                         "math delimiters blanked like $...$ math; raw-source register "
                         "patterns (comments, wrapping) run on the comment-intact source.",
            "ai_score": "Per section: min(100, 4000 * weighted_hits / max(words, 60)); "
                        "i.e. 25 weighted hits per 1000 words = 100. Bands: Clean <10, "
                        "Low 10-25, Medium 25-45, High 45-70, Critical >70. Overall = "
                        "word-weighted mean over non-appendix sections.",
            "emph": "\\emph{} excluding et al. / i.e. / e.g. / vs. / cf. / ad hoc.",
            "em_dash": "Literal '---' in comment-stripped source; '--' (en dash) is not counted.",
            "seam": "Adjacent major sections (>=60 words each) compared on --- /1k, "
                    "\\emph{} /1k, structural hits /1k and mega-lines /1k.",
            "duplicates": ">=12 consecutive normalised words shared by different sections; "
                          "theorem boilerplate and math-heavy windows excluded.",
            "sentence_length": "Abstract, Introduction and Conclusions longest sentence: "
                               "warn if >%s words, fail if >%s words (lexicon general "
                               "max_sentence_words, default %d); findings report line, "
                               "word count and the first 12 words." % (
                                   _fmt_thr(SENTENCE_WARN_WORDS_DEFAULT),
                                   _fmt_thr(SENTENCE_FAIL_WORDS_DEFAULT),
                                   SENTENCE_WARN_WORDS_DEFAULT),
            "body_defensiveness": "Defensive admissions (unverified, unresolved, leaves "
                                  "open, remains open, unrecorded, unavailable, omits, "
                                  "does not assert, cannot verify, pending) counted in "
                                  "main body prose; excludes \\datareq/\\figplaceholder "
                                  "boxes, Abstract, Appendix, Conclusions and "
                                  "Limitations/Conclusions subsections. Warn at >=%d; "
                                  "never fails strict mode." % BODY_DEFENSIVE_WARN_COUNT,
            "recurring_motifs": "Normalised 4-word content phrases appearing in >=%d "
                                "distinct non-appendix sections (headings, table bodies, "
                                "math placeholders and stopword-only phrases excluded); "
                                "advisory info/warn, capped at %d rows." % (
                                    MOTIF_MIN_SECTIONS, MOTIF_MAX_ROWS),
            "strict": "Strict mode exits 1 when any gate has status 'fail' "
                      "(e.g. Introduction table/display equation, CJK/editing comments, "
                      "excessive em-dashes, AI score >= threshold).",
            "input_expansion": "Recursive \\input{}/\\include{} expansion across %d file(s) "
                               "[%s]; commented-out lines are skipped, cycles are guarded, "
                               "and missing files are reported as warnings/findings "
                               "(never a crash)." % (
                                   len(expanded_files), ", ".join(expanded_files)),
            "expanded_files": list(expanded_files),
            "source_coverage": "A manuscript with 0 audited prose words or 0 parsed "
                               "sections fails the source_coverage gate unless "
                               "--allow-fragment is passed; standalone fragments that "
                               "start directly with \\section are parsed.",
            "abstract_defensiveness": "Abstract scanned across line wraps (flowed "
                                       "1:1) for defensive/self-sabotage phrases; "
                                       "--mode draft warns "
                                       "(with --strict: fails on >=2 hard phrases or a "
                                       "severe phrase such as 'leaving ... open', "
                                       "'unmeasured', 'without claiming'); --mode submit "
                                       "fails on any hard phrase or repository placeholder.",
            "mode": "Analysis mode '%s'. In draft mode the bodies of \\datareq{} and "
                    "\\figplaceholder{} are blanked before prose/AI scoring; in submit "
                    "mode they are kept and repository placeholders fail." % mode,
        },
    }
    return result


# ---------------------------------------------------------------------------
# Markdown rendering
# ---------------------------------------------------------------------------

def md_cell(value):
    if value is None:
        return ""
    s = str(value)
    s = s.replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("|", "\\|")
    return s


def md_code(value, max_len=110):
    if value is None:
        return ""
    s = str(value).replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[: max(0, max_len - 3)] + "..."
    s = s.replace("`", "'").replace("|", "\\|")
    return "`" + s + "`" if s else ""


def status_badge(status):
    mapping = {
        "ok": "OK",
        "warn": "WARN",
        "fail": "FAIL",
        "info": "INFO",
        "exceeded": "EXCEEDED",
    }
    return mapping.get(str(status).lower(), str(status).upper())


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(out)


def render_markdown(result):
    lines = []
    add = lines.append
    tex_name = os.path.basename(result.get("tex_path") or "manuscript.tex")
    add("# Paper Audit Report: `%s`" % tex_name)
    add("")
    add("- **Source:** `%s`" % result.get("tex_path"))
    lex = result.get("lexicon", {})
    add("- **Lexicon:** `%s` (%s; %d vocab terms, %d structural patterns, %d exclusions)" % (
        lex.get("path"), lex.get("source"), lex.get("vocab_terms", 0),
        lex.get("structural_patterns", 0), lex.get("exclusions", 0)))
    add("- **Tool:** audit_paper.py v%s" % result.get("version"))
    add("- **Mode:** `%s`%s" % (
        result.get("mode", "draft"),
        " (fragment inspection allowed)" if result.get("allow_fragment") else ""))
    expanded_files = result.get("expanded_files") or []
    add("- **Source files:** %d (%s)" % (
        len(expanded_files), ", ".join(expanded_files) or os.path.basename(result.get("tex_path") or "")))
    strict = result.get("strict", {})
    if strict.get("enabled"):
        add("- **Strict mode:** **%s** (%d failing gate(s), %d warning(s))" % (
            "PASS" if strict.get("passed") else "FAIL",
            len(strict.get("failures", [])), len(strict.get("warnings", []))))
    else:
        add("- **Strict mode:** not requested (gate status: %s)" % (
            "PASS" if strict.get("passed") else "FAIL"))
    add("")

    lex_warnings = lex.get("warnings") or []
    if lex_warnings:
        add("> **Lexicon warning:** " + " ".join(md_cell(w) for w in lex_warnings))
        add("")
    exp_warnings = result.get("expansion_warnings") or []
    if exp_warnings:
        add("> **Input expansion warning:** " + " | ".join(md_cell(w) for w in exp_warnings))
        add("")
    src_cov_gate = None
    for gate in result.get("gates", []):
        if gate.get("id") == "source_coverage":
            src_cov_gate = gate
            break
    if src_cov_gate and src_cov_gate.get("status") == "fail":
        add("> **WARNING — UNAUDITED SOURCE:** %s" % md_cell(src_cov_gate.get("detail")))
        add("")

    summary = result.get("summary", {})
    overall = result.get("overall", {})
    hit_counts = result.get("hit_counts", {})
    by_sev = hit_counts.get("by_severity", {})

    # ------------------------------------------------------------------ 1
    add("## 1. Summary KPI")
    add("")
    kpi_rows = [
        ["Sections detected", "%d (%s)" % (
            summary.get("section_count", 0),
            ", ".join(summary.get("sections", [])) or "none")],
        ["Audited prose words (excl. appendix)",
         "%d" % summary.get("prose_words_audited", 0)],
        ["Overall AI-trace score",
         "**%.1f / 100** (%s), threshold %.1f" % (
             overall.get("ai_score", 0.0), overall.get("rating", ""),
             lex.get("ai_score_threshold", DEFAULT_AI_SCORE_THRESHOLD))],
        ["Highest section AI score",
         "%.1f (%s)" % (overall.get("max_section_score", 0.0),
                        overall.get("max_section_score_rating", ""))],
        ["Fingerprint hits",
         "%d total (vocab %d / structural %d); weighted sum %.2f" % (
             hit_counts.get("total", 0), hit_counts.get("by_kind", {}).get("vocab", 0),
             hit_counts.get("by_kind", {}).get("structural", 0),
             hit_counts.get("weighted_sum", 0.0))],
        ["Hits by severity",
         "Critical %d | High %d | Medium %d | Low %d | Info %d" % (
             by_sev.get("critical", 0), by_sev.get("high", 0),
             by_sev.get("medium", 0), by_sev.get("low", 0), by_sev.get("info", 0))],
        ["Em-dashes (`---`) in prose sections",
         "%d total, %.2f /1k words" % (summary.get("em_dash_total", 0),
                                       summary.get("em_dash_per_1k", 0.0))],
        ["`\\emph{}` (excl. Latin abbreviations)", "%d" % summary.get("emph_total", 0)],
        ["Mega-lines (>%d chars)" % MEGA_LINE_CHARS, "%d" % summary.get("mega_lines_total", 0)],
        ["Citation-wall sentences (>=8 unique keys)", "%d" % summary.get("cite_walls_total", 0)],
        ["CJK comment lines / editing comment lines",
         "%d / %d" % (summary.get("cjk_comment_lines", 0),
                      summary.get("editing_comment_lines", 0))],
        ["Cross-section duplicate phrases",
         "%d (%d high)" % (summary.get("duplicate_phrases", 0),
                           summary.get("duplicate_phrases_high", 0))],
        ["Body defensive admissions (main prose)",
         "%d (%s)" % (summary.get("body_defensive_terms", 0),
                      status_badge(summary.get("body_defensive_status")))],
        ["Recurring cross-section motifs (4-grams in >=4 sections)",
         "%d" % summary.get("recurring_motifs", 0)],
        ["Seam discontinuity alerts",
         "%d (%d high)" % (summary.get("seam_alerts", 0),
                           summary.get("seam_alerts_high", 0))],
        ["Introduction gate", status_badge(summary.get("intro_gate_status"))],
        ["Conclusions gate", status_badge(summary.get("conclusions_gate_status"))],
        ["Abstract defensiveness", status_badge(summary.get("abstract_defensiveness_status"))],
        ["Source coverage", status_badge(summary.get("source_coverage_status"))],
        ["Expanded source files",
         "%d (%s)" % (len(summary.get("expanded_files", [])),
                      ", ".join(summary.get("expanded_files", [])) or "none")],
        ["Analysis mode", md_cell(summary.get("mode", "draft"))],
        ["Highlights environment",
         "ACTIVE (FAIL)" if summary.get("highlights_active") else "inactive (OK)"],
        ["Strict gate result",
         ("**FAIL**" if summary.get("strict_failures", 0) else "**PASS**") +
         " (%d failure(s))" % summary.get("strict_failures", 0)],
    ]
    add(md_table(["Metric", "Value"], [[md_cell(a), md_cell(b)] for a, b in kpi_rows]))
    add("")

    # ------------------------------------------------------------------ 2
    add("## 2. Compliance Gate Summary")
    add("")
    gate_rows = []
    for c in result.get("gates", []):
        gate_rows.append([
            md_cell(c.get("group")),
            md_cell(c.get("label")),
            md_cell(c.get("value")),
            md_cell(c.get("threshold")),
            "**%s**" % status_badge(c.get("status")),
            md_cell(c.get("detail")),
        ])
    add(md_table(["Group", "Check", "Value", "Threshold", "Status", "Detail"], gate_rows))
    add("")
    if strict.get("failures"):
        add("### Strict Failures")
        add("")
        for i, f in enumerate(strict["failures"], 1):
            add("%d. **[%s] %s** (value: %s) -- %s" % (
                i, f.get("group"), f.get("label"), f.get("value"), f.get("detail")))
        add("")
    elif strict.get("warnings"):
        add("No failing gates. Warnings: %d (see table above)." % len(strict["warnings"]))
        add("")

    # ------------------------------------------------------------------ 3
    add("## 3. Section Scorecard")
    add("")
    add("### 3.1 Prose Metrics")
    add("")
    rows = []
    for s in result.get("sections", []):
        rows.append([
            md_cell(s["title"]),
            md_cell(s["kind"]),
            "%d-%d" % (s["start_line"], s["end_line"]),
            str(s["words"]),
            str(s["sentences"]),
            "%.1f / %d" % (s["mean_sentence_len"], s["max_sentence_len"]),
            str(s["paragraphs"]),
            "%d (%.2f)" % (s["em_dash"], s["em_dash_per_1k"]),
            "%d (%.2f)" % (s["emph"], s["emph_per_1k"]),
            str(s["percent"]),
            str(s["pm"]),
            str(s["inline_math"]),
            str(s["questions"]),
            str(len(s["cite_walls"])),
            str(s["rather_than"]),
            "%d (%.1f/1k)" % (s["mega_lines"], s["mega_per_1k"]),
        ])
    add(md_table(
        ["Section", "Kind", "Lines", "Words", "Sents", "Mean/Max sent len", "Paras",
         "`---` (/1k)", "`\\emph{}` (/1k)", "`\\%`", "`\\pm`", "Inline `$`", "`?`",
         "Walls", "Rather than", "Mega"],
        rows,
    ))
    add("")
    add("### 3.2 AI-Fingerprint Scorecard")
    add("")
    score_rows = []
    for s in result.get("sections", []):
        score_rows.append([
            md_cell(s["title"]),
            str(s["words"]),
            str(s["vocab_hits"]),
            str(s["structural_hits"]),
            "%.2f" % s["weighted_hits"],
            "%.2f" % s["weighted_hits_per_1k"],
            "**%.1f**" % s["ai_score"],
            md_cell(s["rating"]),
        ])
    score_rows.append([
        "**OVERALL (word-weighted, excl. appendix)**",
        str(overall.get("weighted_words", 0)),
        "-", "-", "-", "-",
        "**%.1f**" % overall.get("ai_score", 0.0),
        md_cell(overall.get("rating", "")),
    ])
    add(md_table(
        ["Section", "Words", "Vocab hits", "Struct hits", "Weighted", "Wtd/1k",
         "AI score", "Rating"],
        score_rows,
    ))
    add("")

    # ------------------------------------------------------------------ 4
    intro = result.get("intro_gate", {})
    add("## 4. Introduction Compliance Gate (detail)")
    add("")
    if not intro.get("present"):
        add("_No Introduction section detected._")
        add("")
    else:
        im = intro.get("metrics", {})
        add("- Words: **%d**; tables: %d; display equations: %d; `\\pm`: %d; `\\%%`: %d; "
            "non-exempt `\\emph{}`: %d; citation walls: %d." % (
                im.get("words", 0), im.get("tables", 0), im.get("display_equations", 0),
                im.get("pm", 0), im.get("percent", 0), im.get("emph", 0),
                len(im.get("cite_walls", []))))
        walls = im.get("cite_walls", [])
        if walls:
            add("")
            add("**Citation-wall sentences:**")
            for wl in walls:
                add("- Line %d: %d unique cite keys -- %s" % (
                    wl["line"], wl["keys_count"], md_code(wl["snippet"], 160)))
        if im.get("tables", 0):
            add("")
            add("**Tables detected in Introduction:**")
            intro_sec = next((s for s in result.get("sections", [])
                              if s["id"] == intro.get("section_id")), None)
            if intro_sec:
                for tb in intro_sec.get("tables", []):
                    flags = []
                    if tb["has_percent"]:
                        flags.append("\\%")
                    if tb["has_pm"]:
                        flags.append("\\pm")
                    add("- Line %d: %s %s" % (
                        tb["line"], md_cell(tb["caption"]),
                        ("[contains " + ", ".join(flags) + "]") if flags else ""))
        if im.get("display_equations", 0):
            intro_sec = next((s for s in result.get("sections", [])
                              if s["id"] == intro.get("section_id")), None)
            if intro_sec:
                add("")
                add("**Display equations detected in Introduction:** " + ", ".join(
                    "%s at line %d" % (d["type"], d["line"])
                    for d in intro_sec.get("display_equations", [])))
        add("")

    # ------------------------------------------------------------------ 5
    concl = result.get("conclusions_gate", {})
    add("## 5. Conclusions Compliance Gate (detail)")
    add("")
    if not concl.get("present"):
        add("_No Conclusions section detected._")
        add("")
    else:
        cm = concl.get("metrics", {})
        add("- Words: **%d**; paragraphs: %d; `\\%%`: %d; `\\pm`: %d; numeric total: %d." % (
            cm.get("words", 0), cm.get("paragraphs", 0), cm.get("percent", 0),
            cm.get("pm", 0), cm.get("numeric", 0)))
        add("")

    # ------------------------------------------------------------------ 6
    hl = result.get("highlights", {})
    add("## 6. Highlights Check")
    add("")
    if hl.get("active"):
        add("**ACTIVE** `\\begin{highlights}` found at line %s." % hl.get("begin_line"))
        add("")
        add("> `cas-dc.cls` renders the highlights environment as a standalone unnumbered "
            "page 1. Move the highlights to a separate editable file and remove the "
            "environment from the manuscript.")
        add("")
        if hl.get("bullets"):
            brow = []
            for b in hl["bullets"]:
                brow.append([
                    str(b["n"]), str(b["chars"]),
                    "**FAIL**" if b["status"] == "fail" else "OK",
                    md_cell(b["text"]),
                ])
            add(md_table(["#", "Chars", "Status (<=85)", "Bullet text"], brow))
            add("")
    else:
        commented = hl.get("commented", {})
        if commented.get("present"):
            add("No active highlights environment. Commented-out highlights block at "
                "line %s (%d bullet(s))." % (
                    commented.get("begin_line"), len(commented.get("bullets", []))))
            if commented.get("bullets"):
                add("")
                brow = []
                for b in commented["bullets"]:
                    brow.append([
                        str(b["n"]), str(b.get("line", "")), str(b["chars"]),
                        "OK" if b["chars"] <= 85 else "OVER 85",
                        md_cell(b["text"]),
                    ])
                add(md_table(["#", "Line", "Chars", "Status", "Commented bullet text"], brow))
            add("")
        else:
            add("No highlights environment in the manuscript (highlights should be "
                "submitted as a separate editable file).")
            add("")

    # ------------------------------------------------------------------ 7
    add("## 7. Seam Discontinuity Analysis")
    add("")
    seams = result.get("seams", [])
    if seams:
        srows = []
        for sm in seams:
            m = sm["metrics"]
            def _fmt_m(key):
                item = m.get(key, {})
                flag = " (!)" if item.get("flagged") else ""
                return "%.2f -> %.2f (%.1fx)%s" % (
                    item.get("from_value", 0.0), item.get("to_value", 0.0),
                    item.get("ratio", 0.0), flag)
            srows.append([
                md_cell("%s (%s)" % (sm["from_title"], sm["from_kind"])),
                md_cell("%s (%s)" % (sm["to_title"], sm["to_kind"])),
                _fmt_m("em_dash_per_1k"),
                _fmt_m("emph_per_1k"),
                _fmt_m("structural_hits_per_1k"),
                _fmt_m("mega_per_1k"),
            ])
        add(md_table(
            ["From", "To", "`---`/1k", "`\\emph{}`/1k", "Struct hits/1k", "Mega-lines/1k"],
            srows))
        add("")
    alerts = result.get("seam_alerts", [])
    if alerts:
        add("**Seam alerts:**")
        add("")
        arows = []
        for a in alerts:
            arows.append([
                "%s -> %s" % (md_cell(a["from_title"]), md_cell(a["to_title"])),
                md_cell(a["metric_label"]),
                "%.2f -> %.2f" % (a["from_value"], a["to_value"]),
                "%.2fx" % a["ratio"],
                md_cell(a["severity"].upper()),
                md_cell(a["note"]),
            ])
        add(md_table(["Section seam", "Metric", "Values", "Ratio", "Severity", "Note"], arows))
    else:
        add("_No abrupt stylistic jumps detected between adjacent major sections._")
    add("")

    # ------------------------------------------------------------------ 8
    add("## 8. Cross-Section Duplicate Phrases")
    add("")
    dups = result.get("duplicate_phrases", [])
    if dups:
        drow = []
        for d in dups:
            locs = "; ".join("%s L%d" % (loc["section_title"], loc["line"])
                             for loc in d["locations"])
            drow.append([
                str(d["words"]),
                md_cell(d["severity"].upper()),
                md_cell(locs),
                md_code(d["phrase"], 140),
            ])
        add(md_table(["Words", "Severity", "Locations", "Normalised phrase"], drow))
    else:
        add("_No duplicated >=12-word phrases found across different sections "
            "(theorem boilerplate and math macros excluded)._")
    add("")
    motifs = result.get("recurring_motifs", [])
    if motifs:
        add("**Recurring motifs (advisory, 4-grams across >=%d distinct sections):**" % MOTIF_MIN_SECTIONS)
        add("")
        mrows = []
        for m in motifs:
            locs = "; ".join("%s L%d" % (loc["section_title"], loc["line"])
                             for loc in m["locations"][:5])
            mrows.append([
                md_cell(m["severity"].upper()),
                str(m["distinct_sections"]),
                str(m["occurrences"]),
                md_code(m["phrase"], 120),
                md_cell(locs),
            ])
        add(md_table(["Severity", "Sections", "Occurrences", "Normalised 4-gram", "Locations"], mrows))
        add("")
        add("_Inspect whether the same point is restated in 4+ sections (e.g. "
            "\"ensemble runs every tick\"); advisory only._")
        add("")
    else:
        add("_No normalised 4-word phrase recurs across >=%d distinct main sections._" % MOTIF_MIN_SECTIONS)
        add("")

    # ------------------------------------------------------------------ 9
    add("## 9. Comment Hygiene")
    add("")
    ch = result.get("comment_hygiene", {})
    add("- Comment lines in source: %d; CJK comment lines: %d (%d CJK chars); "
        "editing comment lines: %d." % (
            ch.get("comment_lines", 0), ch.get("cjk_comment_lines", 0),
            ch.get("cjk_comment_chars", 0), ch.get("editing_comment_lines", 0)))
    if ch.get("cjk_comments") or ch.get("editing_comments"):
        rows = []
        for c in ch.get("cjk_comments", []):
            rows.append([str(c["line"]), "CJK comment", "%d chars" % c["chars"],
                         md_code(c["text"], 120)])
        for c in ch.get("editing_comments", []):
            rows.append([str(c["line"]), "Editing marker",
                         md_cell(", ".join(c["markers"])), md_code(c["text"], 120)])
        add("")
        add(md_table(["Line", "Kind", "Detail", "Comment text"], rows))
    add("")

    # ------------------------------------------------------------------ 10
    add("## 10. Prioritized Hit List")
    add("")
    add("**Counts by severity:** " + ", ".join(
        "%s %d" % (SEVERITY_LABEL.get(k, k), v) for k, v in by_sev.items()))
    add("")
    add("**Counts by kind:** " + ", ".join(
        "%s %d" % (k, v) for k, v in hit_counts.get("by_kind", {}).items()))
    add("")
    by_term = hit_counts.get("by_term", [])
    if by_term:
        add("**Top matched rules:**")
        add("")
        trows = []
        for rec in by_term[:25]:
            trows.append([
                md_cell(rec["id"]),
                md_cell(rec["kind"]),
                md_cell(rec["severity"].upper()),
                md_cell(rec["category"]),
                str(rec["count"]),
                "%.2f" % rec["weighted"],
            ])
        add(md_table(["Rule / term", "Kind", "Severity", "Category", "Count", "Weighted"], trows))
        add("")
    if result.get("hits"):
        hrows = []
        for i, h in enumerate(result["hits"], 1):
            hrows.append([
                str(i), str(h["line"]),
                md_cell(h["section_title"]),
                md_cell(h["severity"].upper()),
                md_cell(h["kind"]),
                md_code(h["id"], 60),
                md_cell(h["category"]),
                md_code(h["snippet"], 110),
                md_cell(h["hint"]),
            ])
        add(md_table(["#", "Line", "Section", "Sev", "Kind", "Rule / term",
                      "Category", "Snippet", "Replacement hint"], hrows))
    else:
        add("_No lexical or structural fingerprint hits found._")
    if result.get("hits_truncated"):
        add("")
        add("_Showing first %d of %d hits (use `--max-hits N` to change; full counts "
            "are retained in the tables above and in the JSON report)._" % (
                result.get("hits_shown", 0), result.get("hits_total", 0)))
    add("")

    # ------------------------------------------------------------------ 11
    add("## 11. Lexicon Section Thresholds (advisory)")
    add("")
    add("These comparisons use the values from `section_thresholds` in the loaded "
        "lexicon. Where the compliance gates above define explicit toolkit thresholds, "
        "the gate values govern strict mode; this table is advisory.")
    add("")
    grow = []
    for g in result.get("guideline_rows", []):
        grow.append([
            md_cell(g["scope"]), md_cell(g["metric"]), md_cell(g["value"]),
            md_cell(g["limit"]),
            "**EXCEEDED**" if g["exceeded"] else "OK",
        ])
    if grow:
        add(md_table(["Scope", "Metric", "Value", "Limit", "Status"], grow))
    add("")

    # ------------------------------------------------------------------ 12
    add("## 12. Method Notes")
    add("")
    notes = result.get("method_notes", {})
    for key in ("word_count", "scan_copy", "ai_score", "emph", "em_dash", "seam",
                "duplicates", "sentence_length", "body_defensiveness",
                "recurring_motifs", "input_expansion", "expanded_files",
                "source_coverage", "abstract_defensiveness", "mode", "strict"):
        if key in notes:
            val = notes[key]
            if isinstance(val, list):
                val = ", ".join(str(x) for x in val) or "(none)"
            add("- **%s:** %s" % (key.replace("_", " "), val))
    add("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Output handling & CLI
# ---------------------------------------------------------------------------

def write_text_file(path, text):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def emit_outputs(md_text, json_text, fmt, out_path, json_alias_path):
    written = []
    if out_path:
        if fmt == "md":
            write_text_file(out_path, md_text)
            written.append(out_path)
        elif fmt == "json":
            write_text_file(out_path, json_text)
            written.append(out_path)
        else:
            base = out_path
            low = base.lower()
            for ext in (".markdown", ".json", ".md", ".txt"):
                if low.endswith(ext):
                    base = base[:-len(ext)]
                    break
            md_path = base + ".md"
            json_path = base + ".json"
            write_text_file(md_path, md_text)
            write_text_file(json_path, json_text)
            written.extend([md_path, json_path])
    else:
        if fmt == "md":
            sys.stdout.write(md_text)
        elif fmt == "json":
            sys.stdout.write(json_text)
        else:
            sys.stdout.write(md_text)
            sys.stdout.write("\n<!-- ===JSON_BEGIN=== -->\n")
            sys.stdout.write(json_text)
            sys.stdout.write("<!-- ===JSON_END=== -->\n")
    if json_alias_path:
        write_text_file(json_alias_path, json_text)
        written.append(json_alias_path)
    return written


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="audit_paper.py",
        description="Audit a LaTeX manuscript for AI-writing fingerprints, section "
                    "metrics, Introduction/Conclusions compliance, highlights, "
                    "register seams and cross-section repetition (Python 3.7+).",
        epilog="Exit codes: 0 success; 1 strict gate failure; 2 input/usage error.",
    )
    parser.add_argument("tex_path", help="Path to the LaTeX manuscript (.tex)")
    parser.add_argument(
        "--lexicon", default=None, metavar="PATH",
        help="Path to ai_lexicon.json (default: <script_dir>/ai_lexicon.json; "
             "uses a built-in minimal fallback if the default file is missing)",
    )
    parser.add_argument(
        "--format", choices=["md", "json", "both"], default="md",
        help="Output format (default: md). 'both' writes <base>.md and <base>.json "
             "when --out is given, or Markdown + delimited JSON on stdout.",
    )
    parser.add_argument(
        "--out", default=None, metavar="PATH",
        help="Write the report to PATH instead of stdout",
    )
    parser.add_argument(
        "--strict", action="store_true",
        help="Exit with code 1 if any Critical/High gate fails (Introduction "
             "table/display-equation, CJK/editing comments, excessive em-dashes, "
             "AI score >= threshold, seam/duplicate alerts, highlights fails, ...)",
    )
    parser.add_argument(
        "--max-hits", type=int, default=80, dest="max_hits", metavar="N",
        help="Maximum number of hit rows to list (default: 80); full counts are kept",
    )
    parser.add_argument(
        "--allow-fragment", action="store_true", dest="allow_fragment",
        help="Permit auditing a fragment with 0 audited prose words or 0 parsed "
             "sections (otherwise the source_coverage gate fails loudly)",
    )
    parser.add_argument(
        "--mode", choices=["draft", "submit"], default="draft",
        help="Analysis mode (default: draft). In draft mode \\datareq{}/"
             "\\figplaceholder{} bodies are blanked before prose/AI scoring and "
             "Abstract defensiveness warns (fails under --strict on severe or "
             ">=2 phrases); submit mode fails on any hard Abstract defensive "
             "phrase or repository placeholder",
    )
    parser.add_argument(
        "--json", dest="json_path", default=None, metavar="PATH",
        help="Compatibility alias: also write the JSON report to PATH",
    )
    parser.add_argument("--version", action="version",
                        version="audit_paper.py %s" % VERSION)
    return parser


def main(argv=None):
    ensure_utf8_streams()
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not os.path.isfile(args.tex_path):
        eprint("ERROR: manuscript file not found: %s" % args.tex_path)
        return 2
    if args.max_hits < 0:
        eprint("ERROR: --max-hits must be >= 0")
        return 2

    try:
        lexicon = load_lexicon(args.lexicon)
    except LexiconError as exc:
        eprint("ERROR: %s" % exc)
        return 2

    if lexicon.get("source") != "file":
        for w in lexicon.get("warnings", []):
            eprint("WARNING: %s" % w)

    try:
        result = analyze_document(
            args.tex_path, lexicon, args.max_hits,
            allow_fragment=bool(args.allow_fragment),
            mode=args.mode, strict=bool(args.strict),
        )
    except Exception as exc:
        eprint("ERROR: failed to analyze %s: %s" % (args.tex_path, exc))
        return 2
    for w in result.get("expansion_warnings", []):
        eprint("WARNING: %s" % w)

    result["strict"]["enabled"] = bool(args.strict)
    md_text = render_markdown(result)
    if not md_text.endswith("\n"):
        md_text += "\n"
    json_text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"

    if args.format in ("json", "both") or args.json_path:
        # For --format both/md with --json alias, the JSON must be built with
        # the final strict.enabled value (already set above).
        pass

    try:
        emit_outputs(md_text, json_text, args.format, args.out, args.json_path)
    except Exception as exc:
        eprint("ERROR: failed to write output: %s" % exc)
        return 2

    if args.strict and not result["strict"]["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
