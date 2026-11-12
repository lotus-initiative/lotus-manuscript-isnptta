#!/usr/bin/env python3
"""Resolve DOIs in bib/dois.txt to BibTeX via Crossref and merge bib/manual.bib.

Applies deterministic ACS / JNP title formatting (protecting acronyms such as
{LOTUS}, {Wikidata}, {SMILES}, {InChI}, {NMR}, {SPARQL}, {PubChem}, {COCONUT}
and italicizing Latin binomials and journal titles inside article titles) so
that running `./mk bib` always produces a publication-ready `bib/references.bib`.
"""

from __future__ import annotations

import pathlib
import re
import sys
import unicodedata

import httpx

from http_identity import USER_AGENT

ROOT = pathlib.Path(__file__).resolve().parent.parent
BIB_DIR = ROOT / "bib"
DOIS_FILE = BIB_DIR / "dois.txt"
MANUAL_FILE = BIB_DIR / "manual.bib"
OUT_BIB = BIB_DIR / "references.bib"
OUT_KEYS = BIB_DIR / "keys.tsv"

KEY_OVERRIDES = {
    "1971": "PDB1971",
    "Vrandei2014": "Vrandecic2014",
    "CmaraLeret2021": "CamaraLeret2021",
    "CmaraLeret2026": "CamaraLeret2026",
}

YEAR_OVERRIDES = {
    "10.1093/nar/gkae1059": ("2025", "Jan"),
    "10.1093/nar/gkae1063": ("2025", "Jan"),
    "10.1093/nar/gkae1093": ("2025", "Jan"),
}

ADDRESS_OVERRIDES = {
    "10.1145/3132847.3132921": "New York, NY",
}

GREEK_MAP = {
    "α": "{$\\alpha$}",
    "β": "{$\\beta$}",
    "γ": "{$\\gamma$}",
    "δ": "{$\\delta$}",
}

PROTECTED_TITLE_TERMS = [
    "LOTUS",
    "Wikidata",
    "PubChem",
    "COCONUT",
    "MIBiG",
    "MITE",
    "NAPRALERT",
    "IDSM ChemWebRDF",
    "SPARQLing",
    "SPARQL",
    "QLever",
    "InChIKey",
    "InChI",
    "SMILES",
    "IUPAC",
    "OPSIN",
    "DECIMER",
    "STOUT",
    "NMR",
    "SAPID",
    "RXR",
    "FAIR",
    "CARE",
    "AlphaFold",
    "SIB",
    "MassQL",
    "Hyperelodione D",
    "Erectones A and B",
]

ITALIC_TITLE_TERMS = [
    "Journal of Natural Products",
    "Rosmarinus officinalis",
    "Salvia officinalis",
    "Taxomyces andreanae",
    "Swertia chirayita",
    "Hypericum elodeoides",
    "Cortinarius subtortus",
    "Amanita vidua",
    "Callichilia inaequalis",
    "Mitragyna speciosa",
    "Heteromurus nitidus",
]

CASSI_JOURNALS = {
    "ACM Transactions on the Web": "ACM Trans. Web",
    "ACS Central Science": "ACS Cent. Sci.",
    "Agricultural and Biological Chemistry": "Agric. Biol. Chem.",
    "Angewandte Chemie International Edition": "Angew. Chem., Int. Ed.",
    "Bioorganic Chemistry": "Bioorg. Chem.",
    "Briefings in Bioinformatics": "Briefings Bioinf.",
    "Communications of the ACM": "Commun. ACM",
    "Computing in Science & Engineering": "Comput. Sci. Eng.",
    "Current Opinion in Biotechnology": "Curr. Opin. Biotechnol.",
    "Current Opinion in Chemical Biology": "Curr. Opin. Chem. Biol.",
    "Current Research in Food Science": "Curr. Res. Food Sci.",
    "Data Science Journal": "Data Sci. J.",
    "Frontiers in Plant Science": "Front. Plant Sci.",
    "Journal of Agricultural and Food Chemistry": "J. Agric. Food Chem.",
    "Journal of Chemical Information and Computer Sciences": "J. Chem. Inf. Comput. Sci.",
    "Journal of Chemical Information and Modeling": "J. Chem. Inf. Model.",
    "Journal of Cheminformatics": "J. Cheminf.",
    "Journal of Medicinal Chemistry": "J. Med. Chem.",
    "Journal of Natural Products": "J. Nat. Prod.",
    "Journal of Web Semantics": "Web Semant.",
    "Microbiology Resource Announcements": "Microbiol. Resour. Announc.",
    "Natural Product Reports": "Nat. Prod. Rep.",
    "Nature Biotechnology": "Nat. Biotechnol.",
    "Nature Communications": "Nat. Commun.",
    "Nature New Biology": "Nat. New Biol.",
    "Nature Reviews Drug Discovery": "Nat. Rev. Drug Discovery",
    "Nucleic Acids Research": "Nucleic Acids Res.",
    "PLOS Computational Biology": "PLoS Comput. Biol.",
    "Proceedings of the National Academy of Sciences": "Proc. Natl. Acad. Sci. U. S. A.",
    "Quantitative Science Studies": "Quant. Sci. Stud.",
    "Scientific Data": "Sci. Data",
    "The Journal of Organic Chemistry": "J. Org. Chem.",
    "Zeitschrift für Lebensmittel-Untersuchung und -Forschung": "Z. Lebensm.-Unters.-Forsch.",
}


def normalize_journal_field(bib: str) -> str:
    """Standardize BibTeX journal names to ACS CASSI abbreviations."""
    m = re.search(r"(journal\s*=\s*\{)(.*?)(\})", bib, flags=re.S)
    if not m:
        return bib
    full = " ".join(m.group(2).split())
    abbr = CASSI_JOURNALS.get(full, full)
    return bib[: m.start()] + m.group(1) + abbr + m.group(3) + bib[m.end() :]


def ascii_alnum(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9]", "", norm)


def format_title_field(bib: str) -> str:
    """Protect acronyms and italicize Latin binomials inside the BibTeX title={...} field."""
    m = re.search(
        r"(title\s*=\s*\{)(.*?)(\},\s*(?:volume|url|DOI|number|journal|booktitle|publisher|author|year|howpublished|pages|ISSN|ISBN))",
        bib,
        flags=re.S,
    )
    if not m:
        return bib
    prefix, title, suffix = m.group(1), m.group(2), m.group(3)
    # Strip HTML italics from Crossref if present
    title = re.sub(r"<i>(.*?)</i>", r"\\emph{\1}", title)
    title = title.replace("&amp;", r"\&").replace("%", r"\%")
    title = title.replace("\u2014", " -- ").replace("---", "--")
    for phrase in ITALIC_TITLE_TERMS:
        if f"\\emph{{{phrase}}}" not in title:
            title = title.replace(phrase, f"\\emph{{{phrase}}}")
    for term in PROTECTED_TITLE_TERMS:
        if f"{{{term}}}" not in title:
            title = re.sub(rf"(?<!\{{)\b{re.escape(term)}\b(?!\}})", f"{{{term}}}", title)
    return bib[: m.start()] + prefix + title + suffix + bib[m.end() :]


def apply_address_override(bib: str, doi: str) -> str:
    """Inject a missing publisher city for conference proceedings DOIs."""
    addr = ADDRESS_OVERRIDES.get(doi)
    if addr is None or re.search(r"\baddress\s*=", bib, flags=re.IGNORECASE):
        return bib
    return re.sub(r"(\s*\})\s*$", f", address={{{addr}}}\\1", bib)


def main() -> None:
    dois = [
        line.strip() for line in DOIS_FILE.read_text(encoding="utf-8").splitlines() if line.strip() and not line.strip().startswith("#")
    ]
    seen_keys: set[str] = set()
    entries: list[str] = []
    key_rows: list[str] = []
    failed: list[str] = []

    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=30.0, headers=headers, follow_redirects=True) as client:
        for doi in dois:
            url = f"https://api.crossref.org/works/{doi}/transform/application/x-bibtex"
            resp = client.get(url)
            bib = resp.text.strip()
            if not bib.startswith("@"):
                failed.append(doi)
                continue
            m = re.match(r"^@([a-zA-Z]+)\{([^,]+),", bib)
            if not m:
                failed.append(doi)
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
            bib = format_title_field(bib)
            bib = normalize_journal_field(bib)
            if doi in YEAR_OVERRIDES:
                yr, mo = YEAR_OVERRIDES[doi]
                bib = re.sub(r"year\s*=\s*\{[^}]+\}", f"year={{{yr}}}", bib)
                bib = re.sub(r"month\s*=\s*[A-Za-z0-9{}]+", f"month={mo}", bib)
            bib = apply_address_override(bib, doi)
            entries.append(bib)
            key_rows.append(f"{doi}\t{new_key}")

    if failed:
        # Writing a partial bibliography would silently drop cited references.
        for doi in failed:
            print(f"[bib] ERROR: could not resolve DOI {doi}", file=sys.stderr)
        print("[bib] bib/references.bib left unchanged.", file=sys.stderr)
        sys.exit(1)

    if MANUAL_FILE.exists():
        entries.append(MANUAL_FILE.read_text(encoding="utf-8").strip())

    OUT_BIB.write_text("\n\n".join(entries) + "\n", encoding="utf-8")
    OUT_KEYS.write_text("\n".join(key_rows) + "\n", encoding="utf-8")
    print(f"[bib] Wrote {len(key_rows)} DOI entries + manual entries -> {OUT_BIB.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
