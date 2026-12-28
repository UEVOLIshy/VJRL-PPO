#!/usr/bin/env python3
"""Zero-dependency BibTeX & Citation Integrity Checker (Python 3.7+ compatible).

Offline checks:
  - Duplicate entry keys in .bib
  - Missing recommended/required fields per entry type
  - Suspicious/malformed DOIs, years, URLs, placeholder strings (TODO/TBD/XXXX)
  - Duplicated author surname+initial tokens (catches corrupted BibTeX imports like
    "Bertsekas, D. P. and Tsitsiklis, J. N. and Bertsekas, D. P.")
  - Cross-check against .tex \\cite* keys (undefined / unused)
  - Optional title-similarity check to flag near-duplicate entries (e.g., arXiv vs venue)
  - Conference venues mistyped as @article (e.g. journal={Proceedings of ... (CDC)})
    flagged as medium with a suggestion to use @inproceedings + booktitle
  - 5-year recency summary (--reference-year YYYY, default: current year):
    recent_5yr_count, recent_5yr_pct, classic (>10 yrs) count
  - BibTeX .blg log ingestion (auto-detected sibling <stem>.blg when a .tex is given,
    or --blg PATH): Warning--... lines surfaced under bibtex_log_warnings
    (medium for missing/repeated entries, low for empty-field warnings)
  - Standalone .bib invocation (no .tex): citation-dependent metrics are reported as
    N/A in Markdown and null in JSON (never 0 or "cited")

Optional online check (--check-crossref):
  - Queries Crossref REST API for DOIs using urllib.request (respects --timeout and
    --max-online; never runs unless explicitly requested).

Usage:
  python verify_citations.py path/to/paper.tex --bib path/to/refs.bib
  python verify_citations.py path/to/paper.tex --bib refs.bib --reference-year <YYYY>
  python verify_citations.py path/to/refs.bib --format json --out report.json
"""

from __future__ import print_function

import argparse
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

VERSION = "2.2.0"


REQUIRED_FIELDS = {
    "article": ("author", "title", "journal", "year"),
    "inproceedings": ("author", "title", "booktitle", "year"),
    "conference": ("author", "title", "booktitle", "year"),
    "book": ("author", "title", "publisher", "year"),
    "incollection": ("author", "title", "booktitle", "year"),
    "phdthesis": ("author", "title", "school", "year"),
    "mastersthesis": ("author", "title", "school", "year"),
    "techreport": ("author", "title", "institution", "year"),
    "misc": ("title", "year"),
}

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
YEAR_RE = re.compile(r"^(18|19|20)\d{2}$")
PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXXX|INSERT|UNKNOWN|DUMMY|PLACEHOLDER)\b", re.I)
CITE_CMD_RE = re.compile(r"\\cite[a-zA-Z\*]*(?:\[[^\]]*\]){0,2}\{([^}]+)\}")

# v2.1: BibTeX brace-protection linter.
# NOTE: Do NOT "correct" published title spellings (Crossref/venue records can
# contain genuine typos such as "Nonparameteric"); this linter only checks
# brace protection so cas-model2-names.bst will not lowercase acronyms/proper
# nouns.
UNPROTECTED_ACRONYMS = (
    "MPC", "PPO", "SAC", "TD3", "DQN", "CBF", "CLF", "RG", "ERG", "RL",
    "DRL", "LQR", "LQG", "EKF", "UKF", "PID", "UAV", "MAV", "BVR", "IMU",
    "GPU", "CPU", "STM32",
)
UNPROTECTED_PROPER_NAMES = (
    "Hamilton-Jacobi", "Lyapunov", "Kalman", "Bellman", "Markov", "Gaussian",
    "Euler", "Quaternion", "Runge-Kutta", "Pontryagin", "Kullback-Leibler",
    "Bayesian",
)


def _build_unprotected_term_patterns():
    patterns = []
    for term in UNPROTECTED_ACRONYMS:
        patterns.append((
            term,
            re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I),
        ))
    for term in UNPROTECTED_PROPER_NAMES:
        if "-" in term:
            sep = r"\s*(?:-+|–|—|‑)\s*"
            body = sep.join(re.escape(p) for p in term.split("-"))
        else:
            body = re.escape(term)
        patterns.append((
            term,
            re.compile(r"(?<![A-Za-z0-9])" + body + r"(?![A-Za-z0-9])", re.I),
        ))
    return patterns


UNPROTECTED_TITLE_TERM_PATTERNS = _build_unprotected_term_patterns()
LOW_REFERENCE_COUNT_THRESHOLD = 25

# Conference / proceedings venues that are almost never journals.
CONFERENCE_IN_JOURNAL_RE = re.compile(
    r"\b(?:proceedings\s+of|conference\s+on|\bCDC\b|\bACC\b|\bNeurIPS\b|\bICML\b|"
    r"\bICLR\b|\bCVPR\b|\bAAAI\b|\bIROS\b|\bICRA\b|\bIFAC\b)\b",
    re.I,
)
BLG_WARNING_RE = re.compile(r"Warning--(.+)$")


def strip_tex_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        m = re.search(r"(?<!\\)%", line)
        lines.append(line[:m.start()] if m else line)
    return "\n".join(lines)


def parse_bib_entries(bib_text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Robust brace/quote-aware BibTeX parser (stdlib only)."""
    entries = []  # type: List[Dict[str, Any]]
    duplicates = []  # type: List[Dict[str, Any]]
    seen_keys = {}  # type: Dict[str, int]

    n = len(bib_text)
    i = 0
    while i < n:
        at = bib_text.find("@", i)
        if at == -1:
            break
        m = re.match(r"@([a-zA-Z]+)\s*([({])", bib_text[at:])
        if not m:
            i = at + 1
            continue
        entry_type = m.group(1).lower()
        open_ch = m.group(2)
        close_ch = "}" if open_ch == "{" else ")"
        start_body = at + m.end()
        line_no = bib_text.count("\n", 0, at) + 1

        depth = 1
        j = start_body
        in_quote = False
        while j < n and depth > 0:
            ch = bib_text[j]
            if ch == "\\" and j + 1 < n:
                j += 2
                continue
            if ch == '"' and depth == 1:
                in_quote = not in_quote
            elif not in_quote:
                if ch == open_ch:
                    depth += 1
                elif ch == close_ch:
                    depth -= 1
            j += 1
        body = bib_text[start_body:j - 1]
        i = j

        if entry_type in ("comment", "preamble", "string"):
            continue

        comma = body.find(",")
        if comma == -1:
            continue
        key = body[:comma].strip()
        fields_str = body[comma + 1:]

        if key in seen_keys:
            duplicates.append({"key": key, "first_line": seen_keys[key], "dup_line": line_no})
        else:
            seen_keys[key] = line_no

        fields = parse_bib_fields(fields_str)
        entries.append({
            "type": entry_type,
            "key": key,
            "line": line_no,
            "fields": fields,
        })
    return entries, duplicates


def parse_bib_fields(fields_str: str) -> Dict[str, str]:
    fields = {}  # type: Dict[str, str]
    n = len(fields_str)
    i = 0
    while i < n:
        while i < n and fields_str[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break
        m = re.match(r"([a-zA-Z0-9_\-]+)\s*=\s*", fields_str[i:])
        if not m:
            nxt = fields_str.find(",", i)
            if nxt == -1:
                break
            i = nxt + 1
            continue
        name = m.group(1).lower()
        i += m.end()
        if i >= n:
            break
        if fields_str[i] == "{":
            depth = 1
            start = i + 1
            i += 1
            while i < n and depth > 0:
                if fields_str[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if fields_str[i] == "{":
                    depth += 1
                elif fields_str[i] == "}":
                    depth -= 1
                i += 1
            val = fields_str[start:i - 1]
        elif fields_str[i] == '"':
            start = i + 1
            i += 1
            while i < n:
                if fields_str[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if fields_str[i] == '"':
                    break
                i += 1
            val = fields_str[start:i]
            i += 1
        else:
            start = i
            while i < n and fields_str[i] not in ",\r\n":
                i += 1
            val = fields_str[start:i]
        fields[name] = re.sub(r"\s+", " ", val).strip()
    return fields


def normalize_title(title: str) -> str:
    s = re.sub(r"[{}]", "", title.lower())
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def mask_protected_title_spans(title: str) -> str:
    """Blank characters inside inner ``{...}`` groups (length-preserving).

    ``parse_bib_fields`` already strips the outer field delimiters, so every
    ``{`` encountered here is an inner brace-protection group such as ``{MPC}``.
    """
    out = list(title or "")
    depth = 0
    i = 0
    n = len(out)
    while i < n:
        ch = out[i]
        if ch == "\\" and i + 1 < n:
            if depth > 0:
                out[i] = " "
                out[i + 1] = " "
            i += 2
            continue
        if ch == "{":
            depth += 1
            out[i] = " "
        elif ch == "}":
            out[i] = " "
            if depth > 0:
                depth -= 1
        elif depth > 0 and ch != "\n":
            out[i] = " "
        i += 1
    return "".join(out)


def find_unprotected_title_terms(title: str) -> List[Tuple[str, str]]:
    """Return ``[(canonical_term, matched_text)]`` not enclosed in inner braces."""
    masked = mask_protected_title_spans(title)
    found = []
    for term, rx in UNPROTECTED_TITLE_TERM_PATTERNS:
        m = rx.search(masked)
        if m:
            found.append((term, m.group(0)))
    return found


def extract_author_tokens(author_field: str) -> List[str]:
    parts = [p.strip() for p in re.split(r"\s+and\s+", author_field) if p.strip()]
    return [re.sub(r"[{}]", "", p).lower().strip() for p in parts]


def extract_tex_cites(tex_path: str) -> Set[str]:
    with open(tex_path, "r", encoding="utf-8", errors="replace") as f:
        text = strip_tex_comments(f.read())
    keys = set()  # type: Set[str]
    for m in CITE_CMD_RE.finditer(text):
        for k in m.group(1).split(","):
            kk = k.strip()
            if kk:
                keys.add(kk)
    return keys


def find_bib_from_tex(tex_path: str) -> Optional[str]:
    with open(tex_path, "r", encoding="utf-8", errors="replace") as f:
        text = strip_tex_comments(f.read())
    m = re.search(r"\\bibliography\{([^}]+)\}", text)
    if not m:
        return None
    name = m.group(1).split(",")[0].strip()
    if not name.endswith(".bib"):
        name += ".bib"
    cand = os.path.join(os.path.dirname(os.path.abspath(tex_path)), name)
    return cand if os.path.exists(cand) else None


def clean_doi(doi: str) -> str:
    d = doi.strip()
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d, flags=re.I)
    return d.strip()


def check_crossref_doi(doi: str, timeout: float = 8.0) -> Dict[str, Any]:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "SCI-Paper-Toolkit/2.1 (citation-checker)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            msg = data.get("message", {})
            titles = msg.get("title", [])
            title = titles[0] if titles else ""
            year = None
            for yfield in ("published-print", "published-online", "issued", "created"):
                parts = msg.get(yfield, {}).get("date-parts", [])
                if parts and parts[0]:
                    year = str(parts[0][0])
                    break
            return {"status": "ok", "http": resp.status, "title": title, "year": year}
    except urllib.error.HTTPError as e:
        return {"status": "http_error", "http": e.code, "title": "", "year": None}
    except Exception as e:
        return {"status": "error", "error": str(e), "title": "", "year": None}


def _blg_warning_type(msg: str) -> Tuple[str, str]:
    """Classify a BibTeX Warning-- message into (type, key)."""
    low = msg.lower()
    m = re.match(r"empty\s+([a-zA-Z_]+)", msg)
    if m:
        km = re.search(r"\bin\s+([^,\s]+)\s*$", msg)
        return "empty " + m.group(1).lower(), (km.group(1) if km else "")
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


def parse_blg_warnings(blg_path: str) -> List[Dict[str, Any]]:
    """Parse BibTeX .blg output for Warning--... lines (stdlib only)."""
    warnings = []  # type: List[Dict[str, Any]]
    try:
        with open(blg_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except (OSError, IOError):
        return warnings
    for i, line in enumerate(text.splitlines(), 1):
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
            wtype = "repeated entry" if s.startswith("Repeated entry") else "syntax"
            warnings.append({
                "line": i,
                "type": wtype,
                "key": "",
                "message": s,
                "severity": "medium",
            })
    return warnings


def _parse_year(fields: Dict[str, str]) -> Optional[int]:
    raw = re.sub(r"[{}]", "", fields.get("year", "") or "").strip()
    if YEAR_RE.match(raw):
        try:
            return int(raw)
        except ValueError:
            return None
    return None


def analyze(
    bib_path: str,
    tex_path: Optional[str] = None,
    check_crossref: bool = False,
    max_online: int = 20,
    timeout: float = 8.0,
    blg_path: Optional[str] = None,
    reference_year: Optional[int] = None,
) -> Dict[str, Any]:
    with open(bib_path, "r", encoding="utf-8", errors="replace") as f:
        bib_text = f.read()

    has_tex = tex_path is not None
    entries, duplicates = parse_bib_entries(bib_text)
    bib_keys = set(e["key"] for e in entries)
    cited_keys = extract_tex_cites(tex_path) if tex_path else set()

    # Without a .tex, citation-dependent metrics are UNKNOWN -> None (JSON null / N/A),
    # never 0.
    undefined_cites = sorted(cited_keys - bib_keys) if has_tex else None
    unused_bib = sorted(bib_keys - cited_keys) if has_tex else None

    issues = []  # type: List[Dict[str, Any]]
    if has_tex and len(cited_keys) < LOW_REFERENCE_COUNT_THRESHOLD:
        issues.append({
            "severity": "info",
            "key": "(references)",
            "line": 0,
            "kind": "low_reference_count",
            "detail": "Only {0} cited key(s): full engineering/aerospace journal "
                      "articles commonly cite 30-50 references; verify coverage if "
                      "appropriate.".format(len(cited_keys)),
        })
    title_map = defaultdict(list)  # type: Dict[str, List[Dict[str, Any]]]
    doi_counts = 0
    key_to_line = {}  # type: Dict[str, int]

    for e in entries:
        key = e["key"]
        etype = e["type"]
        fields = e["fields"]
        line = e["line"]
        key_to_line.setdefault(key, line)
        is_cited = (not has_tex) or (key in cited_keys)

        # Missing required fields
        req = REQUIRED_FIELDS.get(etype, ("title", "year"))
        missing = [r for r in req if r not in fields or not fields[r]]
        if missing and is_cited:
            issues.append({
                "severity": "medium",
                "key": key,
                "line": line,
                "kind": "missing_field",
                "detail": "Missing required field(s) for @{0}: {1}".format(etype, ", ".join(missing)),
            })

        # Year check
        if "year" in fields and fields["year"]:
            y = re.sub(r"[{}]", "", fields["year"]).strip()
            if not YEAR_RE.match(y) and is_cited:
                issues.append({
                    "severity": "high",
                    "key": key,
                    "line": line,
                    "kind": "bad_year",
                    "detail": "Suspicious year value: '{0}'".format(y),
                })

        # DOI check
        if "doi" in fields and fields["doi"]:
            doi_counts += 1
            cd = clean_doi(fields["doi"])
            if not DOI_RE.match(cd) and is_cited:
                issues.append({
                    "severity": "high",
                    "key": key,
                    "line": line,
                    "kind": "bad_doi",
                    "detail": "Malformed DOI: '{0}'".format(fields["doi"]),
                })

        # Placeholder check
        for fname, fval in fields.items():
            if PLACEHOLDER_RE.search(fval) and is_cited:
                issues.append({
                    "severity": "high",
                    "key": key,
                    "line": line,
                    "kind": "placeholder",
                    "detail": "Placeholder text in field '{0}': {1}".format(fname, fval[:80]),
                })

        # Repeated authors inside one entry (classic corrupted import!)
        if "author" in fields and fields["author"] and is_cited:
            atoks = extract_author_tokens(fields["author"])
            cnt = Counter(atoks)
            rep = [a for a, c in cnt.items() if c >= 2 and len(a) >= 4]
            if rep:
                issues.append({
                    "severity": "high",
                    "key": key,
                    "line": line,
                    "kind": "duplicate_author",
                    "detail": "Repeated author name(s) in entry: {0}".format(", ".join(rep)),
                })

        # Title brace-protection linter (v2.1): acronyms/proper nouns must be
        # enclosed in inner braces so cas-model2-names.bst will not lowercase them.
        if "title" in fields and fields["title"] and is_cited:
            unprotected = find_unprotected_title_terms(fields["title"])
            if unprotected:
                recs = ["'{0}' (use '{{{0}}}')".format(term)
                        for term, _matched in unprotected]
                issues.append({
                    "severity": "low",
                    "key": key,
                    "line": line,
                    "kind": "unprotected_title_case",
                    "detail": "Unprotected acronym/proper noun(s) in title: {0}; "
                              "brace-protect so cas-model2-names.bst will not "
                              "lowercase them.".format(", ".join(recs)),
                })

        # Title dedup check ("cited" is unknown -> None when there is no .tex)
        if "title" in fields and fields["title"]:
            nt = normalize_title(fields["title"])
            if len(nt) >= 18:
                title_map[nt].append({
                    "key": key,
                    "line": line,
                    "type": etype,
                    "year": fields.get("year", ""),
                    "cited": is_cited if has_tex else None,
                })

        # ArXiv / venue check: pages "0--21" or conference venue typed as @article
        if etype == "article" and is_cited:
            pages = fields.get("pages", "")
            if re.match(r"^0\s*[-]+\s*\d+$", pages.replace(" ", "")):
                issues.append({
                    "severity": "low",
                    "key": key,
                    "line": line,
                    "kind": "suspicious_pages",
                    "detail": "Article pages start at 0: '{0}'".format(pages),
                })
            journal = fields.get("journal", "")
            if journal and CONFERENCE_IN_JOURNAL_RE.search(journal):
                issues.append({
                    "severity": "medium",
                    "key": key,
                    "line": line,
                    "kind": "conference_venue_as_article",
                    "detail": "journal='{0}' looks like a conference/proceedings venue; "
                              "change @article to @inproceedings and move the venue to booktitle.".format(
                                  re.sub(r"[{}]", "", journal)[:120]),
                })

    near_dups = []  # type: List[Dict[str, Any]]
    for nt, items in title_map.items():
        if len(items) >= 2:
            near_dups.append({"normalized_title": nt[:90], "entries": items})

    # ---- 5-year recency summary (Mandate 2 support) ----------------------
    ref_year = reference_year if reference_year is not None else datetime.date.today().year
    considered = [e for e in entries if (not has_tex) or (e["key"] in cited_keys)]
    dated_years = []  # type: List[int]
    for e in considered:
        y = _parse_year(e["fields"])
        if y is not None:
            dated_years.append(y)
    recent_count = sum(1 for y in dated_years if y >= ref_year - 4)
    classic_count = sum(1 for y in dated_years if (ref_year - y) > 10)
    n_considered = len(considered)
    recent_pct = round(100.0 * recent_count / n_considered, 1) if n_considered > 0 else None
    classic_pct = round(100.0 * classic_count / n_considered, 1) if n_considered > 0 else None
    recency = {
        "reference_year": ref_year,
        "window_start": ref_year - 4,
        "window_end": ref_year,
        "scope": "cited entries" if has_tex else "all .bib entries",
        "evaluated_entries": n_considered,
        "dated_entries": len(dated_years),
        "undated_entries": n_considered - len(dated_years),
        "recent_5yr_count": recent_count,
        "recent_5yr_pct": recent_pct,
        "classic_count": classic_count,
        "classic_pct": classic_pct,
        "rules": {
            "recent_5yr": "year >= reference_year - 4",
            "classic": "reference_year - year > 10",
        },
    }

    # ---- BibTeX .blg log warnings -----------------------------------------
    blg_used = None  # type: Optional[str]
    blg_requested = blg_path  # type: Optional[str]
    if blg_path:
        if os.path.isfile(blg_path):
            blg_used = blg_path
        else:
            issues.append({
                "severity": "low",
                "key": "(blg)",
                "line": 0,
                "kind": "blg_missing",
                "detail": "BibTeX log not found: {0}".format(blg_path),
            })
    elif has_tex and tex_path:
        cand = os.path.splitext(tex_path)[0] + ".blg"
        if os.path.isfile(cand):
            blg_used = cand
    blg_warnings = parse_blg_warnings(blg_used) if blg_used else []  # type: List[Dict[str, Any]]
    for w in blg_warnings:
        w["bib_line"] = key_to_line.get(w.get("key", ""), 0)
        issues.append({
            "severity": w["severity"],
            "key": w["key"] or "(blg)",
            "line": w.get("bib_line", 0),
            "kind": "bibtex_log_warning",
            "detail": "BibTeX .blg L{0} [{1}]: {2}".format(w["line"], w["type"], w["message"]),
        })

    # Optional Crossref verification
    crossref_results = []  # type: List[Dict[str, Any]]
    if check_crossref:
        checked = 0
        for e in entries:
            if has_tex and e["key"] not in cited_keys:
                continue
            raw_doi = e["fields"].get("doi", "")
            if not raw_doi:
                continue
            if checked >= max_online:
                break
            cd = clean_doi(raw_doi)
            if not DOI_RE.match(cd):
                continue
            res = check_crossref_doi(cd, timeout=timeout)
            res["key"] = e["key"]
            res["doi"] = cd
            res["bib_title"] = re.sub(r"[{}]", "", e["fields"].get("title", ""))
            res["bib_year"] = re.sub(r"[{}]", "", e["fields"].get("year", ""))
            if res["status"] == "ok" and res.get("title"):
                bt = set(normalize_title(res["bib_title"]).split())
                ct = set(normalize_title(res["title"]).split())
                overlap = float(len(bt & ct)) / float(max(1, len(bt))) if bt else 0.0
                res["title_token_overlap"] = round(overlap, 3)
                if overlap < 0.5:
                    issues.append({
                        "severity": "high",
                        "key": e["key"],
                        "line": e["line"],
                        "kind": "doi_title_mismatch",
                        "detail": "DOI resolves to different title (overlap={0}): '{1}'".format(round(overlap, 2), res["title"][:90]),
                    })
            elif res["status"] == "http_error" and res.get("http") == 404:
                issues.append({
                    "severity": "high",
                    "key": e["key"],
                    "line": e["line"],
                    "kind": "doi_404",
                    "detail": "Crossref returned 404 for DOI '{0}'".format(cd),
                })
            crossref_results.append(res)
            checked += 1

    n_medium_blg = sum(1 for w in blg_warnings if w["severity"] == "medium")
    return {
        "version": VERSION,
        "bib_path": bib_path,
        "tex_path": tex_path,
        "blg_path": blg_used,
        "blg_path_requested": blg_requested,
        "summary": {
            "total_bib_entries": len(entries),
            "cited_in_tex": len(cited_keys) if has_tex else None,
            "cited_keys": len(cited_keys) if has_tex else None,
            "undefined_cites": len(undefined_cites) if has_tex else None,
            "unused_bib_entries": len(unused_bib) if has_tex else None,
            "unused_entries": len(unused_bib) if has_tex else None,
            "duplicate_bib_keys": len(duplicates),
            "near_duplicate_titles": len(near_dups),
            "entries_with_doi": doi_counts,
            "total_issues": len(issues),
            "high_issues": sum(1 for x in issues if x["severity"] == "high"),
            "medium_issues": sum(1 for x in issues if x["severity"] == "medium"),
            "low_issues": sum(1 for x in issues if x["severity"] == "low"),
            "info_issues": sum(1 for x in issues if x["severity"] == "info"),
            "crossref_checked": len(crossref_results),
            "bibtex_log_warnings": len(blg_warnings),
            "bibtex_log_warnings_medium": n_medium_blg,
            "bibtex_log_warnings_low": len(blg_warnings) - n_medium_blg,
            "reference_year": ref_year,
            "recent_5yr_count": recent_count,
            "recent_5yr_pct": recent_pct,
            "classic_count": classic_count,
            "classic_pct": classic_pct,
        },
        "undefined_cites": undefined_cites,
        "unused_bib_entries": unused_bib,
        "duplicate_bib_keys": duplicates,
        "near_duplicate_titles": near_dups,
        "issues": issues,
        "recency": recency,
        "bibtex_log_warnings": blg_warnings,
        "crossref_results": crossref_results,
    }


def _fmt_count(value: Any) -> str:
    """None -> N/A (standalone .bib has unknown citation metrics); never 0."""
    if value is None:
        return "N/A"
    return str(value)


def _fmt_pct(value: Any) -> str:
    if value is None:
        return "N/A"
    return "{0:.1f}%".format(value)


def render_markdown(report: Dict[str, Any]) -> str:
    s = report["summary"]
    rec = report.get("recency", {})
    lines = [
        "# Citation & BibTeX Integrity Report",
        "",
        "- **BibTeX**: `{0}`".format(report["bib_path"]),
        "- **TeX**: `{0}`".format(report["tex_path"] or "(not provided)"),
        "- **BibTeX log (.blg)**: `{0}`".format(report.get("blg_path") or "(not found)"),
        "- **Tool**: verify_citations.py v{0}".format(report.get("version", VERSION)),
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
        "| Total `.bib` entries | {0} |".format(s["total_bib_entries"]),
        "| Cited keys in `.tex` | {0} |".format(_fmt_count(s.get("cited_keys", s.get("cited_in_tex")))),
        "| Undefined citations | {0} |".format(_fmt_count(s.get("undefined_cites"))),
        "| Unused `.bib` entries | {0} |".format(_fmt_count(s.get("unused_bib_entries"))),
        "| Duplicate `.bib` keys | {0} |".format(s["duplicate_bib_keys"]),
        "| Near-duplicate titles | {0} |".format(s["near_duplicate_titles"]),
        "| Entries with DOI | {0} |".format(s["entries_with_doi"]),
        "| Issues (High / Med / Low / Info) | {0} / {1} / {2} / {3} |".format(
            s["high_issues"], s["medium_issues"], s["low_issues"], s.get("info_issues", 0)),
        "| BibTeX log warnings | {0} |".format(_fmt_count(s.get("bibtex_log_warnings", 0))),
        "",
    ]
    if report.get("tex_path") is None:
        lines.append("_Standalone `.bib` mode: no `.tex` was provided, so cited keys, undefined "
                     "citations and unused entries are N/A (unknown), not zero._")
        lines.append("")

    # ---- Recency summary (Mandate 2 support) ------------------------------
    if rec:
        lines.append("## Recency Summary (5-year window)")
        lines.append("")
        lines.append("| Metric | Value |")
        lines.append("|---|---:|")
        lines.append("| Reference year | {0} |".format(rec.get("reference_year")))
        lines.append("| Recent window (last 5 years) | {0}-{1} |".format(
            rec.get("window_start"), rec.get("window_end")))
        lines.append("| Evaluated entries ({0}) | {1} |".format(
            rec.get("scope", ""), rec.get("evaluated_entries")))
        lines.append("| Recent (<=5 yrs) count | {0} |".format(rec.get("recent_5yr_count")))
        lines.append("| Recent (<=5 yrs) share, `recent_5yr_pct` | {0} |".format(
            _fmt_pct(rec.get("recent_5yr_pct"))))
        lines.append("| Classic (>10 yrs) count | {0} |".format(rec.get("classic_count")))
        lines.append("| Classic (>10 yrs) share | {0} |".format(_fmt_pct(rec.get("classic_pct"))))
        lines.append("| Undated entries | {0} |".format(rec.get("undated_entries")))
        lines.append("")
        lines.append("_Rules: recent = year >= reference_year - 4; classic = reference_year - year > 10._")
        lines.append("")

    if s.get("undefined_cites"):
        lines.append("## Undefined Citations")
        lines.append("")
        for k in report["undefined_cites"]:
            lines.append("- `{0}`".format(k))
        lines.append("")
    if report["duplicate_bib_keys"]:
        lines.append("## Duplicate BibTeX Keys")
        lines.append("")
        for d in report["duplicate_bib_keys"]:
            lines.append("- `{0}` (first L{1}, duplicate L{2})".format(d["key"], d["first_line"], d["dup_line"]))
        lines.append("")
    if report["near_duplicate_titles"]:
        lines.append("## Near-Duplicate Titles (check preprint vs. venue duplicates)")
        lines.append("")
        for nd in report["near_duplicate_titles"]:
            def _cited_label(x: Dict[str, Any]) -> str:
                c = x.get("cited")
                if c is None:
                    return "N/A"
                return "cited" if c else "unused"
            desc = ", ".join("`{0}` (@{1}, {2}, {3})".format(
                x["key"], x["type"], x["year"] or "?", _cited_label(x)
            ) for x in nd["entries"])
            lines.append("- {0} — {1}".format(nd["normalized_title"], desc))
        lines.append("")
    if report.get("bibtex_log_warnings"):
        lines.append("## BibTeX Log Warnings (.blg)")
        lines.append("")
        lines.append("Log: `{0}`".format(report.get("blg_path") or "(unknown)"))
        lines.append("")
        lines.append("| blg line | Severity | Type | Key | Warning |")
        lines.append("|---:|---|---|---|---|")
        for w in report["bibtex_log_warnings"]:
            lines.append("| {0} | {1} | `{2}` | `{3}` | {4} |".format(
                w.get("line"), w.get("severity"), w.get("type"),
                w.get("key") or "-", str(w.get("message", "")).replace("|", "\\|")
            ))
        lines.append("")
    elif report.get("blg_path"):
        lines.append("## BibTeX Log Warnings (.blg)")
        lines.append("")
        lines.append("_No BibTeX warnings in `{0}`._".format(report.get("blg_path")))
        lines.append("")
    if report["issues"]:
        lines.append("## Entry Issues")
        lines.append("")
        lines.append("| Severity | Line | Key | Kind | Detail |")
        lines.append("|---|---:|---|---|---|")
        for it in sorted(report["issues"], key=lambda x: ({"high": 0, "medium": 1, "low": 2, "info": 3}[x["severity"]], x["line"])):
            line_txt = ("L{0}".format(it["line"]) if it.get("line") else "-")
            lines.append("| {0} | {1} | `{2}` | `{3}` | {4} |".format(
                it["severity"], line_txt, it["key"], it["kind"], it["detail"].replace("|", "\\|")
            ))
        lines.append("")
    if report["crossref_results"]:
        lines.append("## Crossref Online Verification")
        lines.append("")
        lines.append("| Key | DOI | Status | Overlap | Crossref Year |")
        lines.append("|---|---|---|---:|---|")
        for cr in report["crossref_results"]:
            lines.append("| `{0}` | `{1}` | {2} | {3} | {4} |".format(
                cr["key"], cr["doi"], cr.get("status"), cr.get("title_token_overlap", "-"), cr.get("year") or "-"
            ))
        lines.append("")
    return "\n".join(lines)


def ensure_utf8_streams() -> None:
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def main() -> int:
    ensure_utf8_streams()
    parser = argparse.ArgumentParser(description="Verify BibTeX & LaTeX citation integrity (Python 3.7+).")
    parser.add_argument("input_path", help="Path to .tex file or .bib file")
    parser.add_argument("--bib", default=None, help="Path to .bib file (auto-detected if input is .tex)")
    parser.add_argument("--format", choices=("md", "json", "both"), default="md")
    parser.add_argument("--out", default=None, help="Output file path (without extension if --format both)")
    parser.add_argument("--check-crossref", action="store_true", help="Online verify DOIs against Crossref REST API")
    parser.add_argument("--max-online", type=int, default=20, help="Max DOIs to query online (default: 20)")
    parser.add_argument("--timeout", type=float, default=8.0, help="HTTP timeout seconds (default: 8.0)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on undefined cites, duplicate keys, or high issues")
    parser.add_argument("--blg", default=None, metavar="PATH",
                        help="Path to the BibTeX .blg log (default: sibling <stem>.blg when a .tex is given)")
    parser.add_argument("--reference-year", type=int, default=None, metavar="YYYY",
                        help="Reference year for the 5-year recency summary (default: current year)")
    parser.add_argument("--version", action="version",
                        version="verify_citations.py %s" % VERSION)
    args = parser.parse_args()

    if args.reference_year is not None and not (1800 <= args.reference_year <= 2200):
        sys.stderr.write("ERROR: --reference-year must be a 4-digit year (e.g. 2026); got %r\n" % args.reference_year)
        return 2

    inp = os.path.abspath(args.input_path)
    if inp.lower().endswith(".bib"):
        bib_path = inp
        tex_path = None
    else:
        tex_path = inp
        bib_path = os.path.abspath(args.bib) if args.bib else find_bib_from_tex(tex_path)
        if not bib_path or not os.path.exists(bib_path):
            sys.stderr.write("ERROR: Could not locate .bib file. Pass --bib PATH.\n")
            return 2

    report = analyze(
        bib_path=bib_path,
        tex_path=tex_path,
        check_crossref=args.check_crossref,
        max_online=args.max_online,
        timeout=args.timeout,
        blg_path=os.path.abspath(args.blg) if args.blg else None,
        reference_year=args.reference_year,
    )

    if args.format == "json":
        out_str = json.dumps(report, indent=2, ensure_ascii=False)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(out_str + "\n")
        else:
            print(out_str)
    elif args.format == "md":
        out_str = render_markdown(report)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(out_str + "\n")
        else:
            print(out_str)
    else:
        base = args.out or os.path.splitext(inp)[0] + "_citations"
        if base.endswith(".md") or base.endswith(".json"):
            base = os.path.splitext(base)[0]
        with open(base + ".md", "w", encoding="utf-8") as f:
            f.write(render_markdown(report) + "\n")
        with open(base + ".json", "w", encoding="utf-8") as f:
            f.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        print("Wrote {0}.md and {0}.json".format(base))

    s = report["summary"]
    if args.strict and (
        (s.get("undefined_cites") or 0) > 0
        or (s.get("duplicate_bib_keys") or 0) > 0
        or (s.get("high_issues") or 0) > 0
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
