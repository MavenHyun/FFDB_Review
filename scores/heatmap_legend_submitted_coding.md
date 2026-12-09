# heatmap_matrix.tsv legend (resources x the 17 schema fields of Table 1)

Cells are 0, 0.5 or 1. 1 means the field is filled in the way an AI consumer needs, 0.5 a partial or weaker filling,
0 absent or not applicable. Fields whose underlying card value is '?' are listed in `unknown_fields` (draw them hatched);
their cell is 0.

| field | 1 | 0.5 | 0 |
|---|---|---|---|
| stance | Tier A (a functional dimension is present) | Tier B (compositional, no functional-food concept) | excluded (no food concept) |
| food_types | two or more food types covered (S5) | one type | none ticked (unknown) |
| food_row | a food-level record exists (generic food, branded product, ontology class, plant species or part, dish, mixed) | the food is an attribute of a peptide or strain record | not applicable |
| food_id | shared scheme (FoodOn, FDC, NCBI taxon, FoodEx2) | name string only (K-FIND's national code is coded with 'none' as in Table 2) | none |
| components | at least one bioactive class (polyphenols, carotenoids, peptides, glucosinolates, phytosterols, alkaloids, terpenoids, organosulfur, live strains) | nutrients only (vitamins and minerals, fibre, fatty acids) | none or not encoded |
| amounts | quantified | mixed | presence only or not applicable |
| units | units given for quantified or mixed amounts | units exist only for non-content values (assay potency, treatment, clinical) | none or ? |
| compound_ids | any of PubChem, ChEBI, ChEMBL, InChIKey, SMILES, CAS | (not used) | none |
| other_entities | three or more entity types | one or two | none |
| associations | includes a health or activity association (F/C-D, C-T, F-Dr, C-M, F-Mi) | food-contains-compound and/or citation only | none |
| edge_qualifiers | any of dose, direction, effect size, p-value, evidence type, population | citation and/or amount only | nothing |
| source_provenance | no text-mined or predicted content, or such content flagged per record (FooDB, FoodAtlas) | text-mined or predicted content separable by module, section, collection or source tag, or the whole resource is of that kind | text-mined or predicted content mixed in without a trace (ForestFoodKG) |
| evidence_type_field | yes | partial | no or ? |
| negatives | yes | (not used) | no or ? |
| access | obtainable (bulk, repository or API) | query interface only, or registration or key wall | unreachable or no release |
| format | a table or graph format (CSV/TSV, JSON, SQL, OWL/RDF, XLSX, Parquet) | structures or sequences only (SDF, FASTA) | none or ? |
| version | a version number or dated release stated by the resource itself (S5) | version known only from the paper or a registry, or an update, commit or snapshot date only | none |

Provenance coding evidence (source_provenance for resources with text-mined or predicted content):
- foodb: 1 (content rows carry status quantified / detected / expected / predicted (foodb.md))
- foodatlas: 1 (evidence_source Experimental or Predicted and base_evidence per triplet (foodatlas.md))
- foodrugs: 0.5 (text-mined and transcriptomic modules separated by table set, no per-row flag (foodrugs.md))
- nutrichem-2-0: 0.5 (text-mined, experimental and predicted layers separated by section, no per-row score (nutrichem-2-0.md))
- kg4nh: 0.5 (text-mined layer shipped as separate N-Triples files (kg4nh.md))
- biopep-uwm: 0.5 (predicted peptides kept in the separate Virtual collection (biopep-uwm.md))
- iracema: 0.5 (predicted ADME kept separate from measured activities (iracema.md))
- idisk2-0: 0.5 (each row carries its source database tag DSLD, LNHPD or MSKCC; text-mined entities come from MSKCC (idisk2-0.md))
- basil-db: 0.5 (all rows are LLM-extracted, homogeneous, no flag needed (basil-db.md))
- gena: 0.5 (all rows are text-mined sentence assertions, homogeneous (gena.md))
- farfood: 0.5 (every pair is predicted, homogeneous (farfood.md))
- mfppdb: 0.5 (every peptide is predicted, homogeneous (mfppdb.md))
- chemfont: 0.5 (scripted extraction mixed with aggregated terms; the paper claims traceable provenance per fact, not verified (chemfont.md))
- forestfoodkg: 0 (text-mined relations and manual review mixed; no per-edge trace (forestfoodkg.md))
