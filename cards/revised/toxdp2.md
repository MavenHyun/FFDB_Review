# ToxDP2 — revision card (one annotator, 2026-11-30)

Disposition: INCLUDED, with the food entity recorded as not established. The criterion is met through clause
(b): a named resource, documented as queryable on the web, whose records are about food-derived substances
(dietary polyphenols, selected for their occurrence in the diet and assessed for food safety) and which holds
assertions of health effect (toxicity endpoints). The contrast with IRACEMA is exactly where the criterion
bites. IRACEMA was removed because its compounds are synthetic molecules made in Brazilian laboratories, so its
records are not about foods or food-derived substances at all. ToxDP2's records are about substances defined by
dietary occurrence, which is why it stays even though no food table could be established. The resource fails
none of the exclusions: it is not a generic chemistry database (its compound set is defined by diet and its
purpose is food safety), not a recipe site, not a diet application, not a tool without data of its own, and not
a single-study supplementary table.

Inspected from the paper abstract (Crossref, PubMed 34788962, Europe PMC), three third-party full texts that
describe the resource, and the Internet Archive index of its host. No record of the resource itself was seen:
the article is closed access and the host did not answer. Files under
`work/downloads/three-candidates/papers/` and `work/three-candidates/`.

- type: Assertion store (one record is a dietary polyphenol carrying collected and predicted toxicological and
  property values; the nearest neighbors in the set are the Epi Food Chemical Database and DiaNat-DB-v2, both
  compound-rowed assertion stores with no food table)
- scope stance: mixed, recorded with a reason. None of the three food-centric stances fits a compound-rowed
  safety resource. Its entity is the dietary polyphenol, so the compositional stance would be wrong (there is
  no composition layer), evidence-gated would be wrong (compounds enter by dietary occurrence, not by evidence
  of an effect, and much of the data layer is predicted), and not applicable is reserved for resources with no
  food entity at all, which is the IRACEMA case and would wrongly exclude this one.
- food row granularity: not applicable (no food records)
- food identifier: none
- component classes: polyphenols (15 subclasses per the abstract; four major classes named by a third-party
  review as stilbenes, lignans, phenolic acids and flavonoids)
- amounts: not applicable (no food contents; the values are toxicity and property endpoints)
- units: ? The endpoint units could not be read. A 2024 review names organ toxicity, mutagenicity,
  carcinogenicity, developmental toxicity and skin sensitization endpoints together with predicted absorption,
  distribution, metabolism and excretion properties, which are categorical or probability-valued rather than
  amounts.
- compound identifiers: ? (a toxicity prediction resource of this kind normally stores structures, but nothing
  located states which identifiers are carried, so none is claimed)
- other entities: ? The non-compound objects are toxicity endpoints, which are not one of the schema's twelve
  entity types. Diseases appear only in the third-party gloss about adverse outcomes in people with thyroid
  disease, high blood pressure, degenerative disease, epilepsy and heart disease, not as a verified field.
- associations: food or compound – associated with – disease, recorded for the compound to endpoint links, with
  the caveat that the objects are toxicological endpoints rather than named diseases. No other association type
  could be established.
- edge qualifiers: ? Nothing located states whether a data point carries a citation, a dose, a species or a
  study type. The abstract's phrase "collected and predicted data points" means the measured and predicted
  shares are mixed in one layer without a published split, which is precisely the circularity risk that R1-M8
  asks the review to flag: a resource of this kind needs a per-record measured-or-predicted flag, and we cannot
  show that it has one.
- source of records: curated from literature (the collected data points) and computationally predicted (the
  predicted ones, obtained with validated prediction tools, named by a third-party review as a commercial
  discovery suite and QSAR models)
- evidence-type field: ?
- negative results recorded: ?
- access: broken, that is unavailable at the time of access. The documented address
  http://ctf.iitrindia.org/toxdpp/ answers 301 to the institute root, which redirects to https where the TLS
  handshake fails on a self-signed certificate; https on the documented host refuses the connection. The
  documented route in the abstract is a web server (query only), and no download or application programming
  interface is described. The Internet Archive never captured an interface page: its 37 captures under
  /toxdpp/ are style sheets, scripts and images from 14 to 16 June 2022 and the availability interface returns
  no snapshot at all, so there is no archived copy to inspect, unlike PhytoHub. A certificate inspection of the
  host it now redirects to returns the default hosting-panel certificate (organization Plesk, Schaffhausen),
  self-signed and expired, which is what an unconfigured or decommissioned host serves rather than a running
  database. re3data holds no entry for the resource.
- formats: ?
- licence: not stated (closed-access article, Elsevier text-and-data-mining terms in the Crossref record)
- counts:
  - foods: not applicable (no food records; no per-compound food-source field could be established)
  - compounds: 415 (stated; abstract, confirmed in the PubMed record)
  - associations: 25,792 (stated; abstract, "collected and predicted data points"). These are compound by
    endpoint data points, not curated assertions, and the table should carry the stated marker. With 415
    compounds this is about 62 data points per compound, which is consistent with a panel of predicted
    property and endpoint fields rather than with literature assertions.
  - publications: ?
- version: ? The paper calls the database dynamic; no version string or date is visible.
- food types: ? No food records, so the covered food types cannot be read off the resource. The compound list
  implies plant foods and beverages, but that is inference, not a reading.
- bioavailability and metabolism: partial. Predicted absorption, distribution, metabolism and excretion
  properties are reported by the 2024 review that describes the resource. No measured kinetics, no metabolite
  records, no processing or retention factors and no inter-individual response data were established. This is
  the predicted end of the bioavailability axis that R1-M7 asks to be coded, and it contrasts with PhytoHub,
  which holds measured kinetics.
- tier: A (health-effect assertions about food-derived substances). Flag as low confidence wherever the
  headline statistics are reported without the low-confidence entries.
- describing paper: Sinha M, Sachan DK, Bhattacharya R, Singh P, Parthasarathi R. ToxDP2 Database: Toxicity
  prediction of dietary polyphenols. Food Chem 2022;370:131350. DOI 10.1016/j.foodchem.2021.131350, verified
  against Crossref on 2026-11-30 (title, venue, volume 370, article number 131350, issue date 2022-02 and all
  five authors match) and against PubMed 34788962, whose keywords are Food safety, Phytochemicals, Plant
  bioactive compounds, Polyphenols, Structure-function relationship and Toxicity. The database address is not
  in the abstract: it was recovered from a third-party full text, Polyphenols and metabolism: from present
  knowledge to future challenges, J Physiol Biochem 2024 (PMC11502541), which states that the database is
  freely available at http://ctf.iitrindia.org/toxdpp/. Cite the paper; the address is unavailable, so it
  should be given with the access attempt of 2026-11-30.
- why the 2026-10-10 sweep found it and why it was then dropped: the paper is record 601 of oa_raw.json and the
  re-run of the 24 sweep queries on 2026-11-30 returns it at rank 4 of the first page for "polyphenol database"
  (2,633 hits today). Its title is in t1.json and v1.json records the Europe PMC verification matching the
  exact title with the correct DOI, so this candidate, unlike PhytoHub, PHYDGI and PepLab, passed verification
  and was entered in build.py with a correct DOI and journal. No reason is logged for dropping it. The only two
  features that set it apart from the 30 included candidates are that its health layer is safety rather than
  benefit and that its describing paper is closed access, and neither is part of the criterion. The most likely
  reading is an unlogged scope judgment that a toxicity resource is not a functional food database, which the
  operational criterion does not support.
- confidence: low. The identity, the counts and the data classes are solid from the abstract and three
  independent third-party descriptions, but the schema fields rest on a single secondary source, no record was
  seen, and the host is unavailable with no archived interface.
- notes: ToxDP2 is the only resource in the surveyed set whose assertions run against the benefit direction, so
  it is worth a sentence in the Discussion: a comprehensive functional food database needs the safety side of
  the risk and benefit assessment, and the one resource that supplies it is unreachable and closed. It is also
  the sharpest test of the criterion's wording, since it is the nearest neighbor of the removed IRACEMA and is
  separated from it only by the dietary origin of its compounds, which is the clause the criterion turns on.
  The host ctf.iitrindia.org resolves and answers, so the resource is not simply gone: it has moved behind an
  institute certificate that cannot be verified from this network, which the Table 3 wording about separating
  the documented route from the probe outcome should cover.
