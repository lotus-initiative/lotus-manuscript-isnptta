# Figure briefs

Rule for every showcase: one question a natural products chemist actually asks, in plain words. Then the door it was answered through, the catalogue entry that reproduces it, and the answer itself: a count, a time, and one striking finding. Each panel should make a reader think "I need this for my next paper", not "so what".

## Figure 1: From the tree of life to a single stereocentre (gallery, 6 panels)

**Drafted from measured answers** (`scripts/showcase.R`; data in `data/raw/gallery_*`, timings in `data/raw/_gallery_timing.tsv` and `_gallery_similarity.tsv`). Remaining polish: A as a circular tree instead of a heatmap; B and D with 2–3 example structures; C with a thumbnail of a published review table for comparison.

| Panel | Question | Door / catalogue | Final visual | Punchline to look for |
|---|---|---|---|---|
| A, Tree of life | Where in life have alkaloids, terpenoids, polyketides… been reported? | `wd_nps_families` + NPClassifier pathways (export-pubchem-tree) | Circular family-level tree with pathway rings (the LOTUS "magicTree", updated) | Clades rich in one pathway and empty in another; reporting gaps visible as white sectors |
| B, Order | Which plants outside *Quillaja* produce oleanane saponins similar to those of *Q. saponaria* (QS-21 adjuvant family)? | `wd_nps_simillarity_to_classes` (IDSM similarity, federated) | Ranked bar of parent taxa + 3 example structures | Alternative sources for a vaccine-adjuvant scaffold, found in seconds |
| C, Literature | Rebuild a review table: bioactive compounds from actinomycetes, 2014–2019, with taxa and references | `wd_nps_bioactivity_scholarly_subgraph` | Side by side: thumbnail of the published table vs. query result table (row counts) | Weeks of reading reproduced in seconds, and kept up to date |
| D, Chemical space | Which genera contain compounds similar to piperine? | `wd_nps_similarity` adapted (IDSM Sachem) | Top-5 genera with similarity distribution | Pungency chemistry beyond *Piper*; link to SAPID taste work |
| E, Species | Everything reported from rosemary, under both names | LOTUS explorer with nomenclatural links on/off | Two Venn circles: 302 (*R. officinalis*) vs 25 (*S. rosmarinus*) → unified | One switch recovers what a name-only search misses |
| F, Stereocentre | A revised configuration, corrected once | Wikidata edit history + PubChem + Wikipedia module + annotation tool | Before/after structure with the changed stereocentre highlighted; four logos where it propagated | One curation reaches every downstream place, with provenance |

F done: hyperelodione D (Q116482353). Original structure from Qiu et al. 2021 (Bioorg Chem, 10.1016/j.bioorg.2020.104578) is deprecated with reason *structural reassignment* (Q116482192). The revised structure is from Franov et al. 2022 (Angew Chem, 10.1002/anie.202200420). Depictions come from CDK Depict (`figures/structures/`).

## Figure 2: Doors for every reader

**Built from screenshots** (`figures/doors/`, headless Chrome on 2026-10-30; composed in `scripts/showcase.R`). The fact is amarogentin in *Swertia* and *Gentiana*. TODO: (B) PubChem showed a bot check, so capture the Taxonomy section of CID 115149 by hand. (D) Shows the generic 'compounds found in a taxon' entry; consider a catalogue entry that explicitly names *Swertia*. (E) Uses WDQS because QLever was returning 502 at capture time; recapture on QLever if preferred. Original brief: Final: a screenshot strip of five real screens (Wikipedia module on a compound page; PubChem taxonomy section; LOTUS explorer result with a shareable link; one catalogue page with its plain-language question; QLever query), all showing **the same compound–organism fact**, e.g. a *Quassia* quassinoid. Skill needed is shown above each screenshot.

## Figure 3: One curation, everywhere (TikZ in the manuscript)

Hub and spokes: statements in Wikidata at the centre. Coming in: authors' Supporting Information spreadsheet, curators, bots. Going out: PubChem (aligned identifiers, taxonomy trees), Wikipedia modules (en/fr/de/it), Scholia, LOTUS explorer, question catalogue (humans and query-generation systems), annotation tools (TIMA), bulk exports (Zenodo), daily dissemination (Mastodon). **Counts done** (`scripts/service_counts.sh` + PubChem source table, Zenodo community, Mastodon account → `data/raw/service_counts.tsv`; the TikZ is generated from them). Finding: the Wikipedia modules are used on only 2 articles (Amarogentin, en; Quassine, fr). Adopting them in the infoboxes is proposed on the template talk pages, which turns this into a milestone.

## Figure 4: What is known, and what is missing (measured)

`scripts/figures.R` → `figure4_known`. Panels: (A) coverage per group; (B) context, reach, and transmission indicators; (C) occurrences split across names; (D) vernacular-name languages.

## Figure 5: The flow has stopped (measured)

`figure5_flow`. Panels: (A) new pairs by year of first report; (B) share of JNP articles cited in the commons, by year.

## Figure 6: The virtuous circle (TikZ)

## SI: timeline

`figure1_timeline` moves to the Supporting Information. It gives the historical framing, but it doesn't earn a main-text slot.
