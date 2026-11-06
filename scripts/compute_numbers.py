#!/usr/bin/env python3
"""Compute every manuscript statistic from data/raw/ and data/processed/.

Writes data/processed/numbers.json and data/processed/numbers_summary.tsv. The
figure scripts and the Quarto inline expressions both read numbers.json through
scripts/metrics.py, so every number has one definition.

Run via uv:
    uv run python scripts/compute_numbers.py
"""

from __future__ import annotations

import csv
import datetime
import json
import pathlib
import re
from typing import Any

from rdkit import Chem

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"


def read_tsv_dicts(path: pathlib.Path) -> list[dict[str, str]]:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return []
    headers = lines[0].split("\t")
    rows = []
    for ln in lines[1:]:
        vals = ln.split("\t")
        rows.append(dict(zip(headers, vals)))
    return rows


def read_tsv_rows(path: pathlib.Path) -> list[list[str]]:
    return [ln.split("\t") for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def unq(val: str) -> str:
    v = val.strip()
    if v.startswith('"'):
        v = v[1:]
    if '"@' in v:
        v = v.split('"@', 1)[0]
    elif v.endswith('"'):
        v = v[:-1]
    return v


_MONTHS = (
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def format_long_date(iso_date: str) -> str:
    """Format an ISO YYYY-MM-DD date string as 'Month D, YYYY' without zero-padded day."""
    dt = datetime.date.fromisoformat(iso_date[:10])
    return f"{_MONTHS[dt.month]} {dt.day}, {dt.year}"


def curate_meta_commit() -> str:
    """Commit of lotus-explore-rs that produced the archived `lotus curate` run."""
    meta = {r["key"]: r["value"] for r in read_tsv_dicts(RAW_DIR / "lotus_curate_si_example_meta.tsv")}
    return meta["lotus_explore_rs_commit"]


def pct(a: float | int, b: float | int, digits: int = 1) -> str:
    return f"{100.0 * float(a) / float(b):.{digits}f}"


def fmt(x: int | float) -> str:
    return f"{round(float(x)):,}"


def unassigned_stereo_count(smiles: str) -> int:
    """Number of stereocenters and stereo double bonds that RDKit finds but the SMILES leaves unassigned."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"unparsable SMILES: {smiles}")
    return sum(1 for si in Chem.FindPotentialStereo(mol) if si.specified == Chem.StereoSpecified.Unspecified)


def compute() -> dict[str, dict[str, Any]]:
    """Return the {n, g, s} metric dictionaries without writing anything."""
    nom = read_tsv_dicts(RAW_DIR / "02_taxa_nomenclature.tsv")[0]
    lang = read_tsv_dicts(RAW_DIR / "03_vernacular_languages.tsv")
    ster = read_tsv_dicts(RAW_DIR / "04_stereo.tsv")[0]
    wpc = read_tsv_dicts(RAW_DIR / "05a_wikipedia_compounds.tsv")[0]
    wpt = read_tsv_dicts(RAW_DIR / "05b_wikipedia_taxa.tsv")[0]
    pl = read_tsv_dicts(RAW_DIR / "06_plant_coverage.tsv")[0]
    use = read_tsv_dicts(RAW_DIR / "07_taxon_uses.tsv")
    exp = read_tsv_dicts(PROC_DIR / "export_headline.tsv")[0]
    jour = read_tsv_dicts(PROC_DIR / "export_journals.tsv")
    yr = read_tsv_dicts(PROC_DIR / "export_pairs_by_year.tsv")
    cpt = read_tsv_dicts(PROC_DIR / "export_compounds_per_taxon.tsv")
    tpc = read_tsv_dicts(PROC_DIR / "export_taxa_per_compound.tsv")
    ros = read_tsv_dicts(RAW_DIR / "08_rosemary.tsv")
    opsin = json.loads((RAW_DIR / "wd_labels_to_iupac_statistics.json").read_text(encoding="utf-8"))["summary"]

    grp = {g_name: read_tsv_dicts(RAW_DIR / f"09_species_{g_name}.tsv")[0] for g_name in ("fungi", "bacteria", "animals")}
    qual = read_tsv_dicts(RAW_DIR / "10_occurrence_qualifiers.tsv")
    medc = read_tsv_dicts(RAW_DIR / "11_medicinal_coverage.tsv")[0]
    split_other = {unq(r["?link"]): r for r in read_tsv_dicts(RAW_DIR / "12_nomenclature_split.tsv")}
    split_cur = {unq(r["?link"]): r for r in read_tsv_dicts(RAW_DIR / "12b_nomenclature_current.tsv")}
    bas_splits = {unq(r["?t_name"]): r for r in read_tsv_dicts(RAW_DIR / "13_top_basionym_splits.tsv")}
    bas_zero = {unq(r["?t_name"]): r for r in read_tsv_dicts(RAW_DIR / "13b_basionym_zero_current.tsv")}
    four_sw = {unq(r["?switch"]): r for r in read_tsv_dicts(RAW_DIR / "15_nomenclature_four_switches.tsv")}
    nom_ex = {unq(r["?example"]): r for r in read_tsv_dicts(RAW_DIR / "15b_nomenclature_examples.tsv")}
    vern_stmt = read_tsv_dicts(RAW_DIR / "16_vernacular_statements.tsv")[0]

    jnp_rec7 = read_tsv_dicts(PROC_DIR / "export_jnp_recent_7.tsv")
    rec_sum = {r["method"]: r for r in read_tsv_dicts(RAW_DIR / "structure_recovery_summary.tsv")}
    jnp_cr = {int(r["year"]): int(r["articles"]) for r in read_tsv_dicts(RAW_DIR / "crossref_jnp_articles_by_year.tsv")}
    jnp_lt = {int(r["year"]): int(r["jnp_references"]) for r in read_tsv_dicts(PROC_DIR / "export_jnp_refs_by_year.tsv") if r["year"]}
    stereo_sum = {r["key"]: int(r["value"]) for r in read_tsv_dicts(PROC_DIR / "export_stereo_summary.tsv")}
    yr_kg_rows = read_tsv_dicts(PROC_DIR / "export_pairs_by_year_kingdom.tsv")
    tol_rows = read_tsv_dicts(PROC_DIR / "tree_of_life_clades.tsv")
    tks_rows = {r["kingdom_group"]: r for r in read_tsv_dicts(PROC_DIR / "tree_kingdom_summary.tsv")}

    def yr_kg(year: int, kg: str) -> int:
        return sum(int(r["new_pairs"]) for r in yr_kg_rows if int(r["year"]) == year and r["kingdom_group"] == kg)

    def yr_tot(year: int) -> int:
        return sum(int(r["new_pairs"]) for r in yr_kg_rows if int(r["year"]) == year)

    def cov_period(a: int, b: int, digits: int = 0) -> str:
        refs = sum(jnp_lt.get(y, 0) for y in range(a, b + 1) if y != 2005 and jnp_cr.get(y, 0) > 0)
        arts = sum(jnp_cr.get(y, 0) for y in range(a, b + 1) if y != 2005 and jnp_cr.get(y, 0) > 0)
        return pct(refs, arts, digits)

    with (ROOT / "si" / "jnp_example_2027_submission.csv").open(encoding="utf-8", newline="") as fh:
        si_rows = list(csv.DictReader(fh))
    curate = read_tsv_dicts(RAW_DIR / "lotus_curate_si_example.tsv")
    curate_meta = {r["key"]: r["value"] for r in read_tsv_dicts(RAW_DIR / "lotus_curate_si_example_meta.tsv")}
    si_unassigned = [unassigned_stereo_count(r["smiles"]) for r in si_rows]

    cat_q = {r["category"]: int(r["queries"]) for r in read_tsv_dicts(RAW_DIR / "catalogue_counts.tsv")}

    def use_n(qid: str) -> int:
        for r in use:
            if f"/{qid}>" in r["?use"]:
                return int(r["?taxa"])
        raise KeyError(f"use {qid} not found in 07_taxon_uses.tsv")

    jour_by_name = {r["journal"]: r for r in jour}

    bas_other_val = int(split_other["basionym"]["?compound_occurrences_only_under_other_name"])
    bas_cur_val = int(split_cur["basionym"]["?compound_occurrences_under_current_name"])

    n: dict[str, Any] = {
        "compounds": int(exp["compounds"]),
        "connectivities": int(exp["connectivities"]),
        "taxa": int(exp["taxa"]),
        "references": int(exp["references_"]),
        "pairs": int(exp["pairs"]),
        "triplets": int(exp["triplets"]),
        "jnp_pairs": int(exp["jnp_pairs"]),
        "jnp_refs": int(exp["jnp_references"]),
        "jnp_pct": pct(int(exp["jnp_pairs"]), int(exp["pairs"])),
        "jnp_rank": next(i + 1 for i, r in enumerate(jour) if r["journal"] == "Journal of Natural Products"),
        "top_journal": jour[0]["journal"],
        "iso_compounds": int(ster["?with_isomeric_smiles"]),
        "iso_pct": pct(int(ster["?with_isomeric_smiles"]), int(ster["?compounds"])),
        "flat_pct": pct(int(ster["?compounds"]) - int(ster["?with_isomeric_smiles"]), int(ster["?compounds"])),
        "plant_species": int(pl["?species"]),
        "plant_investigated": int(pl["?investigated"]),
        "plant_pct": pct(int(pl["?investigated"]), int(pl["?species"])),
        "taxa_wp_pct": pct(int(wpt["?with_article"]), int(nom["?taxa"])),
        "taxa_wp_articles": int(wpt["?articles"]),
        "cpd_wp": int(wpc["?with_article"]),
        "cpd_wp_pct": pct(int(wpc["?with_article"]), int(ster["?compounds"])),
        "cpd_wp_articles": int(wpc["?articles"]),
        "vern_taxa": int(nom["?with_vernacular"]),
        "vern_pct": pct(int(nom["?with_vernacular"]), int(nom["?taxa"]), 0),
        "vern_langs": len(lang),
        "vern_truthy_names": int(vern_stmt["?investigated_truthy_names"]),
        "vern_statement_names": int(vern_stmt["?investigated_statement_names"]),
        "vern_hidden_names": int(vern_stmt["?investigated_statement_names"]) - int(vern_stmt["?investigated_truthy_names"]),
        "gentiana_truthy": int(vern_stmt["?gentiana_truthy"]),
        "gentiana_statements": int(vern_stmt["?gentiana_statements"]),
        "gentiana_hidden": int(vern_stmt["?gentiana_statements"]) - int(vern_stmt["?gentiana_truthy"]),
        "basionym": int(nom["?with_basionym"]),
        "basionym_pct": pct(int(nom["?with_basionym"]), int(nom["?taxa"]), 0),
        "synonym": int(nom["?with_synonym"]),
        "medicinal": use_n("Q188840"),
        "food": use_n("Q2095"),
        "taxa_le5_pct": pct(
            sum(int(r["taxa"]) for r in cpt if int(r["n_compounds"]) <= 5),
            sum(int(r["taxa"]) for r in cpt),
            0,
        ),
        "cpd_single": sum(int(r["compounds"]) for r in tpc if int(r["n_taxa"]) == 1),
        "cpd_single_pct": pct(
            sum(int(r["compounds"]) for r in tpc if int(r["n_taxa"]) == 1),
            sum(int(r["compounds"]) for r in tpc),
            1,
        ),
        "taxa_single": sum(int(r["taxa"]) for r in cpt if int(r["n_compounds"]) == 1),
        "taxa_single_pct": pct(
            sum(int(r["taxa"]) for r in cpt if int(r["n_compounds"]) == 1),
            sum(int(r["taxa"]) for r in cpt),
            1,
        ),
        "phytochem_pairs": int(jour_by_name["Phytochemistry"]["pairs"]),
        "top2_journal_pct": pct(
            int(jour_by_name["Phytochemistry"]["pairs"]) + int(jour_by_name["Journal of Natural Products"]["pairs"]), int(exp["pairs"])
        ),
        "phytochem_refs": int(jour_by_name["Phytochemistry"]["references_"]),
        "cpb_pairs": int(jour_by_name["Chemical & Pharmaceutical Bulletin"]["pairs"]),
        "planta_med_pairs": int(jour_by_name["Planta Medica"]["pairs"]),
        "cnc_pairs": int(jour_by_name["Chemistry of Natural Compounds"]["pairs"]),
        "pairs_peak_year": int(max(yr, key=lambda r: int(r["new_pairs"]))["year"]),
        "pairs_peak_val": int(max(yr, key=lambda r: int(r["new_pairs"]))["new_pairs"]),
        "pairs_2019": next(int(r["new_pairs"]) for r in yr if int(r["year"]) == 2019),
        "pairs_2023_2026": sum(int(r["new_pairs"]) for r in yr if int(r["year"]) >= 2023),
        "ros_old": next(int(r["?compounds"]) for r in ros if "Rosmarinus" in r["?name"]),
        "ros_new": next(int(r["?compounds"]) for r in ros if "Salvia" in r["?name"]),
        "opsin_total": int(opsin["total_input"]),
        "opsin_match": int(opsin["matches"]),
        "opsin_fail": int(opsin["total_input"]) - int(opsin["matches"]),
        "opsin_pct": f"{float(opsin['success_rate']):.1f}",
        "opsin_fail_pct": f"{100.0 - float(opsin['success_rate']):.1f}",
        "fungi_pct": pct(int(grp["fungi"]["?investigated"]), int(grp["fungi"]["?species"])),
        "fungi_inv": int(grp["fungi"]["?investigated"]),
        "bacteria_pct": pct(int(grp["bacteria"]["?investigated"]), int(grp["bacteria"]["?species"])),
        "bacteria_inv": int(grp["bacteria"]["?investigated"]),
        "fungi_bacteria_pct": pct(
            int(grp["fungi"]["?investigated"]) + int(grp["bacteria"]["?investigated"]),
            int(grp["fungi"]["?species"]) + int(grp["bacteria"]["?species"]),
        ),
        "animals_pct": pct(int(grp["animals"]["?investigated"]), int(grp["animals"]["?species"]), 2),
        "animals_inv": int(grp["animals"]["?investigated"]),
        "qual_statements": sum(int(r["?statements"]) for r in qual),
        "qual_pct": pct(sum(int(r["?statements"]) for r in qual), int(exp["pairs"]), 2),
        "qual_part": next(int(r["?statements"]) for r in qual if "P518>" in r["?q"]),
        "qual_deprecation": next(int(r["?statements"]) for r in qual if "P2241>" in r["?q"]),
        "qual_non_deprecation": sum(int(r["?statements"]) for r in qual) - next(int(r["?statements"]) for r in qual if "P2241>" in r["?q"]),
        "qual_non_deprecation_pct": pct(
            sum(int(r["?statements"]) for r in qual) - next(int(r["?statements"]) for r in qual if "P2241>" in r["?q"]),
            int(exp["pairs"]),
            3,
        ),
        "medicinal_all": int(medc["?medicinal"]),
        "medicinal_enrichment_fold": f"{(int(medc['?investigated']) / int(medc['?medicinal'])) / (int(pl['?investigated']) / int(pl['?species'])):.1f}",
        "medicinal_inv_pct": pct(int(medc["?investigated"]), int(medc["?medicinal"]), 0),
        "bas_taxa": int(split_other["basionym"]["?taxa"]),
        "bas_other": bas_other_val,
        "bas_cur": bas_cur_val,
        "bas_cur_taxa": int(split_cur["basionym"]["?taxa"]),
        "bas_miss_pct": pct(bas_other_val, bas_other_val + bas_cur_val, 1),
        "syn_taxa": int(split_other["synonym"]["?taxa"]),
        "syn_other": int(split_other["synonym"]["?compound_occurrences_only_under_other_name"]),
        # Bidirectional 4-switch counts from 15_nomenclature_four_switches.tsv
        "sw_syn_taxa": int(four_sw["synonym_P1420_P12763"]["?taxa"]),
        "sw_syn_occ": int(four_sw["synonym_P1420_P12763"]["?occurrences_only_under_linked_name"]),
        "sw_bas_taxa": int(four_sw["basionym_P566_P12766"]["?taxa"]),
        "sw_bas_occ": int(four_sw["basionym_P566_P12766"]["?occurrences_only_under_linked_name"]),
        "sw_pro_taxa": int(four_sw["protonym_P1403_P12765"]["?taxa"]),
        "sw_pro_occ": int(four_sw["protonym_P1403_P12765"]["?occurrences_only_under_linked_name"]),
        "sw_nov_taxa": int(four_sw["nomen_novum_P694_P12764"]["?taxa"]),
        "sw_nov_occ": int(four_sw["nomen_novum_P694_P12764"]["?occurrences_only_under_linked_name"]),
        # Showcase examples
        "edelweiss_cur": int(nom_ex["1_edelweiss"]["?queried_compounds"]),
        "edelweiss_uni": int(nom_ex["1_edelweiss"]["?unified_compounds"]),
        "magnolia_bas": int(bas_zero["Houpoea officinalis"]["?only_o"]),
        "rhodiola_bas": int(bas_zero["Sedum rosea"]["?only_o"]),
        "actaea_bas": int(bas_zero["Cimicifuga racemosa"]["?only_o"]),
        "tanacetum_bas": int(bas_zero["Chrysanthemum vulgare"]["?only_o"]),
        "inula_uni": (
            int(bas_splits["Pentanema britannicum"]["?only_o"])
            + int(bas_splits["Pentanema britannicum"]["?only_t"])
            + int(bas_splits["Pentanema britannicum"]["?shared"])
        ),
        "inula_shared": int(bas_splits["Pentanema britannicum"]["?shared"]),
        "dino_old": int(nom_ex["3_dinoflagellate"]["?queried_compounds"]),
        "dino_uni": int(nom_ex["3_dinoflagellate"]["?unified_compounds"]),
        "ros_genus_old": int(nom_ex["5_genus_rosmarinus"]["?queried_compounds"]),
        "ros_genus_new": int(nom_ex["5_genus_rosmarinus"]["?linked_compounds"]),
        "ros_genus_uni": int(nom_ex["5_genus_rosmarinus"]["?unified_compounds"]),
        "ligusticum_old": int(bas_splits["Oreocome striata"]["?only_o"]),
        "ligusticum_new": int(bas_splits["Oreocome striata"]["?only_t"]),
        "ligusticum_shared": int(bas_splits["Oreocome striata"]["?shared"]),
        "picrorhiza_old": int(bas_splits["Neopicrorhiza scrophulariiflora"]["?only_o"]),
        "picrorhiza_new": int(bas_splits["Neopicrorhiza scrophulariiflora"]["?only_t"]),
        "picrorhiza_shared": int(bas_splits["Neopicrorhiza scrophulariiflora"]["?shared"]),
        "jnp_cov_9804": cov_period(1998, 2004),
        "jnp_cov_1620": cov_period(2016, 2020),
        "jnp_cov_2326": cov_period(2023, 2026, 1),
        "jnp_2005_refs": jnp_lt.get(2005, 0),
        "jnp_2005_articles": jnp_cr.get(2005, 0),
        "jnp_2005_pct": pct(jnp_lt.get(2005, 0), jnp_cr.get(2005, 0), 1),
        "multi_iso_skeletons": stereo_sum["multi_isomer_skeletons"],
        "multi_iso_skeletons_pct": pct(stereo_sum["multi_isomer_skeletons"], stereo_sum["planar_skeletons"], 1),
        "multi_iso_compounds": stereo_sum["multi_isomer_compounds"],
        "multi_iso_pct": pct(stereo_sum["multi_isomer_compounds"], int(exp["compounds"]), 1),
        "max_iso_per_skeleton": stereo_sum["max_isomers_per_skeleton"],
        "uhfffaoysa_compounds": stereo_sum["uhfffaoysa_compounds"],
        "uhfffaoysa_pct": pct(stereo_sum["uhfffaoysa_compounds"], int(exp["compounds"]), 1),
        "skel_single_taxon": stereo_sum["single_taxon_skeletons"],
        "skel_single_taxon_pct": pct(stereo_sum["single_taxon_skeletons"], stereo_sum["planar_skeletons"], 1),
        "skel_ge100_taxa": stereo_sum["ge100_taxa_skeletons"],
        "yr_2002_plantae": yr_kg(2002, "Plantae"),
        "yr_2002_plantae_pct": pct(yr_kg(2002, "Plantae"), yr_tot(2002), 1),
        "yr_2019_fungi": yr_kg(2019, "Fungi"),
        "yr_2019_bacteria": yr_kg(2019, "Bacteria & Archaea"),
        "yr_2019_plantae": yr_kg(2019, "Plantae"),
        "yr_2019_microbial_pct": pct(yr_kg(2019, "Fungi") + yr_kg(2019, "Bacteria & Archaea"), yr_tot(2019), 1),
        "tree_clades": len(tol_rows),
        "tree_taxa": sum(int(r["n_taxa"]) for r in tol_rows),
        "tree_pairs": sum(int(r["n_pairs"]) for r in tol_rows),
        "tree_taxa_pct": pct(sum(int(r["n_taxa"]) for r in tol_rows), int(exp["taxa"]), 1),
        "tree_pairs_pct": pct(sum(int(r["n_pairs"]) for r in tol_rows), int(exp["pairs"]), 1),
        "tree_compounds": int(tks_rows["TOTAL"]["tree_compounds"]),
        "tree_compounds_pct": pct(int(tks_rows["TOTAL"]["tree_compounds"]), int(exp["compounds"]), 1),
        "tree_connectivities": int(tks_rows["TOTAL"]["tree_connectivities"]),
        "tree_connectivities_pct": pct(int(tks_rows["TOTAL"]["tree_connectivities"]), int(exp["connectivities"]), 1),
        "tree_plantae_total_taxa": int(tks_rows["Plantae"]["total_taxa"]),
        "tree_fungi_total_taxa": int(tks_rows["Fungi"]["total_taxa"]),
        "tree_animalia_total_taxa": int(tks_rows["Animalia"]["total_taxa"]),
        "tree_bacteria_total_taxa": int(tks_rows["Bacteria & Archaea"]["total_taxa"]),
        "tree_algae_total_taxa": int(tks_rows["Algae & Protists"]["total_taxa"]),
        "tree_unclassified_taxa": int(tks_rows["Unclassified"]["total_taxa"]),
        "jnp_articles_2326": sum(v for y, v in jnp_cr.items() if y >= 2023 and v > 0),
        "jnp_refs_2326": sum(jnp_lt.get(y, 0) for y, v in jnp_cr.items() if y >= 2023 and v > 0),
        "jnp_rec_pairs": len(jnp_rec7),
        "jnp_rec_taxa": len({r["taxon_qid"] for r in jnp_rec7}),
        "jnp_rec_cpds": len({r["compound_qid"] for r in jnp_rec7}),
        "rec_n": int(rec_sum["smiles_2027"]["n_total"]),
        "rec_opsin_p": int(rec_sum["opsin"]["planar_hits"]),
        "rec_opsin_e": int(rec_sum["opsin"]["exact_hits"]),
        "rec_cir_p": int(rec_sum["cir"]["planar_hits"]),
        "rec_cir_e": int(rec_sum["cir"]["exact_hits"]),
        "rec_cir_p_pct": rec_sum["cir"]["planar_pct"],
        "rec_cir_e_pct": rec_sum["cir"]["exact_pct"],
        "rec_chembl_p": int(rec_sum["chembl"]["planar_hits"]),
        "rec_chembl_e": int(rec_sum["chembl"]["exact_hits"]),
        "rec_chembl_p_pct": rec_sum["chembl"]["planar_pct"],
        "rec_chembl_e_pct": rec_sum["chembl"]["exact_pct"],
        "rec_pubchem_p": int(rec_sum["pubchem"]["planar_hits"]),
        "rec_pubchem_e": int(rec_sum["pubchem"]["exact_hits"]),
        "rec_pubchem_p_pct": rec_sum["pubchem"]["planar_pct"],
        "rec_pubchem_e_pct": rec_sum["pubchem"]["exact_pct"],
        "rec_decimer_p": int(rec_sum["decimer"]["planar_hits"]),
        "rec_decimer_e": int(rec_sum["decimer"]["exact_hits"]),
        "rec_decimer_p_pct": rec_sum["decimer"]["planar_pct"],
        "rec_decimer_e_pct": rec_sum["decimer"]["exact_pct"],
        "rec_union_p": int(rec_sum["union_posthoc"]["planar_hits"]),
        "rec_union_e": int(rec_sum["union_posthoc"]["exact_hits"]),
        "rec_union_p_pct": rec_sum["union_posthoc"]["planar_pct"],
        "rec_union_e_pct": rec_sum["union_posthoc"]["exact_pct"],
        "si_rows": len(si_rows),
        "si_articles": len({r["doi"] for r in si_rows if r.get("doi")}),
        "curate_rows": len(curate),
        "curate_complete": sum(1 for r in curate if r["status"] == "existing_complete"),
        "curate_minutes": f"{float(curate_meta['wall_seconds']) / 60:.0f}",
        "curate_date": curate_meta["run_start_utc"][:10],
        "curate_date_long": format_long_date(curate_meta["run_start_utc"][:10]),
        "si_stereo_incomplete": sum(1 for k in si_unassigned if k > 0),
        "catalogue_total": sum(cat_q.values()),
        "catalogue_np": cat_q["NPs"],
        "snapshot": "2026-10-29",
        "snapshot_long": "October 29, 2026",
    }

    # Gallery metrics (Figure 1)
    gt_rows = read_tsv_rows(RAW_DIR / "_gallery_timing.tsv")
    gtime_map: dict[str, float] = {}
    for r in gt_rows:
        q_name, _, _, rows_s, time_s = r[0], r[1], r[2], int(r[3]), float(r[4])
        # The log is append-only: keep the latest successful run of each query (rows == -1 marks a failed run).
        if rows_s >= 0:
            gtime_map[q_name] = time_s

    gs_rows = {r[0]: (int(r[1]), float(r[2]), float(r[3])) for r in read_tsv_rows(RAW_DIR / "_gallery_similarity.tsv")}
    gA = read_tsv_dicts(PROC_DIR / "gallery_A_classes.tsv")

    def gApct(lin_name: str, chem_name: str) -> float:
        for r in gA:
            if r["lineage"] == lin_name and r["chem"] == chem_name:
                return float(r["pct"])
        raise KeyError(f"{lin_name}/{chem_name} not found in gallery_A_classes.tsv")

    def _is_genus_rank(name: str) -> bool:
        return " " not in name and not name.endswith(("aceae", "ales", "mycetes", "phyta", "opsida", "oideae", "inae", "ineae"))

    gB_rows = read_tsv_rows(RAW_DIR / "gallery_quillaja_similarity_by_taxon.tsv")[1:]
    gB_filtered = [(unq(r[1]), int(r[2])) for r in gB_rows if unq(r[1]) != "Quillaja"]
    gB_genera_only = [(t, c) for t, c in gB_filtered if _is_genus_rank(t)]

    gC_rows = read_tsv_rows(RAW_DIR / "gallery_wd_nps_bioactivity_scholarly_subgraph.tsv")[1:]
    gD_rows = read_tsv_rows(RAW_DIR / "gallery_piperine_similarity_by_taxon.tsv")[1:]
    gD_taxa = [(unq(r[1]), int(r[2])) for r in gD_rows]
    gE = read_tsv_dicts(PROC_DIR / "gallery_E_rosemary.tsv")[0]

    cc_lines = (RAW_DIR / "gallery_compound_classes.tsv").read_text(encoding="utf-8").splitlines()[1:]
    classified_cpds = len({ln.split("\t", 1)[0] for ln in cc_lines if ln.strip()})

    # Species totals, SPARQL TTL counts, NPClassifier, LOD clade & missing-link metrics
    npc_sum = read_tsv_dicts(PROC_DIR / "npclassifier_summary.tsv")
    npc_by_pw = {r["pathway"]: int(r["compound_count"]) for r in npc_sum}
    npc_tot = sum(npc_by_pw.values())
    npc_uncl = npc_by_pw.get("Unclassified", 0)
    npc_cls = npc_tot - npc_uncl
    npc_leg = read_tsv_dicts(PROC_DIR / "tree_npclassifier_legend.tsv")
    tol_rows = read_tsv_dicts(PROC_DIR / "tree_of_life_clades.tsv")
    tks_rows = {r["kingdom_group"]: r for r in read_tsv_dicts(PROC_DIR / "tree_kingdom_summary.tsv")}
    eth_rows = read_tsv_rows(RAW_DIR / "17_taxon_ethnobotanical_uses.tsv")[1:]
    xk_pairs = {unq(r[0]): int(r[1]) for r in read_tsv_rows(RAW_DIR / "19_cross_kingdom_shared_structures.tsv")[1:]}
    xk_ex_rows = read_tsv_rows(RAW_DIR / "19b_cross_kingdom_exemplars.tsv")[1:]
    xk_ex = {(unq(r[1]).lower(), unq(r[2]).lower()): int(r[3]) for r in xk_ex_rows}
    clin_rows = {unq(r[0]): (int(r[1]), int(r[2])) for r in read_tsv_rows(RAW_DIR / "20_clinical_drugs_in_taxa.tsv")[1:]}
    clin_kg = {unq(r[0]): (int(r[1]), int(r[2])) for r in read_tsv_rows(RAW_DIR / "20b_clinical_drugs_by_kingdom.tsv")[1:]}
    dep_rows = read_tsv_rows(RAW_DIR / "21_provenance_deprecations.tsv")[1:]
    dep_by_qid = {r[0].rsplit("/", 1)[-1].rstrip(">"): int(r[2]) for r in dep_rows}
    uncaught_r = read_tsv_rows(RAW_DIR / "21b_retracted_references.tsv")[1:][0]
    fu_rows = read_tsv_rows(RAW_DIR / "22_positive_control_audit.tsv")[1:]
    fu_stmts = {r[0] for r in fu_rows}
    fu_taxa = {unq(r[2]) for r in fu_rows}
    fu_other_taxa = {t for t in fu_taxa if t != "Phakellia fusca"}
    fu_other_refs = {r[3] for r in fu_rows if unq(r[2]) != "Phakellia fusca"}
    q_times_sorted = sorted(gtime_map.values())
    mid = len(q_times_sorted) // 2
    q_med = q_times_sorted[mid] if len(q_times_sorted) % 2 else 0.5 * (q_times_sorted[mid - 1] + q_times_sorted[mid])
    top_eth_row = max(tol_rows, key=lambda r: float(r["ethno_pct"]))
    medline_k = next(k for k in clin_rows if k.startswith("MedlinePlus"))
    who_k = next(k for k in clin_rows if k.startswith("WHO"))

    n.update(
        {
            "fungi_species": int(grp["fungi"]["?species"]),
            "bacteria_species": int(grp["bacteria"]["?species"]),
            "animals_species": int(grp["animals"]["?species"]),
            "sparql_ttl_manuscript": len(list((ROOT / "queries" / "manuscript").glob("*.ttl"))),
            "sparql_ttl_gallery": len(list((ROOT / "queries" / "gallery").glob("*.ttl"))),
            "sparql_ttl_total": len(list((ROOT / "queries" / "manuscript").glob("*.ttl")))
            + len(list((ROOT / "queries" / "gallery").glob("*.ttl"))),
            "npc_total": npc_tot,
            "npc_classified": npc_cls,
            "npc_classified_pct": pct(npc_cls, npc_tot),
            "npc_pathways": sum(1 for r in npc_sum if r["pathway"] != "Unclassified"),
            "npc_superclasses_shown": sum(1 for r in npc_leg if "(other)" not in r["bin_label"] and r["pathway"] != "Unclassified"),
            "npc_top_pathway": npc_sum[0]["pathway"],
            "npc_top_pathway_pct": f"{float(npc_sum[0]['pct_of_classified']):.1f}",
            "tree_clades": len(tol_rows),
            "tree_ott_linked": sum(1 for r in tol_rows if r["ott_id"].strip()),
            "ethno_taxa_total": len({r[0] for r in eth_rows}),
            "ethno_uses_distinct": len({r[1] for r in eth_rows}),
            "ethno_enriched_clades": sum(1 for r in tol_rows if r["ethno_enriched"] == "1"),
            "ethno_top_clade": top_eth_row["clade_label"],
            "ethno_top_clade_pct": f"{float(top_eth_row['ethno_pct']):.1f}",
            "xk_plant_fungi": xk_pairs["Plantae-Fungi"],
            "xk_plant_bacteria": xk_pairs["Plantae-Bacteria"],
            "xk_fungi_bacteria": xk_pairs["Fungi-Bacteria"],
            "xk_camptothecin_plants": xk_ex.get(("camptothecin", "plants"), 0),
            "xk_camptothecin_fungi": xk_ex.get(("camptothecin", "fungi"), 0),
            "xk_emodin_plants": xk_ex.get(("emodin", "plants"), 0),
            "xk_emodin_fungi": xk_ex.get(("emodin", "fungi"), 0),
            "xk_emodin_animals": xk_ex.get(("emodin", "animals"), 0),
            "xk_ergometrine_plants": xk_ex.get(("ergometrine", "plants"), 0),
            "xk_ergometrine_fungi": xk_ex.get(("ergometrine", "fungi"), 0),
            "xk_hypericin_plants": xk_ex.get(("hypericin", "plants"), 0),
            "xk_hypericin_fungi": xk_ex.get(("hypericin", "fungi"), 0),
            "xk_paclitaxel_plants": xk_ex.get(("paclitaxel", "plants"), 0),
            "xk_paclitaxel_fungi": xk_ex.get(("paclitaxel", "fungi"), 0),
            "xk_paclitaxel_animals": xk_ex.get(("paclitaxel", "animals"), 0),
            "xk_resveratrol_plants": xk_ex.get(("resveratrol", "plants"), 0),
            "xk_resveratrol_fungi": xk_ex.get(("resveratrol", "fungi"), 0),
            "xk_resveratrol_bacteria": xk_ex.get(("resveratrol", "bacteria"), 0),
            "clin_medline_drugs": clin_rows[medline_k][0],
            "clin_medline_taxa": clin_rows[medline_k][1],
            "clin_who_drugs": clin_rows[who_k][0],
            "clin_who_taxa": clin_rows[who_k][1],
            "clin_plants_drugs": clin_kg["Tracheophyta"][0],
            "clin_fungi_drugs": clin_kg["Fungi"][0],
            "clin_bacteria_drugs": clin_kg["Bacteria"][0],
            "clin_animals_drugs": clin_kg["Animalia"][0],
            "dep_p703_stmts": sum(int(r[2]) for r in dep_rows),
            "dep_p703_retracted": dep_by_qid.get("Q77253277", 0),
            "dep_p703_misread": dep_by_qid.get("Q58439442", 0),
            "dep_p703_conflation": dep_by_qid.get("Q14946528", 0),
            "uncaught_retracted_stmts": int(uncaught_r[0]),
            "uncaught_retracted_cpds": int(uncaught_r[1]),
            "uncaught_retracted_papers": int(uncaught_r[2]),
            "total_retracted_stmts": dep_by_qid.get("Q77253277", 0) + int(uncaught_r[0]),
            "fu_total_stmts": len(fu_stmts),
            "fu_ref_links": len(fu_rows),
            "fu_distinct_taxa": len(fu_taxa),
            "fu_spurious_taxa": len(fu_other_taxa),
            "fu_spurious_refs": len(fu_other_refs),
            "qlever_gallery_queries": len(gtime_map),
            "qlever_max_s": f"{max(gtime_map.values()):.1f}",
            "qlever_median_s": f"{q_med:.2f}",
        }
    )

    g: dict[str, Any] = {
        "A_lineages": len({r["lineage"] for r in gA}),
        "A_chem_classes": len({r["chem"] for r in gA}),
        "A_time": f"{gtime_map['compound_classes'] + gtime_map['taxon_lineages']:.0f}",
        "A_classified": fmt(classified_cpds),
        "A_cnid_terp": gApct("Cnidarians", "terpenoid"),
        "A_echi_ster": gApct("Echinoderms", "steroid"),
        "A_tuni_alk": gApct("Tunicates", "alkaloid"),
        "A_bryo_alk": gApct("Bryozoans", "alkaloid"),
        "A_liver_terp": gApct("Liverworts", "terpenoid"),
        "A_moss_pk": gApct("Mosses", "polyketide"),
        "B_hits": fmt(gs_rows["quillaja"][0]),
        "B_taxa": fmt(len(gB_rows)),
        "B_genera": fmt(len(gB_genera_only)),
        "B_higher": len(gB_rows) - len(gB_genera_only),
        "B_time": gs_rows["quillaja"][2],
        "B_top": [t for t, _ in gB_genera_only[:4]],
        "B_top_n": [cnt for _, cnt in gB_genera_only[:4]],
        "C_cpd": len({r[2] for r in gC_rows}),
        "C_taxa": len({r[0] for r in gC_rows}),
        "C_refs": len({r[5] for r in gC_rows}),
        "C_time": f"{gtime_map['wd_nps_bioactivity_scholarly_subgraph']:.0f}",
        "D_hits": gs_rows["piperine"][0],
        "D_time": gs_rows["piperine"][2],
        "D_piper": next(cnt for t, cnt in gD_taxa if t == "Piper"),
        "D_piperaceae": next(cnt for t, cnt in gD_taxa if t == "Piperaceae"),
        "D_other": [t for t, _ in gD_taxa if t not in ("Piper", "Piperaceae", "Peperomia")],
        "D_genera_other": [t for t, _ in gD_taxa if t not in ("Piper", "Peperomia") and _is_genus_rank(t)],
        "D_higher": [t for t, _ in gD_taxa if not _is_genus_rank(t)],
        "E_unified": int(gE["unified"]),
        "E_new": int(gE["new_name"]),
        "E_old_only": int(gE["old_name"]) - int(gE["shared"]),
        "E_time": f"{gtime_map['rosemary_both_names']:.1f}",
        "F_min_time": f"{min(gtime_map.values()):.2f}",
        "F_max_time": f"{max(gtime_map.values()):.1f}",
    }

    # Downstream services (Figure 3)
    sc_rows = read_tsv_rows(RAW_DIR / "service_counts.tsv")
    sc_map = {(r[0], r[1]): r[2] for r in sc_rows}
    s: dict[str, Any] = {
        "wp_module_articles": sum(int(r[2]) for r in sc_rows if r[0].startswith("wikipedia_")),
        "pubchem_annotations": fmt(int(sc_map[("pubchem", "lotus_annotations")])),
        "pubchem_updated": sc_map[("pubchem", "lotus_last_updated")].replace("/", "-"),
        "zenodo_records": int(sc_map[("zenodo", "records")]),
        "mastodon_posts": int(sc_map[("mastodon", "posts")]),
        "mastodon_followers": int(sc_map[("mastodon", "followers")]),
        "date": sc_rows[0][3],
    }

    n.update(audit_metrics(jnp_lt, jnp_cr, rec_sum))
    return {"n": n, "g": g, "s": s}


def magnolia_monophyly() -> tuple[int, int]:
    """Segregate genera with at least two species in Figure 3A, and how many of them form a clade in the Open Tree phylogeny."""
    from newick import parse_newick

    nwk = (RAW_DIR / "ott_magnoliaceae.nwk").read_text(encoding="utf-8").splitlines()[-1].strip().rstrip(";")
    tree = parse_newick(nwk)
    ott_names: dict[str, list[str]] = {}
    for r in read_tsv_dicts(RAW_DIR / "ott_magnoliaceae_ids.tsv"):
        ott_names.setdefault(r["ott_id"], []).append(r["taxon_name"])
    link: dict[str, str] = {}
    for r in read_tsv_dicts(RAW_DIR / "23_magnoliaceae_name_links.tsv"):
        name, lg = unq(r["?taxon_name"]), unq(r["?link_genus"])
        if lg and lg != "Liriodendron" and name not in link:
            link[name] = lg

    def tips(node_):
        return [node_] if isinstance(node_, str) else [x for k in node_ for x in tips(k)]

    def genus(tip: str) -> str | None:
        return next((link[nm] for nm in ott_names.get(tip.rsplit("_ott", 1)[-1], []) if nm in link), None)

    def clades(node_):
        yield set(tips(node_))
        if not isinstance(node_, str):
            for k in node_:
                yield from clades(k)

    all_clades = list(clades(tree))
    by_genus: dict[str, set[str]] = {}
    for tip in tips(tree):
        g_ = genus(tip)
        if g_:
            by_genus.setdefault(g_, set()).add(tip)
    multi = {g_: s_ for g_, s_ in by_genus.items() if len(s_) > 1}
    mono = sum(1 for s_ in multi.values() if not any(genus(x) for x in min((c for c in all_clades if s_ <= c), key=len) - s_))
    return len(multi), mono


def wilson(k: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for k successes out of total, as fractions."""
    p = k / total
    den = 1 + z * z / total
    mid = (p + z * z / (2 * total)) / den
    half = z * ((p * (1 - p) / total + z * z / (4 * total * total)) ** 0.5) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def audit_metrics(jnp_lt: dict[int, int], jnp_cr: dict[int, int], rec_sum: dict[str, dict[str, str]]) -> dict[str, Any]:
    """Metrics from scripts/audit_export.py outputs and the JNP coverage series."""
    st_rows = read_tsv_dicts(PROC_DIR / "audit_stereo_summary.tsv")
    st = {r["status"]: int(r["structures"]) for r in st_rows}
    sa = {r["status"]: int(r["structures_atoms_only"]) for r in st_rows}
    chiral = st["full"] + st["partial"] + st["none"]
    chiral_atoms = sa["full"] + sa["partial"] + sa["none"]
    tol = read_tsv_dicts(PROC_DIR / "tree_of_life_clades.tsv")
    npc_pw: dict[str, dict[str, int]] = {}
    for r in read_tsv_dicts(PROC_DIR / "tree_npclassifier_clades.tsv"):
        d = npc_pw.setdefault(r["clade_id"], {})
        d[r["pathway"]] = d.get(r["pathway"], 0) + int(r["compound_count"])
    plant_clades = [r["clade_id"] for r in tol if r["kingdom_group"] == "Plantae"]
    terp_lead = sum(1 for c in plant_clades if max(npc_pw[c], key=npc_pw[c].get) == "Terpenoids")
    animals = sorted((r for r in tol if r["kingdom_group"] == "Animalia"), key=lambda r: -int(r["n_compounds"]))
    uq = read_tsv_dicts(PROC_DIR / "tree_clade_unique.tsv")
    uq_share = {r["clade_id"]: 100 * int(r["n_unique"]) / int(r["n_compounds"]) for r in uq}
    uq_lab = {r["clade_id"]: r["clade_label"] for r in tol}
    uq_sorted = sorted(uq_share, key=lambda c: -uq_share[c])
    mag = read_tsv_dicts(RAW_DIR / "23_magnoliaceae_name_links.tsv")
    mag_first: dict[str, tuple[str, int, str]] = {}
    for r in mag:
        name, lg = unq(r["?taxon_name"]), unq(r["?link_genus"])
        if lg and lg != "Liriodendron" and name not in mag_first:
            mag_first[name] = (lg, int(r["?n_taxon"]), r["?n_link"])
    nb = read_tsv_dicts(RAW_DIR / "24_carnosol_neighborhood.tsv")
    comp_org = {r["inchikey"]: int(r["organisms"]) for r in read_tsv_dicts(PROC_DIR / "companion_organisms.tsv")}
    spec = sorted(
        (
            (int(r["?organisms"]) / comp_org[unq(r["?inchikey"])], int(r["?organisms"]), comp_org[unq(r["?inchikey"])], unq(r["?label"]))
            for r in nb
            if unq(r["?kind"]) != "genus" and int(r["?organisms"]) >= 8 and comp_org.get(unq(r["?inchikey"]))
        ),
        reverse=True,
    )
    mono = magnolia_monophyly()
    ott_nwk_txt = (RAW_DIR / "ott_magnoliaceae.nwk").read_text(encoding="utf-8").splitlines()[-1]
    ott_shown_names = {r["taxon_name"] for r in read_tsv_dicts(RAW_DIR / "ott_magnoliaceae_ids.tsv") if f"_ott{r['ott_id']}" in ott_nwk_txt}
    mag_shown_pairs = sum(v[1] for nm, v in mag_first.items() if nm in ott_shown_names)
    mag_omitted_compounds = sum(v[1] for nm, v in mag_first.items() if nm not in ott_shown_names)
    nb_gen = [(unq(r["?label"]), int(r["?organisms"])) for r in nb if unq(r["?kind"]) == "genus"]
    [(unq(r["?label"]), int(r["?organisms"])) for r in nb if unq(r["?kind"]) != "genus"]
    jnp7 = read_tsv_dicts(PROC_DIR / "export_jnp_recent_7.tsv")
    amanita = [r for r in jnp7 if r["taxon_name"].startswith("Amanita")]
    lk = {r["metric"]: r["value"] for r in read_tsv_dicts(PROC_DIR / "audit_leakage.tsv")}
    case = read_tsv_dicts(PROC_DIR / "audit_derep_case.tsv")
    labels = {r["qid"]: r["label"] for r in read_tsv_dicts(RAW_DIR / "derep_case_labels.tsv")}
    top = case[0]
    same_skel = [r for r in case if r["inchikey"][:14] == top["inchikey"][:14]]

    # JNP coverage per year. Wikidata dates about 700 older JNP articles to 2005 (the
    # online-archive date), so the annual series starts in 2006.
    cov_years = [y for y in range(2006, 2027) if jnp_cr.get(y, 0) > 0]
    cov_first = cov_years[0]

    prov_dates = sorted(r[1][:10] for r in read_tsv_rows(RAW_DIR / "_provenance.tsv") if len(r) >= 2 and r[1])
    ott_iso = (RAW_DIR / "ott_magnoliaceae.nwk").read_text(encoding="utf-8").split(", ", 1)[1][:10]
    ask = {r["metric"]: int(r["value"]) for r in read_tsv_dicts(PROC_DIR / "audit_smiles_keys.tsv")}
    ver_map = {r["key"]: r["value"] for r in read_tsv_dicts(RAW_DIR / "structure_recovery_sample_versions.tsv")}

    rec_n = int(rec_sum["smiles_2027"]["n_total"])
    union = rec_sum["union_posthoc"]
    out: dict[str, Any] = {
        "st_structures": fmt(sum(st.values())),
        "st_achiral": fmt(st["achiral"]),
        "st_chiral": fmt(chiral),
        "st_full": fmt(st["full"]),
        "st_full_pct": pct(st["full"], chiral),
        "st_partial": fmt(st["partial"]),
        "st_partial_pct": pct(st["partial"], chiral),
        "st_incomplete": fmt(st["partial"] + st["none"]),
        "st_incomplete_pct": pct(st["partial"] + st["none"], chiral),
        "st_none": fmt(st["none"]),
        "st_none_pct": pct(st["none"], chiral),
        "st_empty_smiles": ask["empty_smiles_iks"],
        "st_invalid_smiles": ask["invalid_smiles_iks"],
        "st_multi_ik_qids": ask["multi_ik_qids"],
        "st_extra_ik_slots": ask["extra_ik_slots"],
        "st_multi_qid_iks": ask["multi_qid_iks"],
        "st_extra_qid_slots": ask["extra_qid_slots"],
        "plant_clades": len(plant_clades),
        "plant_clades_terp_lead": terp_lead,
        "animal_top1": animals[0]["clade_label"],
        "animal_top2": animals[1]["clade_label"],
        "uniq_top": [uq_lab[c] for c in uq_sorted[:4]],
        "uniq_top_pct": f"{min(uq_share[c] for c in uq_sorted[:4]):.0f}",
        "uniq_low": [uq_lab[c] for c in uq_sorted[-6:] if c in {"Poaceae", "Anacardiaceae", "Polygonaceae"}],
        "uniq_low_pct": f"{max(uq_share[c] for c in uq_sorted[-6:] if c in {'Poaceae', 'Anacardiaceae', 'Polygonaceae'}):.0f}",
        "ott_date": ott_iso,
        "ott_date_long": format_long_date(ott_iso),
        "prov_start_long": format_long_date(prov_dates[0]),
        "prov_end_long": format_long_date(prov_dates[-1]),
        "mag_species": len(mag_first),
        "mag_genera": len({v[0] for v in mag_first.values()}),
        "mag_compounds_linked": sum(v[1] for v in mag_first.values()),
        "mag_compounds_on_links": sum(int(v[2] or 0) for v in mag_first.values()),
        "mag_shown_pairs": mag_shown_pairs,
        "mag_omitted_compounds": mag_omitted_compounds,
        "carnosol_organisms": sum(c for _, c in nb_gen),
        "carnosol_genera": len(nb_gen),
        "carnosol_spec": [x[3] for x in spec[:3]],
        "carnosol_spec_shared": [x[1] for x in spec[:3]],
        "carnosol_spec_total": [x[2] for x in spec[:3]],
        "carnosol_carene_shared": next(int(r["?organisms"]) for r in nb if unq(r["?label"]) == "(±)-3-carene"),
        "carnosol_carene_total": next(comp_org[unq(r["?inchikey"])] for r in nb if unq(r["?label"]) == "(±)-3-carene"),
        "carnosol_pinene_shared": next(int(r["?organisms"]) for r in nb if unq(r["?label"]) == "alpha-pinene"),
        "carnosol_pinene_total": next(comp_org[unq(r["?inchikey"])] for r in nb if unq(r["?label"]) == "alpha-pinene"),
        "mag_multi_genera": mono[0],
        "mag_multi_clades": mono[1],
        "st_incomplete_atoms_pct": pct(sa["partial"] + sa["none"], chiral_atoms),
        "st_unparsed": st["unparsed"],
        "st_incomplete_with_full": fmt(int(lk["incomplete_with_full_twin"])),
        "st_incomplete_with_full_pct": pct(int(lk["incomplete_with_full_twin"]), st["partial"] + st["none"], 0),
        "leak_twin_mixed_pct": pct(int(lk["twin_group_has_incomplete"]), int(lk["structures_with_twin"]), 0),
        "rec_amanita_n": len({r["compound_qid"] for r in amanita}),
        "rec_amanita_articles": len({r["doi"] for r in amanita}),
        "leak_twin_pct": f"{100 * float(lk['random_split_twin_share']):.0f}",
        "leak_test_pct": f"{100 * float(lk['test_fraction']):.0f}",
        "matrix_density_pct": f"{100 * float(lk['matrix_density']):.4f}",
        "derep_formula": "C20H26O4",
        "derep_current_hits": sum(int(r["current"]) for r in case),
        "derep_former_hits": sum(int(r["former"]) for r in case),
        "derep_top_label": labels[top["qid"]],
        "derep_top_refs": int(top["references"]),
        "derep_same_skeleton": len(same_skel),
        "derep_same_skeleton_incomplete": sum(1 for r in same_skel if r["stereo"] != "full"),
        "jnp_cov_first_year": cov_first,
        "jnp_cov_first_pct": pct(jnp_lt.get(cov_first, 0), jnp_cr[cov_first], 0),
    }
    # Software versions, read from the lockfile (the newest pin where a package has two).
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    for pkg in ("rdkit", "duckdb", "matplotlib"):
        pins = re.findall(rf'name = "{pkg}"\nversion = "([^"]+)"', lock)
        out[f"v_{pkg}"] = max(pins, key=lambda v: [int(x) for x in v.split(".")])
    out["v_lotus_commit"] = curate_meta_commit()
    out["v_python"] = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    out["chembl_version"] = ver_map["chembl_db_version"].split("_", 1)[-1]
    out["chembl_release_long"] = format_long_date(ver_map["chembl_release_date"])
    smp_path = RAW_DIR / "structure_recovery_sample_benchmark.tsv"
    if smp_path.exists():
        smp = read_tsv_dicts(smp_path)
        tools = ("opsin", "cir", "chembl", "pubchem", "decimer")
        out["smp_n"] = len(smp)
        out["smp_distinct_qids"] = len({r["compound_qid"] for r in smp})
        for tool in tools:
            ok = [r for r in smp if r[f"{tool}_error"] == "0"]
            out[f"smp_{tool}_n"] = len(ok)
            out[f"smp_{tool}_err"] = len(smp) - len(ok)
            out[f"smp_{tool}_e"] = sum(int(r[f"{tool}_exact"]) for r in ok)
            out[f"smp_{tool}_p"] = sum(int(r[f"{tool}_planar"]) for r in ok)

        # Combined result, conservative: a failed query counts as a miss here.
        for kind, key in (("exact", "e"), ("planar", "p")):
            k_hits = sum(any(r[f"{t_}_{kind}"] == "1" for t_ in tools) for r in smp)
            out[f"smp_any_{key}"] = k_hits
            out[f"smp_any_{key}_pct"] = pct(k_hits, len(smp), 0)
            out[f"smp_any_{key}_1dec"] = pct(k_hits, len(smp), 1)
            lo, hi = wilson(k_hits, len(smp))
            out[f"smp_any_{key}_ci"] = f"{100 * lo:.0f}–{100 * hi:.0f}"
        for tool in tools:
            out[f"smp_{tool}_e_pct"] = pct(out[f"smp_{tool}_e"], out[f"smp_{tool}_n"], 0)
            out[f"smp_{tool}_e_all_pct"] = pct(out[f"smp_{tool}_e"], len(smp), 1)
        # In the archived 2026-11-15 TSV, all 88 CIR `cir_error=1` entries were HTTP 500
        # unrecognized-name misses (whereas the updated benchmark_structure_recovery.py now
        # records HTTP 500 directly with `cir_error=0`). On fresh runs, add a separate column if needed.
        out["smp_cir_http500"] = out["smp_cir_err"]
        out["smp_cir_n_all"] = len(smp)
        out["smp_cir_e_all_int_pct"] = pct(out["smp_cir_e"], len(smp), 0)
        out["smp_transport_err"] = out["smp_decimer_err"] + out["smp_chembl_err"]
        flags = read_tsv_dicts(PROC_DIR / "recovery_sample_first_report.tsv")
        new_rows = [r for r, fl in zip(smp, flags, strict=True) if fl["first_reported_here"] == "1"]
        new_hits = sum(any(r[f"{t_}_exact"] == "1" for t_ in tools) for r in new_rows)
        out["smp_new_n"] = len(new_rows)
        out["smp_new_any_e_pct"] = pct(new_hits, len(new_rows), 0)
        lo, hi = wilson(new_hits, len(new_rows))
        out["smp_new_any_e_ci"] = f"{100 * lo:.0f}–{100 * hi:.0f}"
        rlo, rhi = wilson(int(rec_sum["union_posthoc"]["exact_hits"]), int(rec_sum["union_posthoc"]["n_total"]))
        out["rec_union_e_ci_recent"] = f"{100 * rlo:.0f}–{100 * rhi:.0f}"
        out["smp_errors"] = sum(int(r[f"{t_}_error"]) for r in smp for t_ in tools)
        out["smp_queries"] = len(smp) * len(tools)
    for key, col in (("p", "planar_hits"), ("e", "exact_hits")):
        lo, hi = wilson(int(union[col]), rec_n)
        out[f"rec_union_{key}_ci"] = f"{100 * lo:.0f}–{100 * hi:.0f}"
    return out


def main() -> None:
    payload = compute()
    n, g, s = payload["n"], payload["g"], payload["s"]
    out_json = PROC_DIR / "numbers.json"
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    out_tsv = PROC_DIR / "numbers_summary.tsv"
    tsv_lines = ["group\tkey\tvalue"]
    for grp_key, grp_dict in payload.items():
        for k, v in grp_dict.items():
            val_str = json.dumps(v) if isinstance(v, list) else str(v)
            tsv_lines.append(f"{grp_key}\t{k}\t{val_str}")
    out_tsv.write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")
    print(f"[numbers] Computed {len(n)} n-metrics, {len(g)} g-metrics, {len(s)} s-metrics -> {out_json.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
