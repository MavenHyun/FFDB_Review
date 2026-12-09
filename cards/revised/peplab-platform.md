# PepLab Platform — revision card (one annotator, 2026-11-30)

Disposition: INCLUDED. The question the brief poses, whether this is a database with records of its own or a
software platform over existing collections, is settled by the inspection: it is a database with its own
records plus tools. The criterion is met through clauses (a-adjacent) and (b): a named resource, downloadable
under a stable address, whose records are food-derived peptides, each carrying an activity label and, for a
sixth of them, the food or organism it came from. It wraps nothing. The ten open peptide databases it names
(BIOPEP-UWM, APD3, AHTPDB, PlantPepDB, FeptideDB, CancerPPD, BioPepDB, MBPDB, DFBP, FermFooDb) appear in its
Table 1 only as a feature comparison, and the paper states that its sequences were assembled from the
literature and verified against the resources of the National Center for Biotechnology Information and UniProt
rather than imported from any peptide collection. The exclusion for "software tools without a database of their
own" therefore does not apply, even though the DMPep descriptor tool and a planned activity-prediction module
sit on top of the data.

Inspected on the live site, which answered 200 to every request. The describing paper was read from an Internet
Archive capture of the publisher's HTML because the publisher answered 403 to a script. Files under
`work/downloads/three-candidates/peplab_data/` (32 bulk files, records.tsv),
`work/downloads/three-candidates/peplab_site/` (site pages, sitemap) and
`work/downloads/three-candidates/peplab_records/` (537 peptide cards). Scripts in `work/three-candidates/`
(count_peplab.py, dup_check.py, peplab_records.py, analyze_records.py).

- type: Bioactive peptide (one record is a peptide sequence with an activity class; the nearest neighbors in
  the set are BIOPEP-UWM, BioPepDB and MBPDB)
- scope stance: evidence-gated (a peptide enters with the activity proven in the scientific literature, and a
  sequence whose information cannot be verified is not added, per the paper). Two qualifications: a Synthetic
  source group holds 13 records, and a Toxin class holds 251, so the food-derived framing of the title is
  looser than the data.
- food row granularity: peptide sequence (the food appears as a free-text Organism field on the card, not as a
  row of its own)
- food identifier: name only
- component classes: peptides
- amounts: presence only (no food content; the quantitative fields are potency and computed descriptors)
- units: IC50 in µM (303 of 2,784 records), molecular weight in Da, isoelectric point in pH, and the
  dimensionless GRAVY hydrophobicity, aliphatic and Boman indices. The IC50 is almost entirely confined to one
  class: 294 of the 524 ACE-inhibitor records carry it, against 3 antiamnestic, 1 DPP-IV-inhibitor and 5
  multifunctional records and none at all in the other eleven classes.
- compound identifiers: none (the card carries a PepLab identifier, the one-letter and three-letter sequence
  and a chemical formula; no PubChem, ChEBI, InChIKey, SMILES, CAS or UniProt accession appears on any of the
  537 cards read, and the paper's documented "Databases cross-reference, other databases' IDs" section was
  empty on every card)
- other entities: plants, microbes and proteins (all three only as free text inside the Organism string, for
  example Soybean (Glycine max), Lactobacillus helveticus CP790 (alpha(S1)-casein), Bovine kappa casein fr.
  42-49), publications (a References block, present on 8 of the 537 cards read)
- associations: food – contains – compound (434 organism to peptide links, exact) and assertion – cited in –
  publication (8 of 537 cards). The activity class is a field of the record and not an edge to a named target,
  so no compound – targets – gene or protein association is claimed.
- edge qualifiers: assay potency or activity label (the IC50 and the activity class) and citation, the latter
  on 2 percent of the cards read. No dose, no direction, no p-value, no population, no evidence type.
  Predicted-versus-measured flag: not needed for the activity labels, which are all literature-sourced, but
  the computed descriptors are not marked as computed on the card, only in the paper's Table 2.
- source of records: curated from literature (manual extraction, with the activity proven in a publication),
  aggregated from other databases (sequences checked against the National Center for Biotechnology Information
  and UniProt, and against available biological activity databases per the paper), computationally predicted
  (the physicochemical panel is produced by the platform's own DMPep tool; an activity-prediction module is
  announced as under development, and a prediction page is live). A moderated submission form invites
  researchers to propose a sequence with a publication title, which is community curation rather than
  crowdsourcing.
- evidence-type field: no
- negative results recorded: no
- access: bulk download. The Downloads menu serves 16 CSV files and 16 FASTA files, one pair per activity
  class, which together hold the whole database. There is also a query interface (Browse by activity, source or
  length; Search by identifier, sequence, length, activity or organism) and the DMPep analysis tool. No
  application programming interface and no single whole-database dump.
- formats: CSV/TSV, FASTA
- licence: not stated as a licence. The footer reads "© pep-lab.info. All Rights Reserved.", and the guessed
  paths /terms, /license, /privacy and /help all answer 404. The article is CC BY 4.0, which covers the article.
  This is the weakest reuse position among the resources that offer a bulk download.
- counts:
  - foods: 282 (exact; distinct Organism strings on the 434 cards that carry one, of the 437 records in the
    seven source listings; 278 after case folding, since the stored strings include case variants such as
    MIlk and PLant). The strings mix foods (Egg white, Soybean, Manchego cheese), precursor proteins and
    fragments (Bovine kappa casein fr. 42-49), process fractions (Tuna cooking juice, whey protein
    hydrolysate) and species that are not foods (Conus radiatus, Bombina orientalis, Amanita phalloides), so
    the number of distinct foods is lower than 282. Coverage is the headline limitation: a seeded random
    sample of 100 of the 2,347 records outside the source listings carried no organism at all, so the food
    layer exists for 437 of 2,784 records, that is 16 percent.
  - compounds: 2,784 (exact; rows across the 16 CSV files, equal to the distinct PepLab identifiers, the FASTA
    entries and the record pages in sitemap.xml, and equal to the figure the Browse page states). 2,755
    distinct sequence strings, because 26 sequences occur in two records each, 9 of those within one activity
    class, although the paper states that the database does not allow an existing sequence to be recorded.
    The paper's figure is 2,764 on 4 December 2022.
  - associations: 2,784 peptide by activity pairs (exact, one per record, the FermFooDb counting rule), plus at
    least 21 further activity labels in the Other activities field of the cards read, and 434 organism by
    peptide links (exact).
  - publications: approx. 7. Exact for the 537 cards read: 8 carry a References block, naming 5 distinct
    PubMed identifiers, one book, one journal article and one chemical-vendor page. The documented field is
    therefore almost always empty, and no database total exists.
- version: no release number. 2,764 records in the paper on 4 December 2022 and 2,784 on the site on
  2026-11-30. Every one of the 2,786 sitemap entries carries lastmod 2025-11-01, which is the best available
  date for the current content, against the paper's claim of daily updating.
- food types: whole foods (barley, bean, chickpea, maize, rice, soybean, spinach, sunflower, sweet potato,
  peanut, olive seeds), animal or marine (bovine, goat, sheep and human milk, egg, chicken, pork, beef, fish,
  mussel, squid, shrimp, sea cucumber), fermented (fermented milk, Manchego and sheep raw-milk cheese, caprine
  kefir, rice wine, wine, blue fermented mussel sauce, sourdough), algae or fungi (Algae, Red Algae,
  Arthrospira platensis, baker's yeast, Agaricus bisporus, Hypsizygus marmoreus, Tricholoma giganteum),
  medicinal plants (Ephedra distachya, Trichosanthes kirilowii)
- bioavailability and metabolism: no. The per-record numbers are computed physicochemical descriptors only. No
  metabolite, absorption, kinetic, processing or retention data, no inter-individual response data, and no
  record of whether a peptide survives digestion, which is the field a precision-nutrition use of peptide data
  would need first.
- tier: A (bioactive constituents with activity labels)
- describing paper: Terziyski Z, Terziyska M, Deseva I, Hadzhikoleva S, Krastanov A, Mihaylova D, Hadzhikolev
  E. PepLab Platform: Database and Software Tools for Analysis of Food-Derived Bioactive Peptides. Appl Sci
  2023;13(2):961. DOI 10.3390/app13020961, verified against Crossref on 2026-11-30 (title, venue, volume 13,
  page 961, issue date 2023-01-10, all seven authors and the CC BY 4.0 licence match, and the Crossref
  abstract carries the 2,764-record figure). OpenAlex W4315647386 holds the same DOI as gold open access.
  Europe PMC holds no record, because Applied Sciences is not indexed there. The paper gives the address as
  www.pep-lab.info, accessed on 4 December 2022.
- why the 2026-10-10 sweep found it and why it was then dropped: the paper is record 100 of oa_raw.json, and
  the re-run of the 24 sweep queries on 2026-11-30 returns it at rank 3 of the first page for "bioactive
  peptide database food" (426 hits) and at rank 6 for "food bioactive database" (2,410 hits), so two
  independent queries place it well inside the first-page rule. Its title is in t2.json and among the t3
  reformulations, and build.py entered it as a candidate with the correct DOI. The verification step is where
  it fell: v2.json records the Europe PMC query on its exact title with an empty hit list, and
  candidate_map.json carries verified_doi null for this title, because Europe PMC does not index Applied
  Sciences. The same indexing gap that cost PhytoHub and PHYDGI their verification cost this one too.
- confidence: high (the whole content was downloaded and counted, the record schema was read from 537 cards,
  and the paper was read in full; the only soft numbers are the publication count, which rests on the 537
  cards, and the distinct-food count, which depends on how free-text organism strings are collapsed)
- notes: three findings bear on the review's arguments. First, the gap between the documented schema and the
  rendered record is the clearest instance in the revision set of what R1-M6 asks about per-record provenance:
  the paper's Table 2 documents both a References field and a cross-reference field, yet 98 percent of the
  cards read carry no reference and none carries a cross-reference, so the resource records an activity
  assertion with no traceable source. Second, the food link is present for only 16 percent of records, which
  makes it a borderline food resource by coverage even though it passes the criterion by construction. Third,
  its entire content is downloadable as per-activity tables and FASTA files, as with FermFooDb and MBPDB on
  GitHub, so it is easy to reuse and hard to cite per record. Any "only" wording about its bulk route would be
  wrong and is avoided in the draft sentence. The toxin class and
  the amphibian, cone-snail, bee and death-cap sources (17 of the 434 organism strings name an amphibian, an
  insect, a venomous species or a poisonous mushroom) should be mentioned if the review quotes the resource as
  food-derived without qualification.
