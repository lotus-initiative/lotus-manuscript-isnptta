#!/usr/bin/env python3
"""Empirical benchmark of post-hoc chemical structure recovery methods vs.
publication-time SMILES deposition across the 22 recent Journal of Natural
Products compounds (2023-2026) in the open commons.

Evaluates both planar connectivity recovery (first 14-character InChIKey block)
and full stereochemical recovery (complete 27-character InChIKey) across:
  1. Rule-based IUPAC parser (OPSIN, via api.naturalproducts.net / opsin.ch.cam.ac.uk)
  2. Hybrid chemical name resolver (NCI/CADD Chemical Identifier Resolver, CIR)
  3. Curated bioactivity registry lookup (ChEMBL REST API)
  4. Public chemical archive lookup (PubChem PUG REST API by compound name)
  5. Deep-learning Optical Chemical Structure Recognition (DECIMER via
     api.naturalproducts.net/latest/ocsr/process-upload on 600 x 600 pixel 2D depictions)
  6. Author-deposited SMILES + lotus curate (2027 JNP SI mandate)

Outputs:
  data/raw/structure_recovery_benchmark.tsv
  data/raw/structure_recovery_summary.tsv
"""

from __future__ import annotations

import csv
import http.client
import json
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem, Draw

from http_identity import USER_AGENT

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
UA = USER_AGENT


def smiles_to_inchikey(smiles: str) -> str:
    if not smiles:
        return ""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return ""
    return Chem.MolToInchiKey(mol)


def render_2d_png(smiles: str, out_path: Path) -> None:
    mol = Chem.MolFromSmiles(smiles)
    AllChem.Compute2DCoords(mol)
    d2d = Draw.MolDraw2DCairo(600, 600)
    opts = d2d.drawOptions()
    opts.bondLineWidth = 2.0
    opts.padding = 0.08
    d2d.DrawMolecule(mol)
    d2d.FinishDrawing()
    out_path.write_bytes(d2d.GetDrawingText())


def check_match(pred_iks: list[str], true_ik: str) -> tuple[bool, bool]:
    true_block1 = true_ik.split("-")[0]
    planar = any(ik and ik.split("-")[0] == true_block1 for ik in pred_iks)
    exact = any(ik == true_ik for ik in pred_iks)
    return planar, exact


# A 400/404 from a name resolver means "name not understood": a genuine miss.
# Anything else (timeouts, 5xx, connection errors) is an infrastructure failure
# and must not be counted as the tool failing to recover the structure.
NOT_FOUND_CODES = {400, 404}


def run_query(fn: Callable[[str], list[str]], arg: str, attempts: int = 3) -> tuple[list[str], bool]:
    """Return (predicted InChIKeys, errored), retrying transient failures."""
    for attempt in range(attempts):
        try:
            return fn(arg), False
        except urllib.error.HTTPError as exc:
            if exc.code in NOT_FOUND_CODES:
                return [], False
            err = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, http.client.HTTPException) as exc:
            err = str(exc)
        time.sleep(2 + 3 * attempt)
    print(f"  [error] {fn.__name__}({arg!r}): {err}")
    return [], True


def query_opsin(name: str) -> list[str]:
    url = f"https://opsin.ch.cam.ac.uk/opsin/{urllib.parse.quote(name)}.json"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=8) as r:
        data = json.loads(r.read().decode())
        if data.get("status") == "SUCCESS":
            ik = data.get("stdinchikey", "")
            if not ik and data.get("smiles"):
                ik = smiles_to_inchikey(data["smiles"])
            return [ik] if ik else []
    return []


def query_cir(name: str) -> list[str]:
    url = f"https://cactus.nci.nih.gov/chemical/structure/{urllib.parse.quote(name)}/stdinchikey"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            txt = r.read().decode().strip().replace("InChIKey=", "")
            return [line.strip() for line in txt.splitlines() if line.strip()]
    except urllib.error.HTTPError as exc:
        # NCI/CADD CIR returns HTTP 500 ("Page not found (500)") for unresolved trivial NP names,
        # unlike HTTP 502/503/504 proxy or server outages.
        if exc.code == 500:
            return []
        raise


def query_chembl(name: str) -> list[str]:
    url = f"https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q={urllib.parse.quote(name)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode())
        iks = []
        for m in data.get("molecules", []):
            st = m.get("molecule_structures") or {}
            cik = st.get("standard_inchi_key", "")
            if cik:
                iks.append(cik)
        return iks


def query_pubchem(name: str) -> list[str]:
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{urllib.parse.quote(name)}/property/InChIKey/JSON"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=8) as r:
        data = json.loads(r.read().decode())
        return [p["InChIKey"] for p in data.get("PropertyTable", {}).get("Properties", []) if "InChIKey" in p]


def query_decimer_ocsr(smiles: str, tmp_dir: Path, qid: str) -> tuple[str, list[str], bool]:
    """Return (first predicted SMILES, predicted InChIKeys, errored), retrying transient failures."""
    for attempt in range(3):
        result = _decimer_once(smiles, tmp_dir, qid)
        if not result[2]:
            return result
        time.sleep(3 + 3 * attempt)
    print(f"  [error] DECIMER({qid}) failed after retries")
    return result


def _decimer_once(smiles: str, tmp_dir: Path, qid: str) -> tuple[str, list[str], bool]:
    png_path = tmp_dir / f"{qid}.png"
    render_2d_png(smiles, png_path)
    try:
        out = subprocess.check_output(
            [
                "curl",
                "-s",
                "--fail",
                "-X",
                "POST",
                "https://api.naturalproducts.net/latest/ocsr/process-upload?hand_drawn=false",
                "-H",
                "accept: application/json",
                "-H",
                "Content-Type: multipart/form-data",
                "-F",
                f"file=@{png_path};type=image/png",
            ],
            timeout=60,
        ).decode()
        data = json.loads(out)
        pred_smiles_list = data.get("smiles") or []
        if isinstance(pred_smiles_list, str):
            pred_smiles_list = [pred_smiles_list]
        iks = []
        first_smi = ""
        for s in pred_smiles_list:
            if not first_smi:
                first_smi = s
            ik = smiles_to_inchikey(s)
            if ik:
                iks.append(ik)
        return first_smi, iks, False
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError, AttributeError):
        return "", [], True


def record_service_versions(out_path: Path) -> None:
    """Write the run date and the versions the services report, so the text can cite what was actually queried."""
    import datetime as dt

    rows = [("run_date_utc", dt.datetime.now(dt.UTC).strftime("%Y-%m-%d"))]
    try:
        req = urllib.request.Request("https://www.ebi.ac.uk/chembl/api/data/status.json", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=8) as r:
            status = json.loads(r.read().decode())
        rows += [("chembl_db_version", status.get("chembl_db_version", "")), ("chembl_release_date", status.get("chembl_release_date", ""))]
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        rows.append(("chembl_db_version", f"unavailable: {exc}"))
    # OPSIN, CIR, PubChem and the DECIMER endpoint of the Cheminformatics Microservice do not report a version.
    rows += [(k, "not reported by service") for k in ("opsin_version", "cir_version", "pubchem_version", "decimer_version")]
    out_path.write_text("key\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in rows), encoding="utf-8")


def load_sample() -> list[dict[str, str]]:
    """The random sample drawn by scripts/recovery_sample.py: one compound per JNP article."""
    rows = csv.DictReader((RAW_DIR / "recovery_sample.tsv").open(encoding="utf-8"), delimiter="\t")
    return [
        {
            "qid": r["compound_qid"],
            "name": r["name"],
            "inchikey": r["inchikey"],
            "smiles": r["isomeric_smiles"],
            "doi": r["doi"],
            "taxon": r["taxon_name"],
        }
        for r in rows
    ]


def has_stereo(smiles: str) -> int:
    mol = Chem.MolFromSmiles(smiles)
    return int(mol is not None and len(Chem.FindPotentialStereo(mol)) > 0)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", help="Benchmark the random one-compound-per-article sample instead.")
    args = parser.parse_args()
    prefix = "structure_recovery_sample" if args.sample else "structure_recovery"
    rows = list(csv.DictReader((PROC_DIR / "export_jnp_recent_7.tsv").open(), delimiter="\t"))
    labels: dict[str, str] = {}
    for r in csv.DictReader((RAW_DIR / "14_jnp_recent_compounds.tsv").open(), delimiter="\t"):
        qid = r["?c"].split("/")[-1].rstrip(">")
        lbl = r["?label"]
        if lbl.endswith("@en"):
            labels[qid] = lbl[:-3].strip('"')

    compounds: list[dict[str, str]] = []
    seen: set[str] = set()
    for r in rows:
        qid = r["compound_qid"]
        if qid not in seen:
            seen.add(qid)
            compounds.append(
                {
                    "qid": qid,
                    "name": labels.get(qid, qid),
                    "inchikey": r["inchikey"],
                    "smiles": r["isomeric_smiles"],
                    "doi": r["doi"],
                    "taxon": r["taxon_name"],
                }
            )

    if args.sample:
        compounds = load_sample()

    detail_rows: list[dict[str, str | int]] = []
    counts = {
        "opsin": [0, 0],
        "cir": [0, 0],
        "chembl": [0, 0],
        "pubchem": [0, 0],
        "decimer": [0, 0],
        "union_posthoc": [0, 0],
        "smiles_2027": [0, 0],
    }
    errors = dict.fromkeys(counts, 0)

    def lookups(c: dict[str, str], tmp_dir: Path) -> tuple:
        name, smi, qid = c["name"], c["smiles"], c["qid"]
        return (
            run_query(query_opsin, name),
            run_query(query_cir, name),
            run_query(query_chembl, name),
            run_query(query_pubchem, name),
            query_decimer_ocsr(smi, tmp_dir, qid),
        )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda c: lookups(c, tmp_dir), compounds))
        for c, res in zip(compounds, results, strict=True):
            qid, name, ik, smi = c["qid"], c["name"], c["inchikey"], c["smiles"]
            (op_iks, op_err), (ci_iks, ci_err), (ch_iks, ch_err), (pc_iks, pc_err), (_dec_smi, dec_iks, de_err) = res
            for k, err in [("opsin", op_err), ("cir", ci_err), ("chembl", ch_err), ("pubchem", pc_err), ("decimer", de_err)]:
                errors[k] += int(err)
            op_p, op_e = check_match(op_iks, ik)
            ci_p, ci_e = check_match(ci_iks, ik)
            ch_p, ch_e = check_match(ch_iks, ik)
            pc_p, pc_e = check_match(pc_iks, ik)
            de_p, de_e = check_match(dec_iks, ik)
            un_p = any([op_p, ci_p, ch_p, pc_p, de_p])
            un_e = any([op_e, ci_e, ch_e, pc_e, de_e])
            sm_p, sm_e = check_match([smiles_to_inchikey(smi)], ik)

            for k, (p, e) in [
                ("opsin", (op_p, op_e)),
                ("cir", (ci_p, ci_e)),
                ("chembl", (ch_p, ch_e)),
                ("pubchem", (pc_p, pc_e)),
                ("decimer", (de_p, de_e)),
                ("union_posthoc", (un_p, un_e)),
                ("smiles_2027", (sm_p, sm_e)),
            ]:
                counts[k][0] += int(p)
                counts[k][1] += int(e)

            detail_rows.append(
                {
                    "compound_qid": qid,
                    "name": name,
                    "true_inchikey": ik,
                    "has_stereo": has_stereo(smi),
                    "opsin_error": int(op_err),
                    "cir_error": int(ci_err),
                    "chembl_error": int(ch_err),
                    "pubchem_error": int(pc_err),
                    "decimer_error": int(de_err),
                    "opsin_planar": int(op_p),
                    "opsin_exact": int(op_e),
                    "cir_planar": int(ci_p),
                    "cir_exact": int(ci_e),
                    "chembl_planar": int(ch_p),
                    "chembl_exact": int(ch_e),
                    "pubchem_planar": int(pc_p),
                    "pubchem_exact": int(pc_e),
                    "decimer_planar": int(de_p),
                    "decimer_exact": int(de_e),
                    "decimer_pred_inchikey": dec_iks[0] if dec_iks else "",
                    "smiles_2027_planar": int(sm_p),
                    "smiles_2027_exact": int(sm_e),
                }
            )
            print(
                f"{qid:10s} | {name:24s} | OPSIN={int(op_p)}/{int(op_e)} | "
                f"CIR={int(ci_p)}/{int(ci_e)} | ChEMBL={int(ch_p)}/{int(ch_e)} | "
                f"PubChem={int(pc_p)}/{int(pc_e)} | DECIMER={int(de_p)}/{int(de_e)}"
            )

    out_detail = RAW_DIR / f"{prefix}_benchmark.tsv"
    with out_detail.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(detail_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(detail_rows)

    n_total = len(compounds)
    out_sum = RAW_DIR / f"{prefix}_summary.tsv"
    with out_sum.open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["method", "n_total", "planar_hits", "planar_pct", "exact_hits", "exact_pct", "n_errors"])
        for k in ["opsin", "cir", "chembl", "pubchem", "decimer", "union_posthoc", "smiles_2027"]:
            p_hits, e_hits = counts[k]
            w.writerow(
                [
                    k,
                    n_total,
                    p_hits,
                    f"{100.0 * p_hits / n_total:.1f}",
                    e_hits,
                    f"{100.0 * e_hits / n_total:.1f}",
                    errors[k],
                ]
            )
    record_service_versions(RAW_DIR / f"{prefix}_versions.tsv")
    print(f"Wrote {out_detail}, {out_sum} and structure_recovery_versions.tsv")
    n_err = sum(errors.values())
    if n_err:
        # A request error is recorded as a miss in the hit counts; the percentages are not usable as published numbers.
        raise SystemExit(f"{n_err} tool queries failed with network/service errors (see n_errors); rerun before using these numbers.")


if __name__ == "__main__":
    main()
