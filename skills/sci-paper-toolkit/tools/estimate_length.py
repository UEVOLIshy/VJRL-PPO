#!/usr/bin/env python3
"""Estimate manuscript word counts and journal length budgets (Python 3.7+).

Reports:
  - Abstract word count (checks TNNLS <250, JGCD 100-200, Elsevier ~150-250)
  - Per-section stripped prose word counts
  - Equation count, table count, figure count
  - JGCD-style word-equivalent estimate (prose + references + fig/table allowances
    + 10% equation-heavy allowance when equations >= 20)
  - Comparison against AST / JGCD / TAC / Automatica / TNNLS rough budgets

Usage:
  python estimate_length.py path/to/paper.tex
  python estimate_length.py path/to/paper.tex --bbl path/to/paper.bbl --journal jgcd
"""

from __future__ import print_function

import argparse
import os
import re
import sys
from typing import Dict, List, Optional, Tuple


WORD_RE = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")
SEC_RE = re.compile(r"\\section\*?\{([^}]+)\}")
INPUT_INCLUDE_RE = re.compile(r"\\(?:input|include)\s*\{([^{}]+)\}")
PLACEHOLDER_DATA_RE = re.compile(r"\\datareq(?![A-Za-z])")
PLACEHOLDER_FIG_RE = re.compile(r"\\figplaceholder(?![A-Za-z])")


def _split_line_comment(line: str) -> Tuple[str, str]:
    """Return (code_part, comment_part) splitting at the first unescaped %."""
    m = re.search(r"(?<!\\)%", line)
    if not m:
        return line, ""
    return line[:m.start()], line[m.start():]


def _resolve_input_path(name: str, current_dir: str, root_dir: str) -> Optional[str]:
    """Resolve an \\input/\\include argument (with optional omitted .tex)."""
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


def expand_tex_inputs(path: str, seen=None, base_dir=None):
    """Recursively expand \\input{} / \\include{} directives (comment-aware).

    Returns (expanded_text, expanded_files, warnings).  Cycles are broken,
    missing files are reported in *warnings* instead of raising, and a
    single-file manuscript with no includes is returned unchanged.
    """
    abs_path = os.path.abspath(path)
    current_dir = os.path.dirname(abs_path)
    root_dir = base_dir if base_dir is not None else current_dir
    stack = seen if seen is not None else set()
    key = os.path.normcase(abs_path)
    if key in stack:
        return "", [], ["Circular \\input/\\include detected: {0}; skipped.".format(abs_path)]
    branch_seen = set(stack)
    branch_seen.add(key)
    with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    try:
        rel = os.path.relpath(abs_path, root_dir).replace("\\", "/")
    except ValueError:
        rel = abs_path
    files = [rel]  # type: List[str]
    warnings = []  # type: List[str]
    if "\\input" not in raw and "\\include" not in raw:
        return raw, files, warnings
    out_lines = []  # type: List[str]
    for line_no, line in enumerate(raw.split("\n"), 1):
        code, comment = _split_line_comment(line)
        if not INPUT_INCLUDE_RE.search(code):
            out_lines.append(line)
            continue
        pieces = []  # type: List[str]
        pos = 0
        for m in INPUT_INCLUDE_RE.finditer(code):
            pieces.append(code[pos:m.start()])
            target = m.group(1)
            resolved = _resolve_input_path(target, current_dir, root_dir)
            if resolved is None:
                warnings.append(
                    "Missing \\input/\\include file '{0}' referenced in {1} line {2}; skipped.".format(
                        target.strip(), rel, line_no))
            else:
                sub_text, sub_files, sub_warn = expand_tex_inputs(
                    resolved, branch_seen, root_dir)
                for sf in sub_files:
                    if sf not in files:
                        files.append(sf)
                warnings.extend(sub_warn)
                pieces.append(sub_text)
            pos = m.end()
        pieces.append(code[pos:])
        out_lines.append("".join(pieces) + comment)
    return "\n".join(out_lines), files, warnings


def strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        m = re.search(r"(?<!\\)%", line)
        out.append(line[:m.start()] if m else line)
    return "\n".join(out)


def strip_latex_prose(text: str) -> str:
    s = text
    # Drop heavy non-prose environments
    for env in ("equation", "equation\\*", "align", "align\\*", "gather", "gather\\*",
                "multline", "multline\\*", "algorithmic", "tabular", "tabular\\*"):
        s = re.sub(r"\\begin\{" + env + r"\}.*?\\end\{" + env + r"\}", " ", s, flags=re.S)
    s = re.sub(r"\\\[.*?\\\]", " ", s, flags=re.S)
    s = re.sub(r"\$\$.*?\$\$", " ", s, flags=re.S)
    # Remove labels/refs/cites/graphics
    s = re.sub(r"\\(?:label|cite[a-zA-Z\*]*|ref|eqref|cref|Cref|pageref|includegraphics)(?:\[[^\]]*\])*\{[^}]*\}", " ", s)
    # Inline math -> placeholder word removed
    s = re.sub(r"\$[^$]*\$", " ", s)
    s = re.sub(r"\\\(.*?\\\)", " ", s, flags=re.S)
    # Drop LaTeX command names, keep braced text where meaningful
    s = re.sub(r"\\[a-zA-Z]+\*?", " ", s)
    s = re.sub(r"[{}\[\]~&^_]", " ", s)
    return s


def count_words(text: str) -> int:
    return len(WORD_RE.findall(strip_latex_prose(text)))


def split_sections(body: str) -> List[Tuple[str, str]]:
    matches = list(SEC_RE.finditer(body))
    if not matches:
        return [("Body", body)]
    sections = []  # type: List[Tuple[str, str]]
    for idx, m in enumerate(matches):
        title = m.group(1).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        sections.append((title, body[start:end]))
    return sections


def count_bbl_words(bbl_path: Optional[str]) -> int:
    if not bbl_path or not os.path.exists(bbl_path):
        return 0
    with open(bbl_path, "r", encoding="utf-8", errors="replace") as f:
        return count_words(strip_comments(f.read()))


def main() -> int:
    parser = argparse.ArgumentParser(description="Estimate LaTeX manuscript word counts and journal budgets.")
    parser.add_argument("tex_path", help="Path to main .tex file")
    parser.add_argument("--bbl", default=None, help="Optional .bbl file (auto-detected if omitted)")
    parser.add_argument("--journal", choices=("ast", "jgcd", "tac", "automatica", "tnnls", "all"), default="all")
    args = parser.parse_args()

    tex_path = os.path.abspath(args.tex_path)
    raw, expanded_files, exp_warnings = expand_tex_inputs(tex_path)
    for w in exp_warnings:
        sys.stderr.write("WARNING: {0}\n".format(w))
    body = strip_comments(raw)

    doc_m = re.search(r"\\begin\{document\}(.*)\\end\{document\}", body, re.S)
    doc = doc_m.group(1) if doc_m else body

    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", doc, re.S)
    abstract_words = count_words(abs_m.group(1)) if abs_m else 0

    n_eq = len(re.findall(r"\\begin\{(?:equation|align|gather|multline)\*?\}", doc))
    n_fig = len(re.findall(r"\\begin\{figure\*?\}", doc))
    n_tab = len(re.findall(r"\\begin\{table\*?\}", doc))
    n_alg = len(re.findall(r"\\begin\{algorithm\*?\}", doc))
    n_datareq = len(PLACEHOLDER_DATA_RE.findall(doc))
    n_figplaceholder = len(PLACEHOLDER_FIG_RE.findall(doc))

    bbl_path = args.bbl
    if not bbl_path:
        cand = os.path.splitext(tex_path)[0] + ".bbl"
        if os.path.exists(cand):
            bbl_path = cand
    ref_words = count_bbl_words(bbl_path)

    # Trim appendix/bibliography markers for prose breakdown
    sec_list = split_sections(doc)
    total_prose = 0
    print("# Manuscript Length & Budget Estimate")
    print("")
    print("- **File**: `{0}`".format(args.tex_path))
    if len(expanded_files) > 1:
        print("- **Expanded files**: {0}".format(", ".join(expanded_files)))
    print("- **Abstract**: **{0} words** (JGCD: 100-200; TNNLS: <250; Elsevier typical: 150-250)".format(abstract_words))
    print("- **Counts**: {0} equations, {1} figures, {2} tables, {3} algorithms".format(n_eq, n_fig, n_tab, n_alg))
    if n_datareq or n_figplaceholder:
        print("- Placeholders: {0} data requests, {1} figure placeholders".format(
            n_datareq, n_figplaceholder))
    print("- **References (.bbl)**: {0} words".format(ref_words if bbl_path else "N/A (pass --bbl)"))
    print("")
    print("## Section Word Breakdown (stripped prose)")
    print("")
    print("| Section | Words |")
    print("|---|---:|")
    for title, content in sec_list:
        w = count_words(content)
        total_prose += w
        print("| {0} | {1:,} |".format(title, w))
    print("| **Total prose (excl. abstract/refs/floats)** | **{0:,}** |".format(total_prose))

    # Conservative JGCD-style word equivalent (rough rule-of-thumb: 200 w/fig, 200 w/table, +10% if eq>=20)
    base_equiv = abstract_words + total_prose + ref_words + 200 * (n_fig + n_tab)
    eq_factor = 1.10 if n_eq >= 20 else 1.00
    jgcd_equiv = int(round(base_equiv * eq_factor))

    print("")
    print("## Rough Journal Budget Comparison")
    print("")
    print("- **JGCD word-equivalent estimate** (prose + abstract + refs + ~200/float{0}): **~{1:,} words** (Full-Length target: ~10,000-12,000; Note: ~2,500-3,500; Survey: ~18,000-20,000)".format(
        " + 10% equation allowance" if n_eq >= 20 else "",
        jgcd_equiv,
    ))
    targets = {
        "ast": "AST: initial submission flexible; typical ~10-14 published / ~18-26 manuscript pages.",
        "jgcd": "JGCD: ~10,000-12,000 words Full-Length (estimated ~{0:,}).".format(jgcd_equiv),
        "tac": "TAC: Full Paper 12p std (16p max, $125/p over 12); Tech Note 6p std (8p max).",
        "automatica": "Automatica: Regular ~6-8p typical (~10-12p layout max); Brief strictly <=8p.",
        "tnnls": "TNNLS: Regular 10p std (15p max, $200/p over 10); Abstract <250w (yours: {0}w).".format(abstract_words),
    }
    print("")
    keys = list(targets.keys()) if args.journal == "all" else [args.journal]
    for k in keys:
        print("- " + targets[k])
    return 0


if __name__ == "__main__":
    sys.exit(main())
