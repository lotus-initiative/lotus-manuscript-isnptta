# JNP special issue: article proposals

> **Superseded (2026-10-29):** the chosen direction is the Perspective in `manuscript.qmd` (see README.md). This file is kept for the inventory of unpublished work.

*Informatics Strategies in Natural Products: Tools, Technologies, and Applications*
Guest editors: Walker, Kim, Terlouw, Wang; AE Linington.
**Deadline: 2026-11-30** (call page, status open). Rolling publication; the virtual collection follows in spring 2027.

## 1. What the call asks for

- **Topics that fit you directly:**
  - *Databases*: creation, exploration, accuracy and consistency, literature curation.
  - *New discovery modalities*: AI-assisted NP research, foundation models and LLMs.
  - *Spectroscopy*: dereplication.
- **Trends the editors stress:** AI/ML, LLMs and agents, multi-omics, dereplication.
  - Mingxun Wang (GNPS/MassIVE) is a guest editor, so tools that are open, reusable and interoperable will be well received.
- **Article types:**
  - Article and Note can be submitted directly.
  - Review and Perspective need a **presubmission inquiry** to eic@jnp.acs.org. That costs time with a 30-day runway.
- **Requirements:**
  - Standard JNP data and code availability, with data in open repositories. Plan Zenodo DOIs for software and data snapshots.
  - Abstract of at most 200 words for an Article, 100 for a Note. *This comes from a secondary source; check it against the JNP author guidelines.*
  - A table-of-contents graphic is mandatory.
- **LaTeX:** the ACS `achemso` class, `\documentclass[journal=jnprdf,manuscript=article]{achemso}`, or `manuscript=note`, with the `achemso` bibliography style.
  - The ACS LaTeX page returned 403 to my fetch, so confirm the details in the Publishing Center.

## 2. Inventory: what is new and unpublished

| Asset | Novelty | Maturity | Own work? |
|---|---|---|---|
| **lotus-explore-rs** | Rust/WASM explorer of LOTUS on Wikidata via QLever (WDQS fallback). One core serves web, CLI, API, desktop and agents. Taxon search with nomenclatural closure. Query/result SHA-256 hashes. Bioschemas JSON-LD per result set. Curation round-trip via QuickStatements. WebMCP, `llms.txt` and agent catalogs. Bulk export and Zenodo archiving | About 86k lines of Rust, about 1,600 tests, mutation testing, Lighthouse 100 on desktop. Deployed. No DOI yet | Yes |
| lotus-sparql-examples | 85 SHACL-annotated queries, 35 of them on NPs | Maintained | Yes |
| wd-labels-to-iupac | Of 1,341,787 Wikidata chemical labels, 874,916 parse with OPSIN and 838,633 (62.5%) match the InChIKey | Dataset on Zenodo (10.5281/zenodo.17378415); no paper | Yes |
| lotus-daily | Mastodon bot that re-checks posted occurrences for later edits, i.e. public curation feedback | Running; little data (22 logged posts) | Yes |
| EthnoBotaPhyWR | Ethnobotany × phytochemistry × phylogeny (Orchidaceae: 3,055 compounds, 419 uses) | Nearly released; Zenodo DOI still a TODO | Yes |
| marimo Bayesian chemotaxonomic profiler | Scaffold–taxon enrichment with phylogenetic effective sample size, credible intervals and ROPE | Prototype, **not validated** | Yes |
| **tima 2.x** | Many changes since 2019: LOTUS default, ISDB with 1M compounds, adduct graph consensus, Leiden networks, mzTab-M, C similarity code | Mature. A benchmark pipeline exists, but **no metric values are committed**. The EIMA empirical-Bayes idea is a note only | Yes (Zamboni group context) |
| smartclass | SMARTS classes curated in Wikidata | No validation | Yes |
| bop, quack, omni, mmc-rt, lipidoracle | First-principles MS simulation and related tools | Days old | **Nicola Zamboni's**, not yours. Excluded |

## 3. Options, ranked

### A. Article (recommended): LOTUS as an agent-ready, reproducible knowledge service

**Working titles:**
- *"LOTUS Explorer: Reproducible, Agent-Ready Access to the Wikidata Natural Products Knowledge Graph"*
- *"From Structure–Organism Pairs to Answers: Four Years of LOTUS on Wikidata"*

**Why this one:**
- It hits two topics in the call at once: databases (exploration, accuracy, curation) and AI-assisted NP research.
- It is almost entirely built already, and the docs already hold measured numbers.
- It answers the shortcomings the eLife paper itself listed: a heavy pipeline, homonyms, curation that is not yet public, and plans for a website and interfaces.
- Continuity: eLife 2022 → JNP 2026, the first peer-reviewed description of what LOTUS became.

**What makes it a full Article rather than a software note.** Add two small, quantitative studies that can be done in a month:
1. **The state of LOTUS in Wikidata, 2022 vs 2026.** Count occurrence-backed compounds, taxa, references and statements. Measure the share added after the eLife import, and editors and bots over time (edit history or dumps). Run quality audits: the OPSIN label-to-structure result, retracted references, and stereo-incomplete InChIKeys. The audits cover the "data accuracy and consistency" topic.
   - Caveat: the explorer projection counts **2,502,164 compounds**, which includes compounds with no occurrence. Report occurrence-backed counts separately.
2. **An agent evaluation (the trendy part).**
   - Take a fixed set of about 50–100 NP questions, drawn from lotus-sparql-examples and the MetaboLinkAI competency questions.
   - Answer each with an LLM alone, an LLM with web search, and an LLM driving the explorer through WebMCP or the CLI.
   - Score correctness, fabricated occurrences or references, and reproducibility: does the answer carry a query hash?
   - Expected message: tools ground answers in citable evidence, and bare LLMs invent structure–organism pairs. This is a timely result for JNP readers, not only engineering.

**Smaller results to include:**
- **Nomenclature closure recovers missed occurrences.**
  - *Salvia rosmarinus* (31) plus *Rosmarinus officinalis* (595) give 626 rows unified.
  - *Houpoea officinalis* returns 0 hits without the basionym switch.
  - Generalize this across all LOTUS taxa: what share of taxa gain compounds through synonym or basionym links? That turns it into a figure.
- SPARQL engineering: precomputed `VALUES` closure takes 4.9 s against 9.7 s for Gentianales with an identical result. The interleaved variant drops 79 compounds. The QLever "429 = timeout" finding.
- Zero-cost static hosting. Short note on sustainability.

### B. Note (optional second paper, cheap): auditing chemical names in Wikidata

- *"How Many Wikidata Compound Labels Are Their Own Structure?"*: the OPSIN round-trip at 62.5%, with error classes (salts, stereo, trivial names, tautomers) and the effect on name-based NP lookup.
- Uses only a dataset you already have; fits "data accuracy and consistency"; a Note's 100-word abstract.
- **Trade-off:** it competes with A for the same result. Prefer folding it into A unless you want two papers in the collection.

### C. Article: TIMA 2, taxonomically informed annotation seven years on

- Strong and mature, and Mingxun Wang would care. But:
  - the benchmark metrics are not computed and committed yet;
  - 2.13.0.9000 changes results, so you would have to freeze and re-run;
  - the EIMA empirical-Bayes idea is still a design note.
- **In one month that is risky.** Better for a regular JNP or Anal. Chem. submission in 2027, co-written with Zamboni.

### D. Perspective: "Natural products knowledge for machines"

- Theme: why NP data must be agent-ready (provenance, identity, uncertainty, absence data). This reuses the conclusion of your thesis.
- **Drawback:** it needs a presubmission inquiry, and it is weaker than A, which *demonstrates* the same thesis. A's "Conclusions and Perspectives" section can carry this message.

**Recommendation: A, optionally with B folded in.** Keep C for 2027.

## 4. Proposed outline for A (JNP style)

*Abstract (≤200 words) · TOC graphic: one query, many surfaces (browser / CLI / agent), same hash.*

1. **Introduction**
   - The structure–organism pair.
   - LOTUS 2022 and its move to Wikidata.
   - Access barriers: SPARQL skills, WDQS limits, the 2025 split of the scholarly graph, and synonyms.
   - FAIR data and the rise of LLM agents.
   - Aims.
2. **Results and Discussion.** Opens with a roadmap paragraph, as in LOTUS.
   1. *LOTUS in 2026*: growth, contributors, quality audits. **Figure 1**: growth over time with an audit panel.
   2. *One core, many surfaces*: the architecture. **Figure 2**: crates → web/WASM, CLI, API, desktop, WebMCP; QLever → WDQS fallback; IDSM structure search.
   3. *Finding what you mean*:
      - identity resolution (QID, InChIKey, name, SMILES or Molfile) before choosing exact, substructure or similarity search;
      - taxon nomenclatural closure. **Figure 3**: example and generalization across all taxa.
   4. *Reproducible by construction*: URL state, query and result hashes, JSON-LD, exports (CSV, JSON, TTL, SPARQL), `lotus archive` to Zenodo. **Table 1**: each feature mapped to the FAIR principle it serves.
   5. *Closing the curation loop*: TSV to QuickStatements, shareable curation sessions, lotus-daily edit tracking.
   6. *Agents as users*: WebMCP, `llms.txt`, and the evaluation. **Figure 4**: accuracy and fabrication rates by setup. **Table 2**: example questions.
   7. *Use cases*:
      - Gentianales chemotaxonomy;
      - an ethnobotany overlay with EthnoBotaPhyWR (Orchidaceae);
      - export of a taxon-scoped library for taxonomically informed annotation with TIMA.
      - **Figure 5**: a "magicTree"-style taxonomy with chemical-class bars, as in the earlier papers.
   8. *Performance and sustainability*: bundle size, Lighthouse, SPARQL variants, endpoint politeness, hosting cost.
3. **Conclusions and Perspectives**, including "Shortcomings and Challenges": dependence on QLever and Wikidata, a vandalism and quality model, WebMCP still being a draft standard, stereochemistry.
4. **Experimental Section**: software stack and versions, endpoints with dates, query snapshots, evaluation protocol, statistics.
5. **Data and Code Availability**: GitHub plus frozen Zenodo DOIs, as in the LOTUS "Code Freezing" section. Data on Zenodo, figures CC0.
6. **Supporting Information**: full question set and answers, all SPARQL queries, extended benchmarks, CLI reference.

## 5. Manuscript repository architecture (this folder)

The thesis and LOTUS papers used Manubot, but ACS wants LaTeX or Word. My suggestion is the ztscan approach (Quarto → `keep-tex`), using an ACS/achemso format. **Check whether the `quarto-journals/acs` template is current;** if not, use a thin custom format around `achemso`.

```
isnptta/
├── manuscript.qmd          # achemso, journal=jnprdf, manuscript=article; one sentence per line
├── si.qmd                  # Supporting Information → separate PDF
├── _quarto.yml / _extensions/acs/
├── references.bib          # generated from a DOI list (keep the Manubot cite-by-identifier habit)
├── refs/dois.txt
├── queries/*.rq            # every number and figure comes from a SPARQL file; its hash is printed in the caption or SI
├── data/                   # dated snapshots (gitignored if large) → Zenodo
├── scripts/                # `lotus` CLI + R/Python figure scripts (renv or uv lock)
├── eval/                   # agent benchmark: questions.yaml, runners, scored results
├── figures/  toc/          # TOC graphic 3.25 × 1.75 in
├── mk                      # one entry point (rusti-graben style): ./mk data | figs | pdf | ci
└── .github/workflows/      # build PDF + SI on push; spellcheck
```

Before submission:
- give lotus-explore-rs its own Zenodo DOI and `CITATION.cff` entry;
- release EthnoBotaPhyWR, which still has a DOI TODO.

## 6. Timeline (about 4.5 weeks)

| Week | Work |
|---|---|
| Oct 30 – Nov 5 | Freeze explorer v0.2 and mint its DOI. Write the growth and audit queries; take the data snapshot. Scaffold the repository. |
| Nov 6 – 12 | Agent evaluation: question set, runners, scoring. Generalize nomenclature closure. |
| Nov 13 – 19 | Figures 1–5, Results text, Supporting Information. |
| Nov 20 – 26 | Introduction, Conclusions, abstract, TOC graphic. Co-author round. |
| Nov 27 – 30 | Final checks; submit. |

## 7. Open decisions for you

- **Authors:**
  - LOTUS core team (Allard, Bisson, Nothias, Probst, Wolfender, Willighagen?);
  - Zamboni, since you are in his group;
  - James Hare / Wikidata community?
- **Agent evaluation:** in scope (Article) or not (closer to a Note)? Which models? Keep the cost and reproducibility statement in mind.
- **Fold B into A, or submit it as a separate Note?**
- **Simple Analytics** was added on 2026-10-29. If it stays, mention it in a privacy statement.
