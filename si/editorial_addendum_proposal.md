# Text S1: Draft Addendum to the Author Guidelines

## Source organisms in the Supporting Information spreadsheet

The spreadsheet of numbered compounds required from January 2027 should also give, for each compound, the scientific name of the source organism and whether the compound is new, known or revised.
Known compounds isolated or identified in the study should be listed as well.
For a microorganism isolated from a host, the host should be given in a separate column.
A voucher or culture collection number and the organ or culture condition are recommended.
The spreadsheet should be a CSV or TSV file with the headers below, published as the first Supporting Information file under a CC0 waiver or terms that allow unrestricted reuse of its content.

| Column | Status | Content |
|---|---|---|
| `compound_number` | Required from 2027 | Compound number as in the article |
| `name` | Required from 2027 | Trivial or systematic name |
| `smiles` | Required from 2027 | Isomeric SMILES with all assigned stereocenters |
| `organism` | Proposed | Scientific name of the source organism |
| `status` | Proposed | `new`, `known` or `revised` |
| `host` | Recommended | Host of an isolated microorganism, as a scientific name |
| `voucher_or_strain` | Recommended | Herbarium voucher or culture collection number (e.g., DSM 1234) |
| `part` | Recommended | Organ, tissue or culture condition |
| `doi` | Added at publication | Article DOI, added by the Journal |

Authors can check the spreadsheet before submission with the free LOTUS Explorer (<https://lotus-initiative.github.io/lotus-explore-rs>) or the `lotus curate` command.
Where access and benefit-sharing or traditional knowledge terms apply, authors may generalize the organism or organ or leave it blank; harvesters read an empty cell as withheld, not unknown.
