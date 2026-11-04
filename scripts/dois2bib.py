#!/usr/bin/env python3
"""Resolve DOIs in bib/dois.txt to BibTeX via Crossref and merge bib/manual.bib.

Replaces scripts/dois2bib.sh.
Run via uv:
    uv run python scripts/dois2bib.py
"""

from __future__ import annotations

import pathlib
import re
import unicodedata
import httpx

ROOT = pathlib.Path(__file__).resolve().parent.parent
BIB_DIR = ROOT / "bib"
DOIS_FILE = BIB_DIR / "dois.txt"
MANUAL_FILE = BIB_DIR / "manual.bib"
OUT_BIB = BIB_DIR / "references.bib"
OUT_KEYS = BIB_DIR / "keys.tsv"

USER_AGENT = "lotus-manuscript-isnptta/0.1 (https://github.com/lotus-initiative/lotus-manuscript-isnptta; mailto:adrutz@ethz.ch)"

KEY_OVERRIDES = {
    "1971": "PDB1971",
    "Vrandei2014": "Vrandecic2014",
    "CmaraLeret2021": "CamaraLeret2021",
    "CmaraLeret2026": "CamaraLeret2026",
}

GREEK_MAP = {
    "α": "{$\\alpha$}",
    "β": "{$\\beta$}",
    "γ": "{$\\gamma$}",
    "δ": "{$\\delta$}",
}


def ascii_alnum(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9]", "", norm)


def main() -> None:
    dois = [
        line.strip()
        for line in DOIS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    seen_keys: set[str] = set()
    entries: list[str] = []
    key_rows: list[str] = []

    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=30.0, headers=headers, follow_redirects=True) as client:
        for doi in dois:
            url = f"https://api.crossref.org/works/{doi}/transform/application/x-bibtex"
            resp = client.get(url)
            bib = resp.text.strip()
            if not bib.startswith("@"):
                print(f"[warn] Failed to resolve DOI: {doi}")
                continue
            m = re.match(r"^@([a-zA-Z]+)\{([^,]+),", bib)
            if not m:
                continue
            entry_type, raw_key = m.group(1), m.group(2)
            base_key = ascii_alnum(raw_key.replace("_", ""))
            base_key = KEY_OVERRIDES.get(base_key, base_key)
            new_key = base_key
            suffix_idx = 0
            while new_key in seen_keys:
                suffix_idx += 1
                new_key = f"{base_key}{chr(96 + suffix_idx)}"
            seen_keys.add(new_key)

            bib = bib.replace(f"{{{raw_key},", f"{{{new_key},", 1)
            # Preprints/blog posts without journal field -> @misc so BibTeX does not warn
            if entry_type.lower() == "article" and "journal=" not in bib.lower():
                bib = re.sub(r"^@article\{", "@misc{", bib, flags=re.IGNORECASE)
            for greek, tex in GREEK_MAP.items():
                bib = bib.replace(greek, tex)
            entries.append(bib)
            key_rows.append(f"{doi}\t{new_key}")

    if MANUAL_FILE.exists():
        entries.append(MANUAL_FILE.read_text(encoding="utf-8").strip())

    OUT_BIB.write_text("\n\n".join(entries) + "\n", encoding="utf-8")
    OUT_KEYS.write_text("\n".join(key_rows) + "\n", encoding="utf-8")
    print(f"[bib] Wrote {len(key_rows)} DOI entries + manual entries -> {OUT_BIB.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
