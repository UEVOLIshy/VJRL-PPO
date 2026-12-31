#!/usr/bin/env python3
"""Self-test suite for SCI_Paper_Toolkit CLI tools (Python 3.7+ compatible).

Verifies:
  1. Every .py file in tools/ and examples/ compiles cleanly with py_compile
  2. tools/ai_lexicon.json parses as valid UTF-8 JSON and every regex compiles
  3. Core tools run cleanly on small synthetic positive/negative fixtures (temp dir)
  4. v2.0 regression tests:
     - verify_citations.py: standalone .bib reports N/A/null (never 0/"cited"),
       @article with a conference venue (Proceedings of ... (CDC)) is flagged,
       5-year recency summary (recent_5yr_pct) and .blg warning ingestion work
     - stats_check.py: two constant arrays yield welch_t=null (never inf),
       IQR (q1/q3/iqr/iqr_width) is emitted, --paired runs cleanly with
       Holm-Bonferroni fields, scalar JSON input exits non-zero with a clear message
     - check_tex_hygiene.py: recursive \\input{} resolves cross-file labels without
       false undefined-ref alerts, --mode draft allows \\datareq (rc=0) while
       --mode submit --strict blocks it (rc=1)
     - audit_paper.py: 0-word fragment fails --strict unless --allow-fragment;
       Abstract defensiveness catches "leaving global Lyapunov stability open"
       and "target-hardware timing is not measured"
  5. v2.1 regression tests:
     - audit_paper.py: --strict fails a 90-word Introduction sentence (line +
       word count + first 12 words) and warns on >=8 body defensive admissions
     - verify_citations.py: flags unprotected mpc / Hamilton-Jacobi in BibTeX
       titles as unprotected_title_case and passes {MPC} / {Hamilton-Jacobi}
     - check_tex_hygiene.py: flags mixed N·m + Nm unit formats and passes
       unified \\mathrm{N\\cdot m} units

Usage:
  python selftest.py
"""

from __future__ import print_function

import io
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable


def check(label, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print("[{0}] {1}{2}".format(tag, label, (" -- " + detail) if detail else ""))
    return cond


def _run(args, timeout=180):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout)


def _decode(b):
    if isinstance(b, bytes):
        return b.decode("utf-8", "replace")
    return b or ""


def _json_from_stdout(text):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        pass
    a = text.find("{")
    b = text.rfind("}")
    if a != -1 and b > a:
        try:
            return json.loads(text[a:b + 1])
        except Exception:
            return None
    return None


def _write_file(path, text):
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    ok = True

    # 1. py_compile all Python files
    py_files = []
    for sub in ("tools", "examples"):
        d = os.path.join(ROOT, sub)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".py"):
                py_files.append(os.path.join(d, fn))
    for p in py_files:
        try:
            py_compile.compile(p, doraise=True)
            ok = check("py_compile " + os.path.relpath(p, ROOT), True) and ok
        except py_compile.PyCompileError as e:
            ok = check("py_compile " + os.path.relpath(p, ROOT), False, str(e)) and ok

    # 2. Validate ai_lexicon.json if present
    lex_path = os.path.join(HERE, "ai_lexicon.json")
    if os.path.exists(lex_path):
        try:
            with open(lex_path, "r", encoding="utf-8") as f:
                lex = json.load(f)
            ok = check("ai_lexicon.json valid JSON", isinstance(lex, dict)) and ok
            bad_rx = []
            for p in lex.get("structural_patterns", []):
                flags = 0
                fstr = str(p.get("flags", "")).lower()
                if "i" in fstr:
                    flags |= re.I
                if "m" in fstr:
                    flags |= re.M
                if "s" in fstr:
                    flags |= re.S
                try:
                    re.compile(p["regex"], flags)
                except Exception as e:
                    bad_rx.append("{0}: {1}".format(p.get("id", "?"), e))
            ok = check("ai_lexicon.json structural regexes compile", len(bad_rx) == 0,
                       "; ".join(bad_rx[:5]) if bad_rx else "{0} patterns".format(len(lex.get("structural_patterns", [])))) and ok
            ev = lex.get("excess_vocab", {})
            ok = check("ai_lexicon.json excess_vocab >= 50", len(ev) >= 50, "{0} terms".format(len(ev))) and ok
        except Exception as e:
            ok = check("ai_lexicon.json load", False, str(e)) and ok
    else:
        print("[SKIP] ai_lexicon.json not yet present")

    # 3. Synthetic fixture tests
    tmp = tempfile.mkdtemp(prefix="sci_toolkit_test_")
    try:
        bad_bib = os.path.join(tmp, "bad.bib")
        with open(bad_bib, "w", encoding="utf-8") as f:
            f.write(
                "@article{dup1, author={Doe, J. and Doe, J.}, title={Fake Paper}, journal={J}, year={209}, doi={bad_doi}}\n"
                "@article{dup1, author={Smith, A.}, title={Second}, journal={J}, year={2024}}\n"
            )
        bad_tex = os.path.join(tmp, "bad.tex")
        with open(bad_tex, "w", encoding="utf-8") as f:
            f.write(
                "\\documentclass{cas-dc}\n"
                "\\renewcommand{\\dblfloatpagefraction}{0.7}\n"
                "\\begin{document}\n"
                "\\begin{abstract}We delve into an intricate tapestry---without claiming stability---to underscore pivotal results.\\end{abstract}\n"
                "\\begin{highlights}\n"
                "\\item " + ("A" * 95) + "\n"
                "\\end{highlights}\n"
                "\\section{Introduction}\n"
                "What replaces old methods is our paradigm shift. It is not merely fast, but transformative. "
                "See \\cite{dup1,missing_key} and \\ref{eq:nope}.\n"
                "\\begin{equation}x=1\\label{eq:one}\\end{equation}\n"
                "\\begin{table}\\caption{Results}\\begin{tabular}{ll}A & 80.5\\pm 2.1\\%\\\\\\end{tabular}\\end{table}\n"
                "% <-- 修改此处\n"
                "\\section{Conclusions}\n"
                "Overall, we achieve remarkable gains.\n"
                "\\bibliography{bad}\n"
                "\\end{document}\n"
            )

        # verify_citations.py --strict must FAIL on bad_tex + bad_bib
        r = subprocess.run([PY, os.path.join(HERE, "verify_citations.py"), bad_tex, "--bib", bad_bib, "--strict"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok = check("verify_citations.py --strict catches bad bib/cite", r.returncode == 1,
                   "rc={0}".format(r.returncode)) and ok

        # check_highlights.py --strict must FAIL on active 95-char bullet
        r = subprocess.run([PY, os.path.join(HERE, "check_highlights.py"), bad_tex, "--strict"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok = check("check_highlights.py --strict catches active >85-char highlights", r.returncode == 1,
                   "rc={0}".format(r.returncode)) and ok

        # estimate_length.py runs cleanly
        r = subprocess.run([PY, os.path.join(HERE, "estimate_length.py"), bad_tex],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok = check("estimate_length.py runs on synthetic tex", r.returncode == 0,
                   "rc={0}".format(r.returncode)) and ok

        # stats_check.py --demo runs cleanly
        r = subprocess.run([PY, os.path.join(HERE, "stats_check.py"), "--demo"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok = check("stats_check.py --demo runs cleanly", r.returncode == 0,
                   "rc={0}".format(r.returncode)) and ok

        # audit_paper.py if present
        ap = os.path.join(HERE, "audit_paper.py")
        if os.path.exists(ap) and os.path.exists(lex_path):
            r = subprocess.run([PY, ap, bad_tex, "--lexicon", lex_path, "--strict"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            ok = check("audit_paper.py --strict flags bad synthetic tex", r.returncode == 1,
                       "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] audit_paper.py or ai_lexicon.json not yet present")

        # check_tex_hygiene.py if present
        hp = os.path.join(HERE, "check_tex_hygiene.py")
        if os.path.exists(hp):
            r = subprocess.run([PY, hp, bad_tex, "--bib", bad_bib, "--strict"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            ok = check("check_tex_hygiene.py --strict flags bad synthetic tex", r.returncode == 1,
                       "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] check_tex_hygiene.py not yet present")

        # ==============================================================
        # v2.0 REGRESSION TESTS
        # ==============================================================

        vc = os.path.join(HERE, "verify_citations.py")
        sc = os.path.join(HERE, "stats_check.py")

        # ---- verify_citations.py: standalone .bib -> N/A / null -------
        sa_bib = os.path.join(tmp, "standalone.bib")
        _write_file(sa_bib, (
            "@article{old1, author={A, B.}, title={Classic Control Paper}, journal={IEEE Transactions on Automatic Control}, year={2001}, volume={46}, pages={1--10}}\n"
            "@article{recent1, author={C, D.}, title={Recent Learning Paper}, journal={IEEE Transactions on Automatic Control}, year={2024}, pages={1--10}}\n"
            "@article{proc1, author={E, F.}, title={Venue Mistyped}, journal={Proceedings of the 60th IEEE Conference on Decision and Control (CDC)}, year={2021}, pages={100--105}}\n"
            "@article{proc2, author={G, H.}, title={Another Good Paper}, journal={Journal of Guidance, Control, and Dynamics}, year={2025}, pages={1--9}}\n"
            "@article{dupA, author={X, Y.}, title={Same Title For Duplicate Check}, journal={J}, year={2024}, pages={1--2}}\n"
            "@article{dupB, author={X, Y.}, title={Same Title For Duplicate Check}, journal={J}, year={2023}, pages={1--2}}\n"
        ))
        r = _run([PY, vc, sa_bib, "--format", "json", "--reference-year", "2026"])
        rep = _json_from_stdout(_decode(r.stdout))
        sa_nulls = False
        if isinstance(rep, dict):
            s = rep.get("summary", {})
            sa_nulls = (
                s.get("cited_keys", "missing") is None
                and s.get("cited_in_tex", "missing") is None
                and s.get("undefined_cites", "missing") is None
                and s.get("unused_bib_entries", "missing") is None
                and s.get("unused_entries", "missing") is None
                and rep.get("undefined_cites", "missing") is None
                and rep.get("unused_bib_entries", "missing") is None
                and (rep.get("near_duplicate_titles") or [{}])[0].get("entries")
                and all(x.get("cited", "missing") is None
                        for x in rep["near_duplicate_titles"][0]["entries"])
            )
        ok = check("verify_citations.py standalone .bib: cited/undefined/unused are null (JSON)",
                   r.returncode == 0 and sa_nulls, "rc={0}".format(r.returncode)) and ok

        r = _run([PY, vc, sa_bib, "--reference-year", "2026"])
        md = _decode(r.stdout)
        md_ok = (
            "| Cited keys in `.tex` | N/A |" in md
            and "| Undefined citations | N/A |" in md
            and "| Unused `.bib` entries | N/A |" in md
            and ", cited)" not in md
            and "dupA` (@article, 2024, N/A)" in md
        )
        ok = check("verify_citations.py standalone .bib: Markdown shows N/A (never 0/cited)",
                   r.returncode == 0 and md_ok, "rc={0}".format(r.returncode)) and ok

        # @article with conference venue + recency summary
        venue_ok = False
        recency_ok = False
        if isinstance(rep, dict):
            for it in rep.get("issues", []):
                if (it.get("key") == "proc1"
                        and it.get("kind") == "conference_venue_as_article"
                        and it.get("severity") == "medium"):
                    venue_ok = True
            s = rep.get("summary", {})
            rec = rep.get("recency", {})
            # 2026 window = 2022..2026: recent1(2024), proc1(2021 no), proc2(2025), dupA(2024), dupB(2023) -> 4 of 6
            recency_ok = (
                s.get("recent_5yr_count") == 4
                and abs(float(s.get("recent_5yr_pct", -1)) - 66.7) < 0.05
                and s.get("classic_count") == 1
                and rec.get("reference_year") == 2026
            )
        ok = check("verify_citations.py flags @article with conference venue (CDC) as medium",
                   venue_ok) and ok
        ok = check("verify_citations.py reports recent_5yr_pct + classic count",
                   recency_ok) and ok
        r = _run([PY, vc, sa_bib, "--reference-year", "2026"])
        exercises_md_rec = "Recency Summary" in _decode(r.stdout) and "66.7%" in _decode(r.stdout)
        ok = check("verify_citations.py Markdown includes Recency Summary table",
                   exercises_md_rec) and ok

        # .blg ingestion (auto sibling + bibtex_log_warnings section)
        blg_dir = os.path.join(tmp, "blgcase")
        _write_file(os.path.join(blg_dir, "paper.tex"),
                    "\\documentclass{article}\n\\begin{document}\n\\cite{ref1}\n\\bibliography{refs}\n\\end{document}\n")
        _write_file(os.path.join(blg_dir, "refs.bib"),
                    "@article{ref1, author={A, B.}, title={Some Title Here}, journal={IEEE Transactions on Automatic Control}, year={2024}, pages={1--2}}\n")
        _write_file(os.path.join(blg_dir, "paper.blg"),
                    "This is BibTeX\nDatabase file #1: refs.bib\n"
                    "Warning--empty pages in ref1\n"
                    "Warning--empty publisher in ref1\n"
                    'Warning--I didn\'t find a database entry for "ghost2020"\n')
        r = _run([PY, vc, os.path.join(blg_dir, "paper.tex"), "--bib", os.path.join(blg_dir, "refs.bib"),
                  "--format", "json", "--reference-year", "2026"])
        rep_blg = _json_from_stdout(_decode(r.stdout))
        blg_ok = False
        if isinstance(rep_blg, dict):
            ws = rep_blg.get("bibtex_log_warnings") or []
            types = set(w.get("type") for w in ws)
            blg_ok = (len(ws) == 3 and "empty pages" in types and "empty publisher" in types
                      and "missing entry" in types
                      and rep_blg.get("summary", {}).get("bibtex_log_warnings") == 3)
        ok = check("verify_citations.py ingests sibling .blg warnings into bibtex_log_warnings",
                   r.returncode == 0 and blg_ok, "rc={0}".format(r.returncode)) and ok
        r = _run([PY, vc, os.path.join(blg_dir, "paper.tex"), "--bib", os.path.join(blg_dir, "refs.bib")])
        blg_md = "BibTeX Log Warnings" in _decode(r.stdout) and "empty pages" in _decode(r.stdout)
        ok = check("verify_citations.py Markdown surfaces .blg warning section", blg_md) and ok

        # ---- stats_check.py -------------------------------------------
        const_json = os.path.join(tmp, "const_scores.json")
        _write_file(const_json, json.dumps({"A": [5.0, 5.0, 5.0, 5.0, 5.0],
                                            "B": [5.0, 5.0, 5.0, 5.0, 5.0]}))
        r = _run([PY, sc, "--scores-json", const_json, "--resamples", "200"])
        sc_const = _json_from_stdout(_decode(r.stdout))
        const_ok = False
        if isinstance(sc_const, dict) and sc_const.get("pairwise"):
            pw = sc_const["pairwise"][0]
            const_ok = (pw.get("welch_t", "missing") is None
                        and pw.get("welch_df", "missing") is None
                        and "undefined (zero variance in both groups)" in str(pw.get("warning", ""))
                        and "undefined (zero variance in both groups)" in str(pw.get("welch_warning", ""))
                        and '"inf"' not in _decode(r.stdout)
                        and "Infinity" not in _decode(r.stdout))
        ok = check("stats_check.py two constant arrays: welch_t/welch_df are null (not inf)",
                   r.returncode == 0 and const_ok, "rc={0}".format(r.returncode)) and ok

        iqr_json = os.path.join(tmp, "iqr_scores.json")
        _write_file(iqr_json, json.dumps({"A": [1, 2, 3, 4, 5]}))
        r = _run([PY, sc, "--scores-json", iqr_json, "--resamples", "200"])
        sc_iqr = _json_from_stdout(_decode(r.stdout))
        iqr_ok = False
        if isinstance(sc_iqr, dict):
            a = sc_iqr.get("summaries", {}).get("A", {})
            iqr_ok = (a.get("q1") == 2.0 and a.get("q3") == 4.0
                      and a.get("iqr_width") == 2.0 and a.get("iqr") == 2.0)
        ok = check("stats_check.py emits q1/q3/iqr/iqr_width (linear interpolation)",
                   r.returncode == 0 and iqr_ok, "rc={0}".format(r.returncode)) and ok

        paired_json = os.path.join(tmp, "paired_scores.json")
        _write_file(paired_json, json.dumps({
            "A": [10, 12, 11, 13, 14],
            "B": [8, 9, 10, 10, 11],
            "C": [2, 3, 4, 2, 3],
        }))
        r = _run([PY, sc, "--scores-json", paired_json, "--paired", "--resamples", "200"])
        sc_paired = _json_from_stdout(_decode(r.stdout))
        paired_ok = False
        if isinstance(sc_paired, dict) and sc_paired.get("pairwise"):
            all_have = True
            for pw in sc_paired["pairwise"]:
                pr = pw.get("paired")
                if not isinstance(pr, dict):
                    all_have = False
                    break
                for k in ("mean_diff", "ci_95", "paired_t", "df", "p_value",
                          "p_value_holm", "significant_holm_0.05"):
                    if k not in pr:
                        all_have = False
            first_pr = sc_paired["pairwise"][0].get("paired", {})
            paired_ok = (all_have
                         and first_pr.get("mean_diff") == 2.4
                         and first_pr.get("paired_t") == 6.0
                         and abs(first_pr.get("ci_95", [0, 0])[0] - 1.2894) < 0.001
                         and sc_paired.get("paired_analysis", {}).get("enabled") is True)
        ok = check("stats_check.py --paired runs cleanly with paired CI/t/p + Holm fields",
                   r.returncode == 0 and paired_ok, "rc={0}".format(r.returncode)) and ok

        scalar_json = os.path.join(tmp, "scalar_scores.json")
        _write_file(scalar_json, json.dumps({"nominal": 0.62}))
        r = _run([PY, sc, "--scores-json", scalar_json])
        err = _decode(r.stderr)
        scalar_ok = (r.returncode != 0 and "nominal" in err and "list" in err.lower()
                     and "Traceback" not in err)
        ok = check("stats_check.py scalar JSON exits non-zero with helpful error",
                   scalar_ok, "rc={0} err={1}".format(r.returncode, err.strip()[:110])) and ok

        unequal_json = os.path.join(tmp, "unequal_scores.json")
        _write_file(unequal_json, json.dumps({"A": [1, 2, 3], "B": [1, 2]}))
        r = _run([PY, sc, "--scores-json", unequal_json, "--paired", "--resamples", "100"])
        ok = check("stats_check.py --paired rejects unequal n with clear error",
                   r.returncode != 0 and "same number" in _decode(r.stderr).lower(),
                   "rc={0} err={1}".format(r.returncode, _decode(r.stderr).strip()[:90])) and ok

        # ---- check_tex_hygiene.py -------------------------------------
        if os.path.exists(hp):
            mod_dir = os.path.join(tmp, "modular")
            _write_file(os.path.join(mod_dir, "main.tex"), (
                "\\documentclass{cas-dc}\n"
                "\\begin{document}\n"
                "\\input{sec/a}\n"
                "See \\ref{eq:deep} and \\cite{ref1}.\n"
                "% \\input{commented_out_missing}\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n"
            ))
            _write_file(os.path.join(mod_dir, "sec", "a.tex"),
                        "\\section{Introduction}\nWe derive the result below.\n\\input{sec/b}\n")
            _write_file(os.path.join(mod_dir, "sec", "b.tex"),
                        "\\begin{equation}x=1\\label{eq:deep}\\end{equation}\n")
            _write_file(os.path.join(mod_dir, "refs.bib"),
                        "@article{ref1, author={A, B.}, title={Some Paper Title}, journal={IEEE Transactions on Automatic Control}, year={2024}, pages={1--2}}\n")
            r = _run([PY, hp, os.path.join(mod_dir, "main.tex"),
                      "--bib", os.path.join(mod_dir, "refs.bib"), "--format", "json"])
            rep_mod = _json_from_stdout(_decode(r.stdout))
            mod_ok = False
            if isinstance(rep_mod, dict):
                s = rep_mod.get("summary", {})
                ef = s.get("expanded_files") or []
                lab = s.get("labels", {})
                mod_ok = (
                    any(p.endswith("sec/a.tex") for p in ef)
                    and any(p.endswith("sec/b.tex") for p in ef)
                    and len(ef) >= 3
                    and lab.get("undefined_refs") == 0
                    and lab.get("unique_labels", 0) >= 1
                    and "eq:deep" not in (lab.get("undefined_ref_keys") or [])
                )
            ok = check("check_tex_hygiene.py recursive \\input{} resolves cross-file labels (no false undefined-ref)",
                       r.returncode == 0 and mod_ok, "rc={0}".format(r.returncode)) and ok

            ph_dir = os.path.join(tmp, "placeholders")
            _write_file(os.path.join(ph_dir, "draft.tex"), (
                "\\documentclass{cas-dc}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "Some text \\datareq{accuracy}{0.1--0.3} and \\figplaceholder{fig_arch}.\n"
                "TODO [PLACEHOLDER: fill in numbers]\n"
                "% \\datareq{commented}{out}\n"
                "\\end{document}\n"
            ))
            r = _run([PY, hp, os.path.join(ph_dir, "draft.tex"),
                      "--mode", "draft", "--strict", "--format", "json"])
            rep_draft = _json_from_stdout(_decode(r.stdout))
            draft_ok = False
            if isinstance(rep_draft, dict):
                cnt = rep_draft.get("summary", {}).get("placeholders", {}).get("counts", {})
                ph_findings = [f for f in rep_draft.get("findings", []) if f.get("group") == "placeholders"]
                draft_ok = (
                    cnt.get("datareq") == 1 and cnt.get("figplaceholder") == 1
                    and cnt.get("bracket_placeholder") == 1
                    and len(ph_findings) == 1 and ph_findings[0].get("severity") == "info"
                )
            ok = check("check_tex_hygiene.py --mode draft --strict allows \\datareq etc. (rc=0, info inventory)",
                       r.returncode == 0 and draft_ok, "rc={0}".format(r.returncode)) and ok

            r = _run([PY, hp, os.path.join(ph_dir, "draft.tex"),
                      "--mode", "submit", "--strict", "--format", "json"])
            rep_sub = _json_from_stdout(_decode(r.stdout))
            submit_ok = False
            if isinstance(rep_sub, dict):
                high_ph = [f for f in rep_sub.get("findings", [])
                           if f.get("group") == "placeholders" and f.get("severity") == "high"]
                submit_ok = len(high_ph) >= 3
            ok = check("check_tex_hygiene.py --mode submit --strict blocks \\datareq (rc=1, high findings)",
                       r.returncode == 1 and submit_ok, "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] check_tex_hygiene.py not yet present")

        # ---- audit_paper.py v2 regression tests -----------------------
        if os.path.exists(ap) and os.path.exists(lex_path):
            empty_tex = os.path.join(tmp, "empty_fragment.tex")
            _write_file(empty_tex, "% only a comment\n\n")
            r = _run([PY, ap, empty_tex, "--lexicon", lex_path, "--strict"])
            ok = check("audit_paper.py --strict fails 0-word fragment (rc=1)",
                       r.returncode == 1, "rc={0}".format(r.returncode)) and ok
            r = _run([PY, ap, empty_tex, "--lexicon", lex_path, "--strict", "--allow-fragment"])
            ok = check("audit_paper.py --strict --allow-fragment accepts 0-word fragment (rc=0)",
                       r.returncode == 0,
                       "rc={0} err={1}".format(r.returncode, _decode(r.stderr).strip()[:110])) and ok

            def_tex = os.path.join(tmp, "abstract_defensive.tex")
            _write_file(def_tex, (
                "\\documentclass{cas-dc}\n"
                "\\begin{document}\n"
                "\\begin{abstract}\n"
                "We propose a composite policy-action value controller for adaptive decision timing. "
                "The analysis is local, leaving global Lyapunov stability open. "
                "Experiments use a synthetic fixture and target-hardware timing is unmeasured.\n"
                "\\end{abstract}\n"
                "\\section{Introduction}\n"
                "Air combat decision timing matters for survivability. "
                "We study a a synthetic engineering engagement with a composite value function.\n"
                "\\section{Conclusions}\n"
                "We presented a controller and evaluated it in simulation.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, def_tex, "--lexicon", lex_path, "--format", "json",
                      "--max-hits", "500"])
            rep_def = _json_from_stdout(_decode(r.stdout))
            def_ok = False
            if isinstance(rep_def, dict):
                ad = rep_def.get("abstract_defensiveness") or {}
                recs = ad.get("findings") or []
                blob = json.dumps(recs, ensure_ascii=False).lower()
                def_ok = (
                    bool(recs)
                    and any(("lyapunov" in json.dumps(x, ensure_ascii=False).lower()
                             or str(x.get("rule", "")) == "leaving_open"
                             or "leaving" in json.dumps(x, ensure_ascii=False).lower())
                            for x in recs if isinstance(x, dict))
                    and any(("stm32" in json.dumps(x, ensure_ascii=False).lower()
                             or "unmeasured" in json.dumps(x, ensure_ascii=False).lower())
                            for x in recs if isinstance(x, dict))
                    and ("leaving_open" in blob or "lyapunov" in blob)
                )
            ok = check("audit_paper.py Abstract defensiveness catches 'leaving ... Lyapunov ... open' + 'target-hardware timing is unmeasured'",
                       isinstance(rep_def, dict) and def_ok,
                       "rc={0}".format(r.returncode)) and ok
            r = _run([PY, ap, def_tex, "--lexicon", lex_path, "--strict", "--max-hits", "5"])
            ok = check("audit_paper.py --strict fails Abstract with severe defensive phrases (rc=1)",
                       r.returncode == 1, "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] audit_paper.py or ai_lexicon.json not yet present")

        # ==============================================================
        # v2.1 REGRESSION TESTS
        # ==============================================================

        if os.path.exists(ap) and os.path.exists(lex_path):
            # -- sentence-length gate: 90-word Introduction sentence ------
            long_tex = os.path.join(tmp, "v21_long_sentence.tex")
            long_sentence = " ".join(["control"] * 88 + ["response", "converges."])
            _write_file(long_tex, (
                "\\documentclass{cas-dc}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                + long_sentence + "\n"
                "\\section{Conclusions}\n"
                "We presented the controller.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, long_tex, "--lexicon", lex_path, "--strict",
                      "--format", "json", "--max-hits", "0"])
            rep_long = _json_from_stdout(_decode(r.stdout))
            long_ok = False
            if isinstance(rep_long, dict):
                gate = None
                for g in rep_long.get("gates", []):
                    if g.get("id") == "intro_sentence_length":
                        gate = g
                        break
                first12 = " ".join(["control"] * 12)
                long_ok = (
                    gate is not None
                    and gate.get("status") == "fail"
                    and gate.get("value") == 90
                    and "line 4" in str(gate.get("detail", ""))
                    and "90 words" in str(gate.get("detail", ""))
                    and first12 in str(gate.get("detail", ""))
                )
            ok = check("audit_paper.py --strict fails a 90-word Introduction sentence (rc=1, line+count+first 12 words)",
                       r.returncode == 1 and long_ok,
                       "rc={0}".format(r.returncode)) and ok

            # -- body defensive-term density warning (>=8 terms) ----------
            def_tex_v21 = os.path.join(tmp, "v21_body_defensive.tex")
            _write_file(def_tex_v21, (
                "\\documentclass{cas-dc}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "The inertia estimate is unverified. The threshold schedule is unresolved. "
                "The calibration record leaves open one branch. The seed audit remains open here. "
                "The hold margins are unrecorded. The actuator timing is unavailable. "
                "The summary omits the budget. The draft does not assert generality. "
                "The appendix cannot verify the count. One check is pending.\n"
                "\\section{Conclusions}\n"
                "We presented the controller.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, def_tex_v21, "--lexicon", lex_path,
                      "--format", "json", "--max-hits", "0"])
            rep_bd = _json_from_stdout(_decode(r.stdout))
            bd_ok = False
            if isinstance(rep_bd, dict):
                gate = None
                for g in rep_bd.get("gates", []):
                    if g.get("id") == "body_defensive_density":
                        gate = g
                        break
                bd_ok = (
                    gate is not None
                    and gate.get("status") == "warn"
                    and isinstance(gate.get("value"), int)
                    and gate.get("value") >= 8
                )
            ok = check("audit_paper.py warns on >=8 body defensive admissions (status=warn)",
                       r.returncode == 0 and bd_ok,
                       "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] audit_paper.py v2.1 tests (tool or lexicon missing)")

        if os.path.exists(vc):
            # -- BibTeX brace-protection linter ---------------------------
            v21_bib = os.path.join(tmp, "v21_titles.bib")
            _write_file(v21_bib, (
                "@article{v21unprot, author={A, B.}, title={Robust mpc control with Hamilton-Jacobi reachability}, journal={IEEE Transactions on Automatic Control}, year={2024}, pages={1--2}}\n"
                "@article{v21prot, author={C, D.}, title={Robust {MPC} control with {Hamilton-Jacobi} reachability}, journal={IEEE Transactions on Automatic Control}, year={2024}, pages={1--2}}\n"
            ))
            r = _run([PY, vc, v21_bib, "--format", "json", "--reference-year", "2026"])
            rep_t = _json_from_stdout(_decode(r.stdout))
            title_ok = False
            if isinstance(rep_t, dict):
                hits = [it for it in rep_t.get("issues", [])
                        if it.get("kind") == "unprotected_title_case"]
                keys_hit = set(it.get("key") for it in hits)
                blob = " ".join(it.get("detail", "") for it in hits)
                title_ok = (
                    keys_hit == set(["v21unprot"])
                    and "'MPC'" in blob and "'{MPC}'" in blob
                    and "'Hamilton-Jacobi'" in blob
                    and "'{Hamilton-Jacobi}'" in blob
                )
            ok = check("verify_citations.py flags unprotected mpc / Hamilton-Jacobi and passes {MPC} / {Hamilton-Jacobi}",
                       r.returncode == 0 and title_ok,
                       "rc={0}".format(r.returncode)) and ok
        else:
            print("[SKIP] verify_citations.py v2.1 tests (tool missing)")

        if os.path.exists(hp):
            # -- mixed torque/momentum unit formats ------------------------
            mixed_unit_tex = os.path.join(tmp, "v21_mixed_units.tex")
            _write_file(mixed_unit_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "The wheel torque limit is 0.075 N\u00b7m in the figure and 0.075 Nm in the text.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, hp, mixed_unit_tex, "--format", "json"])
            rep_mu = _json_from_stdout(_decode(r.stdout))
            mixed_ok = False
            if isinstance(rep_mu, dict):
                mu = [f for f in rep_mu.get("findings", [])
                      if f.get("id") == "mixed_unit_formats"]
                if mu:
                    detail = str(mu[0].get("detail", ""))
                    mixed_ok = (
                        mu[0].get("severity") in ("low", "medium")
                        and u"N\u00b7m" in detail
                        and "Nm" in detail
                    )
            ok = check("check_tex_hygiene.py flags mixed N\u00b7m + Nm unit formats",
                       r.returncode == 0 and mixed_ok,
                       "rc={0}".format(r.returncode)) and ok

            unified_unit_tex = os.path.join(tmp, "v21_unified_units.tex")
            _write_file(unified_unit_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "The wheel torque limit is $0.075~\\mathrm{N\\cdot m}$ and the "
                "momentum limit is $0.85~\\mathrm{N\\cdot m\\cdot s}$.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, hp, unified_unit_tex, "--format", "json"])
            rep_uu = _json_from_stdout(_decode(r.stdout))
            unified_ok = False
            if isinstance(rep_uu, dict):
                mu = [f for f in rep_uu.get("findings", [])
                      if f.get("id") == "mixed_unit_formats"]
                unified_ok = len(mu) == 0
            ok = check("check_tex_hygiene.py passes unified \\mathrm{N\\cdot m} units",
                       r.returncode == 0 and unified_ok,
                       "rc={0}".format(r.returncode)) and ok

            # v2.2 regression checks: unreferenced fig/tab blocks strict,
            # Intro >1 figure fails, >3 inline math warns, >5 contributions warns,
            # standalone Assumptions subsection in Problem formulation warns.
            unref_fig_tex = os.path.join(tmp, "v22_unref_fig.tex")
            _write_file(unref_fig_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "Short prose with no reference to the figure below.\n"
                "\\begin{figure}\\caption{Orphan.}\\label{fig:orphan}\\end{figure}\n"
                "\\end{document}\n"
            ))
            r = _run([PY, hp, unref_fig_tex, "--strict", "--format", "json"])
            rep_uf = _json_from_stdout(_decode(r.stdout))
            uf_ok = isinstance(rep_uf, dict) and any(
                f.get("id") == "unused_label_fig" and f.get("severity") == "high"
                for f in rep_uf.get("findings", []))
            ok = check("check_tex_hygiene.py --strict blocks unreferenced fig label (high)",
                       r.returncode == 1 and uf_ok,
                       "rc={0}".format(r.returncode)) and ok

            bare_ref_tex = os.path.join(tmp, "v22_bare_ref.tex")
            _write_file(bare_ref_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Experiments}\n"
                "Done (Fig.~\\ref{fig:bare}).\n"
                "\\begin{figure}\\caption{Bare.}\\label{fig:bare}\\end{figure}\n"
                "\\end{document}\n"
            ))
            r = _run([PY, hp, bare_ref_tex, "--format", "json"])
            rep_bf = _json_from_stdout(_decode(r.stdout))
            bf_ok = isinstance(rep_bf, dict) and any(
                f.get("id") == "bare_float_ref" for f in rep_bf.get("findings", []))
            ok = check("check_tex_hygiene.py flags bare parenthetical float ref",
                       r.returncode == 0 and bf_ok,
                       "rc={0}".format(r.returncode)) and ok

            v22_intro_tex = os.path.join(tmp, "v22_intro_rules.tex")
            _write_file(v22_intro_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "Symbols $x_k$, $u_k$, $y_k$, and $z_k$ appear here.\n"
                "\\begin{figure}\\caption{One.}\\label{fig:a}\\end{figure}\n"
                "\\begin{figure}\\caption{Two.}\\label{fig:b}\\end{figure}\n"
                "\\begin{enumerate}\n"
                "\\item One.\n\\item Two.\n\\item Three.\n"
                "\\item Four.\n\\item Five.\n\\item Six.\n"
                "\\end{enumerate}\n"
                "\\section{Problem formulation}\n"
                "\\subsection{Assumptions}\n"
                "Basic assumptions are listed here.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, v22_intro_tex, "--strict", "--allow-fragment", "--format", "json"])
            rep_v22 = _json_from_stdout(_decode(r.stdout))
            v22_map = {}
            if isinstance(rep_v22, dict):
                for c in rep_v22.get("gates", []):
                    v22_map[c.get("id")] = c.get("status")
            ok = check("audit_paper.py --strict fails >1 figure in Introduction (v2.2)",
                       r.returncode == 1 and v22_map.get("intro_figures") == "fail",
                       "rc={0} status={1}".format(r.returncode, v22_map.get("intro_figures"))) and ok
            ok = check("audit_paper.py warns on >3 inline math spans in Introduction (v2.2)",
                       v22_map.get("intro_inline_math") == "warn",
                       "status={0}".format(v22_map.get("intro_inline_math"))) and ok
            ok = check("audit_paper.py warns on 6 contribution items (v2.2)",
                       v22_map.get("intro_contributions_count") == "warn",
                       "status={0}".format(v22_map.get("intro_contributions_count"))) and ok
            ok = check("audit_paper.py warns on standalone Assumptions subsection in PF (v2.2)",
                       v22_map.get("pf_standalone_assumptions") == "warn",
                       "status={0}".format(v22_map.get("pf_standalone_assumptions"))) and ok

            v22_lookup_tex = os.path.join(tmp, "v22_lookup_table.tex")
            _write_file(v22_lookup_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\section{Problem formulation}\n"
                "Table~\\ref{tab:params} lists symbols and units for the problem.\n"
                "\\begin{table}\\caption{Symbols and units for the system.}\\label{tab:params}"
                "\\begin{tabular}{ll}x & m\\end{tabular}\\end{table}\n"
                "\\section{Experiments}\n"
                "Table~\\ref{tab:res} summarizes benchmark performance across seeds.\n"
                "\\begin{table}\\caption{Nominal performance comparison.}\\label{tab:res}"
                "\\begin{tabular}{lr}A & 90\\%\\end{tabular}\\end{table}\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, v22_lookup_tex, "--strict", "--allow-fragment", "--format", "json"])
            rep_lk = _json_from_stdout(_decode(r.stdout))
            lk_map = {}
            if isinstance(rep_lk, dict):
                for c in rep_lk.get("gates", []):
                    lk_map[c.get("id")] = c.get("status")
            ok = check("audit_paper.py warns (non-blocking) on standalone symbol/parameter table (v2.2)",
                       r.returncode == 0 and lk_map.get("body_standalone_lookup_table") == "warn",
                       "rc={0} status={1}".format(r.returncode, lk_map.get("body_standalone_lookup_table"))) and ok

            v22_abs_tex = os.path.join(tmp, "v22_abs_numbers.tex")
            _write_file(v22_abs_tex, (
                "\\documentclass{article}\n"
                "\\begin{document}\n"
                "\\begin{abstract}\n"
                "In 3-DOF air combat, long horizons hinder learning. "
                "We propose a value-gated method for re-decision timing. "
                "Across 10 seeds, it achieves 83.5\\% win rate, 7.8\\% query rate, "
                "1.18 ms latency, 158 MB RAM, and 0.92 AUC over 150 steps.\n"
                "\\end{abstract}\n"
                "\\section{Introduction}\n"
                "Short intro body.\n"
                "\\end{document}\n"
            ))
            r = _run([PY, ap, v22_abs_tex, "--strict", "--allow-fragment", "--format", "json"])
            rep_ab = _json_from_stdout(_decode(r.stdout))
            ab_map = {}
            if isinstance(rep_ab, dict):
                for c in rep_ab.get("gates", []):
                    ab_map[c.get("id")] = c.get("status")
            ok = check("audit_paper.py warns (non-blocking) on >3 numeric tokens in Abstract (v2.2)",
                       r.returncode == 0 and ab_map.get("abstract_conciseness_and_numbers") == "warn",
                       "rc={0} status={1}".format(r.returncode, ab_map.get("abstract_conciseness_and_numbers"))) and ok
        else:
            print("[SKIP] check_tex_hygiene.py v2.1 tests (tool missing)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\nSELFTEST OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
