#!/usr/bin/env python3
"""Language, style, citation, and identifier checks for the manuscript (`./mk check`).

Prose is first rendered roughly as it will appear in the PDF: inline `{python}`
metric expressions are evaluated through scripts/metrics.py and citations and
markup are stripped, so the grammar checker sees real numbers instead of code.
Then these gates run, and the script exits non-zero if any reports an issue:

1. Vale with the ACS, proselint, and write-good styles in styles/.
2. typos over the manuscript, SI, scripts, and README.
3. LanguageTool (en-US) over the rendered prose.
4. Every cited key is CiTO-annotated and present in bib/references.bib and in
   bib/dois.txt (via keys.tsv) or bib/manual.bib.
5. No body sentence longer than MAX_BODY_SENTENCE_WORDS.
6. No em dashes or inline `---`.
7. Abstract no longer than MAX_ABSTRACT_WORDS.
8. None of the known-wrong ontology CURIEs or QIDs in BANNED_IDENTIFIERS.
9. Every inline `{python}` expression evaluates without error.

A missing external tool (vale, typos, languagetool) is an error. Set
LOTUS_SKIP_TOOLS=vale,typos,languagetool to skip one deliberately.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from metrics import fmt, g, n, pct, s  # noqa: E402

PROSE_FILES = [
    ROOT / "manuscript.qmd",
    ROOT / "si" / "supporting_information.qmd",
]

MAX_BODY_SENTENCE_WORDS = 85
MAX_ABSTRACT_WORDS = 200

# Known wrong/hallucinated OBO CURIEs or disambiguation QIDs caught during live OLS4/Wikidata verification
BANNED_IDENTIFIERS: dict[str, str] = {
    "Q4122726": "Wikimedia disambiguation page; use Q3461459 for sponge genus Callyspongia",
    "BCO:0000045": "Non-existent BCO term; use dwc:LivingSpecimen directly",
    "BCO:0000046": "BCO 'material target of observation role'; use dwc:PreservedSpecimen directly",
    "FAO:0000018": "FAO 'unicellular structure'; use FAO:0000011 for mycelium or FAO:0000012 for basidiocarp",
    "UBERON:0001003": "UBERON vertebrate 'skin epidermis'; use UBERON:0001001 for chitin-based arthropod cuticle",
    "PO:0025025": "PO 'root system'; use PO:0009005 (root) + PO:0004518 (bark) for root bark",
    "CHMO:0000146": "CHMO RHEED; use CHMO:0000159 for single-crystal X-ray diffraction",
    "CHMO:0000604": "CHMO HSQC; use CHMO:0000607 for NOESY",
    "CHMO:0000605": "CHMO TOCSY; use CHMO:0000610 for ROESY or CHMO:0000607 for NOESY",
    "CHMO:0000705": "CHMO ESI-FTICR-MS; use CHMO:0000701 for LC-MS/MS",
    "CHMO:0000795": "CHMO UHPLC; use CHMO:0001926 for electronic circular dichroism (ECD)",
    "ECO:0006008": "ECO ChIP-exo evidence; use ECO:0001105 for NMR evidence",
    "ECO:0000062": "ECO cRNA microarray evidence; use ECO:0006200 for circular dichroism evidence",
}

# Rules in LanguageTool that false-positive on scientific notation, chemical names, or line-per-sentence formatting
LT_DISABLED_RULES = ",".join(
    [
        "MORFOLOGIK_RULE_EN_US",
        "WHITESPACE_RULE",
        "UPPERCASE_SENTENCE_START",
        "EN_QUOTES",
        "DASH_RULE",
        "ARROWS",
        "PLUS_MINUS",
        "MULTIPLICATION_SIGN",
        "SENTENCE_WHITESPACE",
        "COMMA_PARENTHESIS_WHITESPACE",
        "UNPAIRED_BRACKETS",
        "EVERYDAY_EVERY_DAY",
    ]
)


# Inline expressions that failed to evaluate; reported as errors by main().
INLINE_ERRORS: set[tuple[str, str]] = set()


def evaluate_inline_python(expr: str) -> str:
    """Evaluate a Quarto `{python} <expr>` snippet against manuscript metrics."""
    try:
        val = eval(expr, {"__builtins__": __builtins__, "n": n, "g": g, "s": s, "fmt": fmt, "pct": pct, "round": round})
        return str(val)
    except (KeyError, NameError, TypeError, ValueError, SyntaxError, ZeroDivisionError) as exc:
        INLINE_ERRORS.add((expr, f"{type(exc).__name__}: {exc}"))
        return "10"


def missing_tool(name: str, hint: str) -> int:
    """A missing checker is a failure, not a pass. Set LOTUS_SKIP_TOOLS=name1,name2 to skip deliberately."""
    skipped = {x.strip() for x in os.environ.get("LOTUS_SKIP_TOOLS", "").split(",") if x.strip()}
    if name in skipped:
        print(f"  [SKIP] {name} skipped via LOTUS_SKIP_TOOLS.")
        return 0
    print(f"  [Tool:ERROR] {name} not found ({hint}). Set LOTUS_SKIP_TOOLS={name} to skip deliberately.")
    return 1


def render_prose_line(line: str) -> str:
    """Convert a raw Quarto/LaTeX markdown line into clean rendered English prose."""
    if line.startswith((":::", "\\includegraphics", "\\newpage", "\\clearpage", "\\begin{", "\\end{", "\\centering", "![](", "| :---")):
        return ""
    # Replace `{python} ...` with actual evaluated metric values
    out = re.sub(
        r"`\{python\}\s*([^`]+)`",
        lambda m: evaluate_inline_python(m.group(1)),
        line,
    )
    # Strip pandoc/CiTO citations like ` [@cito_extends:Rutz2022; @cito_usesDataFrom:Kim2024]`
    out = re.sub(r"\s*\[@[^\]]+\]", "", out)
    # Unwrap Markdown links `[label](https://...)` -> `label` (e.g. moteado Wikidata entity links)
    out = re.sub(r"\[([^\]]+)\]\(https?://[^\)]+\)", r"\1", out)

    # Preserve readable words inside backtick spans while replacing paths/CLI flags/SMILES with neutral nouns
    def _clean_code_span(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9 _-]*", inner):
            return inner
        if re.fullmatch(r"[0-9,%<>=\sA-Za-z-]+", inner) and ".." not in inner:
            return inner
        return "value"

    out = re.sub(r"`([^`]+)`", _clean_code_span, out)
    # Convert LaTeX macros to plain text
    out = re.sub(r"\\textbf\{\[TODO:[^\}]*\]\}", "", out)
    out = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", out)
    out = re.sub(r"\\textbf\{([^}]*)\}", r"\1", out)
    out = re.sub(r"\\emph\{([^}]*)\}", r"\1", out)
    out = re.sub(r"\\url\{([^}]*)\}", "the web portal", out)
    out = re.sub(r"\\cite\{[^}]*\}", "", out)
    # Convert inline math
    out = re.sub(r"\$\\ge\s*([0-9.]+)\$", r"at least \1", out)
    out = re.sub(r"\$\\le\s*([0-9.]+)\$", r"at most \1", out)
    out = re.sub(r"\$\\leftrightarrow\$", "to", out)
    out = re.sub(r"\$\\times\$", "x", out)
    out = re.sub(r"\$([A-Za-z])\$-based", r"\1-based", out)
    out = re.sub(r"\$[^$]+\$", "10", out)
    # Strip markdown bold/italic markers and headings
    out = re.sub(r"^#+\s*", "", out)
    out = re.sub(r"^>\s*", "", out)
    out = out.replace("**", "").replace("*", "")
    out = out.replace("--", "–")
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out


def normalize_domain_collocations_for_lt(text: str) -> str:
    """Normalize domain-specific chemistry/data-commons noun phrases that LanguageTool's POS tagger misclassifies."""
    out = re.sub(r"\b(Natural|natural) (Products|products) (?=[A-Za-z])", r"\1-product ", text)
    out = re.sub(r"\b([Tt]his|[Aa]|[Tt]he|[Oo]pen) [Cc]ommons\b", r"\1 repository", out)
    out = re.sub(r"\bthis genus of\b", "this clade of", out)
    out = re.sub(r"\beach SMILES\b", "each structure", out)
    return out


def extract_rendered_lines(path: pathlib.Path) -> list[tuple[int, str]]:
    """Extract (line_number, rendered_sentence) pairs from a `.qmd` or `.md` file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rendered: list[tuple[int, str]] = []
    in_yaml = False
    in_abstract = False
    in_code_block = False

    for idx, raw in enumerate(lines, start=1):
        if idx == 1 and raw.strip() == "---":
            in_yaml = True
            continue
        if in_yaml:
            if raw.strip() == "---":
                in_yaml = False
                in_abstract = False
                continue
            if raw.startswith("title:"):
                title_text = raw.partition(":")[2].strip().strip('"')
                rendered.append((idx, render_prose_line(title_text)))
            elif raw.startswith("abstract:"):
                in_abstract = True
            elif in_abstract:
                if re.match(r"^[a-zA-Z0-9_-]+:", raw):
                    in_abstract = False
                else:
                    cleaned = render_prose_line(raw.strip())
                    if cleaned:
                        rendered.append((idx, cleaned))
            continue

        if raw.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        if raw.strip().startswith("|"):
            continue

        cleaned = render_prose_line(raw)
        if cleaned:
            rendered.append((idx, cleaned))
    return rendered


def run_vale() -> int:
    """Run Vale with ACS, proselint, and write-good styles."""
    vale_bin = shutil.which("vale")
    if vale_bin is None:
        return missing_tool("vale", "brew install vale")
    cmd = [vale_bin, "--output=JSON", *[str(p.relative_to(ROOT)) for p in PROSE_FILES]]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    try:
        data = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        print(proc.stdout, proc.stderr)
        return 1

    issues = 0
    for filepath, alerts in data.items():
        for a in alerts:
            issues += 1
            line = a.get("Line", 0)
            col = a.get("Span", [0, 0])[0]
            sev = a.get("Severity", "warning").upper()
            check = a.get("Check", "")
            msg = a.get("Message", "")
            print(f"  [Vale:{sev}] {filepath}:{line}:{col} ({check}) -> {msg}")
    return issues


def run_typos() -> int:
    """Run Typos CLI across manuscript, SI, scripts, and README."""
    typos_bin = shutil.which("typos")
    if typos_bin is None:
        return missing_tool("typos", "brew install typos-cli")
    cmd = [
        typos_bin,
        "--format",
        "json",
        "manuscript.qmd",
        "si",
        "scripts",
        "README.md",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    issues = 0
    for line in (proc.stdout or "").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("type") == "typo":
            issues += 1
            path = rec.get("path", "")
            lnum = rec.get("line_num", 0)
            typo = rec.get("typo", "")
            corr = ", ".join(rec.get("corrections", []))
            print(f"  [Typos:ERROR] {path}:{lnum} `{typo}` -> `{corr}`")
    return issues


def run_languagetool() -> int:
    """Run LanguageTool in a single batched JVM call across all rendered prose files."""
    lt_bin = shutil.which("languagetool")
    if lt_bin is None:
        return missing_tool("languagetool", "brew install languagetool")

    chunks: list[str] = []
    offsets: list[tuple[int, int, pathlib.Path, int]] = []
    cursor = 0

    for path in PROSE_FILES:
        rel = path.relative_to(ROOT)
        for line_no, raw_text in extract_rendered_lines(path):
            text = normalize_domain_collocations_for_lt(raw_text)
            start = cursor
            end = start + len(text)
            offsets.append((start, end, rel, line_no))
            chunks.append(text)
            cursor = end + 2

    if not chunks:
        return 0

    full_text = "\n\n".join(chunks)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as tmp:
        tmp.write(full_text)
        tmp_path = pathlib.Path(tmp.name)

    try:
        cmd = [
            lt_bin,
            "-c",
            "utf-8",
            "-l",
            "en-US",
            "--disable",
            LT_DISABLED_RULES,
            "--json",
            str(tmp_path),
        ]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        payload = json.loads(proc.stdout or "{}")
    finally:
        tmp_path.unlink(missing_ok=True)

    issues = 0
    for match in payload.get("matches", []):
        offset = match.get("offset", 0)
        length = match.get("length", 0)
        rule_id = match.get("rule", {}).get("id", "UNKNOWN")
        msg = match.get("message", "")
        repls = [r.get("value", "") for r in match.get("replacements", [])[:3]]
        snippet = full_text[offset : offset + length]

        src_rel = pathlib.Path("manuscript.qmd")
        src_line = 1
        for start, end, rel, lno in offsets:
            if start <= offset <= end:
                src_rel = rel
                src_line = lno
                break

        issues += 1
        repl_str = f" (suggest: {', '.join(repr(r) for r in repls)})" if repls else ""
        print(f"  [LanguageTool:{rule_id}] {src_rel}:{src_line} on {snippet!r} -> {msg}{repl_str}")

    return issues


def find_unannotated_citations(text: str) -> list[str]:
    """Return keys cited as `[@Key]` / `; @Key` without a `cito_<property>:` prefix."""
    return sorted(set(re.findall(r"(?:\[|;\s*)-?@(?!cito_)([A-Za-z][A-Za-z0-9_]*)\b", text)))


def check_bibliography_integrity() -> int:
    """Verify all cited keys in manuscript.qmd exist in references.bib and upstream sources."""
    ms_text = (ROOT / "manuscript.qmd").read_text(encoding="utf-8")
    cited_keys = set(re.findall(r"@cito_[A-Za-z]+:([A-Za-z0-9_]+)", ms_text))
    cited_keys.update(re.findall(r"\\cite\{([A-Za-z0-9_]+)\}", ms_text))
    bare = find_unannotated_citations(ms_text)

    ref_text = (ROOT / "bib" / "references.bib").read_text(encoding="utf-8")
    ref_keys = set(re.findall(r"^@[A-Za-z]+\{([^,]+),", ref_text, flags=re.M))

    manual_text = (ROOT / "bib" / "manual.bib").read_text(encoding="utf-8")
    manual_keys = set(re.findall(r"^@[A-Za-z]+\{([^,]+),", manual_text, flags=re.M))

    keys_tsv = (ROOT / "bib" / "keys.tsv").read_text(encoding="utf-8").splitlines()
    doi_keys = {line.split("\t")[1].strip() for line in keys_tsv if "\t" in line}
    upstream_keys = manual_keys | doi_keys

    issues = 0
    for k in bare:
        issues += 1
        print(f"  [Bib:ERROR] Citation `@{k}` has no CiTO annotation; write `@cito_<property>:{k}`.")
    for k in sorted(cited_keys):
        if k not in ref_keys:
            issues += 1
            print(f"  [Bib:ERROR] Cited key `{k}` is missing from `bib/references.bib`.")
        if k not in upstream_keys:
            issues += 1
            print(f"  [Bib:ERROR] Cited key `{k}` is missing from upstream `bib/dois.txt` (`keys.tsv`) and `bib/manual.bib`.")
    if issues == 0:
        print(
            f"  Verified {len(cited_keys)} unique cited keys across `bib/references.bib` and upstream sources (`dois.txt` + `manual.bib`)."
        )
    return issues


def check_readability_and_sentence_length() -> int:
    """Compute scholarly readability metrics and enforce max body-sentence length."""
    pairs = extract_rendered_lines(ROOT / "manuscript.qmd")
    body_pairs = [
        (lno, text)
        for lno, text in pairs
        if len(text.split()) >= 4 and not text.startswith(("Figure ", "Table ", "(A) ", "(B) ", "(C) ", "(D) ", "(E) ", "(F) "))
    ]
    word_counts = [len(s.split()) for _, s in body_pairs]
    total_words = sum(word_counts)
    avg_len = total_words / max(len(body_pairs), 1)
    sorted_lens = sorted(word_counts)
    median_len = sorted_lens[len(sorted_lens) // 2] if sorted_lens else 0
    max_len = max(word_counts) if word_counts else 0
    print(
        f"  Manuscript prose: {len(body_pairs)} body sentences, {total_words:,} words "
        f"(median {median_len} words/sentence, mean {avg_len:.1f}, max {max_len}; limit <= {MAX_BODY_SENTENCE_WORDS})."
    )
    issues = 0
    for lno, text in body_pairs:
        wc = len(text.split())
        if wc > MAX_BODY_SENTENCE_WORDS:
            issues += 1
            print(f"  [SentenceLength:WARN] manuscript.qmd:{lno} has {wc} words (> {MAX_BODY_SENTENCE_WORDS}): {text[:90]}...")
    return issues


def check_no_em_dashes() -> int:
    """Ensure no Unicode em dashes (U+2014) or inline LaTeX triple-dashes (---) exist in prose, docs, or figure scripts."""
    scan_paths = [
        ROOT / "manuscript.qmd",
        ROOT / "cover_letter.md",
        ROOT / "email_to_editor.md",
        ROOT / "README.md",
        *sorted((ROOT / "si").glob("*.qmd")),
        *sorted((ROOT / "si").glob("*.md")),
        *sorted((ROOT / "scripts").glob("*.py")),
    ]
    issues = 0
    for path in scan_paths:
        if not path.exists():
            continue
        rel = path.relative_to(ROOT)
        for lno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if "\u2014" in line:
                issues += 1
                print(f"  [EmDash:ERROR] {rel}:{lno} contains Unicode em dash (U+2014): {line.strip()[:80]}")
            stripped = line.strip()
            # Allow YAML frontmatter / Markdown horizontal rules (`---`), Markdown table dividers (`|---|`), and LaTeX comments (`% ---`)
            if stripped == "---" or stripped.startswith(("|", "% ---", "# ---")):
                continue
            if "---" in line and path.suffix in {".qmd", ".md", ".tex"}:
                issues += 1
                print(f"  [EmDash:ERROR] {rel}:{lno} contains inline triple-dash `---`: {line.strip()[:80]}")
    if issues == 0:
        print(f"  OK (0 em dashes or inline `---` across {len(scan_paths)} prose, documentation, and script files)")
    return issues


def check_abstract_word_count() -> int:
    """Enforce ACS Journal of Natural Products abstract word-count guardrail."""
    lines = (ROOT / "manuscript.qmd").read_text(encoding="utf-8").splitlines()
    in_yaml = False
    in_abstract = False
    abs_sentences: list[str] = []
    for idx, raw in enumerate(lines, start=1):
        if idx == 1 and raw.strip() == "---":
            in_yaml = True
            continue
        if in_yaml:
            if raw.strip() == "---":
                break
            if raw.startswith("abstract:"):
                in_abstract = True
            elif in_abstract:
                if re.match(r"^[a-zA-Z0-9_-]+:", raw):
                    break
                cleaned = render_prose_line(raw.strip())
                if cleaned:
                    abs_sentences.append(cleaned)
    words = " ".join(abs_sentences).split()
    wc = len(words)
    print(f"  Rendered abstract length: {wc} words (ACS J. Nat. Prod. guardrail <= {MAX_ABSTRACT_WORDS}).")
    if wc > MAX_ABSTRACT_WORDS:
        print(f"  [AbstractLength:ERROR] Abstract has {wc} words (> {MAX_ABSTRACT_WORDS}).")
        return 1
    return 0


def check_identifier_integrity() -> int:
    """Ensure zero hallucinated OBO CURIEs or disambiguation Wikidata QIDs appear in manuscript, SI, or scripts."""
    scan_paths = [
        ROOT / "manuscript.qmd",
        *sorted((ROOT / "si").glob("*.qmd")),
        *sorted((ROOT / "si").glob("*.md")),
        *sorted((ROOT / "si").glob("*.tsv")),
        *sorted((ROOT / "scripts").glob("*.py")),
    ]
    issues = 0
    self_path = pathlib.Path(__file__).resolve()
    for path in scan_paths:
        if not path.exists() or path.resolve() == self_path:
            continue
        rel = path.relative_to(ROOT)
        for lno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for bad_id, reason in BANNED_IDENTIFIERS.items():
                if bad_id in line:
                    issues += 1
                    print(f"  [Identifier:ERROR] {rel}:{lno} contains wrong identifier `{bad_id}` -> {reason}")
    if issues == 0:
        print(f"  OK (0 banned/hallucinated OBO CURIEs or QIDs across {len(scan_paths) - 1} files)")
    return issues


def check_find_replace_artifacts() -> int:
    """Catch accidental global find-and-replace strings such as `commonsed` or `commonsing`."""
    artifact_re = re.compile(r"\bcommons(?:ed|ing|er|ers)\b", re.IGNORECASE)
    scan_paths = [
        ROOT / "manuscript.qmd",
        ROOT / "cover_letter.md",
        ROOT / "README.md",
        *sorted((ROOT / "si").glob("*.qmd")),
        *sorted((ROOT / "si").glob("*.md")),
    ]
    issues = 0
    for path in scan_paths:
        if not path.exists():
            continue
        rel = path.relative_to(ROOT)
        for lno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for match in artifact_re.finditer(line):
                issues += 1
                print(f"  [Artifact:ERROR] {rel}:{lno} contains find-and-replace artifact `{match.group(0)}`")
    if issues == 0:
        print(f"  OK (0 find-and-replace artifacts across {len(scan_paths)} prose and doc files)")
    return issues


def check_todos_absent() -> int:
    """Optional pre-submission check (`--no-todos`): fail if any `[TODO` marker remains."""
    scan_paths = [
        ROOT / "manuscript.qmd",
        ROOT / "cover_letter.md",
        *sorted((ROOT / "si").glob("*.qmd")),
    ]
    issues = 0
    for path in scan_paths:
        if not path.exists():
            continue
        rel = path.relative_to(ROOT)
        for lno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if "[TODO" in line:
                issues += 1
                print(f"  [TODO:ERROR] {rel}:{lno}: {line.strip()[:80]}")
    if issues == 0:
        print("  OK (0 [TODO] markers remaining)")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Language, citation, and identifier checks for the manuscript.")
    parser.add_argument("--no-todos", action="store_true", help="Fail if any [TODO marker remains in prose or cover letter.")
    args = parser.parse_args(argv)

    print("=== 1. Vale (ACS Style Guide + proselint + write-good) ===")
    vale_issues = run_vale()
    if vale_issues == 0:
        print("  OK (0 alerts)")

    print("=== 2. Typos (Source & Prose Spell Checker) ===")
    typos_issues = run_typos()
    if typos_issues == 0:
        print("  OK (0 typos)")

    print("=== 3. LanguageTool (Rendered Quarto Grammar & Syntax Audit) ===")
    lt_issues = run_languagetool()
    if lt_issues == 0:
        print("  OK (0 grammar/style alerts)")

    print("=== 4. Bibliography & CiTO Citation Integrity ===")
    bib_issues = check_bibliography_integrity()

    print("=== 5. Scholarly Prose Readability & Sentence-Length Guardrail ===")
    len_issues = check_readability_and_sentence_length()

    print("=== 6. Zero Em-Dash & Inline Triple-Dash Guardrail ===")
    dash_issues = check_no_em_dashes()

    print("=== 7. ACS Abstract Word-Count Guardrail ===")
    abs_issues = check_abstract_word_count()

    print("=== 8. Ontology CURIE & Wikidata QID Integrity ===")
    id_issues = check_identifier_integrity()

    print("=== 9. Find-and-Replace Artifact Guardrail ===")
    artifact_issues = check_find_replace_artifacts()

    print("=== 10. Inline Python Metric Expressions ===")
    for path in PROSE_FILES:
        extract_rendered_lines(path)
    for expr, err in sorted(INLINE_ERRORS):
        print(f"  [Inline:ERROR] `{{python}} {expr}` -> {err}")
    if not INLINE_ERRORS:
        print("  OK (all inline expressions evaluate)")
    inline_issues = len(INLINE_ERRORS)

    todo_issues = 0
    if args.no_todos:
        print("=== 11. Pre-Submission [TODO] Marker Check ===")
        todo_issues = check_todos_absent()

    total = (
        inline_issues
        + vale_issues
        + typos_issues
        + lt_issues
        + bib_issues
        + len_issues
        + dash_issues
        + abs_issues
        + id_issues
        + artifact_issues
        + todo_issues
    )
    if total > 0:
        print(f"\nFound {total} language/grammar/style/bibliography/identifier issue(s).")
        return 1
    print("\nAll language, grammar, bibliography, identifier, and ACS style checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
