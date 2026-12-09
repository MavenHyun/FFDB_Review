# PHYDGI — revision card (one annotator, 2026-11-30)

Disposition: INCLUDED. The criterion is met through clause (b): a named resource whose records are about
botanicals used as herbal remedies and food supplements, holding assertions of interaction with drugs. It is
queryable in the sense that the describing paper reports the search the database serves (an entity among 58
plants against a drug among 114 substances), but the query interface is not public, so the access route is the
weakest in the surveyed set. Nothing in the criterion fails: it is not a generic chemistry database, not a
recipe site, not a diet application, not a software tool without data of its own, not a single-study table, and
the plant entity is present (unlike IRACEMA, which was removed for holding only synthetic compounds).

Inspected from the describing paper's abstract (Crossref, HAL hal-05709581, DOAJ), the developer's infographic
PDF of 27 July 2022, the developer's live blog post, and an Internet Archive capture of the developer's PHYDGI
page of 2022-12-03. The article full text was not read: ScienceDirect answered 403 to a script and the two
Internet Archive captures of the article page could not be retrieved in this environment. Files under
`work/downloads/three-candidates/phydgi_docs/`.

- type: Interaction (one record is a plant and drug pair whose interaction is reported in the literature; the
  nearest neighbors in the set are InterPAD and FooDrugs, and the nearest resource outside it is Hedrine)
- scope stance: modified or formulated only (plant extracts and preparations used as herbal remedies or food
  supplements, with article selection requiring the fine identification of the plant extract; plain foods are
  not the subject, as in ePlantLIBRA and InterPAD)
- food row granularity: plant species (the Plants section records vernacular and Latin names per the developer
  description; the interaction records identify the extract or preparation used in the source study, so a
  plant-part or extract reading is also defensible and could not be settled without the interface)
- food identifier: name only (vernacular and Latin names; no taxonomic identifier located)
- component classes: none established. No phytochemical table is described in the paper abstract, the
  developer infographic or the developer blog post, and the four sections are Plants, Drugs, Interactions and
  Sources. The interaction mechanism is recorded as text per the developer description, which is where
  constituent names would appear.
- amounts: not applicable (no composition layer)
- units: no composition units. Two graded scales instead. The source reliability grade runs 0 to 4 on the scale
  of De Smet 2007. The pharmacokinetic interaction strength is graded in three levels (low, moderate, high)
  from the change in the area under the curve of the drug taken with the plant.
- compound identifiers: none
- other entities: plants, drugs (international non-proprietary names per the developer description),
  publications (the Sources section). A layer of French pharmacovigilance case reports was announced for the
  end of 2022 and could not be verified.
- associations: food – interacts with – drug (226 records, of which 202 pharmacokinetic and 24
  pharmacodynamic), assertion – cited in – publication (every interaction carries its sources)
- edge qualifiers: citation (on every interaction), effect size (recorded here for the three-level
  pharmacokinetic strength grade, which is a magnitude label derived from the drug area under the curve and not
  a numeric effect size) and evidence type (recorded here for the 0 to 4 reliability grade of the source, which
  encodes the kind and quality of the documentation rather than in vitro, animal or human design). Direction of
  the interaction is implied by an area-under-the-curve change but could not be verified as a field, so it is
  not claimed. Predicted-versus-measured flag: not applicable, all records are literature assertions.
- source of records: curated from literature (articles found in Medline, Scopus and Google Scholar with plant
  names and the keywords herb, drug and interactions; extraction by master's students of the University of
  Bordeaux and the French regional pharmacovigilance centers, review by a phytotherapy researcher and a
  pharmacist; redundancy between reports raises the reliability grade)
- evidence-type field: partial (the reliability grade is stored per source; no study-design class located)
- negative results recorded: ? (nothing in the located material says whether reports of no interaction are kept)
- access: none (on request). No public address for the database could be established. The paper gives none in
  its abstract and conclusion ("This database which will be available for health practitioners ..." is future
  tense at publication), the developer's pages give none, the hosts phydgi.fr and phydgi.com have no DNS
  record, and the developer states the database feeds its commercial prescription platform, whose entry point
  app.synapse-medicine.com answered 404 and whose other doors require registration. No login was attempted.
  re3data holds no entry for the resource, and the Internet Archive has captures of the developer's PHYDGI page
  (closest 2023-01-30) but none of any database interface, because none was ever published.
- formats: ? (no download, export or application programming interface is described anywhere located)
- licence: not stated. The article is CC BY-NC-ND 4.0 per Crossref, which covers the article. The database is a
  Synapse Medicine asset built with the University of Bordeaux and the French regional pharmacovigilance
  centers.
- counts:
  - foods: 58 plants (stated; paper abstract, February 2022, repeated by the developer infographic)
  - compounds: not applicable (no compound records)
  - associations: 226 (stated; developer infographic of 27 July 2022, 202 pharmacokinetic and 24
    pharmacodynamic). The paper abstract states only the searchable 58 plants and 114 drugs, so the interaction
    total rests on the developer document alone and is tagged stated, not exact.
  - publications: ? (a Sources section exists; no total is published)
- version: no release number. Both the paper and the infographic describe the content as of February 2022. The
  developer states annual updates.
- food types: medicinal plants, supplements
- bioavailability and metabolism: partial. The pharmacokinetic records are graded on the change in the area
  under the curve of the co-administered drug, which is drug exposure and not the bioavailability of a food
  component. No metabolite, kinetic, processing, retention or inter-individual response data were located.
- tier: A (interaction assertions about botanicals, which is a functional dimension by the plan's rule, and the
  scope stance is not the compositional one)
- describing paper: Perrot J, Bennetau-Pelissero C, Miremont-Salamé G, Petitet F, Cluzet S, Peyrouzet H,
  Letinier L. Herb-drug interaction resources: The PHYDGI database. Phytomedicine Plus 2022;2(3):100324. DOI
  10.1016/j.phyplu.2022.100324, verified against Crossref on 2026-11-30 (title, venue, volume, article number,
  issue date and all seven authors match), with the same DOI in OpenAlex W4288056833, HAL hal-05709581 and
  DOAJ. Europe PMC holds no record of this DOI, because Phytomedicine Plus is not indexed there. The paper is
  the only peer-reviewed description; cite it together with the developer page if a web reference is wanted.
- why the 2026-10-10 sweep found it and why it was then dropped: the paper is record 284 of oa_raw.json and the
  re-run of the 24 sweep queries on 2026-11-30 returns it at rank 23 of the first page for "food drug
  interaction database" (1,460 hits today), well inside the first-page rule. Its title is in t2.json and among
  the t3 reformulations, and build.py entered it as a candidate with the correct DOI and journal. The
  verification step is where it fell: v2.json shows that the Europe PMC query on its exact title returned only
  "AI empowering traditional Chinese medicine?" (10.1039/d4sc04107k), and candidate_map.json consequently
  carries that wrong DOI as the verified DOI for this title. The resource was lost to an indexing gap, not to
  the inclusion criterion.
- confidence: low. The entity, the two grading scales, the four sections, the counts and the provenance are
  consistent across the paper abstract and two independent developer documents, but no record was seen, the
  article full text was not read, and several schema fields (direction, negatives, formats, compound layer)
  could not be established.
- notes: PHYDGI is the one resource in the revision set with no reachable data at all, and it is the clearest
  case for separating the documented route from the probe outcome, since there is no documented public route to
  probe. It is also the only resource whose assertions carry two independent grades, one for source reliability
  and one for interaction strength, which is the pattern that per-record provenance calls for. The
  developer names a pharmacovigilance case-report layer, which would make it the only interaction resource in
  the set carrying spontaneous-report evidence; this is unverified. The name expands to PHYtotherapy DruG
  Interaction (developer infographic).
