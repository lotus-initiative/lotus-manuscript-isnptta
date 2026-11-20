# Review log

Adversarial review rounds for the submission to the *Journal of Natural Products* special issue "Informatics Strategies in Natural Products: Tools, Technologies, and Applications" (deadline 2026-11-30).
Five reviewers per round: NP chemist (R1), open science advocate (R2), cheminformatician (R3), anti-hype skeptic (R4), editor-in-chief (R5).
Each row: reviewer, point, response, change.

## Step 0: fit brief (2026-11-15)

Sources read: the call for papers on ACS Axial and the JNP Author Guidelines (researcher-resources.acs.org, `coden=jnprdf`), plus the ACS TOC/abstract graphic guidelines (February 2024).

**Hard requirements**

| Item | Rule |
|---|---|
| Abstract | 200 words for Articles and Reviews, 100 for Notes and Perspectives; one paragraph: problem, approach, findings, conclusions |
| Length | No limit for Articles; Perspectives at most 9,000 words; Notes are abbreviated and narrower |
| Title | Clear, concise, no jargon or special abbreviations; no "new" or "novel" |
| Sections | Untitled introduction, Results and Discussion, Experimental Section, Acknowledgments, References |
| Software | Make and version of all software with settings; repository with install instructions, environment file, example dataset |
| Databases | Download option on the website or a full download file |
| Data availability | Permanent link (DOI or accession number) |
| AI use | Disclosed in Acknowledgments with when and how; substantial use detailed in Methods; AI tools are not authors |
| TOC graphic | At most 3.25 × 1.75 in; sans serif 6 to 8 pt; original; text limited to labels; not a figure from the paper |
| Submission | Cover letter states the category; up to 4 suggested reviewers; preprints allowed; SI files described with file type |
| Special issue | Reviews and Perspectives need a pre-submission inquiry to eic@jnp.acs.org; Articles and Notes do not |

Not verified: open access licence terms (the guidelines point to the ACS Open Science site).

**Fit**

- Topic: Databases (exploration, data accuracy and consistency, literature curation). Dereplication is touched, not carried. Not an AI paper.
- Type: Article, cut to the discipline of a Note (target about 3,500 words of main text). A Note's 100-word abstract cannot hold a resource audit and a tool; a Perspective would need an inquiry with 15 days left.
- What the draft got wrong for JNP readers at the start: opens with history instead of a chemist's question; three papers in one (audit, tool, policy proposal with an open TODO); the tool has four sentences and no screenshot; two evaluations are circular; "the commons" is never defined; the app landing page needs a click and uses jargon before any search box appears.

## Round 1 (2026-11-15)

Verdicts: R1 major revision, R2 major revision, R3 major revision, R4 major revision, R5 return for revision before review.
Status column: **fixed** (changed in this round), **app** (queued for the app pass of this round, see the end of the section), **author** (needs a decision or fact only the authors have; marked `[TODO]` in the manuscript), **rebutted**.

### R5, editor-in-chief

| # | Point | Response | Change |
|---|---|---|---|
| 1 | Four papers in one | Accepted. It is now an audit of the record with the Explorer as its instrument | Rewritten; body 4,500 to 3,000 words |
| 2 | Policy proposal and draft guideline addendum do not belong in an Article | Accepted | Text S1 and `si/editorial_addendum_proposal.md` deleted; Table 1 removed; "Joining the Commons" reduced to one section that states what a record needs, without a proposal to the Journal |
| 3 | Six TODO placeholders, the harvesting one being the whole proposal | Harvesting TODO removed with the proposal (no commitment is claimed any more). Others remain | **author**: Zenodo DOI, CRediT, competing interests, funding, AI tools |
| 4 | Title is a slogan | Accepted | "Natural Product Occurrences as Open Data in Wikidata: What the Record Holds, Where It Is Thin, and How to Search It" (**author** to confirm) |
| 5 | Abstract lacks approach and findings | Accepted | Rewritten as problem, approach, findings, limits, conclusion; 198 words; gate lowered from 205 to 200 |
| 6 | First paragraph makes nobody care | Accepted, but opens with the rosemary search instead of the coverage drop, per the brief (start from a chemist's question) | de Candolle, four approaches, herbals, PDB all cut |
| 7 | Recovery benchmark circular | Accepted | Bold claim deleted; Figure 4D moved to SI as Figure S3, labelled a control; two sentences in the main text |
| 8 | No NPAtlas or COCONUT coverage | Rebutted in part: it cannot be measured before the deadline without new data. The text now says so and narrows the claim to the record | "This describes the record, not the field" |
| 9 | No version, tag or DOI; curate demo circular | Versions now computed from `uv.lock`; curate described as a check of the tool on rows taken from the record, with its transient errors | Experimental "Software"; tag and DOI are **author** |
| 10 | Figures too small; 2B is code | 2B removed; Figure 4 reduced to two panels | Figure 1 and 3A label size: open for round 2 |
| 11 | TOC reuses Figure 1 and carries the title | Accepted | Open for round 2 |
| 12 | Section names, keywords, ISO dates, undefined "commons" | Accepted | Introduction untitled; Conclusions folded into Results; dates written out; "commons" removed (0 uses); keyword "Supporting Information" removed |
| 12b | CiTO tags will be stripped | Rebutted for now: the annotations live in the source and Table S4, and are an author choice | **author** to decide whether to keep them in the reference list |
| 13 | Unsent email disagrees with the paper and offers editors co-authorship | Accepted | Replaced by the cover letter (later round); flagged to the authors |
| 14 | Genus *Michelia* resolves to a homonym, 0 results | Accepted | **app** |
| 15 | Landing page is a paragraph about SPARQL | Accepted | **app** |

### R1, natural products chemist

| # | Point | Response | Change |
|---|---|---|---|
| 1 | Publication years wrong; the 2002 peak is an artefact | First answer withdrawn (see "Author feedback after round 1"): the check compared record years with the two-digit year in Elsevier DOIs, which in `S…(00)…` identifiers is the year the identifier was assigned, not the year of publication | Figure 4B (pairs by year) and the peak sentence stay cut; the year check, its metrics and its paragraph are removed |
| 2 | No accuracy audit of triplets | Accepted as a limitation; a 200-triplet manual audit cannot be done or invented before the deadline | Stated in abstract and limits; the "42 flags" sentence now reads as how little was checked |
| 3 | Isolation, detection, culture not distinguished; first report missing | Accepted | Stated in abstract and limits; evidence type added to what a record needs |
| 4 | Carnosol is an oxidation artefact | Accepted | Text now says the list reflects oxidation chemistry and work-up as much as chemotaxonomy. **author**: cite the primary literature (reviewer's names were from memory and not verified) |
| 5 | "Skeleton" is the wrong word | Accepted | "constitution" throughout, figure legends included |
| 6 | Hyperelodione D revision not visible in the app; one anecdote | Sentence about the search deleted; text says we did not count revisions | **app**: show rank and deprecation |
| 7 | What is new versus DNP, SciFinder, Reaxys | Accepted in one paragraph; no comparison table, since we measured none of them | Introduction, third paragraph |
| 8 | Proposal lacks rigor (voucher, authority, part) | Proposal withdrawn (R5-2); voucher, part and evidence type named as what a record needs | "Depositing Occurrences with the Article" |
| 9 | Throat-clearing introduction; which *Magnolia* treatment | Introduction cut. Treatment: the text says both views are kept and takes no side | |
| 10 | Duplicate compounds with useless names | Accepted | **app** |
| 11 | Silent name substitution | Accepted | **app** |
| 12 | Unreadable rows, jargon | Accepted | **app** |
| 13 | No way to report a wrong record | Accepted | **app** |
| 14 | Enter key, example chips, curation columns | Accepted | **app** |

### R3, cheminformatician

| # | Point | Response | Change |
|---|---|---|---|
| 1, 2 | "Exact" search is fingerprint identity; stereo ignored | Accepted; the manuscript no longer claims exact structure search | **app** |
| 3 | Similarity undocumented and unranked | Accepted | **app**; manuscript names the service in Experimental |
| 4 | Salts dead-end | Accepted | **app** |
| 5 | Homonym picked silently | Same as R5-14 | **app** |
| 6 | Deprecated occurrences possibly returned unmarked | To verify | **app** |
| 7 | Figure 4D unsupported | Same as R5-7 | Moved to SI; names are stated to be Wikidata labels; per-tool n shown. DECIMER arm kept in the SI with its n; rebutted that deleting it is needed once it is a control |
| 8 | Wilson interval on clustered pilot | Accepted | Interval removed; "8 of 22" with the *Amanita* note |
| 9 | 864 is a sum over species | Accepted | "species–compound pairs" in text and Figure 3A |
| 10 | Carnosol "specificity" | Accepted | Called a share; caveats on small counts, recorded genera and co-reporting; "recovered from the links alone" deleted. Merging the three carnosol items: not done, would change the query; open |
| 11 | Leakage paragraph | Accepted | Deleted |
| 12 | Stereo audit says nothing on racemates; 227,364 against 227,302 | Racemate caveat added. The two counts differ because one counts InChIKeys and one items | Text; the count note is open for round 2 |
| 13 | Coverage denominators count names; 2005 at 248% | Accepted | "species names in Wikidata, synonyms included"; "times more likely" deleted; year artefact explained |
| 14 | `lotus curate` circular | Accepted | Reworded as a tool check with its errors; perturbed rows not added (no new runs this round) |
| 15 | No comparison | Same as R5-8 | |

### R2, open science

| # | Point | Response | Change |
|---|---|---|---|
| 1 | No DOI in Data Availability | Accepted | **author**: mint one Zenodo record (repo tag, app tag, frozen export, NPClassifier file, checksums). TODO rewritten to say exactly that |
| 2 | "Every number is computed" false without the export | Accepted | Sentence now says "from the archived export and query results"; true once item 1 is done |
| 3 | `npclassifier_lotus.tsv` has no producing script | Accepted, cannot be fixed without the authors | **author** TODO in Experimental |
| 4 | "Wikidata content is CC0" too broad; no LICENSE | Accepted | Licence sentence split by source; LICENSE and CITATION for this repo are **author** |
| 5 | No software versions; ChEMBL 37 inferred | Accepted | RDKit, DuckDB, matplotlib and the `lotus` commit computed from `uv.lock` and the run metadata; ChEMBL version claim deleted |
| 6 | Upstream resources uncited; curators anonymous | Partly: Wikidata editors thanked. New references need `./mk bib` (network), not run without the authors | **author** |
| 7 | Sustainability absent | Partly: fallback and archived export stated. Who maintains and on what funding is **author** | Data and Code Availability |
| 8 | Harvesting TODO | Removed with the proposal | |
| 9 | "17 versioned snapshots" hand-read | Accepted | Sentence deleted |
| 10 | README stale; `01_headline.tsv` is an error body | README fixed (title, 46 queries, SI metrics). The error file: open for round 2 | |
| 11 to 16 | App: no tag or DOI, `lotusnprod` URLs, citing a result, rank not shown, CLI metadata, licence footer | Accepted | **app** and **author** (tag, DOI, authors in CITATION.cff) |

### R4, anti-hype

| # | Point | Response | Change |
|---|---|---|---|
| 1, 2 | AI disclosure inaccurate and understated | Accepted. The disclosure is an author statement, so it stays a TODO, but it now says what the commit histories show and sits in the Experimental Section plus Acknowledgments, as ACS asks | "Use of Language Models"; **author** to confirm, including the translations |
| 3 | "Grounding examples" claim untested | Accepted | Deleted |
| 4 | "shows each query it runs" not strictly true | Accepted | "displays the query of each completed search" |
| 5 | "commons" undefined | Accepted | Defined once as "the record"; 0 uses of "commons" |
| 6, 7, 8 | Ornament, metaphors, PDB generalisation | Accepted | All cut |
| 9 | "long known to phytochemists"; "on the day it appears" | Accepted | Both deleted |
| 10 to 15 | FAQ contradicts UI; 25 s against 30 s; hype on landing; wording; translations; agent extras | Accepted | **app** |

### Cut this round

Introduction history (four paragraphs), PDB analogy, uniqueness paragraph, Figure 2B, Figure 4B, Figure 4D (to SI), leakage paragraph, Table 1, Text S1, Conclusions section, Zenodo and Mastodon counts, ChEMBL version, 46 uses of "commons".

### Gates

`./mk test` 21 passed. `./mk check` passed. `./mk numbers` and `./mk figs` reproduce the committed outputs.

## Author feedback after round 1 (2026-11-16)

| Point | Response | Change |
|---|---|---|
| Title, abstract and introduction read too terse; the earlier phrasing was smoother | Accepted. The opening keeps the rosemary search first, and regains de Candolle, the four approaches of Allard 2018, the herbals and their margins, and "the record has not stood still", each in one or two sentences | Title "Names Change, Links Remain: Searching Natural Product Occurrences as Open Data in Wikidata" (**author** to confirm; R5 called the first half a slogan in round 1); abstract 199 words; introduction five paragraphs |
| The finding on unreliable publication years is incorrect | Accepted. 6,710 of the 9,381 "mismatches" were `S…(00)…` identifiers assigned in 2000 to older articles whose record year is plausible | `export_year_check.tsv`, four metrics, the SQL, the third limit and the abstract clause removed |
| Figure 2 is better than before | Kept | None |
| Stay positive; "is thin" reads negative | Accepted, without hiding a number | "Where the Record Can Grow", "What the Record Does Not Yet Tell"; gaps phrased as what remains to be done; closing paragraph reworded |

Gates: `./mk test` 21 passed, `./mk check` passed, `./mk numbers` and `./mk figs` reproduce the committed outputs, PDFs rebuilt.

### App pass of round 1 (branch `jnp-review` of lotus-explore-rs, not pushed)

Non-test Rust code shrank (+288, −406 lines); tests and docs grew. Gates passed: check, tests, clippy native and wasm, machete, metadata, refquiem. No mutation testing.

| Commit | Answers | Change |
|---|---|---|
| `d9a0d53` | R5-15, R4 hype on landing | `/` is the search form; the welcome page and its strings in four locales are deleted; one plain subtitle |
| `eaffcff` | R1-14 | Example chips: carnosol by name, InChIKey and SMILES; *Salvia rosmarinus*, *Magnolia officinalis*, *Streptomyces*; one DOI |
| `44a5b1b` | found while testing the DOI chip | A search by reference alone returned the whole graph; it now requires an occurrence |
| `8b47ea6` | R4-10 to 15 | FAQ says what leaves the browser, what limits a search and what LOTUS is; two false entries deleted; literal backticks removed; limit hints under the number gate |
| `7e1b92b` | R5-14, R3-5 | Of taxa sharing a name, the one with recorded compounds is used; *Michelia* now returns results |
| `f71cf20` | R1-11 | The result header names the searched taxon and says that linked names are included |
| `506a101` | R3-1, 2, 3 | Labels say what "exact" and similarity compare; behaviour unchanged |
| `033e02b` | R2-12 | URLs point at `lotus-initiative` |

Still open after the pass: rank and deprecation not shown (R1-6, R3-6), duplicate compound rows (R1-10), noisy rows (R1-12), report a wrong record (R1-13), salts (R3-4), similarity score column, tag and DOI (**author**), a native read of the French, German and Italian texts (**author**).

## Author feedback, second note (2026-11-16)

| Point | Response | Change |
|---|---|---|
| Still colder than the earlier version; "the record" makes it a catalogue | Accepted. The earlier introduction is restored almost verbatim after the rosemary opening, and "commons" returns, defined once (this reverses R4-5 of round 1 by author decision) | Introduction; section titles "Searching the Commons", "A Commons Across the Tree of Life", "Where the Commons Can Grow", "Joining the Commons" |
| Limits as stated are unwanted: most compounds were isolated and fully characterized; evidence level was never collected | Accepted. The limits section is gone. The 5-fluorouracil and paclitaxel examples sit with the open flags; the level of evidence is a proposed addition captured when the article is written | "Joining the Commons"; abstract. The sentence that most compounds were isolated and fully characterized is an **author** statement, not computed |

Round 2 reviews were started and stopped by the usage limit before any report; none is logged.
Gates: `./mk test` 21 passed, `./mk check` passed, abstract 200 words, PDFs rebuilt.

## Round 2 (2026-11-19)

Verdicts before Round 2 edits: R1 major revision, R2 minor/major revision, R3 major revision, R4 major revision, R5 major revision.

| Reviewer | Point | Response | Change |
|---|---|---|---|
| R1, R2, R4 | `"commonsed structure"` find-and-replace artifact (`manuscript.qmd`, `si/supporting_information.qmd`) | Accepted | Fixed all occurrences to `"recorded structure"`; added `check_find_replace_artifacts` in `scripts/check_language.py` |
| R1, R2 | Carnosic acid oxidation citations (`[TODO]` line 166), rosmadial 1983 source, paclitaxel endophyte citations | Accepted | Verified Crossref DOIs and cited `Nakatani1983`, `Wenkert1965`, `Schwarz1992`, `Masuda2001`, `Stierle1993`, `Heinig2013` |
| R1, R4 | Prose-vs-Figure 2C (`alpha-pinene` not plotted) & Figure 2B (*Rosmarinus* bar clarity & Figure 2A arrow gap) | Accepted | Aligned prose to `(±)-3-carene` alongside `α-pinene`; labeled *Rosmarinus* `(former)` and explained pre-reclassification statements; anchored `stated in` arrow to dot and repositioned `rank: normal` |
| R1 | Hyperelodione D disconnected dot highlight, `-OH` proximity, ACS italic locants | Accepted | Removed `mset.discard` in `depict_structures.py` for continuous C5 Crimson/Navy highlights; tuned `-OH` geometry; applied ACS italic locants (`*O*-`, `(*Z*)-`) in Figures 2C and S2 and Table S2 |
| R1, R2 | Table S1 & SI template missing `evidence` column | Accepted | Added `evidence` (`isolated`, `detected`, `culture`, `semisynthesis`) to Table S1, `si/structure_organism_template.tsv`, and `si/jnp_example_2027_submission.tsv`; noted `lotus curate` tolerates extra template columns; added `status = revised` guard in `lotus-explore-rs` |
| R2 | Similarity score sorting claim, deprecated `p:P703` filtering, salt/mixture handling, statement UUID display | Accepted | Fixed in `../lotus-explore-rs`: filtered `wikibase:DeprecatedRank`, preserved SMILES case & Molfile header lines in cache keys, allowed numbered NP names + sentence-case name lookup, added `LookupNotice::SaltOrMixture`, localized `Statement · Report` cell label; documented accurate behavior |
| R2 | `227,364` vs `227,302` stereo count reconciliation & `27` unparsed causes | Accepted | Added `audit_smiles_keys.tsv` (`77` multi-IK QIDs / `79` extra slots, `16` multi-QID IKs / `17` extra items; `24` empty + `3` invalid SMILES) and reported in *Audits* |
| R3 | Citation hygiene, CiTO predicate semantics, software/resource citations, repo stale drafts | Accepted | Fixed CiTO predicates (`Franov2022`, `Carroll2020`, `Gaudry2024`, `Rutz2019`); added verified software/DB refs (`Raasveldt2019`, `Hunter2007`, `Hinchliff2015`, `Hendricks2020`, `Zdrazil2024`, `Chandrasekhar2023`, `Kratochvil2018`, `Rajan2023decimer`, `LandrumRDKit`, `NCICIR`); standardized ACS CASSI journals; pruned unused entries from `bib/references.bib`; removed stale `email_to_editor.md`, `PROPOSAL.md`, `.licenses/`, unused `gallery_*.tsv`; fixed `lotus-explore-rs` JSON-LD / CodeMeta / CITATION / `llms.txt` |
| R4, R5 | Table S2 `7` vs `6` articles, LLM disclosure accuracy against git history, SI figure order, ISO dates | Accepted | Computed `n['si_articles'] = 6`; replaced ISO dates with written-out dates; added provenance query range & per-tool recovery outage counts; updated LLM `[TODO]` to record all assistants across both repos; renumbered SI figures `S1_provenance`, `S2_recovery`, `S3_recovery_control`; updated `.suppinfo` & `cover_letter.md` |
| R5 | Figure 1 font size/ring overlap/scoped center total, Figure 3C colorblind safety & `101%` rounding, Fig S1 italic `(sponge)` & S3 `0%` clipping, original `3.25 × 1.75 in` TOC graphic | Accepted | Redesigned `scripts/toc.py` (`975 × 525 px`, carnosol + LOTUS + taxonomic link + DOI card); fixed Fig 1 clade fonts (`6.0 pt`), halos, neutral inner swatch, scoped pair count; switched Fig 3C to Paul Tol Navy/Amber/Crimson + 1-decimal `%`; fixed Fig S1 `(sponge)` & Fig S3 `xlim(-4, 112)` |
| R5, Visual PDF | LuaLaTeX dropped literal `α` and prime `′`, `NCICIR` corporate-author period missing, carnosol TOC `=O` tight spacing, SI Fig S3 caption spilled 1 line onto page 4 and widowed Table S3 heading | Accepted | Switched `α` and `′` to math mode (`$\alpha$-pinene`, `$^\prime$` in Table S2); added period to `NCICIR` author; raised carnosol lactone `o_carb` y-coordinate in `depict_structures.py`; set Fig S2/S3 `width=49%` and moved `\newpage` before Table S3 (clean 5-page SI, byte-deterministic outputs verified) |

Open **author** items kept as `[TODO]`: NPClassifier provenance script/archive, complete AI model & FR/DE/IT translation confirmation, Zenodo DOI + repo license, CRediT roles, competing financial interests, funding confirmation, cover letter date/preprint/reviewers.

## Round 3 (2026-11-20)

Verdicts before Round 3 edits: R1 Minor/Major Revision (weighted Minor), R2 Minor Revision, R3 Major Revision, R4 Minor Revision, R5 Major Revision.

| Reviewer | Point | Response | Change |
|---|---|---|---|
| R1, R5 | Carnosol wedging/tucked geometry (`depict_structures.py`), hyperelodione D `-OH` overlap & vertex polka dots, unused structure depictions & `timeline.tsv` | Accepted | Rewrote `_build_carnosol_mol()` with bridged-abietane 2D layout (`C5-H` dash, `C10->C20` & `C7->O21` wedges, `PJSUUKDQSA-N` round-trip); placed hyperelodione D `-OH` groups cleanly and enabled `continuousHighlight = True` with opaque pastel fills; pruned unused structures (`git rm`) and orphan `data/raw/timeline.tsv` |
| R1, R3, R4, R5 | Superscript citations preceding punctuation (`achemso`/`natmove`), split Figure 1–4 captions across pages, title-page affiliation spacing, End Matter section ordering | Accepted | Added `\AddToHook{begindocument/end}{\let\citep\cite}` and `ACKNOWLEDGMENTS` heading; wrapped Figures 1–4 in atomic Quarto `#fig-...` blocks (`width=85%` on Fig 1); fixed `_extensions/acs/_affiliation.tex` spacing; reordered End Matter (`Experimental Section` including `Data and Code Availability`, `ASSOCIATED CONTENT`, `Author Information` with ORCIDs + CRediT + Notes, `ACKNOWLEDGMENTS`, `REFERENCES`, `TOC Graphic`) |
| R2 | `status = revised` unguarded in Web UI & `lotus curate --offline`, `±` rejected in `could_be_a_compound_name`, missing `StructureSearch` stage, missing statement fallback URL, broad cache hit leaking across taxon searches | Accepted | Fixed in `../lotus-explore-rs`: added `REVISED_ROW_NOTE` & `is_revised_row`/`revised_row_statement` guards in `lotus-curation`, `lotus-cli`, and Web UI (with EN/FR/DE/IT translations); allowed `±` in `lotus-model`; added `QueryStage::StructureSearch`; added `#P703` compound fallback link; excluded `wdt:P171*` from `seeded_broad` cache reuse; expanded mutation-killing tests |
| R2 | `cutoff 1.0` exact SMILES search accuracy, `d429a36` pre-release label, `lotus-sparql-examples` link, Table S2 10-column TSV parity | Accepted | Clarified exact ID lookup vs IDSM Sachem `cutoff 1.0` matching in prose; added `lotus-sparql-examples` link; expanded `build_si_2027_example()` & `si/jnp_example_2027_submission.tsv` to all 10 template columns (`tests/test_sparql_examples.py`) |
| R2, R4 | CIR HTTP-500 survivorship bias in Figure S3 (`112` vs `200`, `+36.9 pp` bias), random-set result omission in prose, sampling phrasing & ChEMBL provenance | Accepted | Treated CIR HTTP 500 as a miss (`n = 200`, `47.0%`, matching the 22-compound set) in `benchmark_structure_recovery.py`, `compute_numbers.py`, and Figure S3; quantified `184/200` (`92%`) alongside `8/22` (`36.4%`) in Results; documented `88` CIR HTTP 500 misses vs `114` DECIMER/ChEMBL transport outages |
| R3, R5 | PubChem `lotus_npclassifier_tree.json` & split license, strict JSON-LD `dct` context, dead W3C URL, missing 15 eLife authors in `CITATION.cff`, `docs/CITATION.md` URL, `api-catalog.json`, BIB/crossref NAR 2025 dates, DuckDB title, CASSI journals, diacritics, access dates, upstream BibTeX sync | Accepted | Updated `lotus-explore-rs` metadata & docs (`lotus_npclassifier_tree.json`, `jsonld_context()`, `repostatus.org/#active`, 15 eLife authors in `CITATION.cff`, `qlever.dev/api/wikidata`, `docs/CITATION.md` in `HOST_BEARING_SOURCES`); updated `Poynton2024`, `Chandrasekhar2024`, `Kim2024` to 2025 NAR dates + `YEAR_OVERRIDES`, fixed `Raasveldt2019`/`Schwarz1992`/`Peroni2012`/diacritics/access dates, pruned uncited entries from `dois.txt`/`keys.tsv`/`manual.bib`, moved `Willighagen2024` to `manual.bib`, added `test_bibliography_files_in_sync` |
| R1, R4, R5 | Strict first-citation order (`Figure 2A`, `Figure 3A`, Tables S1–S4), `863` shown Magnolia pairs & omitted `*M. mutabilis*` metric, orthogonal `evidence` (`cell_culture`), Figure 1/2/3/4/S1–S3 typography & TOC `stated in` arrow, `S1`..`SN` SI page numbers, centered Fig S2/S3, Cover Letter & `README.md` sync | Accepted | Removed premature `Figure 2A`; moved *Magnolia* to open `Names and Structures Change`; renumbered Tables S1–S4 sequentially; computed `mag_shown_pairs` (`863`) and `mag_omitted_compounds` (`1`); updated Fig S1/S2/S3, SI pagination/layout, Cover Letter (EiC + full Guest Editor names + 4-row reviewer template), and `README.md` |

Open **author** items kept as `[TODO]`: NPClassifier provenance script/archive, complete AI model & FR/DE/IT translation confirmation, Zenodo DOI + repo license, CRediT roles, competing financial interests, funding confirmation, cover letter date/preprint/reviewers.

## Round 4 (2026-11-20)

Verdicts before Round 4 edits: R1 Minor Revision, R2 Minor Revision, R3 Minor Revision, R4 Minor Revision, R5 Minor Revision.

| Reviewer | Point | Response | Change |
|---|---|---|---|
| R1 | Carnosol lactone `C=O` close clearance to `C8–C9`, unintended plain-bond `C7–H` injected by default `prepareMolsBeforeDrawing=True`, stubby left tertiary `-OH` wedge on hyperelodione D | Accepted | Widened `width_b` and adjusted `C20=O` in `_build_carnosol_mol()`, disabled `prepareMolsBeforeDrawing` in `draw_mol_acs1996()`, and increased left `-OH` `scale_len` to `0.78` on hyperelodione D (all InChIKey round-trips verified) |
| R2 | `status = revised` emitting `CREATE` dependency blocks in online `lotus curate`, `--explain` ignoring bare compound QIDs, `rdf`/`--offline` doc parity in `docs/cli.md` | Accepted | Guarded `dependency_blocks` in `crates/lotus-curation/src/knowledge.rs`, seeded bare compound QIDs in `crates/lotus-cli/src/main.rs --explain`, restored `rdf` and `status = revised` offline docs in `docs/cli.md` and `curate.rs`, and added unit/CLI regression tests |
| R2, R4 | Explorer UI link to `lotus-sparql-examples`, IDSM Sachem connectivity/cutoff wording, `d429a36` pre-release commit feature mismatch, conditional-probability wording on Fig 2C, relocated *Magnolia* transition & caption scope | Accepted | Clarified `lotus-sparql-examples` as a companion catalog; aligned IDSM Sachem exact (cutoff 1.0), substructure (no cutoff), and similarity wording across Results and Software; clarified `d429a36` vs release branch features; reworded Fig 2C companions by shared-organism share; anchored *Magnolia* opening and Fig 3A caption |
| R2, R4 | Structure recovery contrast (`92.0%` vs `36.4%`, established vs recent, name or drawing), undefined `CIR` acronym, archived `cir_error` binary flag wording | Accepted | Added `smp_any_e_1dec`, aligned contrast and 1-decimal precision, defined `(CIR)`, and matched archived `cir_error` phrasing across `manuscript.qmd`, SI Fig S3, and `compute_numbers.py` |
| R3 | Live `index.html` JSON-LD missing `dct` context binding, `@graph` + root sibling `mainEntity` in `lotus search --format jsonld`, 15 eLife authors missing from `codemeta.json` | Accepted | Added `dct` binding & `datePublished` to `index.html` and updated Nginx/CSP hash; moved `MolecularEntity` nodes inside `@graph` in `output.rs`; emitted 15 eLife authors in `lotus_paper()` & `codemeta.json`; added regression tests |
| R3, R4, R5 | ACS 10-author `; et al.` truncation, `@misc` access dates before year/URL (`Nagoya2010`, `LandrumRDKit`, `NCICIR`, `Rutz2026lotus`), `@inproceedings` locations (`Bast2017`, `Raasveldt2019`), `Zdrazil2024` Spanish compound surname, manual `.bib` whitespace sync | Accepted | Added `\setkeys{acs}{etalmode=truncate,maxauthors=10}`, moved access dates into `note`, added `address = {New York, NY}`, fixed `{M{\'e}ndez Lopez}, David`, and synced multi-line entries in `bib/references.bib` |
| R4, R5 | `Figure S1B` cited before `S1A`, 5-FU misclassified in `.suppinfo`, SI Contents alignment & page numbers, `AUTHOR INFORMATION` casing + clickable links + affiliation consistency, narrow `Funding.` TODO vs personal thanks, flat upload filenames, git-history LLM precision & `README.md` fixes | Accepted | Reordered paragraph to `S1A -> S1B -> S1C`, harmonized `.suppinfo` & SI Contents with page numbers `S2`–`S7`, uppercased `AUTHOR INFORMATION` with `\url`/`\href` and matched title-page affiliations, split personal-thanks TODO from `Funding.`, dropped `si/` prefixes in ACS metadata, fixed LLM disclosure and `README.md` notes |

Open **author** items kept as `[TODO]`: NPClassifier provenance script/archive, complete AI model & FR/DE/IT translation confirmation, Zenodo DOI + repo license harmonization, ACS SI URL/DOI at publication, CRediT roles, competing financial interests, funding confirmation + named acknowledgments, cover letter date/preprint/reviewers.

## Round 5 (2026-11-20)

Verdicts from Round 5 Final Proof: R1 Accept (0 defects), R2 Accept (0 defects), R5 Accept (3 pre-upload cleanups), R3 Minor Revision (4 pipeline/doc fixes), R4 Minor Revision (7 prose/accuracy/metric fixes). `lotus-explore-rs` (`1c17c6d`) and all figures, TOC graphic, and chemical depictions achieved unanimous zero defects.

| Reviewer | Point | Response | Change |
|---|---|---|---|
| R3 | `./mk bib` dropping `address={New York, NY}` on `Bast2017`; single-space formatting drift on `Ozga2026`/`Jagora2026`/`OtogoNNang2023` in `bib/manual.bib` | Accepted | Added `ADDRESS_OVERRIDES` and `apply_address_override()` in `scripts/dois2bib.py`, aligned `bib/manual.bib` with `bib/references.bib`, and added regression tests in `tests/test_manuscript.py` |
| R3, R4 | LLM `[TODO]` conflating Git commit trailers (`Claude`) with Git author metadata (`opencode` in `lotus-explore-rs`); three stale pipeline notes in `README.md` | Accepted | Separated `Co-Authored-By` trailers from `opencode` author metadata in `manuscript.qmd` and updated `README.md` target/script documentation |
| R4 | Sachem similarity cutoff inclusivity (`at or above`), Fig 2C `"highest share"` antecedent, misplaced `"in public databases"` modifier on clean structure drawings, `d429a36` `"release branch"` wording, hardcoded `12-row` and `+2` counts | Accepted | Updated prose in `manuscript.qmd` and captions in `si/supporting_information.qmd` (`{python} n['si_rows']`-row in `.suppinfo`, `{n['uncaught_retracted_stmts']}` in Fig S1B), clarified `"at or above a chosen cutoff"` and `"subsequent pre-release commits"` |
| R1, R4, R5 | Table S2 `lotus curate` `"preserves"` vs tolerates/ignores extra columns; standalone SI `(CIR)` definition; Table S1 ambiregnal note; SI cover-page affiliations matching Title Page; Table S4 path clarity; `cover_letter.md` SI file-type wording | Accepted | Updated `si/supporting_information.qmd` (full numbered cover affiliations + clickable email, `(CIR)`, `(and ambiregnal)`, `"tolerates (ignores)"`, Table S4 archive wording) and harmonized `cover_letter.md` SI phrasing |

Open **author** items kept as `[TODO]`: NPClassifier provenance script/archive, complete AI model & FR/DE/IT translation confirmation, Zenodo DOI + repo license harmonization, ACS SI URL/DOI at publication, CRediT roles, competing financial interests, funding confirmation + named acknowledgments, cover letter date/preprint/reviewers.

## Targeted Revision: 2022 Positioning & Figure 1 Tree-Count Audit (2026-11-20)

| Item | Finding / Goal | Change |
|---|---|---|
| 2022 vs. 2026 positioning (`manuscript.qmd`, `cover_letter.md`, `email_to_editor.md`) | Clarify that this article is not a new bulk data release ("LOTUS v2"), but delivers the practical tooling and workflow fulfilling the 2022 *eLife* paper's promises for the broader natural products community | Reframed `Abstract` (188 rendered words, 1 paragraph), `Introduction` closing, `Searching the Commons` opening, `Joining the Commons` opening/closing, `cover_letter.md`, and `email_to_editor.md` around lowering the barrier to **access**, **curate**, and **publish** structure–organism occurrences without writing SPARQL; preserved rosemary opening, de Candolle 1813, Allard et al. 2018, herbals/margins, and all four empirical audits |
| Figure 1 counting units & coverage (`scripts/summarise_export.py`, `scripts/compute_numbers.py`, `tests/test_numbers.py`, `data/processed/tree_kingdom_summary.tsv`) | Outer ring counts distinct Wikidata compound items (`COUNT(DISTINCT compound_qid)`: `189,187` / `227,302` = `83.2%`, vs. `127,026` / `151,929` 14-char planar connectivities, `83.6%`), sharing compounds across clades (per-clade sum `236,944`); center and kingdom labels omitted unassigned taxa (`8,461` taxa / `100,416` pairs = `18.5%`) | Added deterministic kingdom partition `data/processed/tree_kingdom_summary.tsv`, computed `tree_compounds` (`189,187`), `tree_compounds_pct` (`83.2%`), `tree_connectivities` (`127,026`), `tree_connectivities_pct` (`83.6%`), and per-kingdom `total_taxa` metrics in `compute_numbers.py` (`test_tree_kingdom_summary_partition` added); kept 96 curated clades intact |
| Figure 1 visual scale & labels (`scripts/showcase.py`, `manuscript.qmd`) | `1/10` squeeze above `5,000` with no `10,000` tick compressed `10,000+` clades; inner kingdom labels omitted global kingdom denominators | Relaxed outer-ring compression from `1/10` (`SQUEEZE = 10`) to `1/4` (`SQUEEZE = 4`) above `CAP = 5,000` (`r_comp0 = 0.91`, `r_comp1 = 1.35`) with ticks at `1,000`, `2,500`, `5,000`, `10,000`, `20,000`, and `25,000`; labeled kingdoms `plotted / total` (`Plants 21,507 / 28,259`, `Fungi 2,934 / 3,992`, `Animals 2,464 / 2,637`, `Bacteria & Archaea 1,296 / 1,607`, `Algae & Protists 847 / 945`); updated center circle (`96 clades`, `189,187 / 227,302 compounds (83.2%)`, `443,363 / 543,779 pairs (81.5%)`), ring legend, and Figure 1 caption verbatim |

Gates after edits: `./mk numbers` (`370` n, `34` g, `7` s metrics), `./mk figs` (byte-deterministic across `data/processed/`, `figures/`, and `toc/`), `./mk test` (`28 passed`, `ruff check` + `ruff format --check` clean), `./mk check` (`0` Vale, `0` Typos, `0` LanguageTool alerts, abstract `188` words <= `200`, `0` em dashes/triple-dashes, `56/56` cited keys), `./mk pdf` + `./mk preview` clean, visual inspection of `figures/figure1_tree.png`, `manuscript.pdf`, and `manuscript_editor_preview.pdf` clean, and `git merge-tree --write-tree main jnp-review` clean.



