# Reference-list check, 2026-11-30

The check covered consistent journal abbreviations, volume and pages for every entry, a clean ref 3,
and every DOI and preprint identifier. Everything below was done against the read-only inputs
`manuscript/references.bib` (152 entries, `python3 -I` parse with `bibtools.py`; `grep -c '^@'` gives 151
because one entry header is indented), `manuscript/0_abstract.bbl` (112 `\bibitem` lines by
`grep -c '^\\bibitem'`; the `.blg` line says 111 entries) and `manuscript/jnh.bst`. Nothing outside
`work/references/` and `work/downloads/references/` was written.

## Deliverables (all in `revision1/work/references/`)

| file | what |
|---|---|
| `references.bib` | corrected copy, 152 entries, same order and keys, 71 field edits, parses and compiles (`buildcheck/0_abstract.bbl`, bibtex exit 0, no warnings) |
| `diff.txt` | `diff -u manuscript/references.bib work/references/references.bib` (495 lines) |
| `changes.tsv` | 71 rows: key, field, old, new, evidence. Every field that differs between the two files is logged (checked programmatically, 0 unlogged; author fields identical in all 152 entries) |
| `journal_map.tsv` | 59 journal rows: bib value, Crossref container title, ISSNs, NLM UID, MedlineTA, lookup source, entries |
| `new_refs.bib` | 33 verified new entries plus commented candidate lists and 1 commented unverified entry; compiles with `jnh.bst` (`buildcheck/newrefs/t.bbl`) |
| `new_refs_check.tsv` | per-candidate verdict, DOI, journal, NLM source, year source, registry title, PubMed cross-check |
| `crossref_check.tsv` | per-entry comparison with the registry record (title verdict, fields, dates, ISSNs) |
| `search_hits.tsv` | top-3 Crossref hits for the 22 entries without a DOI |
| `pubmed_check.tsv` | PubMed volume, issue, pages, pubdate, epubdate, ELocationID and MedlineTA (`source`) for 84 of 119 DOIs |
| `fetch_log.tsv` | registry, HTTP status, search status, URL status and arXiv id per entry |
| scripts | `bibtools.py` (brace-aware parser with in-place editing), `fetch.py`, `compare.py`, `nlm.py`, `pubmed.py`, `apply.py`, `newrefs.py`; stdout logs `*_stdout.txt` |
| raw responses | `work/downloads/references/{crossref,datacite,search,web,nlm,pubmed,europepmc,newrefs}/` |

Network: `urllib`/`curl`, client string `ffdb-review/1.0`, no mailto, 0.3 s between Crossref/DataCite calls,
0.34 s between NCBI calls, no browser spoofing, no login. Fetch pass 2026-11-30 13:23-13:26 KST
(`fetch_stdout.txt` last line), NLM 13:27-13:33, PubMed 13:34, Europe PMC 13:40, OUP landing page 13:42,
new references 13:45-13:58 (file mtimes).

## Counts

| what | n | source |
|---|---|---|
| entries in references.bib | 152 (95 article, 28 misc, 25 inproceedings, 4 template types) | `bibtools.parse` |
| entries with a `doi` field | 130 | same |
| DOIs resolved in a registry | 130 of 130 (115 Crossref, 14 DataCite for `10.48550`, 1 Crossref for the medRxiv `10.64898` DOI); 0 failures | `fetch_log.tsv` |
| arXiv ids held only in `note` resolved in DataCite | 5 of 5 (liu2019roberta, clark2020electra, touvron2023llama2, jiang2023mistral, openai2023gpt4) | `fetch_log.tsv` |
| arXiv ids in notes checked against the DOI suffix | 19, 0 mismatches | `fetch_log.tsv` column `arxiv_note` |
| title comparison (normalized) | 134 exact, 0 close, 0 mismatches | `compare.py` output, `crossref_check.tsv` |
| entries without DOI searched in Crossref (rows=3) | 22; 3 exact title plus first-author matches among the cited entries, 1 among the template examples | `search_hits.tsv` |
| PubMed cross-check | 84 of 119 DOIs found; agrees with the corrected bib on volume, issue and pages everywhere except the issue label of jensen2015nutrichem (PubMed "Database issue", bib and Crossref "D1", kept) | `pubmed_check.tsv` |
| journals looked up in the NLM Catalog | 59 of 59 found (54 by ISSN, 3 by title abbreviation, 1 by title, 1 bib-name fallback); all 59 have a MedlineTA; the `isoabbreviation` field is empty in every record | `journal_map.tsv`, `nlm_stdout.txt` |
| PubMed `source` vs the NLM map | 0 disagreements over the 84 PubMed-indexed articles | `pubmed.py` comparison printed in session |
| journal fields changed | 39 of 95 `@article` entries | `changes.tsv` |
| fields filled (empty to value) | 11: volume 4, number 4, pages 3 | `changes.tsv` |
| early-access ids replaced by issue data | 3 (db_tbc2health, db_exposomeexplorer20, db_dianatdbv2) | `changes.tsv` |
| duplicated article numbers collapsed (`x--x` to `x`) | 3 (db_phenolexplorer30, hou2026, yang2025) | `changes.tsv` |
| bogus `number = {0}` removed | 1 (db_phenolexplorer30) | `changes.tsv` |
| years moved to the issue year | 4 (wishart2022 2022 to 2023, db_mbpdb 2023 to 2024, db_tbc2health 2016 to 2017, db_exposomeexplorer20 2019 to 2020) | `changes.tsv` |
| DOIs added | 8 (3 from the Crossref search, 5 arXiv DOIs from DataCite) | `changes.tsv` |
| other | 1 note (lain2025codietcorpus), 1 title (gao2025 HTML tags) | `changes.tsv` |
| websites checked (status only) | 6 cited web entries: 5 answer 200 (chiang2023vicuna and openai2022chatgpt redirect), FooDB `https://foodb.ca/` answers 403 (bot protection, recorded as such); all 6 carry a `cited YYYY-MM-DD` note. Template example hooper1999 URL does not answer | `downloads/references/web/*.txt` |
| new references verified | 33 written live (26 Crossref articles, 2 DataCite arXiv, 5 DataCite datasets, 1 EUR-Lex web entry minus overlap, see list); 1 commented out | `new_refs_check.tsv` |

## Refs 3, 13, 16, 46 before and after (rendered by `jnh.bst`)

3, db_phenolexplorer30
- before: `Database 2013; 2013(0): bat070-bat070.`
- after: `Database (Oxford) 2013; 2013: bat070.` Evidence: Crossref page `bat070-bat070`, issue `0` (registry artifact); PubMed PMID 24103452 pages `bat070`, pii `bat070`; NLM UID 101517697 MedlineTA `Database (Oxford)`.

13, db_tbc2health
- before: `Brief Bioinform 2016; bbw055.`
- after: `Brief Bioinform 2017; 18(5): 830-836.` Evidence: Crossref holds only the advance-access id (page `bbw055`, no volume, issued 2016-07-06); PubMed PMID 27387194 volume 18, issue 5, pages 830-836, pubdate 2017 Sep 1; Europe PMC agrees.

16, db_dianatdbv2
- before: `ACS Omega 2025; acsomega.5c09685.`
- after: `ACS Omega 2025; 10(48): 59782-59791.` Evidence: Crossref has only the article-number placeholder `acsomega.5c09685` (issued 2025-11-24, no volume); PubMed PMID 41502620 volume 10, issue 48, pages 59782-59791, pubdate 2025 Dec 9; Europe PMC agrees. Year 2025 unchanged (online and issue both 2025).

46, db_exposomeexplorer20
- before: `Nucleic Acids Research 2019; gkz1009.`
- after: `Nucleic Acids Res 2020; 48(D1): D908-D912.` Evidence: Crossref holds only article-number `gkz1009` (issued 2019-11-14); PubMed PMID 31724701 volume 48, issue D1, pages D908-D912, pubdate 2020 Jan 8; Europe PMC agrees; MedlineTA `Nucleic Acids Res` from ISSN 1362-4962.

## Other changes worth knowing (all in `changes.tsv`)

- lain2025codietcorpus: the Sci Data paper is published (Crossref 10.1038/s41597-026-08594-1, issued 2026-11-12, 34 authors, first author Lain, exact title). `doi` added. Crossref, PubMed and Europe PMC hold no volume or article number yet, so the stale note `In press. Preprint: bioRxiv, doi:10.1101/2025.09.04.673740` was replaced by `doi:10.1038/s41597-026-08594-1`, which `jnh.bst` prints as the locator (`Sci Data 2026. doi:10.1038/s41597-026-08594-1.`). Revisit before submission for `volume = {13}` and the article number.
- choi2024cookingsense: ELRA registered a DOI for LREC-COLING 2024, 10.63317/4p4geitad7ci (exact title, first author Choi, pages 3983-3996 agree). Added.
- rahimah2026functional: 10.1016/j.jff.2026.107240 (exact title, first author Rahimah, volume 139 and pages 107240 agree). Added; journal to `J Funct Foods`.
- ryu2018: pages `E4304--E4311` from PubMed PMID 29666228 (Crossref has none).
- huang2026dfi: now in an issue, J Chem Inf Model 2026;66(22):14792-14801 (Crossref and PubMed PMID 43070951).
- ni2017: `pages = {bax044}` is the ONE INFERRED VALUE in the file. Crossref has no page, PubMed PMID 29220436 and Europe PMC give no page, the OUP landing page answered 403 (`downloads/references/web/oup_bax044.html`). The inference rests on the five other Database (Oxford) articles in this file (bat070, baad075, baz097, baad049, baz121), all of which have a Crossref page equal to the DOI suffix. Remove it if the authors prefer strict registry evidence.
- gao2025 (not cited at present): title held literal `<i>HealthGenie</i> :` copied from Crossref; tags removed. This is the only edit outside the strict brief.
- The five arXiv preprints cited without a `doi` field received their DataCite DOI (`10.48550/arXiv.<id>`), each record fetched and the title matched exactly. `jnh.bst` does not print DOIs, so the rendering is unchanged.
- Years: the rule applied was "Crossref shows an online year and a later print year and the bib has the online year". wishart2022 (NAR 51(D1) is the 2023 Database issue) and db_mbpdb (Crit Rev Food Sci Nutr 64(31) is 2024). For the two early-access entries the issue year comes from PubMed. Keys were NOT renamed (wishart2022, db_mbpdb still carry the old year in the key; harmless).
- Journal fields in `@inproceedings` (`booktitle`) were left as full proceedings names, as the existing entries do. joshi2024 is an `@article` with `journal = {AAAI}`; the NLM Catalog does hold a record for the AAAI proceedings (ISSN 2374-3468, MedlineTA `Proc AAAI Conf Artif Intell`), so that abbreviation was applied.

## Unverifiable or incomplete entries

- ni2017 article number (inferred, see above).
- lain2025codietcorpus volume and article number (not yet in any registry).
- ha2026mtl: `Food Biosci 2026; 110396.` has no volume. Crossref lists issued 2026-10 and print 2026-10 but no volume; not in PubMed or Europe PMC. Left as is.
- cenikj2021b (BioNLP 2021 workshop paper) has no pages; Crossref has none either. Left as is.
- chung2024flan (JMLR) has no DOI; JMLR does not register DOIs and the Crossref search found nothing. Left as is.
- The seven JNH template examples (lee2013, mohw2015, podolsky1980, hooper1999, harnden2002, kahn2000, borkowski2002) are documentation of the Instructions to Authors and are not cited; left untouched. The Crossref search did find lee2013 (10.4163/jnh.2013.46.6.521, exact title and first author) if a DOI is ever wanted there.
- liu2019roberta and the other arXiv entries without a Crossref record: verified in DataCite only (by design).
- FooDB web entry: URL answers 403 to a plain GET (bot protection); the entry keeps its `cited 2026-11-05` note.

## New references (`new_refs.bib`)

Each live entry has a Crossref- or DataCite-verified DOI, the title matched exactly after normalization and the
first-author surname matched. Journal names are NLM MedlineTA values looked up by ISSN. Volume, issue and pages
come from Crossref, with PubMed used where Crossref lacks a volume or gives a non-page string (BMJ, J Nutr
supplement). Titles were put in sentence case by hand and acronyms braced. Author lists come from the registry.

Verified (33): temple2022, granato2020, bailey2013, ouyang2022 (arXiv 2203.02155, NeurIPS 2022 in note),
lewis2020 (arXiv 2005.11401, NeurIPS 2020 in note), setchell2010, tomasbarberan2017, zeevi2015, berry2020,
manach2005 (81(1 Suppl):230S-242S), ordovas2018, rothwell2015, wilkinson2016, giglio2019, gkoutos2012,
unni2022, jackson2021, brazma2001, yilmaz2011, iwatani2019, kim2006, garg2018 (FlavorDB), andrews2018
(J Nutr 2018;148(Suppl 2):1413S-1421S, 10.1093/jn/nxy092), andrews2017 (Am J Clin Nutr 2017;105(2):526-539,
10.3945/ajcn.116.134544), dwyer2008jfca (J Food Compost Anal 2008;21:S83-S93, 10.1016/j.jfca.2007.07.010),
kang2026hff (Nutrients 2026;18(4):637, 10.3390/nu18040637, a 2026 peer-reviewed account of Korea's
Individually Recognized Functional Ingredient system), park2021hff (Food Supplements and Biomaterials for
Health 2021;1(2):e21, 10.52361/fsbh.2021.1.e21, no NLM record so the full journal name is kept),
usda2022flavonoid (Release 3.3, 10.15482/usda.adc/1529181), bhagwat2016flavonoid (Release 3.2,
10.15482/usda.adc/1324465), bhagwat2015isoflavone (Release 2.1, 10.15482/usda.adc/1324538),
usda2015proanthocyanidin (Release 2, 10.15482/usda.adc/1324621, no creators listed so the publisher is the
corporate author), duke2016 (Dr. Duke's, 10.15482/usda.adc/1239279), eu2006 (Regulation (EC) No 1924/2006,
EUR-Lex URL answered 200 at 13:45 and 202 at 13:58).

Not verified or not found:
- "Dwyer JT et al. (2008) on DSID in J Nutr": no such J Nutr article surfaced. The 2008 Dwyer DSID paper that
  verifies is in J Food Compost Anal (dwyer2008jfca). The J Nutr-scoped and open searches (2006-2010) return
  only FASEB abstracts (Andrews 2007, 2009; Holden 2006), Roseland 2008 JFCA 10.1016/j.jfca.2007.07.009 and
  Roseland 2009 J Am Diet Assoc; see the commented lists in `new_refs.bib`.
- Korean health functional food review: kang2026hff is the best fit found through Crossref (English). Korean
  language sources were not searched (Crossref only). Alternatives listed in the commented `korea_review_*`
  blocks (Food Supplements and Biomaterials for Health 2021-2024 items).
- Existing entries checked before adding: haussmann2019 (FoodKG) and hou2026 (About Herbs) already exist and
  were not duplicated; FlavorDB, DSID, Dr. Duke's and the USDA sets did not exist and were added.

## Needs a human decision

1. NLM place qualifiers. MedlineTA includes `(Oxford)`, `(Basel)`, `(Lond)`, `(Amst)`: Database (Oxford),
   Antioxidants (Basel), Appl Sci (Basel), Computers (Basel), Commun Med (Lond), Smart Health (Amst). The
   submitted list already used `Sensors (Basel)` (kha2023). PubMed prints them; the ISO form drops them. Applied
   as NLM gives them. A one-line sed can strip the parentheses if the editor prefers ISO.
2. NLM capitalization `NPJ Sci Food` (journal brand "npj Science of Food") and `IMetaOmics` (brand
   "iMetaOmics"). Applied as NLM gives them.
3. joshi2024 `AAAI` to `Proc AAAI Conf Artif Intell` (an NLM record exists although it is a proceedings).
4. ni2017 inferred `bax044` (see above).
5. ordovas2018 pages `bmj.k2173`: both Crossref and PubMed (PMID 29898881) give this string; BMJ's own form is
   `BMJ 2018;361:k2173`.
6. choi2026recode has `month = aug`, the only entry with a month, rendering `Bioinformatics 2026 Aug; 42(Suppl 2):
   btag439.` Dropping the month would match the other entries. Not changed.
7. Author fields (reported only, not touched): choi2026recode lists `The CoDiet Consortium` as a personal
   name with a trailing double space (should be `{The CoDiet Consortium}`; hidden today by et al.); b2025
   `Srihari K B` renders as `B SK` (brace the whole name or confirm the surname); goel2024 contains the
   mononym ` Niharika` with a leading space.
8. Titles keep the publishers' em dashes in db_biopepuwm and db_phind and a U+2010 hyphen in db_foodmicrodb
   (`time‐series`); not prose, left as published.
9. `jnh.bst` adds a period after titles ending in `?` (`advice?.` in ponzo2024, `consequences?.` in
   bailey2013). A style fix, not a bib fix.
10. Decide which USDA release rows the survey cites (3.3 vs 3.2); both dataset entries are provided. The
    Release 3.3 DataCite record carries publicationYear 2022 for a March 2018 release.

## What I did NOT check

- Author lists beyond the first author (surnames, initials, order) against the registries.
- Whether each DOI resolves at doi.org (registries only, except the one OUP landing page that answered 403).
- Page ranges of `@inproceedings` entries against Crossref beyond the automatic comparison (no differences
  were flagged by `compare.py`, nothing was changed).
- The full PDF build of the manuscript (only `bibtex` was run against a copy of `0_abstract.aux`).
- The seven template example entries.
- Korean-language literature for the health functional food review (English Crossref queries only).
- Sentence case of existing titles (left as submitted).
