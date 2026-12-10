# Data deposit: survey of functional food databases (JNH-26-0046, revisions 1 and 2)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25033249.svg)](https://doi.org/10.5281/zenodo.25033249)

Survey records behind the review "Towards AI-driven precision nutrition: a comprehensive review of functional food databases and their applications" (Gim M, Mo Y, Choi D, Park D; Journal of Nutrition and Health, manuscript JNH-26-0046, under review), archived on Zenodo at https://doi.org/10.5281/zenodo.25033249. Our own files only; third-party database exports are not included (each card records where and when they were obtained).

- `cards/submitted_2026-11/` the 43 reconciled cards of the submitted survey (JSON + Markdown with per-field provenance)
- `cards/revised/` the revised card of every resource (JSON), the Markdown cards of the resources added at revision, and
  `CHANGES_at_revision.tsv` (every field changed between the two sets, with the reason)
- `cards/survey_rev.tsv` the revised set as one sheet
- `forms/` the two annotators' completed forms (`inspector_01.json`, `inspector_02.json`), the form template, counting rules
- `agreement/` per-field agreement (`S4_agreement.tsv`, named after its table number at revision 1, Supplementary Table S5 at revision 2; the script and the stored counts)
- `probes/` every HTTP probe of 5 to 9 November and 30 November 2026 (TSV, one file per pass), target lists, Internet Archive,
  certificate and name-resolution checks, `probe.py`, `browser_checklist.md` (the protocol of the manual check), and the
  checks of 10 December 2026 of the eleven addresses that had failed the probes: `browser_check_2026-12-10.tsv` (browser,
  university campus network), `browser_check_2026-12-10_mobile.tsv` (browser, mobile data, a network outside the university)
  and `probe_2026-12-10.tsv` (scripted pass from the university network, targets in `targets_2026-12-10.tsv`); only
  NutriGenomeDB loaded, over plain HTTP, and FIDEO's ontology file, unreachable on 30 November, loaded again
- `search/literature_2026-10-10/` the sweep scripts, the 150 queries with hit counts (`S1_queries.tsv`, Supplementary Table S2 at revision 2), the raw record lists
  (titles, identifiers, years), the candidate map and the flow numbers (`flow.json`)
- `search/registries_2026-11-30/` the re3data, NAR Database Collection and Database Commons screens and the resources suggested to us at revision
- `scores/` the eight-criterion score of every resource and the cell coding of Figure 3 (the schema-coverage heatmap, Supplementary Figure S1 at revision 1)
- `references/` the reference-list verification report and the field-by-field changes
- `scripts/` the counting and table-generation scripts (`numbers.py`, `heatmap.py`, `make_tables_rev.py` with its spelling module
  `american.py`, `build_cards_rev.py`, `stats.py`), run with `python3 -I` as shown below

## Reproducing the figures quoted in the article

The scripts keep the folder layout they were written for, so copy the cards into it first. Tested on 9 December 2026
(Python 3.12.9, matplotlib 3.10); every output equalled the file used for the manuscript.

    mkdir -p run/survey run/manuscript run/supplement run/work run/figures run/tex run/agreement
    cp -r cards/revised run/survey/cards_rev
    cp -r cards/submitted_2026-11 run/survey/cards
    python3 -I scripts/numbers.py run/survey run/manuscript run/supplement run/work
    python3 -I scripts/heatmap.py run/survey run/figures run/work
    python3 -I scripts/make_tables_rev.py cards/revised run/tex --out-tsv run/survey_rev.tsv
    python3 -I agreement/t1_agreement.py cards/submitted_2026-11 forms run/agreement

`run/manuscript/numbers.tex` holds every count quoted in the text as a LaTeX macro and `run/supplement/S1_sensitivity.tex` is
Supplementary Table S1. `run/figures/fig3_heatmap.pdf` is Figure 3, and `run/work/scores_rev.tsv` and `heatmap_rev.tsv` equal
the files in `scores/`. `run/tex/` holds Tables 1 and 2 of the article and `run/survey_rev.tsv` equals `cards/survey_rev.tsv`.
`run/agreement/S4_agreement.tsv` equals the file in `agreement/` (Supplementary Table S5). `scripts/build_cards_rev.py`
documents the recodings applied at revision 1; its inputs were the cards as first inspected, and
`cards/revised/CHANGES_at_revision.tsv` logs every change it made. `probes/browser_checklist.md` explains how to re-run a
probe pass with `probes/probe.py`.

## Personal data and local paths

The two annotators appear as inspector 01 and inspector 02; the name in the first form was replaced by that label. Their
free-text notes are in Korean. Where a card quotes a measurement made on a local copy of a database export, the path is
written `<local>/...`; the exports are not part of the deposit. The maintainer's e-mail address was removed from the client
strings of the search scripts.

## License and citation

Released under the Creative Commons Attribution 4.0 International license (`LICENSE`). Every release of this repository
is archived on Zenodo. The DOI 10.5281/zenodo.25033249 (https://doi.org/10.5281/zenodo.25033249) covers all versions and
resolves to the latest one, and the second revision of the manuscript cites it. Release v1.0.0 of 10 December 2026 is archived
as https://doi.org/10.5281/zenodo.25033250 (Zenodo record 25033250). Release v1.0.1 of the same day added the record of a
browser check from the university network (https://doi.org/10.5281/zenodo.25037721, Zenodo record 25037721). Release v1.0.2,
also of 10 December 2026, adds the browser check from a mobile network and the scripted pass of that day and is the deposit
as resubmitted with the second revision on 15 December 2026, archived as https://doi.org/10.5281/zenodo.25040019 (Zenodo record
25040019). Please cite the article named above and this deposit
(`CITATION.cff`, and `.zenodo.json` carries the metadata that Zenodo reads at each release).
