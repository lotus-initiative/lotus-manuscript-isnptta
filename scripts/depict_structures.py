#!/usr/bin/env python3
"""Render 2D chemical structure depictions for the manuscript figures using RDKit.

Generates publication-grade SVG (for 100% native vector embedding in PDF figures)
and high-contrast PNG depictions in figures/structures/, using official Wikidata
Red (#990000) and Wikidata Green (#339966) for the structural/stereochemical
revision of hyperelodione D (Q116482353).

Run via uv:
    uv run python scripts/depict_structures.py
"""

from __future__ import annotations

import io
import pathlib
import re
import xml.etree.ElementTree as ET
from PIL import Image
from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "figures" / "structures"


def clean_mol(smiles: str, prefer_coordgen: bool = True) -> Chem.Mol:
    """Parse SMILES, strip redundant explicit H vertices while preserving @/@@ stereocenters, and compute 2D coords."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    mol = Chem.RemoveHs(mol)
    # Round-trip through canonical isomeric SMILES so explicit [H] inside [C@@](...)([H]) become clean implicit @H
    iso_smi = Chem.MolToSmiles(mol, isomericSmiles=True)
    mol = Chem.MolFromSmiles(iso_smi)
    rdDepictor.SetPreferCoordGen(prefer_coordgen)
    rdDepictor.Compute2DCoords(mol)
    return mol


def crop_png_bytes(png_bytes: bytes, pad: int = 14) -> bytes:
    """Tightly crop transparent margins around an RDKit RGBA PNG depiction, composited on white for crispness."""
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        left = max(0, bbox[0] - pad)
        top = max(0, bbox[1] - pad)
        right = min(img.width, bbox[2] + pad)
        bottom = min(img.height, bbox[3] + pad)
        img = img.crop((left, top, right, bottom))
    out = io.BytesIO()
    img.save(out, format="PNG", dpi=(600, 600))
    return out.getvalue()


def tighten_svg_viewbox(svg_text: str, pad: float = 10.0) -> str:
    """Compute tight bounding box over all SVG <path> and <ellipse> coordinates so vector insets fill their axes."""
    root = ET.fromstring(svg_text)
    xs: list[float] = []
    ys: list[float] = []
    num_re = re.compile(r"[-+]?\d*\.?\d+")
    for el in root.iter():
        tag = el.tag.split("}")[-1]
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
    svg_text = re.sub(
        r"viewBox=['\"][^'\"]+['\"]",
        f"viewBox='{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}'",
        svg_text,
        count=1,
    )
    svg_text = re.sub(r"width=['\"][^'\"]+['\"]", f"width='{w:.1f}px'", svg_text, count=1)
    svg_text = re.sub(r"height=['\"][^'\"]+['\"]", f"height='{h:.1f}px'", svg_text, count=1)
    return svg_text


def draw_mol(
    mol: Chem.Mol,
    stem: str,
    width: int = 520,
    height: int = 400,
    highlight_atoms: list[int] | None = None,
    highlight_bonds: list[int] | None = None,
    highlight_color: tuple[float, float, float, float] = (0.60, 0.0, 0.0, 0.25),
    bond_line_width: float = 3.2,
    min_font: int = 22,
    max_font: int = 32,
) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hl_atoms = highlight_atoms or []
    hl_bonds = highlight_bonds or []
    atom_cols = {idx: highlight_color for idx in hl_atoms}
    bond_cols = {idx: highlight_color for idx in hl_bonds}
    atom_radii = {idx: 0.38 for idx in hl_atoms}

    # 1. PNG (high-DPI Cairo depiction for standalone inspection and Figure 2 banner)
    d_png = rdMolDraw2D.MolDraw2DCairo(width * 2, height * 2)
    opts = d_png.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = bond_line_width * 2.0
    opts.minFontSize = min_font * 2
    opts.maxFontSize = max_font * 2
    opts.multipleBondOffset = 0.16
    opts.padding = 0.08
    opts.useBWAtomPalette()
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

    # 2. SVG (tightly viewBox-cropped vector paths for 100% vector PDF figure embedding)
    d_svg = rdMolDraw2D.MolDraw2DSVG(width, height)
    sopts = d_svg.drawOptions()
    sopts.clearBackground = False
    sopts.bondLineWidth = bond_line_width
    sopts.minFontSize = min_font
    sopts.maxFontSize = max_font
    sopts.multipleBondOffset = 0.16
    sopts.padding = 0.06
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
    svg_tight = tighten_svg_viewbox(d_svg.GetDrawingText(), pad=8.0)
    (OUT_DIR / f"{stem}.svg").write_text(svg_tight, encoding="utf-8")
    print(f"[depict] Wrote vector {stem}.svg and high-DPI {stem}.png")


def main() -> None:
    # 1. Quillaic acid (wd:Q27108090, stereodefined oleanane triterpenoid aglycone of Quillaja saponaria)
    quillaic_smi = (
        "C[C@]12CC[C@H](O)[C@@](C)(C=O)[C@@H]1CC[C@]1(C)[C@@H]2CC=C2"
        "[C@H]3CC(C)(C)CC[C@]3(C(=O)O)[C@H](O)C[C@]21C"
    )
    draw_mol(clean_mol(quillaic_smi, prefer_coordgen=False), "quillaic_acid", width=560, height=400)

    # 2. Piperine (wd:Q412326, from gallery_piperine_seed.tsv)
    piperine_lines = (RAW_DIR / "gallery_piperine_seed.tsv").read_text(encoding="utf-8").splitlines()[1:]
    piperine_smiles = piperine_lines[0].split("\t")[-1].strip().strip('"')
    draw_mol(clean_mol(piperine_smiles, prefer_coordgen=True), "piperine", width=540, height=300)

    # 3. Amarogentin (wd:Q416779), carnosic acid (wd:Q419559), and subtortin A (wd:Q141671552, JNP 2026)
    amarogentin_smi = (
        "C=C[C@@H]1[C@@H]2CCOC(=O)C2=CO[C@H]1O[C@@H]1O[C@H](CO)"
        "[C@@H](O)[C@H](O)[C@H]1OC(=O)c1c(O)cc(O)cc1-c1cccc(O)c1"
    )
    carnosic_smi = "CC(C)c1cc2c(c(O)c1O)[C@H]1CCC[C@@](C)(C(=O)O)[C@H]1CC2"
    subtortin_smi = (
        r"CC(=O)O[C@@H]1CC[C@]2(C)[C@H]3CC(=O)/C(=C(\C(=O)O)[C@@H](O)"
        r"/C=C/[C@]4(C)C[C@H](O)C(=O)C(C)(C)O4)[C@]3(C)CC[C@H]2C1(C)C"
    )
    draw_mol(clean_mol(amarogentin_smi, prefer_coordgen=True), "amarogentin", width=560, height=440)
    draw_mol(clean_mol(carnosic_smi, prefer_coordgen=True), "carnosic_acid", width=480, height=360)
    draw_mol(clean_mol(subtortin_smi, prefer_coordgen=True), "subtortin_a", width=580, height=400)

    # 4. Hyperelodione D (deprecated 2020 vs. normal 2022 from gallery_hyperelodione_d.tsv)
    hyp_rows: dict[str, str] = {}
    for line in (RAW_DIR / "gallery_hyperelodione_d.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        hyp_rows[parts[0]] = parts[1]

    # Use RDKit's native 2D depictor for the bridged bicyclo[3.3.1]nonane core so the bridgehead -OH groups remain separated
    mol_dep = clean_mol(hyp_rows["deprecated"], prefer_coordgen=False)
    mol_norm = clean_mol(hyp_rows["normal"], prefer_coordgen=False)

    # Align both structures by their shared 35-atom tricyclic-core + C5-geranyl + C3-prenyl scaffold
    core_smarts = "CC(C)=CCCC(C)=CCC12CC=C(C)C3CC4C(C)(C)OC(=C(CC=C(C)C)C1=O)C4(O)C32O"
    core = Chem.MolFromSmarts(core_smarts)
    rdDepictor.GenerateDepictionMatching2DStructure(mol_norm, mol_dep, refPatt=core)

    match_dep = set(mol_dep.GetSubstructMatch(core))
    match_norm = set(mol_norm.GetSubstructMatch(core))
    # Also include the dihydropyran C-2 quaternary carbon in the highlight so the new stereocenter is highlighted
    dhp_c2 = Chem.MolFromSmarts("[C;R;X4]([C])([C])([O;R])[C;R][C;R]([O])")
    for m, mset in ((mol_dep, match_dep), (mol_norm, match_norm)):
        sub = m.GetSubstructMatch(dhp_c2)
        if sub:
            mset.discard(sub[0])

    diff_dep = [a.GetIdx() for a in mol_dep.GetAtoms() if a.GetIdx() not in match_dep]
    diff_norm = [a.GetIdx() for a in mol_norm.GetAtoms() if a.GetIdx() not in match_norm]
    bonds_dep = [
        b.GetIdx()
        for b in mol_dep.GetBonds()
        if b.GetBeginAtomIdx() in diff_dep and b.GetEndAtomIdx() in diff_dep
    ]
    bonds_norm = [
        b.GetIdx()
        for b in mol_norm.GetBonds()
        if b.GetBeginAtomIdx() in diff_norm and b.GetEndAtomIdx() in diff_norm
    ]

    # Official Wikidata Red (#990000) for deprecated and Wikidata Green (#339966) for revised normal rank
    wd_red_rgba = (153 / 255.0, 0.0, 0.0, 0.25)
    wd_green_rgba = (51 / 255.0, 153 / 255.0, 102 / 255.0, 0.28)
    draw_mol(
        mol_dep,
        "hyperelodione_d_deprecated",
        width=680,
        height=560,
        highlight_atoms=diff_dep,
        highlight_bonds=bonds_dep,
        highlight_color=wd_red_rgba,
        bond_line_width=2.8,
        min_font=16,
        max_font=22,
    )
    draw_mol(
        mol_norm,
        "hyperelodione_d_normal",
        width=680,
        height=560,
        highlight_atoms=diff_norm,
        highlight_bonds=bonds_norm,
        highlight_color=wd_green_rgba,
        bond_line_width=2.8,
        min_font=16,
        max_font=22,
    )


if __name__ == "__main__":
    main()
