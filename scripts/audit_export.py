#!/usr/bin/env python3
"""Offline audits of the full LOTUS export (data/raw/lotus-export/frozen.csv).

Writes three tables to data/processed/:

- audit_stereo_summary.tsv: per unique structure, RDKit FindPotentialStereo on the
  isomeric SMILES, binned as achiral, fully defined, partly defined, or undefined.
- audit_derep_case.tsv: the rosemary dereplication case. Every structure with
  formula DEREP_FORMULA recorded in DEREP_CURRENT or DEREP_FORMER, with its stereo
  status and number of distinct references.
- audit_leakage.tsv: for an 80/20 random split of unique structures, the expected
  share of test structures that have a stereoisomer (same 14-character InChIKey
  block) in the training set, plus the density of the structure-taxon matrix.

Run via `./mk summarise` (about two minutes). Without frozen.csv the committed
tables are kept.
"""

from __future__ import annotations

import csv
import pathlib
from collections import Counter, defaultdict

from rdkit import Chem, RDLogger
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

ROOT = pathlib.Path(__file__).resolve().parent.parent
FROZEN = ROOT / "data" / "raw" / "lotus-export" / "frozen.csv"
PROC = ROOT / "data" / "processed"

DEREP_FORMULA = "C20H26O4"
DEREP_CURRENT = "Salvia rosmarinus"
DEREP_FORMER = "Rosmarinus officinalis"
TEST_FRACTION = 0.2
# Structures checked with the title test: does the cited article's title name the compound?
TITLE_TEST = {
    "Q238512": ("5-fluorouracil", ("fluorouracil", "5-fu")),
    "Q423762": ("paclitaxel", ("taxol", "paclitaxel", "taxane")),
    "Q419964": ("camptothecin", ("camptothecin",)),
}


def _bin(info) -> tuple[str, int, int]:
    n_el = len(info)
    n_spec = sum(1 for x in info if x.specified == Chem.StereoSpecified.Specified)
    if n_el == 0:
        return "achiral", 0, 0
    if n_spec == n_el:
        return "full", n_el, n_spec
    return ("none" if n_spec == 0 else "partial"), n_el, n_spec


def stereo_status(smiles: str) -> tuple[str, int, int, str, str]:
    """Return (status, n_elements, n_specified, formula, definite_status) for one SMILES.

    status counts every stereocenter and stereogenic double bond that RDKit perceives;
    definite_status counts tetrahedral atom centers only, as a sensitivity check.
    """
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None:
        return "unparsed", 0, 0, "", "unparsed"
    info = Chem.FindPotentialStereo(mol)
    status, n_el, n_spec = _bin(info)
    definite, _, _ = _bin([x for x in info if x.type == Chem.StereoType.Atom_Tetrahedral])
    return status, n_el, n_spec, CalcMolFormula(mol), definite


def companion_classes() -> None:
    """NPClassifier superclass of each compound in the carnosol neighborhood query (Figure 2C)."""
    npc_path = ROOT / "data" / "raw" / "lotus-export" / "npclassifier_lotus.tsv"
    nb_path = ROOT / "data" / "raw" / "24_carnosol_neighborhood.tsv"
    if not npc_path.exists() or not nb_path.exists():
        return
    wanted = {r["?inchikey"].strip('"') for r in csv.DictReader(nb_path.open(encoding="utf-8"), delimiter="\t") if r["?inchikey"]}
    with (PROC / "npclassifier_compound_classes.tsv").open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(["inchikey", "pathway", "superclass"])
        for r in csv.DictReader(npc_path.open(encoding="utf-8"), delimiter="\t"):
            if r["compound_inchikey"] in wanted:
                w.writerow([r["compound_inchikey"], r["np_pathway"], r["np_superclass"]])


def frozen_counts() -> None:
    """Organisms per companion compound (Figure 2C) and year of first report per sample compound (Figure 4D)."""
    nb_path = ROOT / "data" / "raw" / "24_carnosol_neighborhood.tsv"
    smp_path = ROOT / "data" / "raw" / "recovery_sample.tsv"
    if not FROZEN.exists() or not nb_path.exists() or not smp_path.exists():
        return
    wanted = {r["?inchikey"].strip('"') for r in csv.DictReader(nb_path.open(encoding="utf-8"), delimiter="\t") if r["?inchikey"]}
    sample = list(csv.DictReader(smp_path.open(encoding="utf-8"), delimiter="\t"))
    sample_q = {r["compound_qid"] for r in sample}
    taxa: dict[str, set[str]] = defaultdict(set)
    first: dict[str, str] = {}
    with FROZEN.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["compound_inchikey"] in wanted:
                taxa[row["compound_inchikey"]].add(row["taxon_qid"])
            year = (row["reference_date"] or "")[:4]
            if row["compound_qid"] in sample_q and year and (row["compound_qid"] not in first or year < first[row["compound_qid"]]):
                first[row["compound_qid"]] = year
    with (PROC / "companion_organisms.tsv").open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(["inchikey", "organisms"])
        for ik in sorted(taxa):
            w.writerow([ik, len(taxa[ik])])
    with (PROC / "recovery_sample_first_report.tsv").open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(["compound_qid", "reference_qid", "article_year", "first_report_year", "first_reported_here"])
        for r in sample:
            fy = first.get(r["compound_qid"], "")
            w.writerow([r["compound_qid"], r["reference_qid"], r["year"], fy, int(bool(r["year"]) and fy == r["year"])])


def main() -> None:
    companion_classes()
    frozen_counts()
    if not FROZEN.exists():
        print(f"[audit] {FROZEN.relative_to(ROOT)} not present; keeping committed audit tables")
        return
    RDLogger.DisableLog("rdApp.*")

    smiles: dict[str, str] = {}
    qid: dict[str, str] = {}
    all_qids: set[str] = set()
    qids_per_ik: dict[str, set[str]] = defaultdict(set)
    iks_per_qid: dict[str, set[str]] = defaultdict(set)
    taxa: dict[str, set[str]] = defaultdict(set)
    refs: dict[tuple[str, str], set[str]] = defaultdict(set)
    pairs: set[tuple[str, str]] = set()
    titled: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    with FROZEN.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            row_qid = row["compound_qid"]
            all_qids.add(row_qid)
            ik = row["compound_inchikey"]
            if not ik:
                continue
            smiles.setdefault(ik, row["compound_smiles_iso"] or row["compound_smiles_can"])
            qid.setdefault(ik, row_qid)
            qids_per_ik[ik].add(row_qid)
            iks_per_qid[row_qid].add(ik)
            pairs.add((ik, row["taxon_qid"]))
            taxa[ik].add(row["taxon_name"])
            if row_qid in TITLE_TEST:
                titled[row_qid].add((row["taxon_name"], row["reference_qid"], row["reference_title"]))
            if row["taxon_name"] in (DEREP_CURRENT, DEREP_FORMER):
                refs[(ik, row["taxon_name"])].add(row["reference_qid"])

    status: dict[str, tuple[str, int, int, str, str]] = {ik: stereo_status(smi) for ik, smi in smiles.items()}

    counts = Counter(s[0] for s in status.values())
    definite = Counter(s[4] for s in status.values())
    with (PROC / "audit_stereo_summary.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["status", "structures", "structures_atoms_only"])
        for key in ("achiral", "full", "partial", "none", "unparsed"):
            w.writerow([key, counts.get(key, 0), definite.get(key, 0)])

    empty_smiles_iks = sum(1 for smi in smiles.values() if not smi)
    invalid_smiles_iks = sum(1 for ik, smi in smiles.items() if smi and status[ik][0] == "unparsed")
    multi_ik_qids = sum(1 for s in iks_per_qid.values() if len(s) > 1)
    extra_ik_slots = sum(len(s) - 1 for s in iks_per_qid.values() if len(s) > 1)
    multi_qid_iks = sum(1 for s in qids_per_ik.values() if len(s) > 1)
    extra_qid_slots = sum(len(s) - 1 for s in qids_per_ik.values() if len(s) > 1)
    with (PROC / "audit_smiles_keys.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["metric", "value"])
        w.writerow(["distinct_qids", len(all_qids)])
        w.writerow(["distinct_inchikeys", len(smiles)])
        w.writerow(["empty_smiles_iks", empty_smiles_iks])
        w.writerow(["invalid_smiles_iks", invalid_smiles_iks])
        w.writerow(["multi_ik_qids", multi_ik_qids])
        w.writerow(["extra_ik_slots", extra_ik_slots])
        w.writerow(["multi_qid_iks", multi_qid_iks])
        w.writerow(["extra_qid_slots", extra_qid_slots])

    with (PROC / "audit_title_test.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["compound", "taxon", "title_names_compound", "title"])
        for cq, (label, terms) in TITLE_TEST.items():
            for taxon, _ref, title in sorted(titled[cq]):
                w.writerow([label, taxon, int(any(term in title.lower() for term in terms)), title])

    case = [ik for ik, s in status.items() if s[3] == DEREP_FORMULA and taxa[ik] & {DEREP_CURRENT, DEREP_FORMER}]
    case.sort(key=lambda ik: (-len(refs[(ik, DEREP_FORMER)] | refs[(ik, DEREP_CURRENT)]), ik))
    with (PROC / "audit_derep_case.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["inchikey", "qid", "smiles", "stereo", "n_stereo", "n_specified", "current", "former", "references"])
        for ik in case:
            st, n_el, n_spec, _, _ = status[ik]
            n_refs = len(refs[(ik, DEREP_CURRENT)] | refs[(ik, DEREP_FORMER)])
            w.writerow([ik, qid[ik], smiles[ik], st, n_el, n_spec, int(DEREP_CURRENT in taxa[ik]), int(DEREP_FORMER in taxa[ik]), n_refs])

    # Expected share of test structures with a same-skeleton twin in train under a random split:
    # a structure in a skeleton of size k has 1 - TEST_FRACTION**(k - 1) chance that some twin is in train.
    skeleton_size = Counter(ik[:14] for ik in smiles)
    expected = sum(1.0 - TEST_FRACTION ** (skeleton_size[ik[:14]] - 1) for ik in smiles) / len(smiles)
    groups: dict[str, list[str]] = defaultdict(list)
    for ik in smiles:
        groups[ik[:14]].append(status[ik][0])
    with_twin = [ik for ik in smiles if skeleton_size[ik[:14]] > 1]
    twin_mixed = sum(1 for ik in with_twin if {"partial", "none"} & set(groups[ik[:14]]))
    incomplete_with_full = sum(1 for ik in smiles if status[ik][0] in ("partial", "none") and "full" in groups[ik[:14]])
    n_taxa = len({t for _, t in pairs})
    density = len(pairs) / (len(smiles) * n_taxa)
    with (PROC / "audit_leakage.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["metric", "value"])
        w.writerow(["structures", len(smiles)])
        w.writerow(["taxa", n_taxa])
        w.writerow(["pairs", len(pairs)])
        w.writerow(["test_fraction", TEST_FRACTION])
        w.writerow(["random_split_twin_share", f"{expected:.4f}"])
        w.writerow(["matrix_density", f"{density:.3e}"])
        w.writerow(["structures_with_twin", len(with_twin)])
        w.writerow(["twin_group_has_incomplete", twin_mixed])
        w.writerow(["incomplete_with_full_twin", incomplete_with_full])
    print(f"[audit] stereo {dict(counts)}; derep case {len(case)} structures; twin share {expected:.3f}")


if __name__ == "__main__":
    main()
