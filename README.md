# Names Change, Links Remain: Searching Natural Product Occurrences as Open Data in Wikidata

Reproducible source repository for the article submitted to the *Journal of Natural Products* virtual special issue *Informatics Strategies in Natural Products: Tools, Technologies, and Applications*.

The article introduces the LOTUS natural products commons on Wikidata to natural products chemists: how it is searched with the [LOTUS Explorer](https://lotus-initiative.github.io/lotus-explore-rs), what data it holds, how taxonomic and chemical revisions keep links intact, where coverage gaps remain, and how new articles can join the commons. Every metric in the prose, every data-driven table, and every figure is generated directly from the archived datasets in `data/` by the scripts in `scripts/`.

**Ready-to-read outputs committed in this repository:**

- [`manuscript.pdf`](manuscript.pdf) (main article) and [`si/supporting_information.pdf`](si/supporting_information.pdf) (Supporting Information)
- [`si/structure_organism_template.csv`](si/structure_organism_template.csv) (blank 10-column Supporting Information submission template)
- [`si/jnp_example_2027_submission.csv`](si/jnp_example_2027_submission.csv) (worked 12-row curation example from recent *Journal of Natural Products* articles)

## How Everything Fits Together

The workflow splits cleanly into **networked data collection** (optional, queries live APIs and updates snapshots) and **offline deterministic builds** (reproduces all summaries, numbers, figures, checks, and PDFs solely from committed files in `data/` and `bib/`).

```mermaid
flowchart LR
  subgraph LIVE["1. Live Services (Networked Snapshot Targets)"]
    WD["Wikidata via QLever & lotus export"]
    EXT["Crossref, PubChem, ChEMBL, OPSIN, CIR, DECIMER"]
    OTT["Open Tree of Life API"]
  end

  subgraph SNAP["2. Raw Snapshots (data/raw/ & bib/)"]
    RAW_Q["45 SPARQL query TSVs & timings"]
    RAW_E["Service counts & recovery benchmarks"]
    RAW_T["Magnoliaceae Newick subtree"]
    BIB["bib/references.bib & keys.tsv"]
  end

  subgraph OFFLINE["3. Offline Deterministic Pipeline (./mk)"]
    SUM["./mk summarise (DuckDB & RDKit audits)"]
    NUM["./mk numbers (scripts/compute_numbers.py)"]
    STR["./mk structures (RDKit ACS-1996 SVG/PNG)"]
    FIG["./mk figs (showcase.py, figures.py, toc.py)"]
    CHK["./mk check & ./mk test (pytest, ruff, vale, LanguageTool)"]
    PDF["./mk pdf (Quarto + LuaLaTeX + CiTO filter)"]
  end

  subgraph OUT["4. Publication Artifacts"]
    PROC["data/processed/*.tsv & numbers.json"]
    FIGS["figures/*.pdf, *.png & toc/toc.*"]
    DOCS["manuscript.pdf & si/supporting_information.pdf"]
  end

  WD -->|"./mk data"| RAW_Q
  EXT -->|"./mk external & recovery_sample.py"| RAW_E
  EXT -->|"./mk bib (Crossref)"| BIB
  OTT -->|"fetch_ott_tree.py"| RAW_T

  RAW_Q --> SUM
  SUM --> PROC
  RAW_Q --> NUM
  RAW_E --> NUM
  PROC --> NUM
  NUM -->|"numbers.json (n, g, s)"| FIG
  NUM -->|"numbers.json (n, g, s)"| PDF

  STR --> FIGS
  PROC --> FIG
  RAW_Q --> FIG
  RAW_E --> FIG
  RAW_T --> FIG
  FIG --> FIGS

  FIGS --> PDF
  BIB --> PDF
  CHK -.->|"validates prose, metrics & tests"| PDF
  PDF --> DOCS
```

## Where Every Figure and Table Comes From

Every visual and table in the article and Supporting Information traces back to specific archived datasets and scripts:

```mermaid
flowchart LR
  subgraph IN["Archived Inputs"]
    TREE_D["data/processed/tree_*.tsv"]
    CARN["data/raw/24_carnosol_neighborhood.tsv & companion_organisms.tsv & npclassifier_compound_classes.tsv"]
    MAGN["data/raw/23_magnoliaceae_*.tsv, 25_magnoliaceae_*.tsv, ott_magnoliaceae.nwk & audit_stereo_summary.tsv"]
    JNP["data/raw/crossref_jnp_articles_by_year.tsv & export_jnp_refs_by_year.tsv"]
    PROV["data/raw/22_positive_control_audit.tsv, 21_provenance_deprecations.tsv & 19b_cross_kingdom_exemplars.tsv"]
    REC["data/raw/structure_recovery_*.tsv"]
    LOGO["toc/lotus_logo.svg"]
    NUMJ["data/processed/numbers.json & cito_annotations.tsv"]
    SI_CSV["si/jnp_example_2027_submission.csv & 12_nomenclature_split.tsv"]
  end

  subgraph SCRIPTS["Rendering Scripts & Sources"]
    DEP["scripts/depict_structures.py"]
    SHOWCASE["scripts/showcase.py"]
    FIGS["scripts/figures.py"]
    TOCS["scripts/toc.py & svg_logo.py"]
    SI_Q["si/supporting_information.qmd"]
  end

  subgraph ART["Manuscript Figures, TOC & SI Tables"]
    F1["Figure 1 (figures/figure1_tree.*)"]
    F2["Figure 2 (figures/figure2_statement.*)"]
    F3["Figure 3 (figures/figure3_living.*)"]
    F4["Figure 4 (figures/figure4_missing.*)"]
    FS1["Figure S1 (figures/figureS1_provenance.*)"]
    FS23["Figures S2 & S3 (figures/figureS2_recovery.*, figureS3_recovery_control.*)"]
    TOC["TOC Graphic (toc/toc.*)"]
    TABLES["Tables S1 to S4 (in SI PDF)"]
  end

  TREE_D --> SHOWCASE --> F1
  DEP -->|"carnosol"| F2
  CARN --> FIGS --> F2
  DEP -->|"hyperelodione D"| F3
  MAGN --> FIGS --> F3
  JNP --> FIGS --> F4
  NUMJ --> FIGS
  DEP -->|"5-fluorouracil"| FS1
  PROV --> FIGS --> FS1
  REC --> FIGS --> FS23
  DEP -->|"carnosol"| TOC
  LOGO --> TOCS --> TOC
  NUMJ --> SI_Q --> TABLES
  SI_CSV --> SI_Q
```

| Output | Script / Source | Primary Inputs |
|---|---|---|
| **Figure 1** (`figures/figure1_tree.*`) | `scripts/showcase.py` | `data/processed/tree_of_life_clades.tsv`, `tree_kingdom_summary.tsv`, `tree_clade_unique.tsv`, `tree_npclassifier_*.tsv` |
| **Figure 2** (`figures/figure2_statement.*`) | `scripts/figures.py`, `scripts/depict_structures.py` | `data/raw/24_carnosol_neighborhood.tsv`, `data/processed/npclassifier_compound_classes.tsv`, `companion_organisms.tsv`, `carnosol.svg` |
| **Figure 3** (`figures/figure3_living.*`) | `scripts/figures.py`, `scripts/depict_structures.py` | `data/raw/23_magnoliaceae_name_links.tsv`, `25_magnoliaceae_linked_lineages.tsv`, `ott_magnoliaceae.nwk`, `audit_stereo_summary.tsv`, `hyperelodione_d_*.svg` |
| **Figure 4** (`figures/figure4_missing.*`) | `scripts/figures.py` | `data/raw/crossref_jnp_articles_by_year.tsv`, `data/processed/export_jnp_refs_by_year.tsv`, `data/processed/numbers.json` |
| **Figure S1** (`figures/figureS1_provenance.*`) | `scripts/figures.py`, `scripts/depict_structures.py` | `data/raw/22_positive_control_audit.tsv`, `21_provenance_deprecations.tsv`, `19b_cross_kingdom_exemplars.tsv`, `fluorouracil.svg` |
| **Figures S2 & S3** (`figures/figureS2_recovery.*`, `figureS3_recovery_control.*`) | `scripts/figures.py` | `data/raw/structure_recovery_benchmark.tsv`, `data/raw/structure_recovery_sample_benchmark.tsv` |
| **TOC Graphic** (`toc/toc.*`) | `scripts/toc.py`, `scripts/svg_logo.py` | `toc/lotus_logo.svg`, `figures/structures/carnosol.svg` |
| **Tables S1 to S4** (`si/supporting_information.pdf`) | `si/supporting_information.qmd` | `data/processed/numbers.json`, `data/processed/cito_annotations.tsv`, `si/jnp_example_2027_submission.csv` |
| **Embedded metrics (`n`, `g`, `s`)** | `scripts/compute_numbers.py`, `scripts/metrics.py` | All `data/raw/*.tsv` and `data/processed/*.tsv` -> `data/processed/numbers.json` |

## Repository Map

```mermaid
flowchart TD
  ROOT["lotus-manuscript-isnptta/"] --> MS["manuscript.qmd & si/supporting_information.qmd"]
  ROOT --> QUERIES["queries/ (33 manuscript + 12 gallery .ttl)"]
  ROOT --> DATA["data/raw/ & data/processed/"]
  ROOT --> SCRIPTS["scripts/ (Python & DuckDB SQL)"]
  ROOT --> TESTS["tests/ (pytest suite)"]
  ROOT --> BIB["bib/ (dois.txt, manual.bib, references.bib)"]
  ROOT --> FIGS_DIR["figures/ & toc/"]
  ROOT --> EXT["_extensions/ (acs & cito) & styles/ (Vale)"]
```

| Path | Contents |
|---|---|
| `manuscript.qmd` | Manuscript source (ACS `achemso`, journal `jnprdf`) |
| `si/` | Supporting Information source (Tables S1 to S4), the blank 10-column 2027 template (`structure_organism_template.csv`), and the worked 12-row example (`jnp_example_2027_submission.csv`) |
| `queries/manuscript/`, `queries/gallery/` | 45 executable SHACL-annotated SPARQL `.ttl` files targeting the QLever Wikidata endpoint (`https://qlever.dev/api/wikidata`, plus IDSM Sachem similarity lookup in `fetch_sparql.py`) |
| `data/raw/` | Query results, external counts, benchmark tables, query provenance hashes (`_provenance.tsv`), and timing logs (`_gallery_timing.tsv`, `_gallery_similarity.tsv`) |
| `data/processed/` | DuckDB summaries, RDKit audit tables, `numbers.json`, `numbers_summary.tsv`, and extracted CiTO annotations (`cito_annotations.tsv`) |
| `scripts/` | Python and DuckDB SQL scripts orchestrated by `./mk`; shared color semantics live in `scripts/palette.py` |
| `tests/` | pytest suite verifying metrics, bibliography sync, SI tables, benchmark consistency, and prose checks |
| `bib/` | `dois.txt`, `manual.bib`, generated `references.bib`, and `keys.tsv` |
| `figures/`, `toc/` | Rendered PDF/PNG figures, RDKit structure depictions, and TOC graphic |
| `styles/`, `.vale.ini`, `_typos.toml` | Prose-lint rules and domain vocabulary |
| `_extensions/acs/` | Quarto ACS format with vendored `achemso.cls` |
| `_extensions/cito/` | Lua filter resolving `@cito_<property>:Key` citations and writing `cito_annotations.tsv` |

## Setup

1. Install [uv](https://docs.astral.sh/uv/), then create the locked Python 3.13 environment:

   ```bash
   uv sync
   ```

   On Intel macOS the lockfile selects the newest RDKit release that still ships an `x86_64` wheel. Do not bypass `uv.lock`.

2. Install [Quarto](https://quarto.org/) (1.4 or later) and a LaTeX distribution with `lualatex` plus the `achemso`, `booktabs`, `longtable`, `xcolor`, and `luatex85` packages.

3. Install the prose checkers used by `./mk check`:

   ```bash
   brew install vale languagetool typos-cli
   ```

   A missing checker makes `./mk check` fail. To skip a specific tool intentionally, set for example `LOTUS_SKIP_TOOLS=languagetool`.

4. Optional (only needed for `./mk data`): install the `lotus` CLI to re-export all occurrence triplets from Wikidata:

   ```bash
   cargo install --git https://github.com/lotus-initiative/lotus-explore-rs lotus-cli
   ```

## Building (`./mk`)

All workflows run through `./mk` from the repository root:

| Command | What it does | Network |
|---|---|---|
| `./mk` | Runs `check`, then `figs`, then `pdf` | No |
| `./mk check` | Runs Vale, LanguageTool, typos, citation, sentence-length, abstract-length, identifier, and inline-metric checks | No |
| `./mk test` | Runs `ruff check`, `ruff format --check`, and `pytest` | No |
| `./mk numbers` | Recomputes `data/processed/numbers.json` and `numbers_summary.tsv` from `data/` | No |
| `./mk summarise` | Reruns DuckDB summaries and RDKit audits on `data/raw/lotus-export/frozen.csv` and rebuilds `si/jnp_example_2027_submission.csv` | No |
| `./mk structures` | Redraws the 4 RDKit ACS-1996 chemical structure depictions in `figures/structures/` | No |
| `./mk figs` | Recomputes numbers and redraws structures, Figures 1 to 4, Figures S1 to S3, and the TOC graphic | No |
| `./mk pdf` | Renders `manuscript.pdf` and `si/supporting_information.pdf` | No |
| `./mk bib` | Rebuilds `bib/references.bib` and `bib/keys.tsv` from `bib/dois.txt` (Crossref) and `bib/manual.bib` | Yes |
| `./mk external` | Refreshes Crossref, Wikipedia, and PubChem counts and reruns the structure-recovery benchmark | Yes |
| `./mk data` | Reruns all 45 SPARQL queries and the full Wikidata export | Yes |

Offline targets are deterministic: running `./mk numbers`, `./mk summarise`, or `./mk figs` on an unchanged checkout leaves `git status` clean. Network targets query live services and will update snapshots as Wikidata, PubChem, and Crossref evolve.

Set `LOTUS_CONTACT` to a contact email address before running network targets if you want it sent in the `User-Agent` header (Crossref routes requests with a contact address to its faster polite pool).

## Where to Make a Change

Generated files are committed so readers and collaborators can inspect the PDFs without installing Quarto or LaTeX. Edit the source file and regenerate its outputs rather than editing generated artifacts by hand.

| To change | Edit | Generated (do not edit) | Then run |
|---|---|---|---|
| Manuscript text and tables | `manuscript.qmd` | `manuscript.tex`, `manuscript.pdf`, `data/processed/cito_annotations.tsv` | `./mk check && ./mk pdf` |
| Supporting Information | `si/supporting_information.qmd`, `si/structure_organism_template.csv` | `si/supporting_information.pdf`, `si/jnp_example_2027_submission.csv` | `./mk check && ./mk pdf` (`jnp_example_2027_submission.csv` via `./mk summarise`) |
| Computed metrics (`n`, `g`, `s`) | `scripts/compute_numbers.py` | `data/processed/numbers.json`, `data/processed/numbers_summary.tsv` | `./mk numbers && ./mk` |
| Reference with a DOI | `bib/dois.txt` | `bib/references.bib`, `bib/keys.tsv` | `./mk bib && ./mk pdf` |
| Reference without a DOI | `bib/manual.bib` | `bib/references.bib` | `./mk bib && ./mk pdf` |
| Figure 1 | `scripts/showcase.py`, `data/processed/tree_*.tsv` | `figures/figure1_tree.*` | `./mk figs && ./mk pdf` |
| Figures 2 to 4 & S1 to S3 | `scripts/figures.py` | `figures/figure{2..4}_*`, `figures/figureS{1..3}_*` | `./mk figs && ./mk pdf` |
| TOC graphic | `scripts/toc.py`, `scripts/svg_logo.py` | `toc/toc.*` | `./mk figs` |
| Structure depictions | `scripts/depict_structures.py` | `figures/structures/*` | `./mk structures` |
| Color palette | `scripts/palette.py` | none | `./mk figs && ./mk pdf` |
| Wikidata export summaries | `scripts/summarise_export.sql`, `gallery.sql`, `summarise_export.py` | `data/processed/*.tsv` | `./mk summarise && ./mk` |
| Audits (stereo, leakage, titles) | `scripts/audit_export.py` | `data/processed/audit_*.tsv`, `npclassifier_compound_classes.tsv`, `companion_organisms.tsv`, `recovery_sample_first_report.tsv` | `./mk summarise && ./mk` |
| SPARQL queries | `queries/manuscript/*.ttl`, `queries/gallery/*.ttl`, `scripts/fetch_sparql.py` | `data/raw/*.tsv`, `data/raw/gallery_*.tsv` | `./mk data && ./mk` |
| External counts & recovery benchmark | `scripts/fetch_external.py`, `scripts/benchmark_structure_recovery.py` | `data/raw/service_counts.tsv`, `crossref_jnp_articles_by_year.tsv`, `structure_recovery_*.tsv` | `./mk external && ./mk` |
| Open Tree of Life subtree (Fig. 3A) | `scripts/fetch_ott_tree.py` | `data/raw/ott_magnoliaceae.nwk`, `data/raw/ott_magnoliaceae_ids.tsv` | network; run manually |
| Random structure recovery sample (Fig. S3) | `scripts/recovery_sample.py`, `scripts/benchmark_structure_recovery.py --sample` | `data/raw/recovery_sample.tsv`, `data/raw/structure_recovery_sample_*.tsv` | network; run manually |
| `lotus curate` SI example run | `lotus curate si/jnp_example_2027_submission.csv --format tsv` | `data/raw/lotus_curate_si_example.tsv`, `lotus_curate_si_example_meta.tsv` | `./mk numbers && ./mk` |

## Writing and Citation Conventions

- Write **one sentence per line** in `.qmd` files so version control diffs stay clear at sentence granularity.
- **Never hardcode numbers** derived from data. Reference metrics loaded by `scripts/metrics.py` (`n` for manuscript counts, `g` for cross-name gallery lookups such as rosemary, `s` for downstream services), e.g., `` `{python} fmt(n['pairs'])` `` renders as `543,779`. `./mk check` and `pytest` fail if any inline expression references a missing key.
- Annotate every citation with a [CiTO](http://purl.org/spar/cito/) predicate, e.g., `[@cito_citesAsDataSource:Rutz2022]` or `[@cito_usesMethodIn:Bolyen2019; @cito_usesMethodIn:Pluskal2010]`. `./mk check` rejects bare `[@Key]` citations. Citation keys are listed in `bib/keys.tsv`.
- Do not use Unicode em dashes or inline triple-dashes; `./mk check` enforces this across prose, docs, and scripts.
- Refer to computational methods by function ("optical chemical structure recognition", "protein structure prediction") in narrative sections and reserve specific tool names and versions for the Experimental Section.

The initial Wikidata entity links in `manuscript.qmd` were seeded with [moteado](https://github.com/oolonek/moteado) before manual prose and citation refinement:

```bash
moteado --auto-taxa --auto-chemicals --in-place manuscript.qmd --log moteado-review.log
```

Automated name matching can miss or misidentify entities, so review any diff and log carefully before committing.

## Tests and Continuous Integration

`./mk test` runs `ruff` and `pytest` to verify that:

- `data/processed/numbers.json` matches what `scripts/compute_numbers.py` computes from the committed TSVs.
- `si/jnp_example_2027_submission.csv` matches what `scripts/summarise_export.py` builds.
- Structure-recovery summary tables match their per-compound detail tables.
- Every inline `{python}` metric expression in `manuscript.qmd` and `si/supporting_information.qmd` evaluates cleanly.
- Every citation carries a CiTO property, Table S4 matches extracted annotations, and `bib/dois.txt`, `bib/keys.tsv`, `bib/manual.bib`, and `bib/references.bib` stay in 1:1 sync with cited keys.

GitHub Actions (`.github/workflows/check.yml`) runs `./mk test`, verifies zero drift on `./mk numbers`, and runs `./mk check` with Vale, LanguageTool, and `typos` installed. CI does not compile the LaTeX PDFs.

To enable pre-commit hooks locally:

```bash
uvx pre-commit install
```

## Data Provenance and Known Limitations

- **Frozen Wikidata export archival.** `data/raw/lotus-export/frozen.csv` (340 MB, exported 2026-10-29) is gitignored due to size and will be minted alongside this repository and the corresponding `lotus-explore-rs` release on Zenodo upon acceptance. Without `frozen.csv` on disk, `./mk summarise` preserves the committed `data/processed/*.tsv` outputs.
- **Open Tree of Life subtree.** `scripts/fetch_ott_tree.py` queries the Open Tree of Life API directly; it is excluded from `./mk` and was run once on 2026-11-15.
- **TOC logo.** `toc/lotus_logo.svg` is sourced from `lotus-explore-rs` and rendered as vector paths via `scripts/svg_logo.py` (see `toc/README.md`).
- **Random recovery sample.** `scripts/recovery_sample.py` and `scripts/benchmark_structure_recovery.py --sample` query Wikidata and five external resolution services; they are excluded from `./mk` and were run once on 2026-11-15.
- **Hand-read entity labels and service counts.** Compound labels in `data/raw/derep_case_labels.tsv` (used in `compute_numbers.py` and the rosemary dereplication case) were retrieved from the Wikidata API on 2026-11-15. Mastodon and Zenodo counts in `data/raw/service_counts.tsv` were recorded manually on 2026-10-30; `scripts/fetch_external.py` carries them forward without querying those services.
- **Benchmark error accounting.** Across `1,000` queries on the 200-pair random sample (`192` distinct compounds in `data/raw/structure_recovery_sample_benchmark.tsv`), the archived 2026-11-15 run recorded `88` CIR HTTP 500 resolver responses in `cir_error` and scores them as misses (`n = 200`); the updated `scripts/benchmark_structure_recovery.py` now classifies HTTP 500 directly as a non-error miss (`cir_error = 0`), while `114` transport or upstream outages (`111` in DECIMER, `3` in ChEMBL) are excluded from per-tool denominators in Figure S3. The 22-compound 2023 to 2026 table (`data/raw/structure_recovery_benchmark.tsv`) has no per-tool error columns.
- **Tool versions.** `data/raw/structure_recovery_sample_versions.tsv` records ChEMBL 37 (released May 1, 2026); `data/raw/structure_recovery_versions.tsv` records inferred metadata dates, as OPSIN, CIR, PubChem, and the DECIMER microservice do not report version headers.
- **`lotus curate` execution time.** The archived run (`data/raw/lotus_curate_si_example.tsv`, metadata alongside) took roughly 3 minutes for 12 rows due to remote API waits; an earlier run returned transient errors on 3 rows that resolved on retry.

## License

Code, scripts, tests, build files, Lua filters, and SPARQL queries (`scripts/`, `tests/`, `queries/`, `mk`, `_extensions/cito/`) are licensed under the MIT License; manuscript prose, figures, TOC graphic, and documentation (`manuscript.qmd`, `si/`, `figures/`, `toc/`, `README.md`) are licensed under Creative Commons Attribution 4.0 International (`CC-BY-4.0`; see `LICENSE`). Wikidata structured data remain under `CC0-1.0`, and vendored/third-party content retains its original terms.
