#!/usr/bin/env python3
"""Render 2D chemical structure depictions for the manuscript figures using RDKit
in ACS Document 1996 publication style (`SetACS1996Mode`).

Generates publication-grade SVG (for 100% native vector embedding in PDF figures)
and high-contrast 600-DPI PNG depictions in figures/structures/, using Paul Tol
Crimson (#BB5566) and Navy (#2F6DB5) for the structural/stereochemical revision of
hyperelodione D (Q116482353).

Run via uv:
    uv run python scripts/depict_structures.py
"""

from __future__ import annotations

import io
import math
import pathlib
import re
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
from rdkit import Chem
from rdkit.Chem import rdAbbreviations, rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.Geometry import Point2D, Point3D

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "figures" / "structures"

# Standard JNP / ACS functional group abbreviations for crowded natural product cores
NP_ABBREVS = [d for d in rdAbbreviations.GetDefaultAbbreviations() if d.label in ("CO2H", "CHO", "OAc")]


def _get_xy(mol: Chem.Mol) -> np.ndarray:
    conf = mol.GetConformer()
    return np.array(
        [[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y] for i in range(mol.GetNumAtoms())],
        dtype=float,
    )


def _set_xy(mol: Chem.Mol, xy: np.ndarray) -> None:
    conf = mol.GetConformer()
    for i in range(mol.GetNumAtoms()):
        conf.SetAtomPosition(i, Point3D(float(xy[i, 0]), float(xy[i, 1]), 0.0))


def rotate_mol_2d(mol: Chem.Mol, deg: float) -> None:
    """Rotate 2D conformer in place by `deg` degrees counter-clockwise around its centroid."""
    xy = _get_xy(mol)
    c = xy.mean(axis=0)
    rad = math.radians(deg)
    rot = np.array([[math.cos(rad), -math.sin(rad)], [math.sin(rad), math.cos(rad)]], dtype=float)
    _set_xy(mol, (xy - c) @ rot.T + c)


def flip_mol_2d(mol: Chem.Mol, horizontal: bool = False, vertical: bool = False) -> None:
    """Flip 2D conformer without inverting 3D/2D stereochemical perception."""
    xy = _get_xy(mol)
    c = xy.mean(axis=0)
    xy_c = xy - c
    if horizontal:
        xy_c[:, 0] *= -1.0
    if vertical:
        xy_c[:, 1] *= -1.0
    _set_xy(mol, xy_c + c)


def align_ring_junctions_vertical(mol: Chem.Mol) -> None:
    """Rotate a fused polycyclic system (e.g. steroid/triterpenoid) so its non-aromatic
    shared ring-junction bonds are vertical (90 deg) and Ring A is on the bottom-left."""
    ri = mol.GetRingInfo()
    xy = _get_xy(mol)
    j_vecs: list[np.ndarray] = []
    for b in mol.GetBonds():
        if ri.NumBondRings(b.GetIdx()) >= 2 and not b.GetIsAromatic():
            u, v = b.GetBeginAtomIdx(), b.GetEndAtomIdx()
            vec = xy[v] - xy[u]
            if vec[1] < 0:
                vec = -vec
            j_vecs.append(vec)
    if not j_vecs:
        return
    mean_v = np.mean(j_vecs, axis=0)
    ang = math.degrees(math.atan2(mean_v[1], mean_v[0]))
    rotate_mol_2d(mol, 90.0 - ang)


def _point_in_polygon(pt: np.ndarray, poly: np.ndarray) -> bool:
    """Ray-casting check for whether 2D point `pt` lies strictly inside polygon `poly`."""
    x, y = float(pt[0]), float(pt[1])
    inside = False
    n_pts = len(poly)
    j = n_pts - 1
    for i in range(n_pts):
        xi, yi = float(poly[i, 0]), float(poly[i, 1])
        xj, yj = float(poly[j, 0]), float(poly[j, 1])
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def relieve_exocyclic_leaf_clashes(mol: Chem.Mol, shorten_h: float = 0.82) -> None:
    """Only adjust degree-1 ring substituents (such as explicit bridgehead Hs or bridged-core -OHs)
    that actually point inside a ring polygon or collide with another atom/bond (< 0.72 * bond_len).
    Leaves all unobstructed 120-deg aromatic -OH, carbonyl, and gem-dimethyl groups untouched."""
    mean_bl = rdMolDraw2D.MeanBondLength(mol)
    xy = _get_xy(mol)
    ri = mol.GetRingInfo()
    atom_rings = [list(r) for r in ri.AtomRings() if len(r) >= 3]

    leaves: list[tuple[int, int, float]] = []
    for a in mol.GetAtoms():
        if a.GetDegree() != 1:
            continue
        nb = a.GetNeighbors()[0]
        if not nb.IsInRing():
            continue
        is_h = a.GetSymbol() == "H"
        target_len = mean_bl * (shorten_h if is_h else 0.95)
        leaves.append((a.GetIdx(), nb.GetIdx(), target_len))

    for _pass in range(2):
        for leaf_idx, parent_idx, target_len in leaves:
            p_pos = xy[parent_idx]
            l_pos = xy[leaf_idx]
            is_h = mol.GetAtomWithIdx(leaf_idx).GetSymbol() == "H"

            # Shorten explicit bridgehead H bonds slightly along their existing vector first
            if is_h:
                v_cur = l_pos - p_pos
                n_cur = float(np.linalg.norm(v_cur))
                if n_cur > 1e-6:
                    l_pos = p_pos + target_len * (v_cur / n_cur)
                    xy[leaf_idx] = l_pos

            other_atoms = [i for i in range(mol.GetNumAtoms()) if i not in (leaf_idx, parent_idx)]
            other_pts = xy[other_atoms]
            bond_samples = np.array(
                [
                    (1.0 - t) * xy[b.GetBeginAtomIdx()] + t * xy[b.GetEndAtomIdx()]
                    for b in mol.GetBonds()
                    if leaf_idx not in (b.GetBeginAtomIdx(), b.GetEndAtomIdx())
                    and parent_idx not in (b.GetBeginAtomIdx(), b.GetEndAtomIdx())
                    for t in (0.25, 0.50, 0.75)
                ]
            )
            ring_polys = [xy[r] for r in atom_rings]
            ring_centers = [np.mean(p, axis=0) for p in ring_polys]

            def _min_clearance(pt: np.ndarray, ang_rad: float) -> tuple[float, float]:
                # Account for the horizontal width of "HO" / "OH" labels on oxygen atoms
                pts_to_check = [pt]
                if mol.GetAtomWithIdx(leaf_idx).GetSymbol() == "O":
                    if math.cos(ang_rad) <= 0.15:
                        pts_to_check.append(pt + np.array([-0.42 * mean_bl, 0.0]))
                    if math.cos(ang_rad) >= -0.15:
                        pts_to_check.append(pt + np.array([0.42 * mean_bl, 0.0]))
                da = min(float(np.min(np.hypot(other_pts[:, 0] - p[0], other_pts[:, 1] - p[1]))) for p in pts_to_check)
                db = (
                    min(float(np.min(np.hypot(bond_samples[:, 0] - p[0], bond_samples[:, 1] - p[1]))) for p in pts_to_check)
                    if len(bond_samples)
                    else mean_bl
                )
                return da, db

            cur_ang = math.atan2(l_pos[1] - p_pos[1], l_pos[0] - p_pos[0])
            d_atoms, d_mids = _min_clearance(l_pos, cur_ang)
            in_any_ring = any(_point_in_polygon(l_pos, poly) for poly in ring_polys)

            # Also check if a bridgehead H is pointing sideways instead of along the shared ring-junction bond
            shared_junction_dir = None
            for b in mol.GetAtomWithIdx(parent_idx).GetBonds():
                if ri.NumBondRings(b.GetIdx()) >= 2 and not b.GetIsAromatic():
                    other_idx = b.GetOtherAtomIdx(parent_idx)
                    v_out = p_pos - xy[other_idx]
                    n_out = float(np.linalg.norm(v_out))
                    if n_out > 1e-6:
                        shared_junction_dir = v_out / n_out
                    break

            misaligned_bridgehead_h = False
            if is_h and shared_junction_dir is not None:
                v_unit = (l_pos - p_pos) / max(1e-6, float(np.linalg.norm(l_pos - p_pos)))
                if float(np.dot(v_unit, shared_junction_dir)) < 0.75:
                    misaligned_bridgehead_h = True

            # If this substituent is not inside a ring, not clashing, and not a sideways bridgehead H, keep its ideal angle!
            if not in_any_ring and d_atoms >= 0.72 * mean_bl and d_mids >= 0.58 * mean_bl and not misaligned_bridgehead_h:
                continue

            other_nbs = [n.GetIdx() for n in mol.GetAtomWithIdx(parent_idx).GetNeighbors() if n.GetIdx() != leaf_idx]
            nb_angles = [math.atan2(xy[n_i, 1] - p_pos[1], xy[n_i, 0] - p_pos[0]) for n_i in other_nbs]

            best_ang = cur_ang
            best_score = -1e9
            cand_angles = [math.radians(a) for a in range(0, 360, 5)]
            if shared_junction_dir is not None:
                j_ang = math.atan2(shared_junction_dir[1], shared_junction_dir[0])
                cand_angles.extend([j_ang, j_ang + math.radians(15), j_ang - math.radians(15)])

            for ang in cand_angles:
                min_ang_sep = min(abs((ang - na + math.pi) % (2 * math.pi) - math.pi) for na in nb_angles)
                if min_ang_sep < math.radians(22):
                    continue

                cand_pos = p_pos + target_len * np.array([math.cos(ang), math.sin(ang)])
                ca_d, cm_d = _min_clearance(cand_pos, ang)
                cand_in_ring = any(_point_in_polygon(cand_pos, poly) for poly in ring_polys)
                d_rc = float(min(np.linalg.norm(cand_pos - rc) for rc in ring_centers)) if ring_centers else mean_bl

                penalty = -10.0 * mean_bl if cand_in_ring else 0.0
                if d_rc < 0.95 * mean_bl:
                    penalty -= 3.0 * (0.95 * mean_bl - d_rc)

                j_bonus = 0.0
                if shared_junction_dir is not None and is_h:
                    cos_j = math.cos(ang) * shared_junction_dir[0] + math.sin(ang) * shared_junction_dir[1]
                    j_bonus = 0.45 * cos_j * mean_bl

                score = min(ca_d, 1.35 * cm_d) + 0.18 * min_ang_sep * mean_bl + penalty + j_bonus
                if score > best_score:
                    best_score = score
                    best_ang = ang

            xy[leaf_idx] = p_pos + target_len * np.array([math.cos(best_ang), math.sin(best_ang)])

    _set_xy(mol, xy)


def prepare_np_mol(
    smiles: str,
    prefer_coordgen: bool = True,
    condense_abbrevs: bool = True,
    align_junctions: bool = False,
    rotate_deg: float = 0.0,
    flip_h: bool = False,
    flip_v: bool = False,
) -> Chem.Mol:
    """Parse SMILES, optionally condense -CO2H / -CHO / -OAc, compute clean 2D coordinates,
    prepare explicit chiral bridgehead Hs, and relieve exocyclic clashes."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    mol = Chem.RemoveHs(mol)
    iso_smi = Chem.MolToSmiles(mol, isomericSmiles=True)
    mol = Chem.MolFromSmiles(iso_smi)
    if condense_abbrevs:
        mol = rdAbbreviations.CondenseMolAbbreviations(mol, NP_ABBREVS, maxCoverage=1.0)
    rdDepictor.SetPreferCoordGen(prefer_coordgen)
    rdDepictor.Compute2DCoords(mol)
    rdDepictor.NormalizeDepiction(mol, canonicalize=0)
    if align_junctions:
        align_ring_junctions_vertical(mol)
    if flip_h or flip_v:
        flip_mol_2d(mol, horizontal=flip_h, vertical=flip_v)
    if abs(rotate_deg) > 1e-4:
        rotate_mol_2d(mol, rotate_deg)
    # Prepare for drawing so explicit chiral bridgehead Hs exist before clash relief
    mol_draw = rdMolDraw2D.PrepareMolForDrawing(mol, addChiralHs=True)
    relieve_exocyclic_leaf_clashes(mol_draw)
    return mol_draw


def crop_png_bytes(png_bytes: bytes, pad: int = 16) -> bytes:
    """Tightly crop margins around an RDKit PNG depiction."""
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    # Find non-white / non-transparent bounding box
    arr = np.asarray(img)
    mask = (arr[:, :, 3] > 10) & ((arr[:, :, 0] < 250) | (arr[:, :, 1] < 250) | (arr[:, :, 2] < 250))
    if np.any(mask):
        ys, xs = np.where(mask)
        left = max(0, int(xs.min()) - pad)
        top = max(0, int(ys.min()) - pad)
        right = min(img.width, int(xs.max()) + pad + 1)
        bottom = min(img.height, int(ys.max()) + pad + 1)
        img = img.crop((left, top, right, bottom))
    out = io.BytesIO()
    img.save(out, format="PNG", dpi=(600, 600))
    return out.getvalue()


def tighten_svg_viewbox(svg_text: str, pad: float = 3.2) -> str:
    """Strip background <rect> and compute tight bounding box over all SVG <path> and <ellipse>
    elements so ACS 1996 vector insets fill their target axes with zero wasted whitespace."""
    root = ET.fromstring(svg_text)
    xs: list[float] = []
    ys: list[float] = []
    num_re = re.compile(r"[-+]?\d*\.?\d+")
    for el in list(root):
        tag = el.tag.split("}")[-1]
        if tag == "rect":
            root.remove(el)
            continue
        if tag == "path" and "d" in el.attrib:
            tokens = re.findall(r"[A-Za-z]|[-+]?\d*\.?\d+", el.attrib["d"])
            coords: list[float] = [float(t) for t in tokens if num_re.fullmatch(t)]
            xs.extend(coords[0::2])
            ys.extend(coords[1::2])
        elif tag == "ellipse":
            cx = float(el.attrib.get("cx", "0"))
            cy = float(el.attrib.get("cy", "0"))
            rx = float(el.attrib.get("rx", "0"))
            ry = float(el.attrib.get("ry", "0"))
            xs.extend([cx - rx, cx + rx])
            ys.extend([cy - ry, cy + ry])
    if not xs or not ys:
        return svg_text
    x0, x1 = min(xs) - pad, max(xs) + pad
    y0, y1 = min(ys) - pad, max(ys) + pad
    w, h = x1 - x0, y1 - y0
    out_xml = ET.tostring(root, encoding="unicode")
    out_xml = re.sub(
        r"viewBox=['\"][^'\"]+['\"]",
        f"viewBox='{x0:.2f} {y0:.2f} {w:.2f} {h:.2f}'",
        out_xml,
        count=1,
    )
    out_xml = re.sub(r"width=['\"][^'\"]+['\"]", f"width='{w:.2f}px'", out_xml, count=1)
    out_xml = re.sub(r"height=['\"][^'\"]+['\"]", f"height='{h:.2f}px'", out_xml, count=1)
    return out_xml


def draw_mol_acs1996(
    mol: Chem.Mol,
    stem: str,
    highlight_atoms: list[int] | None = None,
    highlight_bonds: list[int] | None = None,
    highlight_color: tuple[float, float, float, float] = (0.60, 0.0, 0.0, 0.25),
) -> None:
    """Render `mol` in strict ACS Document 1996 style (scaled 4x for 0.025-pt coordinate
    precision: 57.6-px bond length, 2.6-px line width, 40-px Arial labels) to both SVG and PNG."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hl_atoms = highlight_atoms or []
    hl_bonds = highlight_bonds or []
    atom_cols = {idx: highlight_color for idx in hl_atoms}
    bond_cols = {idx: highlight_color for idx in hl_bonds}
    atom_radii = {idx: 0.34 for idx in hl_atoms}
    mean_bl = rdMolDraw2D.MeanBondLength(mol)
    scale = 4.0

    # 1. Vector SVG in exact ACS 1996 proportions at 4x coordinate resolution
    d_svg = rdMolDraw2D.MolDraw2DSVG(-1, -1)
    sopts = d_svg.drawOptions()
    rdMolDraw2D.SetACS1996Mode(sopts, mean_bl / scale)
    sopts.fixedFontSize = round(10 * scale)
    sopts.bondLineWidth = 0.65 * scale
    sopts.multipleBondOffset = 0.18
    sopts.clearBackground = False
    sopts.useBWAtomPalette()
    d_svg.DrawMolecule(
        mol,
        highlightAtoms=hl_atoms,
        highlightAtomColors=atom_cols,
        highlightBonds=hl_bonds,
        highlightBondColors=bond_cols,
        highlightAtomRadii=atom_radii,
    )
    d_svg.FinishDrawing()
    svg_tight = tighten_svg_viewbox(d_svg.GetDrawingText(), pad=10.0)
    (OUT_DIR / f"{stem}.svg").write_text(svg_tight, encoding="utf-8")

    # 2. High-DPI Cairo PNG at the exact same 4x ACS 1996 dimensions
    d_png = rdMolDraw2D.MolDraw2DCairo(-1, -1)
    popts = d_png.drawOptions()
    rdMolDraw2D.SetACS1996Mode(popts, mean_bl / scale)
    popts.fixedFontSize = round(10 * scale)
    popts.bondLineWidth = 0.65 * scale
    popts.multipleBondOffset = 0.18
    popts.clearBackground = True
    popts.useBWAtomPalette()
    d_png.DrawMolecule(
        mol,
        highlightAtoms=hl_atoms,
        highlightAtomColors=atom_cols,
        highlightBonds=hl_bonds,
        highlightBondColors=bond_cols,
        highlightAtomRadii=atom_radii,
    )
    d_png.FinishDrawing()
    cropped_png = crop_png_bytes(d_png.GetDrawingText(), pad=18)
    (OUT_DIR / f"{stem}.png").write_bytes(cropped_png)
    print(f"[depict] Wrote ACS-1996 vector {stem}.svg and high-DPI {stem}.png")


def main() -> None:
    # 1. Quillaic acid (wd:Q27108137, CID 101810, pentacyclic olean-12-ene triterpenoid aglycone of Quillaja saponaria)
    quillaic_smi = "C[C@]12CC[C@@H]([C@@]([C@@H]1CC[C@@]3([C@@H]2CC=C4[C@]3(C[C@H]([C@@]5([C@H]4CC(CC5)(C)C)C(=O)O)O)C)C)(C)C=O)O"
    mol_quillaic = prepare_np_mol(
        quillaic_smi,
        prefer_coordgen=True,
        condense_abbrevs=True,
        align_junctions=True,
        flip_v=False,
    )
    draw_mol_acs1996(mol_quillaic, "quillaic_acid")

    # 2. Piperine (wd:Q414501, CID 638024, from gallery_piperine_seed.tsv)
    piperine_lines = (RAW_DIR / "gallery_piperine_seed.tsv").read_text(encoding="utf-8").splitlines()[1:]
    piperine_smiles = piperine_lines[0].split("\t")[-1].strip().strip('"')
    mol_piperine = prepare_np_mol(
        piperine_smiles,
        prefer_coordgen=True,
        condense_abbrevs=False,
    )
    draw_mol_acs1996(mol_piperine, "piperine")

    # 3. Amarogentin (wd:Q3613679, CID 115149), carnosic acid (wd:Q412827, CID 65126), and subtortin A (wd:Q141671552, JNP 2026)
    amarogentin_smi = "C=C[C@@H]1[C@@H]2CCOC(=O)C2=CO[C@H]1O[C@H]3[C@@H]([C@H]([C@@H]([C@H](O3)CO)O)O)OC(=O)C4=C(C=C(C=C4C5=CC(=CC=C5)O)O)O"
    carnosic_smi = "CC(C)C1=C(C(=C2C(=C1)CC[C@@H]3[C@@]2(CCCC3(C)C)C(=O)O)O)O"
    carnosol_smi = "CC(C)C1=C(C(=C2C(=C1)[C@@H]3C[C@@H]4[C@@]2(CCCC4(C)C)C(=O)O3)O)O"
    subtortin_smi = (
        r"CC(=O)O[C@@H]1CC[C@]2(C)[C@H]3CC(=O)/C(=C(\C(=O)O)[C@@H](O)"
        r"/C=C/[C@]4(C)C[C@H](O)C(=O)C(C)(C)O4)[C@]3(C)CC[C@H]2C1(C)C"
    )
    mol_amarogentin = prepare_np_mol(
        amarogentin_smi,
        prefer_coordgen=True,
        condense_abbrevs=False,
    )
    # Angle the secoiridoid C-9 bridgehead H slightly down-right (-62 deg) away from the C-7 vinyl group
    xy_am = _get_xy(mol_amarogentin)
    bl_am = rdMolDraw2D.MeanBondLength(mol_amarogentin)
    for a in mol_amarogentin.GetAtoms():
        if a.GetSymbol() == "H" and a.GetDegree() == 1:
            nb = a.GetNeighbors()[0]
            rad_am = math.radians(-62.0)
            xy_am[a.GetIdx()] = xy_am[nb.GetIdx()] + 0.76 * bl_am * np.array([math.cos(rad_am), math.sin(rad_am)])
    _set_xy(mol_amarogentin, xy_am)

    mol_carnosic = prepare_np_mol(
        carnosic_smi,
        prefer_coordgen=True,
        condense_abbrevs=True,
        align_junctions=True,
    )
    mol_carnosol_raw = Chem.MolFromSmiles(Chem.MolToSmiles(Chem.RemoveHs(Chem.MolFromSmiles(carnosol_smi)), isomericSmiles=True))
    rdDepictor.SetPreferCoordGen(False)
    rdDepictor.Compute2DCoords(mol_carnosol_raw)
    rdDepictor.NormalizeDepiction(mol_carnosol_raw, canonicalize=0)
    # Tuck the bicyclic lactone C(=O)-O bridge into the open interior pocket so no C=O bond crosses the ring C5-H bond.
    lactone_match = mol_carnosol_raw.GetSubstructMatch(Chem.MolFromSmarts("[C;R](=[O;D1])[O;R][C;R]"))
    if len(lactone_match) >= 3:
        c_acyl, o_carb, o_ring = lactone_match[0], lactone_match[1], lactone_match[2]
        c_conf = mol_carnosol_raw.GetConformer()
        c_conf.SetAtomPosition(c_acyl, Point3D(-0.76, -0.45, 0.0))
        c_conf.SetAtomPosition(o_carb, Point3D(-0.04, -0.34, 0.0))
        c_conf.SetAtomPosition(o_ring, Point3D(-0.56, -1.42, 0.0))
    mol_carnosol = rdMolDraw2D.PrepareMolForDrawing(mol_carnosol_raw, addChiralHs=True)
    mol_subtortin = prepare_np_mol(
        subtortin_smi,
        prefer_coordgen=True,
        condense_abbrevs=True,
        align_junctions=True,
    )
    draw_mol_acs1996(mol_amarogentin, "amarogentin")
    draw_mol_acs1996(mol_carnosic, "carnosic_acid")
    draw_mol_acs1996(mol_carnosol, "carnosol")
    draw_mol_acs1996(mol_subtortin, "subtortin_a")

    # 4. Figure 2 missing-link exemplars (canonical/isomeric SMILES verified on QLever)
    fig2_specs = [
        ("camptothecin", "CC[C@@]1(C2=C(COC1=O)C(=O)N3CC4=CC5=CC=CC=C5N=C4C3=C2)O"),
        ("ergometrine", "C[C@@H](CO)NC(=O)[C@H]1CN([C@@H]2CC3=CNC4=CC=CC(=C34)C2=C1)C"),
        ("emodin", "CC1=CC(=C2C(=C1)C(=O)C3=CC(=CC(=C3C2=O)O)O)O"),
        ("fluorouracil", "C1=C(C(=O)NC(=O)N1)F"),
    ]
    for stem, smi in fig2_specs:
        draw_mol_acs1996(prepare_np_mol(smi), stem)

    # 4. Hyperelodione D (deprecated 2020 vs. normal 2022 from gallery_hyperelodione_d.tsv)
    hyp_rows: dict[str, str] = {}
    for line in (RAW_DIR / "gallery_hyperelodione_d.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) >= 2 and "Rank" in parts[1]:
            smi = parts[0].strip().strip('"')
            rank_key = "deprecated" if "DeprecatedRank" in parts[1] else "normal"
            hyp_rows[rank_key] = smi
        elif len(parts) >= 2:
            hyp_rows[parts[0].strip()] = parts[1].strip().strip('"')

    mol_dep_raw = Chem.RemoveHs(Chem.MolFromSmiles(hyp_rows["deprecated"]))
    mol_norm_raw = Chem.RemoveHs(Chem.MolFromSmiles(hyp_rows["normal"]))
    mol_dep_raw = Chem.MolFromSmiles(Chem.MolToSmiles(mol_dep_raw, isomericSmiles=True))
    mol_norm_raw = Chem.MolFromSmiles(Chem.MolToSmiles(mol_norm_raw, isomericSmiles=True))

    rdDepictor.SetPreferCoordGen(False)
    rdDepictor.Compute2DCoords(mol_dep_raw)
    rdDepictor.Compute2DCoords(mol_norm_raw)
    core_smarts = "CC(C)=CCCC(C)=CCC12CC=C(C)C3CC4C(C)(C)OC(=C(CC=C(C)C)C1=O)C4(O)C32O"
    core = Chem.MolFromSmarts(core_smarts)
    rdDepictor.GenerateDepictionMatching2DStructure(mol_norm_raw, mol_dep_raw, refPatt=core)

    for m_raw in (mol_dep_raw, mol_norm_raw):
        rotate_mol_2d(m_raw, -72.0)

    mol_dep = rdMolDraw2D.PrepareMolForDrawing(mol_dep_raw, addChiralHs=True)
    mol_norm = rdMolDraw2D.PrepareMolForDrawing(mol_norm_raw, addChiralHs=True)

    for md in (mol_dep, mol_norm):
        mean_bl = rdMolDraw2D.MeanBondLength(md)
        xy = _get_xy(md)
        for a in md.GetAtoms():
            if a.GetSymbol() == "O" and a.GetDegree() == 1:
                nb = a.GetNeighbors()[0]
                if nb.GetHybridization() == Chem.HybridizationType.SP3 and nb.IsInRing():
                    c_pos = xy[nb.GetIdx()]
                    other_sp3_oh = [
                        x.GetNeighbors()[0].GetIdx()
                        for x in md.GetAtoms()
                        if x.GetSymbol() == "O"
                        and x.GetDegree() == 1
                        and x.GetNeighbors()[0].GetHybridization() == Chem.HybridizationType.SP3
                        and x.GetNeighbors()[0].IsInRing()
                        and x.GetIdx() != a.GetIdx()
                    ]
                    if other_sp3_oh and c_pos[0] < xy[other_sp3_oh[0], 0]:
                        # Left tertiary -OH (C36): +86 deg keeps label 'OH' upright and clear of C=O and left C=C
                        ang_deg, scale_len = 86.0, 0.62
                    else:
                        # Right tertiary -OH (C38): -34 deg places 'OH' cleanly inside the lower-right ring pocket
                        ang_deg, scale_len = -34.0, 0.62
                    rad = math.radians(ang_deg)
                    xy[a.GetIdx()] = c_pos + scale_len * mean_bl * np.array([math.cos(rad), math.sin(rad)])
            elif a.GetSymbol() == "H" and a.GetDegree() == 1:
                nb = a.GetNeighbors()[0]
                v_h = xy[a.GetIdx()] - xy[nb.GetIdx()]
                n_h = float(np.linalg.norm(v_h))
                if n_h > 1e-6:
                    xy[a.GetIdx()] = xy[nb.GetIdx()] + 0.78 * mean_bl * (v_h / n_h)
        _set_xy(md, xy)

    match_dep = set(mol_dep.GetSubstructMatch(core))
    match_norm = set(mol_norm.GetSubstructMatch(core))

    # Keep explicit Hs inside match_dep/match_norm so only the continuous C5 revised moiety is highlighted
    diff_dep = [a.GetIdx() for a in mol_dep.GetAtoms() if a.GetIdx() not in match_dep and a.GetSymbol() != "H"]
    diff_norm = [a.GetIdx() for a in mol_norm.GetAtoms() if a.GetIdx() not in match_norm and a.GetSymbol() != "H"]
    bonds_dep = [b.GetIdx() for b in mol_dep.GetBonds() if b.GetBeginAtomIdx() in diff_dep and b.GetEndAtomIdx() in diff_dep]
    bonds_norm = [b.GetIdx() for b in mol_norm.GetBonds() if b.GetBeginAtomIdx() in diff_norm and b.GetEndAtomIdx() in diff_norm]

    # Paul Tol colorblind-safe Crimson vs Navy highlights matching Figure 3B panel headers
    tol_crimson_rgba = (187 / 255.0, 85 / 255.0, 102 / 255.0, 0.26)
    tol_navy_rgba = (47 / 255.0, 109 / 255.0, 181 / 255.0, 0.24)
    draw_mol_acs1996(
        mol_dep,
        "hyperelodione_d_deprecated",
        highlight_atoms=diff_dep,
        highlight_bonds=bonds_dep,
        highlight_color=tol_crimson_rgba,
    )
    draw_mol_acs1996(
        mol_norm,
        "hyperelodione_d_normal",
        highlight_atoms=diff_norm,
        highlight_bonds=bonds_norm,
        highlight_color=tol_navy_rgba,
    )

    depict_derep_case()


def depict_derep_case() -> None:
    """Draw every structure of the rosemary dereplication case on one shared 2D frame.

    Stereocentres that RDKit finds but the record leaves undefined are highlighted.
    """
    rows = [ln.split("\t") for ln in (ROOT / "data" / "processed" / "audit_derep_case.tsv").read_text(encoding="utf-8").splitlines()]
    head, body = rows[0], rows[1:]
    recs = [dict(zip(head, r)) for r in body]
    ref = Chem.MolFromSmiles(recs[0]["smiles"])
    rdDepictor.SetPreferCoordGen(True)
    rdDepictor.Compute2DCoords(ref)
    rotate_mol_2d(ref, 180.0)
    # Try the whole skeleton first (duplicates get the identical layout), then smaller shared cores.
    skeleton = Chem.MolFromSmiles(Chem.MolToSmiles(ref, isomericSmiles=False))
    patterns = [
        Chem.MolFromSmarts(Chem.MolToSmarts(skeleton)),
        Chem.MolFromSmarts(Chem.MolToSmarts(MurckoScaffold.GetScaffoldForMol(skeleton))),
    ]
    undefined_rgba = (0.87, 0.67, 0.20, 0.45)
    for rec in recs:
        mol = Chem.MolFromSmiles(rec["smiles"])
        ref_conf = ref.GetConformer()
        for patt in patterns:
            if mol.HasSubstructMatch(patt) and ref.HasSubstructMatch(patt):
                pairs = zip(mol.GetSubstructMatch(patt), ref.GetSubstructMatch(patt))
                coord_map = {mi: Point2D(ref_conf.GetAtomPosition(ri).x, ref_conf.GetAtomPosition(ri).y) for mi, ri in pairs}
                rdDepictor.SetPreferCoordGen(False)
                rdDepictor.Compute2DCoords(mol, coordMap=coord_map)
                rdDepictor.SetPreferCoordGen(True)
                break
        else:
            rdDepictor.Compute2DCoords(mol)
            flip_mol_2d(mol, horizontal=True)
        undefined = [
            si.centeredOn
            for si in Chem.FindPotentialStereo(mol)
            if si.specified == Chem.StereoSpecified.Unspecified and si.type == Chem.StereoType.Atom_Tetrahedral
        ]
        mol = rdMolDraw2D.PrepareMolForDrawing(mol, addChiralHs=True)
        draw_mol_acs1996(mol, f"derep_{rec['qid']}", highlight_atoms=undefined, highlight_color=undefined_rgba)


if __name__ == "__main__":
    main()
