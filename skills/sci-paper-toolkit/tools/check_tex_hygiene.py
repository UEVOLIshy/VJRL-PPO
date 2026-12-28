#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_tex_hygiene.py -- LaTeX hygiene / consistency checker (Python 3.7+).

Part of the SCI Paper Authoring Toolkit.  Zero-dependency (standard library
only).  Performs six families of checks on a LaTeX manuscript (after
recursively expanding ``\\input``/``\\include`` files):

  1. Labels & references: duplicate \\label, undefined \\ref/\\eqref/\\cref/
     \\Cref/\\pageref, unused labels grouped by prefix (eq:, tab:, fig:,
     sec:, thm:/lem:, ...), dangling references to removed floats.
  2. Citations & BibTeX: all \\cite* keys vs .bib entries, duplicate bib keys,
     undefined cite keys, unused bib entries, BibTeX ``.blg`` warnings.
  3. Character & comment hygiene: CJK characters (comments vs active text),
     leftover editing markers (``% <--``, TODO, FIXME, XXX, CHECKME), null
     bytes, non-ASCII characters in non-comment lines.
  4. Typography & captions: caption ``(a),`` comma typos, missing space before
     ``\\cite``, unit typesetting hints (``$0.2 s$`` vs ``$0.2~\\mathrm{s}$``),
     double spaces / stray punctuation, display equations not ending in
     ``.``/``,``/``;`` (informational heuristic).
  5. Figures, tables & float traps: every ``\\includegraphics`` resolves on
     disk (tex directory + ``figs/``), file size and PNG/JPEG pixel dimensions,
     cas-dc ``\\dblfloatpagefraction < 0.9`` warning, active ``highlights``
     environment, missing float position specifiers, ``figure*`` ordering vs
     ``\\section{Conclusions}``, float first-reference order.
  6. Build log & PDF health: parse the LaTeX ``.log`` (``!`` errors,
     undefined/multiply-defined, Float too large, No positions, Overfull
     \\hbox > 20pt, hyperref Empty anchor / duplicate destination warnings,
     Output written), the BibTeX ``.blg`` (``Warning--empty pages`` etc.), and
     -- via ``pdfinfo``/``pdftotext`` or a raw MediaBox fallback -- the
     physical page size in mm (A4 mismatch check when ``a4paper`` is passed),
     physical page count vs printed ``Page X of Y`` footers and near-blank /
     float-only pages (< 200 words, no section heading).

Draft vs submit mode (--mode):
  * ``\\datareq{...}{...}``, ``\\figplaceholder{...}`` and ``[PLACEHOLDER: ...]``
    tokens are counted in both modes.
  * ``--mode draft`` (default): reported as ``info`` in the ``Draft Placeholders``
    inventory; they NEVER fail ``--strict``.
  * ``--mode submit``: any remaining placeholder is a ``high`` finding that
    blocks ``--strict`` (exit 1).

Recursive \\input / \\include expansion:
  Comment-safe (commands inside ``%`` comments are ignored), cycle-safe, and
  handles omitted ``.tex`` extensions and sub-directories.  Cross-file
  ``\\label``/``\\ref``/``\\cite``/graphics resolve across the whole modular
  paper; expanded files are listed in ``summary["expanded_files"]``.

Usage
-----
    python check_tex_hygiene.py paper.tex
    python check_tex_hygiene.py paper.tex --bib refs.bib --strict
    python check_tex_hygiene.py paper.tex --mode submit --strict
    python check_tex_hygiene.py paper.tex --format both --out hygiene_report

If --bib / --log / --pdf / --blg are omitted they are auto-detected: the
bibliography from ``\\bibliography{...}`` (or ``\\addbibresource{...}``)
relative to the .tex file, and ``<stem>.log`` / ``<stem>.pdf`` /
``<stem>.blg`` next to it.

Exit codes: 0 = completed (strict passed or not requested);
1 = strict mode requested and at least one critical/high finding exists;
2 = input/usage error.
"""

import argparse
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from collections import OrderedDict, defaultdict

VERSION = "2.2.0"

SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}
SEVERITY_LABEL = {
    "critical": "Critical",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
    "info": "Info",
}
GROUP_ORDER = {
    "inputs": 0,
    "labels_refs": 1,
    "citations_bib": 2,
    "char_comment": 3,
    "typography_caption": 4,
    "floats_graphics": 5,
    "log_pdf": 6,
    "placeholders": 7,
}
GROUP_LABEL = {
    "inputs": "Input Expansion",
    "labels_refs": "Labels & References",
    "citations_bib": "Citations & BibTeX",
    "char_comment": "Character & Comment Hygiene",
    "typography_caption": "Typography & Captions",
    "floats_graphics": "Figures, Tables & Float Traps",
    "log_pdf": "Build Log & PDF Health",
    "placeholders": "Draft Placeholders",
}

A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0
A4_TOLERANCE_MM = 5.0
MM_PER_PT = 25.4 / 72.0

NON_ASCII_SAMPLE_LIMIT = 15

# ---------------------------------------------------------------------------
# Regexes
# ---------------------------------------------------------------------------

CJK_RE = re.compile(
    u"[\u2e80-\u2fdf\u3000-\u303f\u3040-\u30ff\u3100-\u312f"
    u"\u3200-\u32ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
    u"\ufe30-\ufe4f\uff00-\uffef]"
)

EDITING_MARKER_RE = re.compile(
    r"<--|-->|(?i:\b(?:TODO|FIXME|CHECKME)\b)|\bXXX\b"
)

LABEL_RE = re.compile(r"\\label\s*\{([^{}]+)\}")
REF_RE = re.compile(
    r"\\(ref|eqref|autoref|cref|Cref|pageref|nameref|vref|cpageref|"
    r"labelcref|namecref|subref)\*?\s*\{([^{}]+)\}"
)
CITE_RE = re.compile(
    r"\\(?:cite[a-zA-Z]*|nocite|parencite|textcite|autocite|footcite|"
    r"smartcite|supercite|fullcite)\*?\s*(?:\[[^\]]*\]\s*){0,2}\{([^{}]*)\}"
)
BIBLIOGRAPHY_RE = re.compile(r"\\bibliography\s*\{([^{}]+)\}")
ADDBIBRESOURCE_RE = re.compile(r"\\addbibresource\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}")

# Recursive \input{...} / \include{...} expansion
INPUT_CMD_RE = re.compile(r"\\(?:input|include)(?![a-zA-Z])\s*\{([^{}]+)\}")

# Draft placeholders
DATAREQ_RE = re.compile(r"\\datareq(?![a-zA-Z])\s*\{")
FIGPLACEHOLDER_RE = re.compile(r"\\figplaceholder(?![a-zA-Z])\s*(?:\[[^\]]*\])?\s*\{")
BRACKET_PLACEHOLDER_RE = re.compile(r"\[PLACEHOLDER\s*:[^\]\n]*\]?")

# a4paper request in the preamble/geometry
A4PAPER_RE = re.compile(
    r"\\(?:documentclass|usepackage|RequirePackage)\s*\[[^\]]*\ba4paper\b[^\]]*\]"
    r"|\\geometry\s*\{[^{}]*\ba4paper\b[^{}]*\}"
)

# BibTeX .blg warnings
BLG_WARNING_RE = re.compile(r"Warning--(.+)$")

CAPTION_START_RE = re.compile(
    r"\\(?:caption|subcaption|captionof)\*?\s*(?:\[[^\]]*\])?\s*(?:\{[^{}]*\}\s*)?\{"
)
CAPTION_COMMA_RE = re.compile(r"\([a-zA-Z0-9]\)\s*,\s+(?=[A-Z]|\\[A-Za-z])")

INCLUDEGRAPHICS_RE = re.compile(
    r"\\includegraphics\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]+)\}"
)
DBLFLOAT_RE = re.compile(r"\\dblfloatpagefraction\s*\}\s*\{([^{}]+)\}")
DBLFLOAT_ASSIGN_RE = re.compile(r"\\dblfloatpagefraction\s*=\s*([0-9]*\.?[0-9]+)")
HIGHLIGHTS_BEGIN_RE = re.compile(r"\\begin\s*\{highlights\}")
FLOAT_BEGIN_RE = re.compile(r"\\begin\{(figure\*?|table\*?|algorithm\*?)\}")
SECTION_RE = re.compile(
    r"\\section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]*)\}"
)
FLOAT_ENV_RE = re.compile(r"\\begin\{(figure\*?|table\*?)\}(.*?)\\end\{\1\}", re.S)
CONCLUSIONS_RE = re.compile(r"\\section(?![a-zA-Z])\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]*)\}")

DISPLAY_ENV_RE = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|flalign\*?|"
    r"eqnarray\*?|displaymath|dmath\*?)\}(.*?)\\end\{\1\}",
    re.S,
)
BRACKET_DISPLAY_RE = re.compile(r"(?<!\\)\\\[(.*?)(?<!\\)\\\]", re.S)
DOLLAR_DISPLAY_RE = re.compile(r"(?<!\\)\$\$(.*?)(?<!\\)\$\$", re.S)
INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?!\$)(?:\\.|[^$\\])+?(?<!\\)\$(?!\$)")
INLINE_PAREN_MATH_RE = re.compile(r"\\\(.*?\\\)", re.S)

UNITS = set(
    "s ms us ns min h hr Hz kHz MHz GHz m mm cm km um nm kg g mg ug "
    "N kN Pa kPa MPa GPa J kJ MJ W kW MW V mV kV A mA K C F H rad deg sr "
    "mol cd dB L mL".split()
)
PROTECT_MATH_RE = re.compile(
    r"\\(?:mathrm|text|textnormal|operatorname|mathbf|mathsf|mathit|"
    r"textup|mbox|unit|si|qty|num)\s*\{[^{}]*\}"
)
ITALIC_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_.])\d+(?:\.\d+)?((?:~|\\,|\\;|\\!|\\ |\s)*)([A-Za-z]+)(?![A-Za-z_'])"
)
MATHRM_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_.])\d+(?:\.\d+)?((?:\s|~|\\,|\\;|\\!|\\ )*)\\mathrm\{\s*([A-Za-z]+)\s*\}"
)

PAGE_FOOTER_RE = re.compile(r"Page\s+(\d+)\s+of\s+(\d+)")
PAGE_HEADING_RE = re.compile(
    r"^\s*(?:(?:\d+|[A-Z])(?:\.\d+)+\.?\s+[A-Z]|(?:\d+|[A-Z])\.\s+[A-Z][A-Za-z]|"
    r"Abstract\b|References\b|Appendix\b|Acknowledg\w*\b|Introduction\b|"
    r"Conclusions?\b)"
)
FLOAT_CAPTION_RE = re.compile(r"^\s*(?:Figure|Fig\.|Table)\s+\d+")

# ---------------------------------------------------------------------------
# v2.1: notation consistency (mixed unit formats, dual time subscripts)
# ---------------------------------------------------------------------------

# (kind, style, variant_label, regex).  Angular-momentum variants are listed
# before torque variants so a momentum unit is never also counted as torque.
# ``style`` is the format family; torque and angular momentum sharing one style
# (e.g. \mathrm{N\cdot m} + \mathrm{N\cdot m\cdot s}) are NOT "mixed".
UNIT_FORMAT_SPECS = (
    ("angular_momentum", "mathrm-dot", r"\mathrm{N\cdot m\cdot s}",
     r"\\mathrm\{\s*N\s*\\cdot\s*m\s*\\cdot\s*s\s*\}"),
    ("angular_momentum", "mathrm-thinspace", r"\mathrm{N\,m\,s}",
     r"\\mathrm\{\s*N\s*\\,\s*m\s*\\,\s*s\s*\}"),
    ("angular_momentum", "cdot", r"N\cdot m\cdot s",
     r"(?<![A-Za-z\\])N\s*\\cdot\s*m\s*\\cdot\s*s(?![A-Za-z])"),
    ("angular_momentum", "thinspace", r"N\,m\,s",
     r"(?<![A-Za-z\\])N\s*\\,\s*m\s*\\,\s*s(?![A-Za-z])"),
    ("angular_momentum", "unicode-dot", u"N\u00b7m\u00b7s", u"N\u00b7m\u00b7s"),
    ("angular_momentum", "ascii-dot", "N.m.s",
     r"(?<![A-Za-z0-9])N\.m\.s(?![A-Za-z])"),
    ("angular_momentum", "plain-nospace", "Nms",
     r"(?<![A-Za-z0-9\\])Nms(?![A-Za-z0-9])"),
    ("angular_momentum", "plain-space", "N m s",
     r"(?<![A-Za-z0-9\\])N[ \t]+m[ \t]+s(?![A-Za-z])"),
    ("torque", "mathrm-dot", r"\mathrm{N\cdot m}",
     r"\\mathrm\{\s*N\s*\\cdot\s*m\s*\}"),
    ("torque", "mathrm-thinspace", r"\mathrm{N\,m}",
     r"\\mathrm\{\s*N\s*\\,\s*m\s*\}"),
    ("torque", "cdot", r"N\cdot m",
     r"(?<![A-Za-z\\])N\s*\\cdot\s*m(?![A-Za-z])(?!\s*\\cdot\s*s)"),
    ("torque", "thinspace", r"N\,m",
     r"(?<![A-Za-z\\])N\s*\\,\s*m(?![A-Za-z])(?!\s*\\,\s*s)"),
    ("torque", "unicode-dot", u"N\u00b7m", u"N\u00b7m(?!\u00b7s)"),
    ("torque", "ascii-dot", "N.m",
     r"(?<![A-Za-z0-9])N\.m(?![A-Za-z])(?!\.s)"),
    ("torque", "plain-nospace", "Nm",
     r"(?<![A-Za-z0-9\\])Nm(?![A-Za-z0-9])"),
    ("torque", "plain-space", "N m",
     r"(?<![A-Za-z0-9\\])N[ \t]+m(?![A-Za-z0-9])"),
)

TIME_SUBSCRIPT_SPECS = (
    ("sigma_t", "sigma", "t", re.compile(r"\\sigma_(?:t(?![A-Za-z0-9])|\{t\})")),
    ("sigma_k", "sigma", "k", re.compile(r"\\sigma_(?:k(?![A-Za-z0-9])|\{k\})")),
    ("e_t", "e", "t", re.compile(r"(?<![A-Za-z\\])e_(?:t(?![A-Za-z0-9])|\{t\})")),
    ("e_k", "e", "k", re.compile(r"(?<![A-Za-z\\])e_(?:k(?![A-Za-z0-9])|\{k\})")),
)


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def ensure_utf8_streams():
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
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def split_doc_lines(raw_text):
    lines = raw_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def split_line_comment(line):
    """Return (clean_line, comment_text_or_None); clean line keeps offsets."""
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


def extract_braced(text, open_idx):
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


def collapse_ws(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def truncate(text, max_len=120):
    s = collapse_ws(text)
    if len(s) <= max_len:
        return s
    return s[: max(0, max_len - 3)] + "..."


def human_bytes(num):
    try:
        n = float(num)
    except Exception:
        return str(num)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024.0 or unit == "GB":
            if unit == "B":
                return "%d B" % int(n)
            return "%.1f %s" % (n, unit)
        n /= 1024.0
    return "%.1f GB" % n


def offset_to_line(line_starts, offset):
    import bisect
    if not line_starts:
        return 1
    if offset < 0:
        offset = 0
    return bisect.bisect_right(line_starts, offset)


# ---------------------------------------------------------------------------
# Recursive \input / \include expansion
# ---------------------------------------------------------------------------

MAX_INPUT_DEPTH = 40


def _resolve_input_path(name, current_dir, main_dir):
    """Resolve an \\input/\\include target (omitted .tex allowed).

    Tries the including file's directory first, then the main .tex directory
    (LaTeX resolves relative to the compile directory = main .tex dir).
    Returns (absolute_path_or_None, tried_candidates).
    """
    raw = name.strip().strip('"')
    if not raw:
        return None, []
    names = [raw]
    if not raw.lower().endswith(".tex"):
        names.insert(0, raw + ".tex")
    bases = []
    for b in (current_dir, main_dir):
        if b and b not in bases:
            bases.append(b)
    tried = []
    if os.path.isabs(raw):
        for nm in names:
            tried.append(nm)
            if os.path.isfile(nm):
                return os.path.abspath(nm), tried
        return None, tried
    for base in bases:
        for nm in names:
            full = os.path.join(base, nm)
            tried.append(full)
            if os.path.isfile(full):
                return os.path.abspath(full), tried
    return None, tried


def expand_inputs(main_path):
    """Recursively inline \\input{...} / \\include{...} (comment-safe, cycle-safe).

    Returns a dict with:
      lines          expanded source lines (strings)
      origins        per-line (relative_file, original_line_number)
      expanded_files relative paths of every file read (main first)
      files          metadata records [{path, depth, source_lines}]
      cycles         [{file, line, target}] cycle edges that were refused
      missing        [{command, target, file, line}] unresolved inputs
      input_commands number of \\input/\\include commands expanded
    """
    main_abs = os.path.abspath(main_path)
    main_dir = os.path.dirname(main_abs)

    def rel_of(path):
        try:
            r = os.path.relpath(path, main_dir)
        except Exception:
            r = path
        return r.replace(os.sep, "/")

    expanded_files = []
    files_meta = OrderedDict()
    cycles = []
    missing = []
    counters = {"input_commands": 0}
    out_lines = []  # list of (text, rel_file, orig_line)

    def expand_file(path, stack, depth):
        if depth > MAX_INPUT_DEPTH:
            return
        rel_path = rel_of(path)
        if path not in files_meta:
            files_meta[path] = {"path": rel_path, "depth": depth, "source_lines": 0}
            expanded_files.append(rel_path)
        src_lines = split_doc_lines(read_text_file(path))
        files_meta[path]["source_lines"] = len(src_lines)
        base_dir = os.path.dirname(path)

        for idx, line in enumerate(src_lines, 1):
            clean, _comment = split_line_comment(line)
            matches = list(INPUT_CMD_RE.finditer(clean))
            if not matches:
                out_lines.append((line, rel_path, idx))
                continue
            cursor = 0
            for m in matches:
                target = m.group(1)
                resolved, _tried = _resolve_input_path(target, base_dir, main_dir)
                if resolved is None:
                    missing.append({
                        "command": m.group(0),
                        "target": target.strip(),
                        "file": rel_path,
                        "line": idx,
                    })
                    continue
                if resolved in stack:
                    cycles.append({
                        "file": rel_path,
                        "line": idx,
                        "target": rel_of(resolved),
                    })
                    continue
                between = line[cursor:m.start()]
                if between.strip():
                    out_lines.append((between, rel_path, idx))
                cursor = m.end()
                counters["input_commands"] += 1
                expand_file(resolved, stack + [resolved], depth + 1)
            tail = line[cursor:]
            if tail.strip():
                out_lines.append((tail, rel_path, idx))

    expand_file(main_abs, [main_abs], 0)

    return {
        "lines": [t for (t, _f, _l) in out_lines],
        "origins": [(f, l) for (_t, f, l) in out_lines],
        "expanded_files": expanded_files,
        "files": list(files_meta.values()),
        "cycles": cycles,
        "missing": missing,
        "input_commands": counters["input_commands"],
    }


def _blg_warning_type(msg):
    """Classify a BibTeX Warning-- message into (type, key)."""
    m = re.match(r"empty\s+([a-zA-Z_]+)", msg)
    if m:
        km = re.search(r"\bin\s+([^,\s]+)\s*$", msg)
        return "empty " + m.group(1).lower(), (km.group(1) if km else "")
    low = msg.lower()
    if "didn't find a database entry" in low:
        km = re.search(r'for\s+"([^"]+)"', msg)
        return "missing entry", (km.group(1) if km else "")
    if "repeated entry" in low:
        km = re.search(r"\bfor\s+([^,\s]+)", msg)
        return "repeated entry", (km.group(1) if km else "")
    if "to sort, need author or key" in low:
        km = re.search(r"\bin\s+([^,\s]+)\s*$", msg)
        return "sort key", (km.group(1) if km else "")
    if "can't use both volume and number" in low:
        km = re.search(r"\bin\s+([^,\s]+)\s*$", msg)
        return "conflicting fields", (km.group(1) if km else "")
    km = re.search(r"\bin\s+([^,\s]+)\s*$", msg)
    return "other", (km.group(1) if km else "")


def parse_blg_warnings(blg_path):
    """Parse BibTeX .blg output for Warning--... lines and repeated entries."""
    warnings = []
    try:
        text = read_text_file(blg_path)
    except Exception:
        return warnings
    for i, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if not s:
            continue
        m = BLG_WARNING_RE.search(s)
        if m:
            msg = m.group(1).strip()
            wtype, key = _blg_warning_type(msg)
            severity = "medium" if wtype in ("missing entry", "repeated entry") else "low"
            warnings.append({
                "line": i,
                "type": wtype,
                "key": key,
                "message": msg,
                "severity": severity,
            })
        elif s.startswith("Repeated entry") or s.startswith("I was expecting"):
            warnings.append({
                "line": i,
                "type": "repeated entry" if s.startswith("Repeated entry") else "syntax",
                "key": "",
                "message": s,
                "severity": "medium",
            })
    return warnings


def pdf_mediabox_points(pdf_path):
    """Fallback page-size probe: first /MediaBox [x0 y0 x1 y1] in raw PDF bytes."""
    try:
        with open(pdf_path, "rb") as fh:
            data = fh.read(4 * 1024 * 1024)
    except Exception:
        return None
    m = re.search(
        rb"/MediaBox\s*\[\s*(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\]",
        data)
    if not m:
        return None
    try:
        x0, y0, x1, y1 = [float(x) for x in m.groups()]
    except Exception:
        return None
    w, h = abs(x1 - x0), abs(y1 - y0)
    if w > 0 and h > 0:
        return w, h
    return None


# ---------------------------------------------------------------------------
# Findings container
# ---------------------------------------------------------------------------

class Findings(object):
    def __init__(self):
        self.items = []

    def add(self, fid, group, severity, line, message, detail="", snippet=""):
        sev = severity if severity in SEVERITY_ORDER else "info"
        self.items.append({
            "id": fid,
            "group": group,
            "group_label": GROUP_LABEL.get(group, group),
            "severity": sev,
            "line": int(line) if isinstance(line, (int, float)) and line else None,
            "message": message,
            "detail": detail or "",
            "snippet": snippet or "",
        })

    def sorted(self):
        def key(f):
            return (-SEVERITY_ORDER.get(f["severity"], 0),
                    GROUP_ORDER.get(f["group"], 99),
                    f["line"] if f["line"] is not None else 0,
                    f["id"])
        return sorted(self.items, key=key)


# ---------------------------------------------------------------------------
# 1. Labels & references
# ---------------------------------------------------------------------------

LABEL_PREFIX_GROUPS = {
    "thm": "thm_lem", "lem": "thm_lem", "theorem": "thm_lem", "lemma": "thm_lem",
    "def": "thm_lem", "assum": "thm_lem", "assumption": "thm_lem",
    "prop": "thm_lem", "cor": "thm_lem", "rem": "thm_lem", "claim": "thm_lem",
}


def check_labels_and_refs(ct, line_of, rep):
    labels = []
    for m in LABEL_RE.finditer(ct):
        key = m.group(1).strip()
        if key:
            labels.append((key, line_of(m.start())))
    by_key = OrderedDict()
    for key, ln in labels:
        by_key.setdefault(key, []).append(ln)

    for key, lns in by_key.items():
        if len(lns) > 1:
            rep.add(
                "duplicate_label", "labels_refs", "high", lns[1],
                "Duplicate \\label{%s} defined %d times" % (key, len(lns)),
                "Lines: " + ", ".join(str(x) for x in lns),
            )

    refs = []
    for m in REF_RE.finditer(ct):
        cmd = m.group(1)
        ln = line_of(m.start())
        for k in m.group(2).split(","):
            k = k.strip()
            if k:
                refs.append((k, ln, cmd))

    label_set = set(by_key.keys())
    undefined = OrderedDict()
    for k, ln, cmd in refs:
        if k not in label_set:
            if k not in undefined:
                undefined[k] = {"cmd": cmd, "lines": []}
            undefined[k]["lines"].append(ln)

    for k, info in undefined.items():
        cmd = info["cmd"]
        if "concept_comparison" in k:
            rep.add(
                "dangling_removed_ref", "labels_refs", "high", info["lines"][0],
                "Dangling reference to removed float/label \\%s{%s}" % (cmd, k),
                "No matching \\label{%s} exists; line(s): %s. Removed tables/figures "
                "must leave zero dangling references." % (
                    k, ", ".join(str(x) for x in info["lines"])),
            )
        else:
            rep.add(
                "undefined_ref", "labels_refs", "high", info["lines"][0],
                "Undefined reference: \\%s{%s}" % (cmd, k),
                "No matching \\label{%s}; line(s): %s" % (
                    k, ", ".join(str(x) for x in info["lines"])),
            )

    ref_keys = set(k for k, _ln, _cmd in refs)
    unused = [k for k in by_key.keys() if k not in ref_keys]
    grouped = OrderedDict()
    for k in unused:
        pref = k.split(":", 1)[0] if ":" in k else "(no prefix)"
        grp = LABEL_PREFIX_GROUPS.get(pref, pref)
        grouped.setdefault(grp, []).append(k)
    for grp, keys in grouped.items():
        sample = ", ".join("%s (L%d)" % (k, by_key[k][0]) for k in keys[:25])
        more = "" if len(keys) <= 25 else " ... (+%d more)" % (len(keys) - 25)
        sev = "high" if grp in ("fig", "figure", "tab", "table") else "low"
        msg = (
            "%d unreferenced %s \\label (every figure and table must be cited and explained in body prose)"
            % (len(keys), grp)
            if sev == "high"
            else "%d unused \\label with prefix '%s'" % (len(keys), grp)
        )
        rep.add(
            "unused_label_%s" % grp, "labels_refs", sev, by_key[keys[0]][0],
            msg, "Keys: " + sample + more,
        )

    # v2.2: advisory check for bare/drive-by figure & table references lacking prose explanation
    float_ref_keys = [
        k for k in sorted(by_key.keys())
        if k.split(":", 1)[0] in ("fig", "figure", "tab", "table") and k in ref_keys
    ]
    bare_floats = []
    for k in float_ref_keys:
        occs = [ln for rk, ln, _cmd in refs if rk == k]
        has_substantive = False
        for m in REF_RE.finditer(ct):
            if k not in [x.strip() for x in m.group(2).split(",")]:
                continue
            prev_dot = re.search(r"\.(?:\s|$)(?!.*?\.(?:\s|$))", ct[:m.start()], re.S)
            prev_par = ct.rfind("\n\n", 0, m.start())
            s_start = max((prev_dot.end() if prev_dot else 0), (prev_par + 2 if prev_par != -1 else 0))
            next_dot = re.search(r"\.(?:\s|$)", ct[m.end():], re.S)
            next_par = ct.find("\n\n", m.end())
            s_end_candidates = [
                (m.end() + next_dot.start()) if next_dot else -1,
                next_par,
            ]
            s_end_candidates = [p for p in s_end_candidates if p != -1]
            s_end = min(s_end_candidates) if s_end_candidates else len(ct)
            sent = ct[s_start:s_end]
            # Strip commands/refs/math to count actual explanatory prose words
            sent_plain = REF_RE.sub(" ", sent)
            sent_plain = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", sent_plain)
            sent_plain = re.sub(r"[{}()~,\[\]]", " ", sent_plain)
            words = re.findall(r"[A-Za-z]{2,}", sent_plain)
            # Check whether this occurrence is purely inside a short parenthetical
            pre = ct[max(0, m.start() - 25):m.start()]
            post = ct[m.end():min(len(ct), m.end() + 5)]
            in_bare_paren = bool(re.search(r"\(\s*(?:see\s+|cf\.\s*)?(?:Fig(?:ure)?s?|Tables?)?\.?\s*~?\s*$", pre, re.I)) and bool(re.match(r"\s*[,;)]", post))
            if not in_bare_paren and len(words) >= 8:
                has_substantive = True
                break
        if not has_substantive:
            bare_floats.append((k, occs[0]))
    if bare_floats:
        rep.add(
            "bare_float_ref", "labels_refs", "low", bare_floats[0][1],
            "%d figure/table label(s) only have bare or ultra-short reference(s)" % len(bare_floats),
            "Add brief prose explaining the purpose, process, principle, or key takeaway for: "
            + ", ".join("%s (L%d)" % (k, ln) for k, ln in bare_floats[:20]),
        )

    stats = {
        "label_count": len(labels),
        "unique_labels": len(by_key),
        "duplicate_labels": sum(1 for lns in by_key.values() if len(lns) > 1),
        "ref_commands": len(refs),
        "unique_ref_keys": len(ref_keys),
        "undefined_refs": len(undefined),
        "unused_labels": len(unused),
        "unused_by_group": dict((g, len(v)) for g, v in grouped.items()),
        "unused_label_keys": grouped,
        "undefined_ref_keys": list(undefined.keys()),
    }
    return stats


# ---------------------------------------------------------------------------
# 2. Citations & BibTeX
# ---------------------------------------------------------------------------

def _skip_balanced(text, open_idx, open_ch, close_ch):
    """Return index just after the balanced group starting at open_idx."""
    n = len(text)
    if open_ch == "{":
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
                    return i + 1
            i += 1
        return n
    depth_p = 0
    depth_b = 0
    i = open_idx
    while i < n:
        ch = text[i]
        if ch == "{":
            depth_b += 1
        elif ch == "}":
            depth_b = max(0, depth_b - 1)
        elif ch == "(" and depth_b == 0:
            depth_p += 1
        elif ch == ")" and depth_b == 0:
            depth_p -= 1
            if depth_p == 0:
                return i + 1
        i += 1
    return n


def parse_bib_entries(text):
    """Return list of (entry_type, key, line_number); comment/string/preamble skipped."""
    entries = []
    line_starts = []
    pos = 0
    for ln in text.split("\n"):
        line_starts.append(pos)
        pos += len(ln) + 1
    i = 0
    n = len(text)
    head_re = re.compile(r"@\s*([A-Za-z]+)\s*([{(])")
    while i < n:
        if text[i] == "@":
            m = head_re.match(text, i)
            if m:
                etype = m.group(1).lower()
                open_ch = m.group(2)
                close_ch = "}" if open_ch == "{" else ")"
                open_idx = m.end() - 1
                end_idx = _skip_balanced(text, open_idx, open_ch, close_ch)
                if etype not in ("comment", "string", "preamble"):
                    j = open_idx + 1
                    while j < n and text[j] not in ",})":
                        j += 1
                    key = text[open_idx + 1:j].strip()
                    if key:
                        entries.append((etype, key, offset_to_line(line_starts, i)))
                i = end_idx
                continue
        i += 1
    return entries


def check_citations_and_bib(ct, line_of, bib_path, rep):
    cites = []
    for m in CITE_RE.finditer(ct):
        ln = line_of(m.start())
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                cites.append((k, ln))
    cite_by_key = OrderedDict()
    for k, ln in cites:
        if k == "*":
            continue
        cite_by_key.setdefault(k, []).append(ln)

    stats = {
        "cite_commands": len(list(CITE_RE.finditer(ct))),
        "cite_keys_total": len([c for c in cites if c[0] != "*"]),
        "unique_cite_keys": len(cite_by_key),
        "bib_path": bib_path,
        "bib_present": False,
        "bib_entries": 0,
        "bib_unique_keys": 0,
        "duplicate_bib_keys": 0,
        "undefined_cite_keys": [],
        "unused_bib_keys": [],
    }

    if not bib_path or not os.path.isfile(bib_path):
        return stats

    stats["bib_present"] = True
    try:
        bib_text = read_text_file(bib_path)
    except Exception as exc:
        rep.add("bib_unreadable", "citations_bib", "high", None,
                "Could not read bibliography file: %s" % bib_path, str(exc))
        return stats
    entries = parse_bib_entries(bib_text)
    bib_by_key = OrderedDict()
    for etype, key, ln in entries:
        bib_by_key.setdefault(key, []).append((ln, etype))

    dup_keys = [(k, v) for k, v in bib_by_key.items() if len(v) > 1]
    for k, v in dup_keys:
        rep.add(
            "duplicate_bib_key", "citations_bib", "high", None,
            "Duplicate BibTeX key '%s' defined %d times in %s" % (
                k, len(v), os.path.basename(bib_path)),
            "Bib lines: " + ", ".join(str(x[0]) for x in v),
        )

    bib_keys = set(bib_by_key.keys())
    undef = OrderedDict()
    for k, lns in cite_by_key.items():
        if k not in bib_keys:
            undef[k] = lns
    for k, lns in undef.items():
        rep.add(
            "undefined_cite", "citations_bib", "high", lns[0],
            "Undefined citation key: \\cite{%s}" % k,
            "Key not found in %s; cited on line(s): %s" % (
                os.path.basename(bib_path), ", ".join(str(x) for x in lns)),
        )

    unused = [k for k in bib_by_key.keys() if k not in cite_by_key]
    if unused and cite_by_key:
        sample = ", ".join(unused[:30])
        more = "" if len(unused) <= 30 else " ... (+%d more)" % (len(unused) - 30)
        rep.add(
            "unused_bib_entries", "citations_bib", "low", None,
            "%d unused BibTeX entr%s in %s" % (
                len(unused), "y" if len(unused) == 1 else "ies",
                os.path.basename(bib_path)),
            "Keys: " + sample + more,
        )

    stats.update({
        "bib_entries": len(entries),
        "bib_unique_keys": len(bib_keys),
        "duplicate_bib_keys": len(dup_keys),
        "undefined_cite_keys": list(undef.keys()),
        "unused_bib_keys": unused,
    })
    return stats


# ---------------------------------------------------------------------------
# 3. Character & comment hygiene
# ---------------------------------------------------------------------------

def check_character_hygiene(raw_text, lines, clean_lines, comments, rep):
    cjk_total_chars = 0
    cjk_comment_lines = []
    cjk_active_lines = []
    editing_comments = []
    non_ascii_active = []
    comment_line_count = 0

    for i, line in enumerate(lines):
        ln = i + 1
        comment = comments[i]
        clean = clean_lines[i]
        if comment is not None:
            comment_line_count += 1
            cjk_found = CJK_RE.findall(comment)
            if cjk_found:
                cjk_total_chars += len(cjk_found)
                cjk_comment_lines.append({
                    "line": ln, "chars": len(cjk_found),
                    "text": truncate(comment, 140),
                })
            markers = EDITING_MARKER_RE.findall(comment)
            if markers:
                uniq = []
                for mk in markers:
                    if mk.upper() not in [u.upper() for u in uniq]:
                        uniq.append(mk)
                editing_comments.append({
                    "line": ln, "markers": uniq,
                    "text": truncate(comment, 140),
                })
        cjk_clean = CJK_RE.findall(clean)
        if cjk_clean:
            cjk_total_chars += len(cjk_clean)
            cjk_active_lines.append({
                "line": ln, "chars": len(cjk_clean),
                "text": truncate(line, 140),
            })
        for ch in clean:
            if ord(ch) > 127:
                non_ascii_active.append({
                    "line": ln, "char": ch, "codepoint": "U+%04X" % ord(ch),
                    "text": truncate(line, 100),
                })

    null_positions = [m.start() for m in re.finditer("\x00", raw_text)]
    null_lines = []
    for pos in null_positions[:20]:
        null_lines.append(raw_text.count("\n", 0, pos) + 1)

    if cjk_comment_lines:
        rep.add(
            "cjk_in_comments", "char_comment", "high", cjk_comment_lines[0]["line"],
            "%d CJK character(s) in %d comment line(s)" % (
                sum(c["chars"] for c in cjk_comment_lines), len(cjk_comment_lines)),
            "Line(s): " + ", ".join(str(c["line"]) for c in cjk_comment_lines[:30]),
            snippet=cjk_comment_lines[0]["text"],
        )
    if cjk_active_lines:
        rep.add(
            "cjk_in_active_text", "char_comment", "high", cjk_active_lines[0]["line"],
            "%d CJK character(s) in %d non-comment line(s)" % (
                sum(c["chars"] for c in cjk_active_lines), len(cjk_active_lines)),
            "Line(s): " + ", ".join(str(c["line"]) for c in cjk_active_lines[:30]),
            snippet=cjk_active_lines[0]["text"],
        )
    if editing_comments:
        sample = "; ".join("L%d: %s" % (c["line"], ", ".join(c["markers"]))
                           for c in editing_comments[:15])
        rep.add(
            "editing_comment_markers", "char_comment", "high",
            editing_comments[0]["line"],
            "%d comment line(s) contain leftover editing markers" % len(editing_comments),
            "Markers: " + sample,
            snippet=editing_comments[0]["text"],
        )
    if non_ascii_active:
        lines_set = sorted(set(x["line"] for x in non_ascii_active))
        chars = OrderedDict()
        for x in non_ascii_active:
            key = "%s (%s)" % (x["char"], x["codepoint"])
            chars[key] = chars.get(key, 0) + 1
        rep.add(
            "non_ascii_non_comment", "char_comment", "medium",
            non_ascii_active[0]["line"],
            "%d non-ASCII character(s) on %d non-comment line(s)" % (
                len(non_ascii_active), len(lines_set)),
            "Line(s): " + ", ".join(str(x) for x in lines_set[:25]) +
            " | Chars: " + ", ".join("%s x%d" % (k, v) for k, v in list(chars.items())[:10]),
            snippet=non_ascii_active[0]["text"],
        )
    if null_positions:
        rep.add(
            "null_bytes", "char_comment", "critical", null_lines[0] if null_lines else None,
            "%d null byte(s) found in source" % len(null_positions),
            "Line(s): " + ", ".join(str(x) for x in null_lines),
        )

    return {
        "comment_lines": comment_line_count,
        "cjk_total_chars": cjk_total_chars,
        "cjk_comment_lines": cjk_comment_lines,
        "cjk_active_lines": cjk_active_lines,
        "editing_comment_lines": editing_comments,
        "non_ascii_active_count": len(non_ascii_active),
        "non_ascii_active_lines": sorted(set(x["line"] for x in non_ascii_active)),
        "non_ascii_active_samples": non_ascii_active[:NON_ASCII_SAMPLE_LIMIT],
        "null_bytes": len(null_positions),
    }


# ---------------------------------------------------------------------------
# 4. Typography & captions
# ---------------------------------------------------------------------------

def _tail_punctuation(body):
    """Return the last meaningful character of a display-math body."""
    t = body
    t = re.sub(r"\\label\s*\{[^{}]*\}", " ", t)
    t = re.sub(r"\\(?:nonumber|notag)\b", " ", t)
    t = re.sub(r"\\tag\*?\s*\{[^{}]*\}", " ", t)
    t = re.sub(
        r"\\begin\s*\{(?:aligned|split|cases|array|gathered|subarray)\}"
        r"(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", t)
    t = re.sub(
        r"\\end\s*\{(?:aligned|split|cases|array|gathered|subarray)\}", " ", t)
    rows = re.split(r"\\\\", t)
    last = ""
    for row in reversed(rows):
        if row.strip():
            last = row.strip()
            break
    last = re.sub(r"(?:\\(?:,|;|:|!|quad|qquad|\s)|~|\s)+$", "", last)
    if not last:
        return ""
    return last[-1]


def check_typography(raw_text, ct, lines, clean_lines, doc_start_line, line_of, rep):
    # ---- caption "(a)," comma typos --------------------------------------
    caption_comma_hits = []
    for m in CAPTION_START_RE.finditer(ct):
        open_idx = m.end() - 1
        content = extract_braced(ct, open_idx)
        c_start = open_idx + 1
        c_end = min(len(ct), c_start + len(content))
        for mm in CAPTION_COMMA_RE.finditer(ct, c_start, c_end):
            caption_comma_hits.append({
                "line": line_of(mm.start()),
                "match": mm.group(0).strip(),
                "snippet": truncate(ct[max(c_start, mm.start() - 40):mm.end() + 50], 130),
            })
    if caption_comma_hits:
        rep.add(
            "caption_label_comma", "typography_caption", "medium",
            caption_comma_hits[0]["line"],
            "%d caption sub-label comma typo(s) '(a), Text'" % len(caption_comma_hits),
            "Line(s): " + ", ".join(
                "L%d '%s'" % (h["line"], h["match"]) for h in caption_comma_hits[:15]) +
            " -- use '(a) Text' without the comma.",
            snippet=caption_comma_hits[0]["snippet"],
        )

    # ---- missing space before \cite --------------------------------------
    missing_space = []
    for m in re.finditer(r"\\cite[a-zA-Z]*\*?\s*(?:\[[^\]]*\]\s*){0,2}\{", ct):
        s = m.start()
        if s <= 0:
            continue
        prev = ct[s - 1]
        if prev not in " \t\n~([{":
            missing_space.append({
                "line": line_of(s),
                "snippet": truncate(ct[max(0, s - 35):m.end() + 20], 110),
            })
    if missing_space:
        rep.add(
            "missing_space_before_cite", "typography_caption", "medium",
            missing_space[0]["line"],
            "%d \\cite command(s) without a preceding space" % len(missing_space),
            "Line(s): " + ", ".join("L%d" % h["line"] for h in missing_space[:20]),
            snippet=missing_space[0]["snippet"],
        )

    # ---- math unit typesetting hints -------------------------------------
    math_spans = []
    for m in INLINE_MATH_RE.finditer(ct):
        math_spans.append((m.start(), m.group(0)))
    for m in INLINE_PAREN_MATH_RE.finditer(ct):
        math_spans.append((m.start(), m.group(0)))
    for m in DISPLAY_ENV_RE.finditer(ct):
        math_spans.append((m.start(), m.group(0)))
    for m in BRACKET_DISPLAY_RE.finditer(ct):
        math_spans.append((m.start(), m.group(0)))
    for m in DOLLAR_DISPLAY_RE.finditer(ct):
        math_spans.append((m.start(), m.group(0)))
    math_spans.sort(key=lambda x: x[0])

    italic_units = []
    mathrm_spacing = []
    for start, txt in math_spans:
        protected = PROTECT_MATH_RE.sub(lambda m: " UNIT ", txt)
        for m in ITALIC_UNIT_RE.finditer(protected):
            sep = m.group(1) or ""
            unit = m.group(2)
            if unit not in UNITS:
                continue
            # Single-letter "units" (m, s, L, ...) are only treated as units
            # when explicitly separated from the number; "2L_C" is a product.
            if len(unit) == 1 and not sep:
                continue
            italic_units.append({
                "line": line_of(start),
                "match": collapse_ws(m.group(0)),
                "math": truncate(txt, 70),
            })
        for m in MATHRM_UNIT_RE.finditer(txt):
            between = m.group(1) or ""
            if m.group(2) not in UNITS:
                continue
            if "~" in between or "\\," in between or "\\;" in between or "\\ " in between or "\\!" in between:
                continue
            mathrm_spacing.append({
                "line": line_of(start),
                "match": collapse_ws(m.group(0)),
                "math": truncate(txt, 70),
            })

    if italic_units:
        rep.add(
            "italic_unit", "typography_caption", "low", italic_units[0]["line"],
            "%d italic unit(s) in math (e.g. '$0.2 s$' instead of '$0.2~\\mathrm{s}$')" % len(italic_units),
            "; ".join("L%d `%s`" % (h["line"], h["match"]) for h in italic_units[:12]),
            snippet=italic_units[0]["math"],
        )
    if mathrm_spacing:
        rep.add(
            "mathrm_unit_missing_space", "typography_caption", "low",
            mathrm_spacing[0]["line"],
            "%d \\mathrm unit(s) not separated from the number by '~' or '\\,'" % len(mathrm_spacing),
            "; ".join("L%d `%s`" % (h["line"], h["match"]) for h in mathrm_spacing[:12]) +
            " -- use e.g. '5~\\mathrm{Hz}'.",
            snippet=mathrm_spacing[0]["math"],
        )

    # ---- double spaces / stray punctuation --------------------------------
    double_spaces = []
    stray_punct = []
    for i, l in enumerate(clean_lines):
        ln = i + 1
        if ln < doc_start_line:
            continue
        s = l.strip()
        if not s:
            continue
        if s.startswith("\\") or "&" in l or "\\begin{" in l or "\\end{" in l:
            continue
        lm = re.sub(r"(?<!\\)\$(?!\$)(?:\\.|[^$\\])+?(?<!\\)\$", "MATH", l)
        lm = re.sub(r"\\\(.*?\\\)", "MATH", lm)
        lm = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", "CMD", lm)
        for m in re.finditer(r"(?<=[A-Za-z0-9,.;:)\]])\s{2,}(?=[A-Za-z0-9(\[]|CMD)", lm):
            if len(double_spaces) < 60:
                double_spaces.append({
                    "line": ln,
                    "snippet": truncate(lm[max(0, m.start() - 25):m.end() + 25], 90),
                })
        for m in re.finditer(r"(?<![\\\d])\s+[,;:](?=\s|$)|,,|;;", lm):
            if len(stray_punct) < 60:
                stray_punct.append({
                    "line": ln,
                    "snippet": truncate(lm[max(0, m.start() - 25):m.end() + 25], 90),
                })
    if double_spaces:
        rep.add(
            "double_space", "typography_caption", "low", double_spaces[0]["line"],
            "%d double-space anomaly(ies) in prose lines" % len(double_spaces),
            "Line(s): " + ", ".join("L%d" % h["line"] for h in double_spaces[:20]),
            snippet=double_spaces[0]["snippet"],
        )
    if stray_punct:
        rep.add(
            "stray_punctuation", "typography_caption", "low",
            stray_punct[0]["line"],
            "%d stray punctuation anomaly(ies) in prose lines" % len(stray_punct),
            "Line(s): " + ", ".join("L%d `%s`" % (h["line"], h["snippet"][:40])
                                    for h in stray_punct[:10]),
            snippet=stray_punct[0]["snippet"],
        )

    # ---- display-equation ending punctuation (informational) --------------
    eq_total = 0
    eq_bad = []
    for m in DISPLAY_ENV_RE.finditer(ct):
        eq_total += 1
        last = _tail_punctuation(m.group(2))
        if last not in ". , ;".replace(" ", ""):
            eq_bad.append({"line": line_of(m.start()), "env": m.group(1), "last": last,
                           "tail": truncate(m.group(2), 60)})
    for m in BRACKET_DISPLAY_RE.finditer(ct):
        eq_total += 1
        last = _tail_punctuation(m.group(1))
        if last not in ".,;":
            eq_bad.append({"line": line_of(m.start()), "env": r"\[...\]", "last": last,
                           "tail": truncate(m.group(1), 60)})
    for m in DOLLAR_DISPLAY_RE.finditer(ct):
        eq_total += 1
        last = _tail_punctuation(m.group(1))
        if last not in ".,;":
            eq_bad.append({"line": line_of(m.start()), "env": "$$...$$", "last": last,
                           "tail": truncate(m.group(1), 60)})
    eq_bad.sort(key=lambda x: x["line"])
    if eq_bad:
        rep.add(
            "equation_missing_punctuation", "typography_caption", "info",
            eq_bad[0]["line"],
            "%d of %d display equation(s) do not end with '.'/','/';' (heuristic)" % (
                len(eq_bad), eq_total),
            "Line(s): " + ", ".join("L%d(%s, last='%s')" % (
                h["line"], h["env"], h["last"]) for h in eq_bad[:25]),
        )

    return {
        "caption_comma_hits": caption_comma_hits,
        "missing_space_before_cite": missing_space,
        "italic_unit_hits": italic_units,
        "mathrm_spacing_hits": mathrm_spacing,
        "double_spaces": double_spaces,
        "stray_punctuation": stray_punct,
        "display_equations_total": eq_total,
        "display_equations_unpunctuated": eq_bad,
    }


def collect_math_spans(ct):
    """Return sorted [(offset, math_text)] for inline and display math spans."""
    spans = []
    for m in INLINE_MATH_RE.finditer(ct):
        spans.append((m.start(), m.group(0)))
    for m in INLINE_PAREN_MATH_RE.finditer(ct):
        spans.append((m.start(), m.group(0)))
    for m in DISPLAY_ENV_RE.finditer(ct):
        spans.append((m.start(), m.group(0)))
    for m in BRACKET_DISPLAY_RE.finditer(ct):
        spans.append((m.start(), m.group(0)))
    for m in DOLLAR_DISPLAY_RE.finditer(ct):
        spans.append((m.start(), m.group(0)))
    spans.sort(key=lambda x: x[0])
    return spans


def check_notation_consistency(ct, line_of, rep):
    """v2.1: mixed torque/momentum unit formats and dual time subscripts."""
    # ---- mixed torque / angular-momentum unit formats ---------------------
    covered = []
    variant_records = OrderedDict()
    for kind, style, label, pat in UNIT_FORMAT_SPECS:
        rx = re.compile(pat)
        for m in rx.finditer(ct):
            s, e = m.start(), m.end()
            if any(s < b and e > a for a, b in covered):
                continue
            covered.append((s, e))
            rec = variant_records.get(label)
            if rec is None:
                rec = {
                    "variant": label,
                    "kind": kind,
                    "style": style,
                    "count": 0,
                    "lines": [],
                    "samples": [],
                }
                variant_records[label] = rec
            rec["count"] += 1
            ln = line_of(s)
            if ln not in rec["lines"]:
                rec["lines"].append(ln)
            if len(rec["samples"]) < 3:
                rec["samples"].append({
                    "line": ln,
                    "snippet": truncate(ct[max(0, s - 25):e + 25], 90),
                })
    variants = list(variant_records.values())
    styles = []
    for v in variants:
        if v["style"] not in styles:
            styles.append(v["style"])
    mixed = len(styles) >= 2
    if mixed:
        names = ", ".join(v["variant"] for v in variants)
        detail_bits = []
        for v in variants:
            sample_lines = ", ".join("L%d `%s`" % (
                smp["line"], smp["snippet"]) for smp in v["samples"])
            detail_bits.append("%s (%s, style=%s, x%d; %s)" % (
                v["variant"], v["kind"], v["style"], v["count"], sample_lines))
        first_sample = variants[0]["samples"][0] if variants[0]["samples"] else None
        rep.add(
            "mixed_unit_formats", "typography_caption", "low",
            first_sample["line"] if first_sample else None,
            "%d torque/momentum unit format style(s) coexist (%s): %s" % (
                len(styles), ", ".join(styles), names),
            "; ".join(detail_bits) +
            " -- unify to `\\mathrm{N\\cdot m}` and `\\mathrm{N\\cdot m\\cdot s}` "
            "(or one chosen style) in prose, tables and figures.",
            snippet=first_sample["snippet"] if first_sample else "",
        )

    # ---- dual time-index subscripts ---------------------------------------
    math_spans = collect_math_spans(ct)
    sub_stats = OrderedDict()
    for key, sym, idx, rx in TIME_SUBSCRIPT_SPECS:
        sub_stats[key] = {"symbol": sym, "subscript": idx, "count": 0, "lines": []}
        for span_start, txt in math_spans:
            for m in rx.finditer(txt):
                rec = sub_stats[key]
                rec["count"] += 1
                ln = line_of(span_start + m.start())
                if ln not in rec["lines"]:
                    rec["lines"].append(ln)
    pairs = []
    for sym in ("sigma", "e"):
        t_rec = sub_stats[sym + "_t"]
        k_rec = sub_stats[sym + "_k"]
        if t_rec["count"] > 0 and k_rec["count"] > 0:
            pairs.append((sym, t_rec, k_rec))
    def _sub_label(sym):
        # \sigma is a control word; e is a plain math italic letter.
        return ("\\" if sym == "sigma" else "") + sym

    if pairs:
        pair_bits = []
        first_line = None
        for sym, t_rec, k_rec in pairs:
            lbl = _sub_label(sym)
            pair_bits.append(
                "%s_t (x%d, L%s) vs %s_k (x%d, L%s)" % (
                    lbl, t_rec["count"],
                    ", ".join(str(x) for x in t_rec["lines"][:6]) or "-",
                    lbl, k_rec["count"],
                    ", ".join(str(x) for x in k_rec["lines"][:6]) or "-"))
            pair_line = min(t_rec["lines"] + k_rec["lines"])
            if first_line is None or pair_line < first_line:
                first_line = pair_line
        rep.add(
            "mixed_time_subscripts", "typography_caption", "info", first_line,
            "Both time-index subscripts t and k appear for the same symbol (%s)" % (
                "; ".join("%s_t / %s_k" % (_sub_label(sym), _sub_label(sym)) for sym, _t, _k in pairs)),
            "; ".join(pair_bits) +
            " -- check figure/text symbol parity (for example \\sigma_t vs \\sigma_k).",
        )

    return {
        "unit_formats": {
            "variants": variants,
            "styles": styles,
            "distinct_styles": len(styles),
            "mixed": mixed,
        },
        "time_subscripts": {
            "occurrences": dict((k, v["count"]) for k, v in sub_stats.items()),
            "lines": dict((k, v["lines"]) for k, v in sub_stats.items()),
            "mixed": bool(pairs),
            "mixed_pairs": ["%s_t vs %s_k" % (_sub_label(sym), _sub_label(sym)) for sym, _t, _k in pairs],
        },
    }


# ---------------------------------------------------------------------------
# 5. Figures, tables & float traps
# ---------------------------------------------------------------------------

def png_dimensions(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
        if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
            width, height = struct.unpack(">II", head[16:24])
            return width, height
    except Exception:
        pass
    return None


def jpeg_dimensions(path):
    try:
        with open(path, "rb") as fh:
            if fh.read(2) != b"\xff\xd8":
                return None
            while True:
                b = fh.read(1)
                if not b:
                    return None
                if b != b"\xff":
                    continue
                marker = fh.read(1)
                while marker == b"\xff":
                    marker = fh.read(1)
                if not marker:
                    return None
                m = marker[0]
                if m in (0xd8, 0xd9, 0x01) or 0xd0 <= m <= 0xd7:
                    continue
                seg_len_b = fh.read(2)
                if len(seg_len_b) < 2:
                    return None
                seg_len = (seg_len_b[0] << 8) | seg_len_b[1]
                if 0xc0 <= m <= 0xcf and m not in (0xc4, 0xc8, 0xcc):
                    seg = fh.read(max(0, seg_len - 2))
                    if len(seg) >= 5:
                        h = (seg[1] << 8) | seg[2]
                        w = (seg[3] << 8) | seg[4]
                        return w, h
                    return None
                fh.seek(seg_len - 2, 1)
    except Exception:
        return None


def resolve_graphic(name, tex_dir, extra_dirs=None):
    """Return (resolved_path_or_None, tried_candidates)."""
    name = name.strip().strip('"')
    if not name:
        return None, []
    exts = ("", ".png", ".jpg", ".jpeg", ".pdf", ".eps", ".PNG", ".JPG", ".PDF")
    bases = []
    if os.path.isabs(name):
        bases.append("")
    else:
        dirs = [tex_dir]
        for d in (extra_dirs or []):
            if d and d not in dirs:
                dirs.append(d)
        for d in dirs:
            bases.append(d)
            bases.append(os.path.join(d, "figs"))
            bases.append(os.path.join(d, "figures"))
    cands = []
    for base in bases:
        for ext in exts:
            cand = name + ext if ext else name
            full = cand if not base else os.path.join(base, cand)
            cands.append(full)
            if os.path.isfile(full):
                return full, cands
    return None, cands


def check_graphics_and_floats(ct, tex_dir, line_of, rep, extra_dirs=None):
    # ---- includegraphics --------------------------------------------------
    graphics = []
    missing = []
    for m in INCLUDEGRAPHICS_RE.finditer(ct):
        name = m.group(1).strip()
        ln = line_of(m.start())
        resolved, tried = resolve_graphic(name, tex_dir, extra_dirs=extra_dirs)
        if resolved is None:
            missing.append({"line": ln, "name": name})
            rep.add(
                "missing_graphic", "floats_graphics", "high", ln,
                "\\includegraphics{%s} not found on disk" % name,
                "Searched: " + "; ".join(tried[:6]),
            )
            continue
        size = 0
        try:
            size = os.path.getsize(resolved)
        except Exception:
            pass
        dims = None
        ext = os.path.splitext(resolved)[1].lower()
        if ext == ".png":
            dims = png_dimensions(resolved)
        elif ext in (".jpg", ".jpeg"):
            dims = jpeg_dimensions(resolved)
        rec = {
            "line": ln,
            "name": name,
            "resolved": resolved,
            "bytes": size,
            "size_human": human_bytes(size),
            "width": dims[0] if dims else None,
            "height": dims[1] if dims else None,
        }
        graphics.append(rec)
        if size > 5 * 1024 * 1024:
            rep.add(
                "large_graphic", "floats_graphics", "low", ln,
                "Large graphic %s (%s)%s" % (
                    os.path.basename(resolved), human_bytes(size),
                    (", %dx%d px" % dims) if dims else ""),
                "Embedded raster images above 5 MB bloat the compiled PDF; consider "
                "downsampling or cropping.",
            )

    if graphics:
        total = sum(g["bytes"] for g in graphics)
        biggest = max(graphics, key=lambda g: g["bytes"])
        rep.add(
            "graphics_summary", "floats_graphics", "info", None,
            "%d graphic(s) resolved (%s total; largest %s, %s)" % (
                len(graphics), human_bytes(total), os.path.basename(biggest["resolved"]),
                biggest["size_human"]),
            "; ".join("%s L%d %s%s" % (
                os.path.basename(g["resolved"]), g["line"], g["size_human"],
                (" %dx%d" % (g["width"], g["height"])) if g["width"] else "")
                for g in graphics[:20]),
        )

    # ---- \dblfloatpagefraction -------------------------------------------
    frac_value = None
    frac_line = None
    for m in DBLFLOAT_RE.finditer(ct):
        try:
            frac_value = float(m.group(1))
            frac_line = line_of(m.start())
        except ValueError:
            pass
    if frac_value is None:
        for m in DBLFLOAT_ASSIGN_RE.finditer(ct):
            try:
                frac_value = float(m.group(1))
                frac_line = line_of(m.start())
            except ValueError:
                pass
    if frac_value is not None:
        if frac_value < 0.9:
            rep.add(
                "dblfloatpagefraction_low", "floats_graphics", "high", frac_line,
                "\\dblfloatpagefraction = %s (< 0.9): cas-dc float-page trap" % (
                    ("%g" % frac_value)),
                "Values below 0.9 can leave float-only pages / excess white space; "
                "cas-dc submissions should set \\renewcommand{\\dblfloatpagefraction}{0.95}.",
            )
        else:
            rep.add(
                "dblfloatpagefraction_ok", "floats_graphics", "info", frac_line,
                "\\dblfloatpagefraction = %s (>= 0.9)" % ("%g" % frac_value),
                "cas-dc float-page setting is within the recommended range.",
            )

    # ---- active highlights -------------------------------------------------
    hl = HIGHLIGHTS_BEGIN_RE.search(ct)
    if hl:
        rep.add(
            "active_highlights", "floats_graphics", "high", line_of(hl.start()),
            "Active \\begin{highlights} environment in manuscript",
            "cas-dc.cls renders the highlights environment as a standalone unnumbered "
            "page 1; move highlights to a separate editable file and comment out/remove "
            "the environment.",
        )

    # ---- float position specifiers ----------------------------------------
    nopos = []
    for m in FLOAT_BEGIN_RE.finditer(ct):
        env = m.group(1)
        if env.startswith("algorithm") and "algorithmic" in env:
            continue
        after = ct[m.end():m.end() + 6]
        if not re.match(r"\s*\[", after):
            nopos.append({"line": line_of(m.start()), "env": env})
    if nopos:
        rep.add(
            "float_missing_position", "floats_graphics", "low",
            nopos[0]["line"],
            "%d float environment(s) without a position specifier" % len(nopos),
            "Line(s): " + ", ".join("L%d(\\begin{%s})" % (x["line"], x["env"])
                                    for x in nopos[:25]) +
            " -- prefer [htbp]/[tbp] to control placement.",
        )

    # ---- figure* after Conclusions ----------------------------------------
    concl_line = None
    for m in CONCLUSIONS_RE.finditer(ct):
        title = collapse_ws(m.group(1)).lower()
        if "conclusion" in title:
            concl_line = line_of(m.start())
            break
    if concl_line is not None:
        late_stars = []
        for m in re.finditer(r"\\begin\{(figure\*)\}", ct):
            ln = line_of(m.start())
            if ln > concl_line:
                late_stars.append(ln)
        if late_stars:
            rep.add(
                "figure_star_after_conclusions", "floats_graphics", "medium",
                late_stars[0],
                "%d figure* environment(s) placed after \\section{Conclusions} (line %d)" % (
                    len(late_stars), concl_line),
                "Lines: " + ", ".join(str(x) for x in late_stars) +
                " -- starred floats after the conclusions can be deferred to the end.",
            )

    # ---- float numbering vs first-reference order -------------------------
    floats = []  # (kind, label, env_line)
    for m in FLOAT_ENV_RE.finditer(ct):
        kind = "fig" if m.group(1).startswith("figure") else "tab"
        env_line = line_of(m.start())
        for lm in LABEL_RE.finditer(m.group(2)):
            key = lm.group(1).strip()
            if key:
                floats.append((kind, key, env_line))
    first_ref = {}
    for m in REF_RE.finditer(ct):
        ln = line_of(m.start())
        for k in m.group(2).split(","):
            k = k.strip()
            if k and k not in first_ref:
                first_ref[k] = ln
    order_findings = []
    for kind, kind_label in (("fig", "Figure"), ("tab", "Table")):
        seq = [(key, env_line, first_ref[key]) for (k, key, env_line) in floats
               if k == kind and key in first_ref]
        for prev, cur in zip(seq, seq[1:]):
            if cur[2] < prev[2]:
                order_findings.append({
                    "message": "%s '%s' (float line %d) is first cited at line %d, "
                               "before preceding %s '%s' (float line %d, first cited at line %d)" % (
                                   kind_label, cur[0], cur[1], cur[2],
                                   kind_label.lower(), prev[0], prev[1], prev[2]),
                    "line": cur[2],
                })
    if order_findings:
        rep.add(
            "float_reference_order", "floats_graphics", "medium",
            order_findings[0]["line"],
            "%d float first-reference order inversion(s) vs float numbering" % len(order_findings),
            " | ".join(o["message"] for o in order_findings[:8]),
        )
    unreferenced = [key for (_k, key, _ln) in floats if key not in first_ref]
    if unreferenced:
        rep.add(
            "unreferenced_float_label", "floats_graphics", "low", None,
            "%d float/subfigure label(s) never referenced in text" % len(unreferenced),
            "Keys: " + ", ".join(unreferenced[:30]),
        )

    return {
        "graphics": graphics,
        "missing_graphics": missing,
        "dblfloatpagefraction": frac_value,
        "dblfloatpagefraction_line": frac_line,
        "active_highlights_line": line_of(hl.start()) if hl else None,
        "float_missing_position": nopos,
        "conclusions_line": concl_line,
        "figure_star_after_conclusions": late_stars if concl_line is not None else [],
        "float_order_violations": order_findings,
        "unreferenced_float_labels": unreferenced,
        "figure_count": len(re.findall(r"\\begin\{figure\*?\}", ct)),
        "table_count": len(re.findall(r"\\begin\{table\*?\}", ct)),
    }


# ---------------------------------------------------------------------------
# 5b. Draft / submit placeholders
# ---------------------------------------------------------------------------

def check_placeholders(ct, line_of, mode, rep):
    """Inventory \\datareq, \\figplaceholder and [PLACEHOLDER: ...] tokens.

    draft  -> info finding only (never blocks --strict)
    submit -> high findings (blocks --strict) for any remaining token
    """
    datareq = []
    for m in DATAREQ_RE.finditer(ct):
        datareq.append({
            "line": line_of(m.start()),
            "snippet": truncate(ct[m.start():m.start() + 120], 110),
        })
    figph = []
    for m in FIGPLACEHOLDER_RE.finditer(ct):
        figph.append({
            "line": line_of(m.start()),
            "snippet": truncate(ct[m.start():m.start() + 120], 110),
        })
    bracket = []
    for m in BRACKET_PLACEHOLDER_RE.finditer(ct):
        bracket.append({
            "line": line_of(m.start()),
            "snippet": truncate(m.group(0), 110),
        })

    counts = {
        "datareq": len(datareq),
        "figplaceholder": len(figph),
        "bracket_placeholder": len(bracket),
        "total": len(datareq) + len(figph) + len(bracket),
    }

    def _lines(items):
        return ", ".join("L%d" % x["line"] for x in items[:25]) + (
            " ... (+%d more)" % (len(items) - 25) if len(items) > 25 else "")

    if mode == "submit":
        for kind, items, rid in (
            ("\\\\datareq", datareq, "submit_datareq"),
            ("\\\\figplaceholder", figph, "submit_figplaceholder"),
            ("[PLACEHOLDER: ...]", bracket, "submit_bracket_placeholder"),
        ):
            if items:
                rep.add(
                    rid, "placeholders", "high", items[0]["line"],
                    "%d %s placeholder(s) remain in submit mode" % (len(items), kind),
                    "Line(s): " + _lines(items) +
                    " -- replace with real data before submission, or run --mode draft "
                    "while the paper is still in progress.",
                    snippet=items[0]["snippet"],
                )
    elif counts["total"] > 0:
        all_items = datareq + figph + bracket
        first = min(all_items, key=lambda x: x["line"])
        rep.add(
            "draft_placeholders", "placeholders", "info", first["line"],
            "%d draft placeholder(s) allowed in draft mode (\\datareq %d, "
            "\\figplaceholder %d, [PLACEHOLDER:] %d)" % (
                counts["total"], counts["datareq"], counts["figplaceholder"],
                counts["bracket_placeholder"]),
            "\\datareq lines: %s | \\figplaceholder lines: %s | [PLACEHOLDER:] lines: %s. "
            "These are informational in --mode draft; use --mode submit to enforce removal." % (
                _lines(datareq) or "-", _lines(figph) or "-", _lines(bracket) or "-"),
            snippet=first["snippet"],
        )

    return {
        "mode": mode,
        "datareq": datareq,
        "figplaceholder": figph,
        "bracket_placeholder": bracket,
        "counts": counts,
    }


# ---------------------------------------------------------------------------
# 5c. BibTeX .blg diagnostics
# ---------------------------------------------------------------------------

def check_blg(blg_path, blg_explicit, rep):
    stats = {
        "present": False,
        "path": blg_path,
        "warnings": [],
        "warning_count": 0,
        "by_type": {},
        "medium_count": 0,
        "low_count": 0,
    }
    if not blg_path or not os.path.isfile(blg_path):
        if blg_explicit:
            rep.add("blg_missing", "citations_bib", "medium", None,
                    "BibTeX log (.blg) not found: %s" % blg_path,
                    "Supplied with --blg; BibTeX warning checks were skipped.")
        else:
            rep.add("blg_not_found", "citations_bib", "info", None,
                    "BibTeX log not found (auto-detected <stem>.blg); BibTeX warning checks skipped",
                    "Looked for: %s" % blg_path)
        return stats
    stats["present"] = True
    warnings = parse_blg_warnings(blg_path)
    stats["warnings"] = warnings
    stats["warning_count"] = len(warnings)
    by_type = OrderedDict()
    for w in warnings:
        by_type[w["type"]] = by_type.get(w["type"], 0) + 1
    stats["by_type"] = dict(by_type)
    stats["medium_count"] = sum(1 for w in warnings if w["severity"] == "medium")
    stats["low_count"] = sum(1 for w in warnings if w["severity"] == "low")
    if warnings:
        sev = "medium" if stats["medium_count"] > 0 else "low"
        rep.add(
            "blg_warnings", "citations_bib", sev, None,
            "%d BibTeX .blg warning(s) in %s: %s" % (
                len(warnings), os.path.basename(blg_path),
                ", ".join("%s x%d" % (k, v) for k, v in by_type.items())),
            "; ".join("blg L%d [%s] %s" % (w["line"], w["type"], w["message"])
                      for w in warnings[:20]) +
            (" ... (+%d more)" % (len(warnings) - 20) if len(warnings) > 20 else ""),
        )
    return stats


# ---------------------------------------------------------------------------
# 6. Build log & PDF health
# ---------------------------------------------------------------------------

def check_log(log_path, log_explicit, rep):
    stats = {
        "log_path": log_path,
        "present": False,
        "tex_errors": [],
        "undefined_references": [],
        "undefined_citations": [],
        "undefined_summary_lines": [],
        "multiply_defined": [],
        "float_too_large": [],
        "no_float_positions": [],
        "overfull_hbox_total": 0,
        "overfull_hbox_big": [],
        "overfull_vbox_big": [],
        "hyperref_empty_anchors": [],
        "hyperref_duplicate_destinations": [],
        "output_pages": None,
        "output_bytes": None,
        "output_file": None,
    }
    if not log_path or not os.path.isfile(log_path):
        if log_explicit:
            rep.add("log_missing", "log_pdf", "medium", None,
                    "Build log not found: %s" % log_path,
                    "Log checks (errors, undefined references, overfull boxes) were skipped.")
        else:
            rep.add("log_not_found", "log_pdf", "info", None,
                    "Build log not found (auto-detected <stem>.log); log checks skipped",
                    "Looked for: %s" % log_path)
        return stats

    stats["present"] = True
    try:
        text = read_text_file(log_path)
    except Exception as exc:
        rep.add("log_unreadable", "log_pdf", "medium", None,
                "Could not read build log: %s" % log_path, str(exc))
        return stats
    lines = text.split("\n")

    def tex_line_near(idx):
        for j in range(idx, min(len(lines), idx + 4)):
            m = re.search(r"l\.(\d+)", lines[j])
            if m:
                return int(m.group(1))
        return None

    # errors
    for i, l in enumerate(lines):
        if l.startswith("!"):
            stats["tex_errors"].append({
                "log_line": i + 1, "line": tex_line_near(i),
                "text": truncate(l, 160),
            })
    if stats["tex_errors"]:
        rep.add(
            "log_tex_errors", "log_pdf", "critical",
            stats["tex_errors"][0].get("line"),
            "%d TeX error line(s) ('!') in build log" % len(stats["tex_errors"]),
            "; ".join("log L%d: %s" % (e["log_line"], e["text"])
                      for e in stats["tex_errors"][:8]),
        )

    # undefined references / citations
    undef_re = re.compile(
        r"(Reference|Citation)\s+[`']([^']*)'\s+on\s+page\s+\d+\s+undefined"
        r"(?:\s+on\s+input\s+line\s+(\d+))?", re.I)
    for i, l in enumerate(lines):
        m = undef_re.search(l)
        if m:
            kind = m.group(1).lower()
            rec = {
                "key": m.group(2),
                "line": int(m.group(3)) if m.group(3) else None,
                "log_line": i + 1,
            }
            if kind == "reference":
                stats["undefined_references"].append(rec)
            else:
                stats["undefined_citations"].append(rec)
        elif "undefined" in l.lower() and "warning" not in l.lower():
            stats["undefined_summary_lines"].append(truncate(l, 140))
    for rid, key, items in (("log_undefined_reference", "undefined_references", "reference"),
                            ("log_undefined_citation", "undefined_citations", "citation")):
        seen = OrderedDict()
        for rec in stats[key]:
            if rec["key"] not in seen:
                seen[rec["key"]] = rec
        if seen:
            rep.add(
                rid, "log_pdf", "high",
                list(seen.values())[0].get("line"),
                "%d undefined %s key(s) reported by LaTeX" % (len(seen), items),
                "; ".join("`%s' (L%s)" % (k, v.get("line") if v.get("line") else "?")
                          for k, v in list(seen.items())[:20]),
            )

    # multiply defined
    for i, l in enumerate(lines):
        if "multiply defined" in l.lower() or "multiply-defined" in l.lower():
            lm = re.search(r"[Ll]abel\s+[`']([^']+)'", l)
            il = re.search(r"input line\s+(\d+)", l)
            stats["multiply_defined"].append({
                "label": lm.group(1) if lm else "",
                "line": int(il.group(1)) if il else None,
                "log_line": i + 1,
                "text": truncate(l, 140),
            })
    if stats["multiply_defined"]:
        rep.add(
            "log_multiply_defined", "log_pdf", "high",
            stats["multiply_defined"][0].get("line"),
            "%d multiply-defined label(s) reported by LaTeX" % len(stats["multiply_defined"]),
            "; ".join("`%s'%s" % (x["label"], (" (L%d)" % x["line"]) if x["line"] else "")
                      for x in stats["multiply_defined"][:15]),
        )

    # Float too large
    for i, l in enumerate(lines):
        if "Float too large" in l:
            joined = l
            if i + 1 < len(lines) and "input line" not in joined:
                joined = joined + " " + lines[i + 1]
            il = re.search(r"input line\s+(\d+)", joined)
            pt = re.search(r"by\s+([\d.]+)\s*pt", joined)
            stats["float_too_large"].append({
                "line": int(il.group(1)) if il else None,
                "pt": float(pt.group(1)) if pt else None,
                "log_line": i + 1, "text": truncate(joined, 160),
            })
    if stats["float_too_large"]:
        rep.add(
            "log_float_too_large", "log_pdf", "high",
            stats["float_too_large"][0].get("line"),
            "%d 'Float too large' warning(s) in build log" % len(stats["float_too_large"]),
            "; ".join("L%s%s" % (
                x.get("line") if x.get("line") else "?",
                (" (%.1fpt)" % x["pt"]) if x.get("pt") is not None else "")
                for x in stats["float_too_large"][:10]),
        )

    # No positions in optional float specifier
    for i, l in enumerate(lines):
        if "No positions in optional float specifier" in l:
            il = re.search(r"input line\s+(\d+)", l)
            if not il and i + 1 < len(lines):
                il = re.search(r"input line\s+(\d+)", lines[i + 1])
            stats["no_float_positions"].append({
                "line": int(il.group(1)) if il else None, "log_line": i + 1,
            })
    if stats["no_float_positions"]:
        rep.add(
            "log_no_float_positions", "log_pdf", "medium",
            stats["no_float_positions"][0].get("line"),
            "%d 'No positions in optional float specifier' warning(s)" % len(
                stats["no_float_positions"]),
            "Lines: " + ", ".join("L%s" % (x.get("line") or "?")
                                  for x in stats["no_float_positions"][:15]) +
            " -- use [htbp]/[tbp] rather than [h] or empty specifiers.",
        )

    # Overfull hbox / vbox
    oh_re = re.compile(r"Overfull \\hbox \(([\d.]+)pt too wide\)(.*)$")
    ov_re = re.compile(r"Overfull \\vbox \(([\d.]+)pt too high\)(.*)$")
    for i, l in enumerate(lines):
        m = oh_re.search(l)
        if m:
            pt = float(m.group(1))
            rest = m.group(2)
            lm = re.search(r"(?:at lines?|in paragraph at lines?|detected at line)\s+(\d+)", l)
            rec = {"pt": pt, "line": int(lm.group(1)) if lm else None, "log_line": i + 1}
            stats["overfull_hbox_total"] += 1
            if pt > 20.0:
                stats["overfull_hbox_big"].append(rec)
            continue
        m = ov_re.search(l)
        if m:
            pt = float(m.group(1))
            if pt > 20.0:
                lm = re.search(r"at lines?\s+(\d+)", l)
                stats["overfull_vbox_big"].append({
                    "pt": pt, "line": int(lm.group(1)) if lm else None, "log_line": i + 1})
    if stats["overfull_hbox_big"]:
        big = sorted(stats["overfull_hbox_big"], key=lambda x: -x["pt"])
        rep.add(
            "log_overfull_hbox", "log_pdf", "medium",
            big[0].get("line"),
            "%d Overfull \\hbox warning(s) > 20pt (max %.1fpt)" % (
                len(big), big[0]["pt"]),
            "; ".join("%.1fpt%s" % (x["pt"], (" at line %d" % x["line"]) if x["line"] else "")
                      for x in big[:15]),
        )
    if stats["overfull_vbox_big"]:
        big = sorted(stats["overfull_vbox_big"], key=lambda x: -x["pt"])
        rep.add(
            "log_overfull_vbox", "log_pdf", "low", big[0].get("line"),
            "%d Overfull \\vbox warning(s) > 20pt (max %.1fpt)" % (len(big), big[0]["pt"]),
            "; ".join("%.1fpt" % x["pt"] for x in big[:10]),
        )

    # Output written
    om = re.search(r"Output written on (.+?) \((\d+) pages?, (\d+) bytes\)", text)
    if om:
        stats["output_file"] = om.group(1)
        stats["output_pages"] = int(om.group(2))
        stats["output_bytes"] = int(om.group(3))
        rep.add(
            "log_output", "log_pdf", "info", None,
            "Output written on %s (%d pages, %s)" % (
                os.path.basename(om.group(1)), stats["output_pages"],
                human_bytes(stats["output_bytes"])),
        )

    # hyperref diagnostics: "Empty anchor" and duplicate PDF destinations
    for i, l in enumerate(lines):
        low = l.lower()
        rec = None
        if "empty anchor" in low:
            il = re.search(r"input line\s+(\d+)", l)
            if not il and i + 1 < len(lines):
                il = re.search(r"input line\s+(\d+)", lines[i + 1])
            rec = {
                "line": int(il.group(1)) if il else None,
                "log_line": i + 1,
                "text": truncate(l, 160),
            }
            stats["hyperref_empty_anchors"].append(rec)
        elif "destination with the same identifier" in low:
            dm = re.search(r"identifier\s*\(([^)]*)\)", l)
            il = re.search(r"input line\s+(\d+)", l)
            if not il and i + 1 < len(lines):
                il = re.search(r"input line\s+(\d+)", lines[i + 1])
            stats["hyperref_duplicate_destinations"].append({
                "name": truncate(dm.group(1), 80) if dm else "",
                "line": int(il.group(1)) if il else None,
                "log_line": i + 1,
                "text": truncate(l, 160),
            })
    if stats["hyperref_empty_anchors"]:
        rep.add(
            "log_hyperref_empty_anchor", "log_pdf", "low",
            stats["hyperref_empty_anchors"][0].get("line"),
            "%d hyperref 'Empty anchor' warning(s) in build log" % len(
                stats["hyperref_empty_anchors"]),
            "; ".join("log L%d: %s" % (x["log_line"], x["text"])
                      for x in stats["hyperref_empty_anchors"][:8]) +
            " -- an internal link targets an empty \\hypertarget/anchor; "
            "check \\ref/\\hyperref to section titles with empty content.",
        )
    if stats["hyperref_duplicate_destinations"]:
        dup_names = []
        for x in stats["hyperref_duplicate_destinations"]:
            nm = x.get("name") or ""
            if nm and nm not in dup_names:
                dup_names.append(nm)
        rep.add(
            "log_hyperref_duplicate_destination", "log_pdf", "low",
            stats["hyperref_duplicate_destinations"][0].get("line"),
            "%d duplicate PDF destination warning(s) ('destination with the same identifier')" % len(
                stats["hyperref_duplicate_destinations"]),
            "Duplicate destinations: " + ("; ".join(dup_names[:12]) if dup_names else "see build log") +
            " -- duplicated \\label/\\hypertarget names or repeated float anchors can make "
            "PDF hyperlinks jump to the wrong place.",
        )
    return stats


def _run_tool(cmd, timeout=60):
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=timeout)
        out = proc.stdout.decode("utf-8", "replace")
        err = proc.stderr.decode("utf-8", "replace")
        return proc.returncode, out, err
    except Exception as exc:
        return None, "", str(exc)


def check_pdf(pdf_path, pdf_explicit, log_stats, rep, a4_info=None):
    stats = {
        "pdf_path": pdf_path,
        "present": False,
        "size_bytes": None,
        "size_human": None,
        "pdfinfo_available": False,
        "pdftotext_available": False,
        "page_count_pdfinfo": None,
        "page_size_pt": None,
        "page_size_mm": None,
        "page_size_label": None,
        "page_size_source": None,
        "a4paper_declared": bool(a4_info),
        "a4_deviation_mm": None,
        "pages": [],
        "footer_mismatches": [],
        "near_blank_pages": [],
        "text_checked": False,
    }
    if not pdf_path or not os.path.isfile(pdf_path):
        if pdf_explicit:
            rep.add("pdf_missing", "log_pdf", "medium", None,
                    "PDF not found: %s" % pdf_path,
                    "PDF page checks (footers, near-blank pages, page size) were skipped.")
        else:
            rep.add("pdf_not_found", "log_pdf", "info", None,
                    "Compiled PDF not found (auto-detected <stem>.pdf); PDF checks skipped",
                    "Looked for: %s" % pdf_path)
        return stats

    stats["present"] = True
    try:
        stats["size_bytes"] = os.path.getsize(pdf_path)
        stats["size_human"] = human_bytes(stats["size_bytes"])
    except Exception:
        pass

    pdfinfo_exe = shutil.which("pdfinfo")
    pdftotext_exe = shutil.which("pdftotext")
    stats["pdfinfo_available"] = bool(pdfinfo_exe)
    stats["pdftotext_available"] = bool(pdftotext_exe)

    # Page size: prefer `pdfinfo` "Page size: W x H pts"; fall back to raw MediaBox.
    if pdfinfo_exe:
        rc, out, err = _run_tool([pdfinfo_exe, pdf_path])
        if rc == 0:
            pm = re.search(r"^Pages:\s+(\d+)", out, re.M)
            if pm:
                stats["page_count_pdfinfo"] = int(pm.group(1))
            ps = re.search(
                r"^Page size:\s+([\d.]+)\s+x\s+([\d.]+)\s+pts(?:\s+\(([^)]*)\))?",
                out, re.M)
            if ps:
                wpt, hpt = float(ps.group(1)), float(ps.group(2))
                stats["page_size_pt"] = {"width": round(wpt, 2), "height": round(hpt, 2)}
                stats["page_size_mm"] = {
                    "width": round(wpt * MM_PER_PT, 1),
                    "height": round(hpt * MM_PER_PT, 1),
                }
                stats["page_size_label"] = ps.group(3).strip() if ps.group(3) else None
                stats["page_size_source"] = "pdfinfo"
        if stats["page_count_pdfinfo"] is not None and log_stats.get("output_pages"):
            if stats["page_count_pdfinfo"] != log_stats["output_pages"]:
                rep.add(
                    "pdf_page_count_mismatch", "log_pdf", "medium", None,
                    "PDF has %d pages but build log reported %d" % (
                        stats["page_count_pdfinfo"], log_stats["output_pages"]),
                    "The PDF may be stale relative to the log; recompile before inspection.",
                )
    if stats["page_size_pt"] is None:
        mb = pdf_mediabox_points(pdf_path)
        if mb is not None:
            wpt, hpt = mb
            stats["page_size_pt"] = {"width": round(wpt, 2), "height": round(hpt, 2)}
            stats["page_size_mm"] = {
                "width": round(wpt * MM_PER_PT, 1),
                "height": round(hpt * MM_PER_PT, 1),
            }
            stats["page_size_source"] = "mediabox"

    # Physical page size diagnostics (A4 check catches cas-dc's 210 x 280 mm quirk)
    if stats["page_size_mm"] is not None:
        wmm = stats["page_size_mm"]["width"]
        hmm = stats["page_size_mm"]["height"]
        dw = abs(wmm - A4_WIDTH_MM)
        dh = abs(hmm - A4_HEIGHT_MM)
        stats["a4_deviation_mm"] = {"width": round(dw, 1), "height": round(dh, 1)}
        size_desc = "%.1f x %.1f mm (%.1f x %.1f pt; source: %s)" % (
            wmm, hmm, stats["page_size_pt"]["width"], stats["page_size_pt"]["height"],
            stats["page_size_source"])
        rep.add(
            "pdf_page_size", "log_pdf", "info", None,
            "PDF page size: %.1f x %.1f mm" % (wmm, hmm),
            size_desc + (", pdfinfo label: %s" % stats["page_size_label"]
                         if stats.get("page_size_label") else ""),
        )
        if a4_info and (dw > A4_TOLERANCE_MM or dh > A4_TOLERANCE_MM):
            rep.add(
                "pdf_a4paper_mismatch", "log_pdf", "medium", a4_info.get("line"),
                "a4paper requested but PDF page size is %.1f x %.1f mm "
                "(deviates %.1f mm from A4 210 x 297 mm)" % (wmm, hmm, max(dw, dh)),
                "Measured %.1f x %.1f mm vs A4 210 x 297 mm: width off by %.1f mm, "
                "height off by %.1f mm (tolerance 5 mm). Classic cas-dc quirk: Elsevier's "
                "cas-dc class produces 210 x 280 mm pages even when a4paper is passed. "
                "a4paper declared at %s line %s." % (
                    wmm, hmm, dw, dh,
                    a4_info.get("file") or "source", a4_info.get("origin_line") or "?"),
            )
        elif a4_info:
            rep.add(
                "pdf_a4paper_ok", "log_pdf", "info", None,
                "a4paper requested and PDF page size is %.1f x %.1f mm (within 5 mm of A4)" % (
                    wmm, hmm),
                size_desc,
            )

    if not pdfinfo_exe and not pdftotext_exe:
        rep.add("pdf_tools_missing", "log_pdf", "info", None,
                "pdfinfo/pdftotext not on PATH; PDF page text checks skipped",
                "PDF present: %s (%s)" % (os.path.basename(pdf_path), stats["size_human"]))
        return stats

    if not pdftotext_exe:
        rep.add("pdftotext_missing", "log_pdf", "info", None,
                "pdftotext not on PATH; page text/footer checks skipped",
                "PDF present: %s (%s)" % (os.path.basename(pdf_path), stats["size_human"]))
        return stats

    rc, out, err = _run_tool([pdftotext_exe, "-layout", pdf_path, "-"], timeout=120)
    if rc != 0 or not out:
        rep.add("pdf_text_extract_failed", "log_pdf", "medium", None,
                "pdftotext failed on %s" % os.path.basename(pdf_path),
                truncate(err or "no text extracted", 160))
        return stats
    stats["text_checked"] = True
    raw_pages = out.split("\f")
    if raw_pages and not raw_pages[-1].strip():
        raw_pages.pop()
    total_pages = len(raw_pages)

    in_refs = False
    pages = []
    for idx, page_text in enumerate(raw_pages, 1):
        p_lines = page_text.split("\n")
        words = len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", page_text))
        footer = None
        footer_matches = PAGE_FOOTER_RE.findall(page_text)
        if footer_matches:
            footer = footer_matches[-1]
        heading = ""
        for ln in p_lines:
            if PAGE_HEADING_RE.match(ln):
                heading = collapse_ws(ln)[:80]
                break
        float_caption = ""
        for ln in p_lines:
            if FLOAT_CAPTION_RE.match(ln):
                float_caption = collapse_ws(ln)[:90]
                break
        is_refs_heading = bool(re.match(r"^\s*References\b", page_text, re.M)) or \
            any(re.match(r"^\s*References\s*$", ln) for ln in p_lines)
        if is_refs_heading:
            in_refs = True
        flags = []
        if footer:
            fx, fy = int(footer[0]), int(footer[1])
            if fx != idx:
                flags.append("footer_mismatch")
                stats["footer_mismatches"].append({
                    "page": idx, "footer_page": fx, "footer_total": fy})
                rep.add(
                    "page_footer_mismatch", "log_pdf", "high", None,
                    "Physical page %d shows printed footer 'Page %d of %d'" % (idx, fx, fy),
                    "Printed page numbers must match the physical page index.",
                )
            if fy != total_pages:
                flags.append("total_mismatch")
                stats["footer_mismatches"].append({
                    "page": idx, "footer_page": fx, "footer_total": fy})
                rep.add(
                    "page_total_mismatch", "log_pdf", "high", None,
                    "Footer reports 'of %d' but PDF has %d pages (page %d)" % (
                        fy, total_pages, idx),
                    "Check for a stale PDF or a hard-coded page total.",
                )
        near_blank = bool(words < 200 and not heading and not in_refs)
        if near_blank:
            flags.append("near_blank")
            stats["near_blank_pages"].append(idx)
            detail = "words=%d, section heading=%s" % (words, "none")
            if float_caption:
                detail += ", float caption: %s" % float_caption
            rep.add(
                "near_blank_page", "log_pdf", "medium", None,
                "Physical page %d is near-blank/float-only (%d words, no section heading)" % (
                    idx, words),
                detail + ". Check float placement (\\dblfloatpagefraction / [tbp]).",
                snippet=float_caption,
            )
        pages.append({
            "page": idx,
            "words": words,
            "heading": heading,
            "footer": ("Page %d of %d" % (int(footer[0]), int(footer[1]))) if footer else "",
            "float_caption": float_caption,
            "flags": flags,
        })

    stats["pages"] = pages
    stats["total_pages"] = total_pages
    if total_pages and not any(p["footer"] for p in pages):
        rep.add("no_page_footers", "log_pdf", "info", None,
                "No 'Page X of Y' footers found in PDF text",
                "Footer/physical page consistency could not be verified.")
    rep.add(
        "pdf_pages_summary", "log_pdf", "info", None,
        "PDF: %d pages, %s, %d words total; %d near-blank page(s)" % (
            total_pages, stats["size_human"],
            sum(p["words"] for p in pages), len(stats["near_blank_pages"])),
        ("Near-blank page(s): " + ", ".join(str(x) for x in stats["near_blank_pages"]))
        if stats["near_blank_pages"] else "No near-blank/float-only pages detected.",
    )
    return stats


# ---------------------------------------------------------------------------
# Markdown rendering
# ---------------------------------------------------------------------------

def md_cell(value):
    if value is None:
        return ""
    s = str(value)
    s = s.replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s.replace("|", "\\|")


def md_code(value, max_len=120):
    if value is None:
        return ""
    s = str(value).replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[: max(0, max_len - 3)] + "..."
    s = s.replace("`", "'").replace("|", "\\|")
    return ("`" + s + "`") if s else ""


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(out)


def _line_text(line):
    return str(line) if line is not None else "-"


def _finding_line_text(f, main_file):
    ln = f.get("line")
    base = str(ln) if ln is not None else "-"
    sf = f.get("source_file")
    if sf and main_file and sf != main_file:
        base += " (%s:%s)" % (sf, f.get("source_line"))
    return base


def render_markdown(result):
    out = []
    add = out.append
    tex_name = os.path.basename(result.get("tex_path") or "manuscript.tex")
    inputs = result.get("inputs", {})
    summary = result.get("summary", {})
    strict = result.get("strict", {})
    expanded_files = summary.get("expanded_files") or [tex_name]
    main_file = expanded_files[0] if expanded_files else tex_name
    add("# LaTeX Hygiene Report: `%s`" % tex_name)
    add("")
    add("- **Source:** `%s`" % result.get("tex_path"))
    add("- **Mode:** `%s`" % (result.get("mode") or summary.get("mode") or "draft"))
    add("- **Expanded inputs:** %s" % ", ".join("`%s`" % f for f in expanded_files))
    add("- **Bibliography:** `%s` (%s)" % (
        inputs.get("bib") or "not found",
        inputs.get("bib_source") or "none"))
    add("- **Build log:** `%s`" % (inputs.get("log") or "not found"))
    add("- **BibTeX log:** `%s`" % (inputs.get("blg") or "not found"))
    add("- **PDF:** `%s`" % (inputs.get("pdf") or "not found"))
    add("- **Tool:** check_tex_hygiene.py v%s" % result.get("version"))
    if strict.get("enabled"):
        add("- **Strict mode:** **%s** (%d critical/high finding(s))" % (
            "PASS" if strict.get("passed") else "FAIL",
            len(strict.get("failures", []))))
    else:
        add("- **Strict result:** %s (%d critical/high finding(s))" % (
            "PASS" if strict.get("passed") else "FAIL",
            len(strict.get("failures", []))))
    add("")

    add("## 1. Summary KPI")
    add("")
    labels = summary.get("labels", {})
    cites = summary.get("citations", {})
    chars = summary.get("characters", {})
    floats = summary.get("floats", {})
    log = summary.get("log", {})
    pdf = summary.get("pdf", {})
    blg = summary.get("blg", {})
    ph = summary.get("placeholders", {})
    ph_counts = ph.get("counts", {})
    by_sev = summary.get("by_severity", {})
    page_mm = pdf.get("page_size_mm")
    page_desc = "?"
    if isinstance(page_mm, dict):
        page_desc = "%.1f x %.1f mm" % (page_mm.get("width", 0.0), page_mm.get("height", 0.0))
    rows = [
        ["Source lines (expanded / original)",
         "%d / %s" % (summary.get("tex_lines", 0), summary.get("source_lines", "?"))],
        ["Expanded \\input/\\include files",
         "%d file(s): %s" % (len(expanded_files), ", ".join(expanded_files))],
        ["Mode / draft placeholders",
         "%s; total %d (\\datareq %d, \\figplaceholder %d, [PLACEHOLDER:] %d)" % (
             summary.get("mode", result.get("mode", "draft")),
             ph_counts.get("total", 0), ph_counts.get("datareq", 0),
             ph_counts.get("figplaceholder", 0), ph_counts.get("bracket_placeholder", 0))],
        ["Findings",
         "%d total: Critical %d | High %d | Medium %d | Low %d | Info %d" % (
             summary.get("findings_total", 0), by_sev.get("critical", 0),
             by_sev.get("high", 0), by_sev.get("medium", 0),
             by_sev.get("low", 0), by_sev.get("info", 0))],
        ["\\label / \\ref",
         "%d labels (%d unique), %d refs (%d unique); %d undefined, %d unused" % (
             labels.get("label_count", 0), labels.get("unique_labels", 0),
             labels.get("ref_commands", 0), labels.get("unique_ref_keys", 0),
             labels.get("undefined_refs", 0), labels.get("unused_labels", 0))],
        ["Citations / BibTeX",
         "%d unique cite keys, %d undefined; bib entries %d (%d unused, %d duplicate keys)" % (
             cites.get("unique_cite_keys", 0), len(cites.get("undefined_cite_keys", [])),
             cites.get("bib_entries", 0), len(cites.get("unused_bib_keys", [])),
             cites.get("duplicate_bib_keys", 0))],
        ["CJK / editing comments",
         "%d CJK chars (%d comment lines, %d active lines); %d editing-comment lines" % (
             chars.get("cjk_total_chars", 0), len(chars.get("cjk_comment_lines", [])),
             len(chars.get("cjk_active_lines", [])),
             len(chars.get("editing_comment_lines", [])))],
        ["Non-ASCII active / null bytes",
         "%d char(s) on %d line(s) / %d null byte(s)" % (
             chars.get("non_ascii_active_count", 0),
             len(chars.get("non_ascii_active_lines", [])),
             chars.get("null_bytes", 0))],
        ["Graphics",
         "%d resolved, %d missing; figures %d, tables %d" % (
             len(floats.get("graphics", [])), len(floats.get("missing_graphics", [])),
             floats.get("figure_count", 0), floats.get("table_count", 0))],
        ["\\dblfloatpagefraction",
         ("%g" % floats["dblfloatpagefraction"])
         if floats.get("dblfloatpagefraction") is not None else "not set"],
        ["Active highlights",
         "line %s" % floats.get("active_highlights_line")
         if floats.get("active_highlights_line") else "none (OK)"],
        ["Build log",
         "%s; errors %d, undefined refs %d, undefined cites %d, overfull hbox>20pt %d; "
         "hyperref empty anchor %d, duplicate destination %d" % (
             "present" if log.get("present") else "missing",
             len(log.get("tex_errors", [])), len(log.get("undefined_references", [])),
             len(log.get("undefined_citations", [])),
             len(log.get("overfull_hbox_big", [])),
             log.get("hyperref_empty_anchor_count", 0),
             log.get("hyperref_duplicate_destination_count", 0))],
        ["BibTeX .blg",
         "%s; %d warning(s) (%s)" % (
             "present" if blg.get("present") else "missing",
             blg.get("warning_count", 0),
             ", ".join("%s x%d" % (k, v) for k, v in (blg.get("by_type") or {}).items()) or "none")],
        ["PDF",
         "%s; %s pages; page size %s; footer mismatches %d, near-blank pages %d" % (
             "present" if pdf.get("present") else "missing",
             pdf.get("total_pages") if pdf.get("total_pages") is not None else "?",
             page_desc,
             len([m for m in pdf.get("footer_mismatches", [])
                  if m.get("page")]),
             len(pdf.get("near_blank_pages", [])))],
        ["Strict gate",
         ("**FAIL**" if strict.get("failures") else "**PASS**") +
         " (%d critical/high finding(s))" % len(strict.get("failures", []))],
    ]
    add(md_table(["Metric", "Value"], [[md_cell(a), md_cell(b)] for a, b in rows]))
    add("")

    findings = result.get("findings", [])
    add("## 2. Findings")
    add("")
    if not findings:
        add("_No hygiene findings._")
        add("")
    else:
        frows = []
        for i, f in enumerate(findings, 1):
            frows.append([
                str(i), _finding_line_text(f, main_file),
                "**%s**" % SEVERITY_LABEL.get(f.get("severity"), f.get("severity")),
                md_cell(GROUP_LABEL.get(f.get("group"), f.get("group"))),
                md_code(f.get("id"), 40),
                md_cell(f.get("message")),
                md_cell(f.get("detail")),
                md_code(f.get("snippet"), 80),
            ])
        add(md_table(["#", "Tex line", "Severity", "Group", "ID", "Message", "Detail", "Snippet"],
                     frows))
        add("")
    if strict.get("failures"):
        add("### Strict Failures (critical/high)")
        add("")
        for i, f in enumerate(strict["failures"], 1):
            add("%d. **%s** [%s] line %s: %s -- %s" % (
                i, SEVERITY_LABEL.get(f["severity"], f["severity"]),
                GROUP_LABEL.get(f["group"], f["group"]),
                _finding_line_text(f, main_file),
                f.get("message"), f.get("detail")))
        add("")

    add("## 3. Labels & References")
    add("")
    add("- Labels: **%d** (unique %d, duplicates %d); reference commands: **%d** "
        "(unique keys %d); undefined references: **%d**; unused labels: **%d**." % (
            labels.get("label_count", 0), labels.get("unique_labels", 0),
            labels.get("duplicate_labels", 0), labels.get("ref_commands", 0),
            labels.get("unique_ref_keys", 0), labels.get("undefined_refs", 0),
            labels.get("unused_labels", 0)))
    add("")
    if labels.get("unused_label_keys"):
        urows = []
        for grp, keys in labels.get("unused_label_keys", {}).items():
            urows.append([md_cell(grp), str(len(keys)),
                          md_code(", ".join(keys[:15]) + (" ..." if len(keys) > 15 else ""), 160)])
        add("**Unused labels by prefix group:**")
        add("")
        add(md_table(["Prefix group", "Count", "Labels"], urows))
        add("")
    if labels.get("undefined_ref_keys"):
        add("**Undefined reference keys:** " + md_code(", ".join(labels["undefined_ref_keys"]), 300))
        add("")

    add("## 4. Citations & BibTeX")
    add("")
    add("- Unique cited keys: **%d**; undefined: **%d**; bib entries: **%d** (unique %d, "
        "duplicate keys %d); unused bib entries: **%d**." % (
            cites.get("unique_cite_keys", 0), len(cites.get("undefined_cite_keys", [])),
            cites.get("bib_entries", 0), cites.get("bib_unique_keys", 0),
            cites.get("duplicate_bib_keys", 0), len(cites.get("unused_bib_keys", []))))
    if cites.get("undefined_cite_keys"):
        add("- Undefined cite keys: " + md_code(", ".join(cites["undefined_cite_keys"]), 300))
    if cites.get("unused_bib_keys"):
        keys = cites["unused_bib_keys"]
        add("- Unused bib keys: " + md_code(", ".join(keys[:40]) +
                                           (" ..." if len(keys) > 40 else ""), 400))
    add("")

    add("## 5. Graphics Inventory")
    add("")
    graphics = floats.get("graphics", [])
    if graphics:
        grows = []
        for g in graphics:
            grows.append([
                _line_text(g["line"]),
                md_code(g["name"], 50),
                g["size_human"],
                ("%d x %d" % (g["width"], g["height"])) if g.get("width") else "-",
            ])
        add(md_table(["Line", "File", "Size", "Pixels"], grows))
    else:
        add("_No \\includegraphics found._")
    if floats.get("missing_graphics"):
        add("")
        add("Missing: " + ", ".join("`%s` (L%d)" % (m["name"], m["line"])
                                   for m in floats["missing_graphics"]))
    add("")

    add("## 6. Build Log Summary")
    add("")
    if log.get("present"):
        add("- TeX errors: %d; undefined refs: %d; undefined cites: %d; multiply defined: %d; "
            "Float too large: %d; No positions: %d." % (
                len(log.get("tex_errors", [])), len(log.get("undefined_references", [])),
                len(log.get("undefined_citations", [])), len(log.get("multiply_defined", [])),
                len(log.get("float_too_large", [])), len(log.get("no_float_positions", []))))
        add("- Overfull \\hbox: %d total, %d above 20pt; Overfull \\vbox > 20pt: %d." % (
            log.get("overfull_hbox_total", 0), len(log.get("overfull_hbox_big", [])),
            len(log.get("overfull_vbox_big", []))))
        add("- hyperref: %d 'Empty anchor' warning(s); %d duplicate PDF destination "
            "warning(s) ('destination with the same identifier')." % (
                log.get("hyperref_empty_anchor_count", len(log.get("hyperref_empty_anchors", []))),
                log.get("hyperref_duplicate_destination_count",
                        len(log.get("hyperref_duplicate_destinations", [])))))
        if log.get("hyperref_duplicate_destinations"):
            names = []
            for x in log["hyperref_duplicate_destinations"]:
                nm = x.get("name") or x.get("text") or ""
                if nm and nm not in names:
                    names.append(nm)
            add("- Duplicate destinations: " + "; ".join(md_code(n, 70) for n in names[:12]))
        if log.get("overfull_hbox_big"):
            add("- Overfull \\hbox > 20pt: " + "; ".join(
                "%.1fpt%s" % (x["pt"], (" at line %d" % x["line"]) if x.get("line") else "")
                for x in sorted(log["overfull_hbox_big"], key=lambda x: -x["pt"])[:15]))
        if log.get("output_pages") is not None:
            add("- Output written: %s pages, %s." % (
                log["output_pages"], human_bytes(log.get("output_bytes") or 0)))
    else:
        add("_Build log not available._")
    add("")
    if blg.get("present"):
        add("**BibTeX log (.blg):** `%s` — %d warning(s) (medium %d, low %d)%s" % (
            blg.get("path") or inputs.get("blg"),
            blg.get("warning_count", 0), blg.get("medium_count", 0), blg.get("low_count", 0),
            (": " + ", ".join("%s x%d" % (k, v) for k, v in (blg.get("by_type") or {}).items()))
            if blg.get("by_type") else ""))
        add("")
        bw = blg.get("warnings", [])
        if bw:
            brows = []
            for w in bw[:60]:
                brows.append([
                    str(w["line"]), md_cell(w["severity"]), md_code(w["type"], 30),
                    md_code(w["key"] or "-", 30), md_cell(w["message"]),
                ])
            add(md_table(["blg line", "Severity", "Type", "Key", "Warning"], brows))
            if len(bw) > 60:
                add("")
                add("_Showing first 60 of %d .blg warnings._" % len(bw))
            add("")
    else:
        add("_BibTeX .blg log not available._")
        add("")

    add("## 7. PDF Page Scan")
    add("")
    if pdf.get("page_size_mm"):
        pmm = pdf["page_size_mm"]
        ppt = pdf.get("page_size_pt") or {}
        add("- **Physical page size:** **%.1f x %.1f mm** (%.1f x %.1f pt; source: %s%s)" % (
            pmm.get("width", 0.0), pmm.get("height", 0.0),
            ppt.get("width", 0.0), ppt.get("height", 0.0),
            pdf.get("page_size_source") or "?",
            (", pdfinfo label: %s" % pdf.get("page_size_label"))
            if pdf.get("page_size_label") else ""))
        dev = pdf.get("a4_deviation_mm")
        if dev:
            add("- A4 reference 210 x 297 mm: deviation %.1f mm (width) / %.1f mm (height)" % (
                dev.get("width", 0.0), dev.get("height", 0.0)))
        if pdf.get("a4paper_declared"):
            info = pdf.get("a4paper_declared_info") or {}
            add("- `a4paper` requested: yes (%s line %s)" % (
                info.get("file") or "source", info.get("origin_line") or "?"))
        else:
            add("- `a4paper` requested: no")
        add("")
    else:
        add("- Physical page size: not measured (PDF missing or pdfinfo/MediaBox unavailable)")
        add("")
    pages = result.get("pdf_pages") or pdf.get("pages", [])
    if pdf.get("present") and pages:
        prows = []
        for p in pages:
            prows.append([
                str(p["page"]), str(p["words"]),
                md_code(p["heading"], 45) if p["heading"] else "-",
                md_code(p["footer"], 20) if p["footer"] else "-",
                md_code(p["float_caption"], 45) if p["float_caption"] else "-",
                md_cell(", ".join(p["flags"])) if p["flags"] else "ok",
            ])
        add(md_table(["Page", "Words", "Section heading", "Printed footer",
                      "Float caption", "Flags"], prows))
        add("")
    elif pdf.get("present"):
        add("_PDF present (%s) but page text was not extracted (pdfinfo/pdftotext unavailable or failed)._" %
            pdf.get("size_human"))
        add("")
    else:
        add("_PDF not available._")
        add("")

    # ------------------------------------------------------------------ 8
    add("## 8. Draft Placeholders")
    add("")
    ph_mode = result.get("mode") or summary.get("mode") or "draft"
    add("Mode: **%s** — %s" % (
        ph_mode,
        "placeholders are `high` findings that block `--strict`."
        if ph_mode == "submit" else
        "placeholders are `info` only (inventory); they never fail `--strict`."))
    add("")
    add("| Token | Count |")
    add("|---|---:|")
    for label, key in (("`\\datareq{...}{...}`", "datareq"), ("`\\figplaceholder{...}`", "figplaceholder"),
                       ("`[PLACEHOLDER: ...]`", "bracket_placeholder"), ("**Total**", "total")):
        add("| %s | %d |" % (label, ph_counts.get(key, 0)))
    add("")
    for title, key in (("\\datareq", "datareq"), ("\\figplaceholder", "figplaceholder"),
                       ("[PLACEHOLDER:]", "bracket_placeholder")):
        items = ph.get(key, [])
        if items:
            add("**%s (%d):**" % (title, len(items)))
            add("")
            add(md_table(["Line", "Snippet"],
                         [[_line_text(x.get("line")), md_code(x.get("snippet"), 100)] for x in items[:40]]))
            if len(items) > 40:
                add("")
                add("_Showing first 40 of %d._" % len(items))
            add("")
    if ph_counts.get("total", 0) == 0:
        add("_No draft placeholders found._")
        add("")

    # ------------------------------------------------------------------ 9
    add("## 9. Method Notes")
    add("")
    notes = result.get("method_notes", {})
    for key in ("labels", "citations", "characters", "typography", "floats", "expansion",
                "placeholders", "blg", "log", "pdf", "strict"):
        if key in notes:
            add("- **%s:** %s" % (key, notes[key]))
    add("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Output & CLI
# ---------------------------------------------------------------------------

def write_text_file(path, text):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def emit_outputs(md_text, json_text, fmt, out_path):
    if out_path:
        if fmt == "md":
            write_text_file(out_path, md_text)
        elif fmt == "json":
            write_text_file(out_path, json_text)
        else:
            base = out_path
            low = base.lower()
            for ext in (".markdown", ".json", ".md", ".txt"):
                if low.endswith(ext):
                    base = base[:-len(ext)]
                    break
            write_text_file(base + ".md", md_text)
            write_text_file(base + ".json", json_text)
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


def autodetect_bib(clean_text, tex_dir):
    names = []
    for m in BIBLIOGRAPHY_RE.finditer(clean_text):
        for n in m.group(1).split(","):
            n = n.strip()
            if n:
                names.append(n)
    for m in ADDBIBRESOURCE_RE.finditer(clean_text):
        n = m.group(1).strip()
        if n:
            names.append(n)
    cands = []
    for n in names:
        n2 = n if n.lower().endswith(".bib") else n + ".bib"
        p = n2 if os.path.isabs(n2) else os.path.join(tex_dir, n2)
        cands.append(p)
    for p in cands:
        if os.path.isfile(p):
            return p, "auto"
    try:
        bibs = [os.path.join(tex_dir, f) for f in sorted(os.listdir(tex_dir))
                if f.lower().endswith(".bib") and
                os.path.isfile(os.path.join(tex_dir, f))]
        if len(bibs) == 1:
            return bibs[0], "auto"
    except Exception:
        pass
    if cands:
        return cands[0], "auto-missing"
    return None, None


def analyze(tex_path, bib_arg, log_arg, pdf_arg, mode="draft", blg_arg=None):
    if mode not in ("draft", "submit"):
        raise ValueError("mode must be 'draft' or 'submit' (got %r)" % (mode,))
    exp = expand_inputs(tex_path)
    lines = exp["lines"]
    origins = exp["origins"]
    expanded_files = exp["expanded_files"]
    tex_dir = os.path.dirname(os.path.abspath(tex_path))
    stem = os.path.splitext(os.path.basename(tex_path))[0]
    raw_text = "\n".join(lines)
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
    ct = "\n".join(clean_lines)

    def line_of(offset):
        return offset_to_line(line_starts, offset)

    doc_start_line = 1
    m_doc = re.search(r"\\begin\s*\{document\}", ct)
    if m_doc:
        doc_start_line = line_of(m_doc.start())

    rep = Findings()

    # ---- Input expansion diagnostics (missing files, cycles) --------------
    for miss in exp["missing"]:
        rep.add(
            "missing_input", "inputs", "medium", None,
            "\\input/\\include target not found: %s" % miss["target"],
            "%s at %s line %d (searched relative to the including file and the main .tex "
            "directory; .tex extension optional)." % (
                miss["command"], miss["file"], miss["line"]),
        )
    for cyc in exp["cycles"]:
        rep.add(
            "input_cycle", "inputs", "medium", None,
            "Cyclic \\input/\\include ignored: %s -> %s" % (cyc["file"], cyc["target"]),
            "Cycle detected at %s line %d; the repeated inclusion was skipped to keep "
            "the expansion finite." % (cyc["file"], cyc["line"]),
        )

    # Inputs: bib / log / pdf / blg
    inputs = {"bib": None, "bib_source": None, "log": None, "log_source": None,
              "pdf": None, "pdf_source": None, "blg": None, "blg_source": None}
    if bib_arg:
        bib_path = bib_arg
        bib_source = "cli"
    else:
        bib_path, bib_source = autodetect_bib(ct, tex_dir)
    inputs["bib"] = bib_path
    inputs["bib_source"] = bib_source
    bib_declared = bool(BIBLIOGRAPHY_RE.search(ct) or ADDBIBRESOURCE_RE.search(ct))
    if bib_path and not os.path.isfile(bib_path):
        if bib_source in ("cli", "auto-missing") or bib_declared:
            rep.add(
                "bib_missing", "citations_bib", "high", None,
                "Bibliography file not found: %s" % bib_path,
                "Declared via \\bibliography/\\addbibresource." if bib_declared
                else "Supplied with --bib.",
            )
    elif not bib_path:
        rep.add(
            "bib_not_detected", "citations_bib", "info", None,
            "No bibliography file detected",
            "No \\bibliography{...}/\\addbibresource{...} and no unique *.bib next to the .tex; "
            "citation/bib checks skipped.",
        )

    if log_arg:
        log_path, log_source = log_arg, "cli"
    else:
        p = os.path.join(tex_dir, stem + ".log")
        log_path, log_source = p, "auto"
    inputs["log"] = log_path
    inputs["log_source"] = log_source

    if pdf_arg:
        pdf_path, pdf_source = pdf_arg, "cli"
    else:
        p = os.path.join(tex_dir, stem + ".pdf")
        pdf_path, pdf_source = p, "auto"
    inputs["pdf"] = pdf_path
    inputs["pdf_source"] = pdf_source

    if blg_arg:
        blg_path, blg_source = blg_arg, "cli"
    else:
        p = os.path.join(tex_dir, stem + ".blg")
        blg_path, blg_source = p, "auto"
    inputs["blg"] = blg_path
    inputs["blg_source"] = blg_source

    # a4paper request in \documentclass[...]/geometry/\usepackage[...]
    a4_info = None
    m_a4 = A4PAPER_RE.search(ct)
    if m_a4:
        ln_a4 = line_of(m_a4.start())
        origin_a4 = origins[ln_a4 - 1] if 0 < ln_a4 <= len(origins) else ("?", 0)
        a4_info = {
            "line": ln_a4,
            "file": origin_a4[0],
            "origin_line": origin_a4[1],
            "match": truncate(m_a4.group(0), 90),
        }

    extra_dirs = []
    for rel in expanded_files[1:]:
        d = os.path.dirname(os.path.abspath(os.path.join(tex_dir, rel)))
        if d and d not in extra_dirs:
            extra_dirs.append(d)

    label_stats = check_labels_and_refs(ct, line_of, rep)
    cite_stats = check_citations_and_bib(ct, line_of, bib_path, rep)
    char_stats = check_character_hygiene(raw_text, lines, clean_lines, comments, rep)
    typo_stats = check_typography(raw_text, ct, lines, clean_lines, doc_start_line,
                                  line_of, rep)
    notation_stats = check_notation_consistency(ct, line_of, rep)
    float_stats = check_graphics_and_floats(ct, tex_dir, line_of, rep,
                                            extra_dirs=extra_dirs)
    placeholder_stats = check_placeholders(ct, line_of, mode, rep)
    blg_stats = check_blg(blg_path, blg_arg is not None, rep)
    log_stats = check_log(log_path, log_arg is not None, rep)
    pdf_stats = check_pdf(pdf_path, pdf_arg is not None, log_stats, rep, a4_info=a4_info)

    findings = rep.sorted()
    main_rel = expanded_files[0] if expanded_files else os.path.basename(tex_path)
    for f in findings:
        ln = f.get("line")
        f["source_file"] = None
        f["source_line"] = None
        if ln is not None and 1 <= ln <= len(origins):
            src_file, src_line = origins[ln - 1]
            f["source_file"] = src_file
            f["source_line"] = src_line
    by_severity = OrderedDict((k, 0) for k in ("critical", "high", "medium", "low", "info"))
    by_group = OrderedDict((g, 0) for g in GROUP_ORDER)
    for f in findings:
        by_severity[f["severity"]] = by_severity.get(f["severity"], 0) + 1
        by_group[f["group"]] = by_group.get(f["group"], 0) + 1
    strict_failures = [f for f in findings if f["severity"] in ("critical", "high")]

    result = {
        "tool": "check_tex_hygiene",
        "version": VERSION,
        "mode": mode,
        "tex_path": os.path.abspath(tex_path),
        "inputs": inputs,
        "summary": {
            "mode": mode,
            "tex_lines": len(lines),
            "source_lines": exp["files"][0]["source_lines"] if exp["files"] else len(lines),
            "expanded_files": expanded_files,
            "expansion": {
                "input_commands": exp["input_commands"],
                "files": exp["files"],
                "cycles": exp["cycles"],
                "missing": exp["missing"],
            },
            "findings_total": len(findings),
            "by_severity": by_severity,
            "by_group": by_group,
            "placeholders": {
                "mode": placeholder_stats["mode"],
                "counts": placeholder_stats["counts"],
                "datareq": placeholder_stats["datareq"],
                "figplaceholder": placeholder_stats["figplaceholder"],
                "bracket_placeholder": placeholder_stats["bracket_placeholder"],
            },
            "blg": {
                "present": blg_stats["present"],
                "path": blg_stats["path"],
                "warning_count": blg_stats["warning_count"],
                "medium_count": blg_stats["medium_count"],
                "low_count": blg_stats["low_count"],
                "by_type": blg_stats["by_type"],
                "warnings": blg_stats["warnings"],
            },
            "labels": {
                "label_count": label_stats["label_count"],
                "unique_labels": label_stats["unique_labels"],
                "duplicate_labels": label_stats["duplicate_labels"],
                "ref_commands": label_stats["ref_commands"],
                "unique_ref_keys": label_stats["unique_ref_keys"],
                "undefined_refs": label_stats["undefined_refs"],
                "unused_labels": label_stats["unused_labels"],
                "unused_by_group": label_stats["unused_by_group"],
                "unused_label_keys": label_stats["unused_label_keys"],
                "undefined_ref_keys": label_stats["undefined_ref_keys"],
            },
            "citations": {
                "cite_commands": cite_stats["cite_commands"],
                "cite_keys_total": cite_stats["cite_keys_total"],
                "unique_cite_keys": cite_stats["unique_cite_keys"],
                "bib_present": cite_stats["bib_present"],
                "bib_entries": cite_stats["bib_entries"],
                "bib_unique_keys": cite_stats["bib_unique_keys"],
                "duplicate_bib_keys": cite_stats["duplicate_bib_keys"],
                "undefined_cite_keys": cite_stats["undefined_cite_keys"],
                "unused_bib_keys": cite_stats["unused_bib_keys"],
            },
            "characters": {
                "comment_lines": char_stats["comment_lines"],
                "cjk_total_chars": char_stats["cjk_total_chars"],
                "cjk_comment_lines": char_stats["cjk_comment_lines"],
                "cjk_active_lines": char_stats["cjk_active_lines"],
                "editing_comment_lines": char_stats["editing_comment_lines"],
                "non_ascii_active_count": char_stats["non_ascii_active_count"],
                "non_ascii_active_lines": char_stats["non_ascii_active_lines"],
                "null_bytes": char_stats["null_bytes"],
            },
            "floats": {
                "graphics": float_stats["graphics"],
                "missing_graphics": float_stats["missing_graphics"],
                "dblfloatpagefraction": float_stats["dblfloatpagefraction"],
                "dblfloatpagefraction_line": float_stats["dblfloatpagefraction_line"],
                "active_highlights_line": float_stats["active_highlights_line"],
                "float_missing_position": float_stats["float_missing_position"],
                "conclusions_line": float_stats["conclusions_line"],
                "figure_star_after_conclusions": float_stats["figure_star_after_conclusions"],
                "float_order_violations": float_stats["float_order_violations"],
                "unreferenced_float_labels": float_stats["unreferenced_float_labels"],
                "figure_count": float_stats["figure_count"],
                "table_count": float_stats["table_count"],
            },
            "log": {
                "present": log_stats["present"],
                "tex_errors": log_stats["tex_errors"],
                "undefined_references": log_stats["undefined_references"],
                "undefined_citations": log_stats["undefined_citations"],
                "undefined_summary_lines": log_stats.get("undefined_summary_lines", []),
                "multiply_defined": log_stats["multiply_defined"],
                "float_too_large": log_stats["float_too_large"],
                "no_float_positions": log_stats["no_float_positions"],
                "overfull_hbox_total": log_stats["overfull_hbox_total"],
                "overfull_hbox_big": log_stats["overfull_hbox_big"],
                "overfull_vbox_big": log_stats["overfull_vbox_big"],
                "hyperref_empty_anchors": log_stats["hyperref_empty_anchors"],
                "hyperref_duplicate_destinations": log_stats["hyperref_duplicate_destinations"],
                "hyperref_empty_anchor_count": len(log_stats["hyperref_empty_anchors"]),
                "hyperref_duplicate_destination_count": len(log_stats["hyperref_duplicate_destinations"]),
                "output_pages": log_stats["output_pages"],
                "output_bytes": log_stats["output_bytes"],
                "output_file": log_stats["output_file"],
            },
            "pdf": {
                "present": pdf_stats["present"],
                "size_bytes": pdf_stats.get("size_bytes"),
                "size_human": pdf_stats.get("size_human"),
                "page_count_pdfinfo": pdf_stats.get("page_count_pdfinfo"),
                "page_size_pt": pdf_stats.get("page_size_pt"),
                "page_size_mm": pdf_stats.get("page_size_mm"),
                "page_size_label": pdf_stats.get("page_size_label"),
                "page_size_source": pdf_stats.get("page_size_source"),
                "a4paper_declared": pdf_stats.get("a4paper_declared", False),
                "a4paper_declared_info": a4_info,
                "a4_deviation_mm": pdf_stats.get("a4_deviation_mm"),
                "total_pages": pdf_stats.get("total_pages"),
                "footer_mismatches": pdf_stats.get("footer_mismatches", []),
                "near_blank_pages": pdf_stats.get("near_blank_pages", []),
                "text_checked": pdf_stats.get("text_checked", False),
            },
        },
        "typography": {
            "caption_comma_hits": typo_stats["caption_comma_hits"],
            "missing_space_before_cite": typo_stats["missing_space_before_cite"],
            "italic_unit_hits": typo_stats["italic_unit_hits"],
            "mathrm_spacing_hits": typo_stats["mathrm_spacing_hits"],
            "double_spaces": typo_stats["double_spaces"],
            "stray_punctuation": typo_stats["stray_punctuation"],
            "display_equations_total": typo_stats["display_equations_total"],
            "display_equations_unpunctuated": typo_stats["display_equations_unpunctuated"],
        },
        "notation": {
            "unit_formats": notation_stats["unit_formats"],
            "time_subscripts": notation_stats["time_subscripts"],
        },
        "non_ascii_samples": char_stats["non_ascii_active_samples"],
        "pdf_pages": pdf_stats.get("pages", []),
        "findings": findings,
        "strict": {
            "enabled": None,  # filled by CLI
            "passed": len(strict_failures) == 0,
            "failures": [
                {"id": f["id"], "group": f["group"], "severity": f["severity"],
                 "line": f["line"], "message": f["message"], "detail": f["detail"],
                 "source_file": f.get("source_file"), "source_line": f.get("source_line")}
                for f in strict_failures
            ],
        },
        "method_notes": {
            "labels": "\\label definitions and \\ref/\\eqref/\\autoref/\\cref/\\Cref/"
                      "\\pageref/\\nameref/\\vref/\\cpageref/\\labelcref/\\subref uses are "
                      "extracted from comment-stripped source; unused labels are grouped by "
                      "prefix (eq:, tab:, fig:, sec:, thm_lem, ...).",
            "citations": "All \\cite* / \\nocite keys are compared with keys parsed from the "
                         ".bib file; @comment/@string/@preamble blocks are ignored; duplicate "
                         "bib keys are flagged.",
            "characters": "CJK = CJK ideographs, kana, hangul and full-width forms; comment "
                          "text is inspected separately from active (non-comment) source; "
                          "editing markers are searched in comments; non-ASCII is searched in "
                          "non-comment lines.",
            "typography": "Caption comma typos only inspect \\caption/\\subcaption content; "
                          "unit checks inspect math spans (italic unit tokens and \\mathrm "
                          "units not separated by '~' or '\\,'); equation punctuation is an "
                          "informational heuristic.",
            "notation": "Torque/angular-momentum unit variants (\\mathrm{N\\cdot m}, "
                        "\\mathrm{N\\,m}, N·m, N.m, Nm, N m and the N·m·s family) are "
                        "counted in comment-stripped active prose and tables; two or more "
                        "coexisting styles raise a low mixed_unit_formats finding. Active "
                        "math is also scanned for dual time subscripts (\\sigma_t with "
                        "\\sigma_k, or e_t with e_k), raising an info mixed_time_subscripts "
                        "reminder about figure/text symbol parity.",
            "floats": "Graphics are resolved under the .tex directory, figs/ and figures/; "
                      "PNG dimensions come from IHDR, JPEG from SOF markers; cas-dc "
                      "\\dblfloatpagefraction must be >= 0.9; active highlights and "
                      "figure* after Conclusions are flagged.",
            "log": "Parses the LaTeX .log for '!' errors, undefined references/citations, "
                   "multiply-defined labels, Float too large, No positions in optional "
                   "float specifier, Overfull \\hbox > 20pt, hyperref 'Empty anchor' and "
                   "'destination with the same identifier' warnings, and Output written.",
            "pdf": "Uses pdfinfo/pdftotext when available on PATH (raw /MediaBox fallback for "
                   "page size): converts the physical 'Page size: W x H pts' to mm "
                   "(summary.pdf.page_size_mm), flags an a4paper request when the measured "
                   "size deviates > 5 mm from A4 (210 x 297 mm; cas-dc outputs 210 x 280 mm), "
                   "compares physical page count with the log and printed 'Page X of Y' "
                   "footers, and flags pages with < 200 words and no section heading "
                   "(float-only/near-blank).",
            "expansion": "Recursive \\input/\\include expansion is comment-safe (commands in "
                         "% comments are ignored), cycle-safe (a repeated file on the current "
                         "stack is skipped), and handles omitted .tex extensions and "
                         "sub-directories. Expansions are inlined for all checks; findings on "
                         "expanded lines carry source_file/source_line. Expanded files are "
                         "listed in summary.expanded_files.",
            "placeholders": "\\datareq{...}{...}, \\figplaceholder{...} and [PLACEHOLDER: ...] "
                            "tokens are counted from comment-stripped expanded source. --mode "
                            "draft (default) reports them as info in the Draft Placeholders "
                            "inventory (never fails --strict); --mode submit turns any "
                            "remaining token into a high finding that blocks --strict.",
            "blg": "Auto-detects sibling <stem>.blg (or --blg PATH) and parses BibTeX "
                   "'Warning--...' lines (e.g. empty pages/publisher/journal, missing entries, "
                   "repeated entries): missing/repeated entries are medium, empty-field "
                   "warnings are low.",
            "strict": "Strict mode exits 1 when any critical or high finding is present "
                      "(including submit-mode placeholders).",
        },
    }
    return result


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="check_tex_hygiene.py",
        description="Check a LaTeX manuscript for label/ref/citation hygiene, character "
                    "and comment residue, typography/caption glitches, float traps, "
                    "draft placeholders, and build-log/PDF health (Python 3.7+). "
                    "\\input/\\include files are expanded recursively first.",
        epilog="Exit codes: 0 success; 1 strict failure (critical/high finding); "
               "2 input/usage error.",
    )
    parser.add_argument("tex_path", help="Path to the LaTeX manuscript (.tex)")
    parser.add_argument("--bib", default=None, metavar="PATH",
                        help="Path to the .bib file (default: auto-detect from "
                             "\\bibliography{...} relative to the .tex file)")
    parser.add_argument("--log", default=None, metavar="PATH",
                        help="Path to the LaTeX build log (default: <stem>.log next to the .tex)")
    parser.add_argument("--pdf", default=None, metavar="PATH",
                        help="Path to the compiled PDF (default: <stem>.pdf next to the .tex)")
    parser.add_argument("--blg", default=None, metavar="PATH",
                        help="Path to the BibTeX .blg log (default: <stem>.blg next to the .tex)")
    parser.add_argument("--mode", choices=["draft", "submit"], default="draft",
                        help="Manuscript stage (default: draft). draft: \\datareq, "
                             "\\figplaceholder and [PLACEHOLDER: ...] are info-only in the "
                             "Draft Placeholders inventory and never fail --strict. submit: "
                             "any remaining placeholder is a high finding and fails --strict.")
    parser.add_argument("--format", choices=["md", "json", "both"], default="md",
                        help="Output format (default: md). 'both' writes <base>.md and "
                             "<base>.json when --out is given, or Markdown + delimited JSON "
                             "on stdout.")
    parser.add_argument("--out", default=None, metavar="PATH",
                        help="Write the report to PATH instead of stdout")
    parser.add_argument("--strict", action="store_true",
                        help="Exit with code 1 if any critical/high finding exists")
    parser.add_argument("--version", action="version",
                        version="check_tex_hygiene.py %s" % VERSION)
    return parser


def main(argv=None):
    ensure_utf8_streams()
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not os.path.isfile(args.tex_path):
        eprint("ERROR: manuscript file not found: %s" % args.tex_path)
        return 2
    try:
        result = analyze(args.tex_path, args.bib, args.log, args.pdf,
                         mode=args.mode, blg_arg=args.blg)
    except Exception as exc:
        eprint("ERROR: failed to analyze %s: %s" % (args.tex_path, exc))
        return 2

    result["strict"]["enabled"] = bool(args.strict)
    md_text = render_markdown(result)
    if not md_text.endswith("\n"):
        md_text += "\n"
    json_text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    try:
        emit_outputs(md_text, json_text, args.format, args.out)
    except Exception as exc:
        eprint("ERROR: failed to write output: %s" % exc)
        return 2

    if args.strict and not result["strict"]["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
