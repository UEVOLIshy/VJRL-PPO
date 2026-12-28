#!/usr/bin/env python3
"""Validate Elsevier Highlights bullets (Python 3.7+ compatible).

Checks:
  - Bullet count is within 3..5
  - Each bullet is <= 85 characters including spaces (Elsevier rule; the
    limit is configurable via --max-chars)
  - Detects an active \\begin{highlights}...\\end{highlights} environment in a
    .tex file (source type inferred from the content and the .tex extension);
    an active environment is reported as an issue
  - In .tex input, commented-out highlights blocks are parsed for validation

NOT checked (manual review required):
  - Number density / numeric data dumps in bullets
  - Confidence-interval (CI) dumps
  - Trailing-period style consistency across bullets

Usage:
  python check_highlights.py highlights.txt
  python check_highlights.py path/to/paper.tex --strict
"""

from __future__ import print_function

import argparse
import os
import re
import sys
from typing import Any, Dict, List


def ensure_utf8_streams() -> None:
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def extract_bullets(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    looks_like_tex = bool(re.search(
        r"\\(?:documentclass|begin\{document\}|begin\{highlights\}|end\{highlights\})",
        text,
    ))
    source_kind = "tex" if (path.lower().endswith(".tex") or looks_like_tex) else "text"
    active_in_tex = False
    bullets = []  # type: List[str]

    if source_kind == "tex":
        # Remove commented lines first
        uncommented = []
        for line in text.splitlines():
            if line.lstrip().startswith("%"):
                continue
            m = re.search(r"(?<!\\)%", line)
            uncommented.append(line[:m.start()] if m else line)
        body = "\n".join(uncommented)
        m = re.search(r"\\begin\{highlights\}(.*?)\\end\{highlights\}", body, re.S)
        if m:
            active_in_tex = True
            for item in re.split(r"\\item\b", m.group(1))[1:]:
                clean = re.sub(r"\s+", " ", item.replace("\\%", "%").replace("\\&", "&")).strip()
                if clean:
                    bullets.append(clean)
        else:
            # Look for commented highlights block for validation
            cm = re.search(r"%\s*\\begin\{highlights\}(.*?)%\s*\\end\{highlights\}", text, re.S)
            if cm:
                for line in cm.group(1).splitlines():
                    im = re.match(r"^\s*%\s*\\item\s+(.*)$", line)
                    if im:
                        clean = re.sub(r"\s+", " ", im.group(1).replace("\\%", "%").replace("\\&", "&")).strip()
                        if clean:
                            bullets.append(clean)
    else:
        for line in text.splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            s = re.sub(r"^[-*\u2022]\s+", "", s)
            bullets.append(s)

    return {"source_kind": source_kind, "active_in_tex": active_in_tex, "bullets": bullets}


def main() -> int:
    ensure_utf8_streams()
    parser = argparse.ArgumentParser(description="Validate Elsevier Highlights bullets (<=85 chars, 3-5 items).")
    parser.add_argument("path", help="Path to highlights.txt or .tex file")
    parser.add_argument("--max-chars", type=int, default=85, help="Max characters per bullet (default: 85)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any rule violation")
    args = parser.parse_args()

    info = extract_bullets(os.path.abspath(args.path))
    bullets = info["bullets"]
    errors = []  # type: List[str]

    print("Source: {0} ({1})".format(args.path, info["source_kind"]))
    if info["source_kind"] == "tex" and info["active_in_tex"]:
        print("WARNING: \\begin{highlights} is ACTIVE inside .tex (cas-dc.cls renders a standalone unnumbered page 1).")
        errors.append("active_highlights_in_tex")

    if not bullets:
        print("No highlights bullets found.")
        return 1 if args.strict else 0

    if not (3 <= len(bullets) <= 5):
        errors.append("bullet_count={0} (expected 3-5)".format(len(bullets)))

    print("\n| # | Chars | Status | Bullet |")
    print("|---:|---:|---|---|")
    for idx, b in enumerate(bullets, 1):
        n = len(b)
        status = "OK" if n <= args.max_chars else "TOO LONG (+{0})".format(n - args.max_chars)
        if n > args.max_chars:
            errors.append("bullet_{0}_too_long={1}".format(idx, n))
        print("| {0} | {1} | {2} | {3} |".format(idx, n, status, b.replace("|", "\\|")))

    if errors:
        print("\nIssues: " + ", ".join(errors))
        return 1 if args.strict else 0
    print("\nPASS: All Elsevier Highlights rules satisfied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
