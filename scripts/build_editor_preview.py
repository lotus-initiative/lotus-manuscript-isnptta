"""Build watermarked pre-submission editor-preview PDFs without altering clean submission files."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MANUSCRIPT_WATERMARK = r"""
\usepackage{eso-pic}
\usepackage{tikz}
\AddToShipoutPictureFG{%
  \begin{tikzpicture}[remember picture, overlay]
    \node[rotate=38, scale=2.15, text=black, opacity=0.11, font=\sffamily\bfseries, align=center]
      at (current page.center) {%
        DRAFT VERSION $\cdot$ FOR EDITORS ONLY\\[0.18em]
        {\scriptsize (Unpurified Crude Extract $\cdot$ Stereocenters Still Settling $\cdot$ Not Final Submission)}%
      };
    \node[anchor=north, yshift=-0.32cm, text=red!70!black, opacity=0.80, font=\ttfamily\scriptsize\bfseries]
      at (current page.north) {%
        [ DRAFT VERSION FOR EDITORS ONLY $\cdot$ CRUDE EXTRACT PREVIEW (NOT YET THE FINAL SUBMISSION) ]%
      };
    \node[anchor=south, yshift=0.32cm, text=red!70!black, opacity=0.80, font=\ttfamily\scriptsize\bfseries]
      at (current page.south) {%
        [ PRE-SUBMISSION DRAFT FOR JNP EDITORIAL DISCUSSION $\cdot$ DO NOT CITE OR DISTRIBUTE ]%
      };
  \end{tikzpicture}%
}
""".strip("\n")

SI_WATERMARK = r"""
\usepackage{eso-pic}
\usepackage{tikz}
\AddToShipoutPictureFG{%
  \begin{tikzpicture}[remember picture, overlay]
    \node[rotate=38, scale=2.15, text=black, opacity=0.11, font=\sffamily\bfseries, align=center]
      at (current page.center) {%
        DRAFT SI $\cdot$ FOR EDITORS ONLY\\[0.18em]
        {\footnotesize (Unpurified Crude Extract $\cdot$ Stereocenters Still Settling $\cdot$ Not Final SI)}%
      };
    \node[anchor=north, yshift=-0.32cm, text=red!70!black, opacity=0.80, font=\ttfamily\scriptsize\bfseries]
      at (current page.north) {%
        [ DRAFT SUPPORTING INFORMATION FOR EDITORS ONLY $\cdot$ CRUDE EXTRACT PREVIEW (NOT FINAL) ]%
      };
    \node[anchor=south, yshift=0.32cm, text=red!70!black, opacity=0.80, font=\ttfamily\scriptsize\bfseries]
      at (current page.south) {%
        [ PRE-SUBMISSION DRAFT FOR JNP EDITORIAL DISCUSSION $\cdot$ DO NOT CITE OR DISTRIBUTE ]%
      };
  \end{tikzpicture}%
}
""".strip("\n")


def inject_watermark(qmd_text: str, watermark_latex: str, *, disable_keep_tex: bool = False) -> str:
    """Insert a foreground LaTeX watermark block into the YAML include-in-header text scalar."""
    parts = qmd_text.split("\n---\n", 1)
    if len(parts) != 2 or not parts[0].startswith("---\n"):
        raise ValueError("Expected YAML frontmatter delimited by '---'")
    frontmatter, body = parts
    if disable_keep_tex:
        frontmatter = re.sub(r"^(\s*keep-tex:\s*)true(\s*)$", r"\1false\2", frontmatter, flags=re.MULTILINE)

    lines = frontmatter.splitlines()
    text_idx = None
    child_indent = ""
    for i, line in enumerate(lines):
        if re.match(r"^\s*text:\s*\|\s*$", line):
            text_idx = i
            break
    if text_idx is None:
        raise ValueError("Could not find 'text: |' under include-in-header in frontmatter")

    insert_at = text_idx + 1
    while insert_at < len(lines):
        candidate = lines[insert_at]
        if candidate.strip() == "":
            insert_at += 1
            continue
        if not child_indent:
            child_indent = candidate[: len(candidate) - len(candidate.lstrip())]
        if candidate.startswith(child_indent):
            insert_at += 1
            continue
        break

    if not child_indent:
        base = lines[text_idx]
        child_indent = " " * (len(base) - len(base.lstrip()) + 2)

    indented = [f"{child_indent}{line}" if line else "" for line in watermark_latex.splitlines()]
    updated_lines = lines[:insert_at] + indented + lines[insert_at:]
    return "\n".join(updated_lines) + "\n---\n" + body


def _cleanup_paths(paths: list[Path]) -> None:
    for path in paths:
        if path.exists():
            path.unlink()


def _render_preview(
    source_qmd: Path,
    target_pdf: Path,
    fmt: str,
    watermark_latex: str,
    *,
    disable_keep_tex: bool = False,
) -> None:
    stem = f"_{source_qmd.stem}_preview"
    tmp_qmd = source_qmd.with_name(f"{stem}.qmd")
    rendered_pdf = source_qmd.with_name(f"{stem}.pdf")
    tmp_text = inject_watermark(
        source_qmd.read_text(encoding="utf-8"),
        watermark_latex,
        disable_keep_tex=disable_keep_tex,
    )
    tmp_qmd.write_text(tmp_text, encoding="utf-8")

    env = os.environ.copy()
    scripts_dir = str(ROOT / "scripts")
    existing_pp = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{scripts_dir}{os.pathsep}{existing_pp}" if existing_pp else scripts_dir
    venv_python = ROOT / ".venv" / "bin" / "python"
    if venv_python.exists():
        env.setdefault("QUARTO_PYTHON", str(venv_python))

    cleanup_candidates = [
        tmp_qmd,
        rendered_pdf,
        source_qmd.with_name(f"{stem}.tex"),
        source_qmd.with_name(f"{stem}.aux"),
        source_qmd.with_name(f"{stem}.log"),
        source_qmd.with_name(f"{stem}.out"),
        source_qmd.with_name(f"{stem}.bbl"),
        source_qmd.with_name(f"{stem}.blg"),
        source_qmd.with_name(f"{stem}.fls"),
        source_qmd.with_name(f"{stem}.fdb_latexmk"),
        source_qmd.with_name(f"{stem}.quarto_ipynb"),
        source_qmd.with_name(f"acs-{stem}.bib"),
    ]
    try:
        cmd = ["quarto", "render", str(tmp_qmd.relative_to(ROOT)), "--to", fmt, "--execute-daemon-restart"]
        subprocess.run(cmd, cwd=ROOT, env=env, check=True)
        if not rendered_pdf.exists():
            raise FileNotFoundError(f"Expected Quarto output {rendered_pdf}")
        rendered_pdf.replace(target_pdf)
        print(f"[preview] Wrote {target_pdf.relative_to(ROOT)}")
    finally:
        _cleanup_paths(cleanup_candidates)


def main() -> int:
    _render_preview(
        ROOT / "manuscript.qmd",
        ROOT / "manuscript_editor_preview.pdf",
        "acs-pdf",
        MANUSCRIPT_WATERMARK,
        disable_keep_tex=True,
    )
    _render_preview(
        ROOT / "si" / "supporting_information.qmd",
        ROOT / "si" / "supporting_information_editor_preview.pdf",
        "pdf",
        SI_WATERMARK,
        disable_keep_tex=False,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
