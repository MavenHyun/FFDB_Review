# Database inspection form

**Database:** ______________________  **Inspector:** ____________
**URL inspected:** ______________________  **Date:** __________
**Version / last updated:** ____________  **Time spent:** ______ min

Mark every item. Use `X` to tick. For anything you could not establish,
write `?` instead of leaving it blank — `?` and "not there" are different.

---

## 1. Access

- [ ] Bulk download   - [ ] API   - [ ] GitHub   - [ ] Web search only
- [ ] Login required  - [ ] API key required     - [ ] Broken / no response

**Formats:** - [ ] CSV/TSV - [ ] JSON - [ ] SQL - [ ] OWL/RDF - [ ] XLSX - [ ] none

**Licence:** ________________   **Documented schema?** - [ ] Yes - [ ] No

---

## 2. Foods covered

- [ ] Whole foods (apple, green tea)      - [ ] Fermented foods
- [ ] Fortified / enriched products       - [ ] Supplements / nutraceuticals
- [ ] Packaged branded products           - [ ] Medicinal plants / botanicals
- [ ] Dishes / recipes                    - [ ] Animal or marine
- [ ] Algae / fungi

**One food row = ** - [ ] ontology class - [ ] generic food - [ ] branded product
- [ ] plant species - [ ] plant part - [ ] extract - [ ] dish

**Food identifier used:** - [ ] FoodOn - [ ] FoodEx2 - [ ] FDC - [ ] NCBI taxon
- [ ] name only - [ ] none

---

## 3. Components covered

- [ ] Polyphenols      - [ ] Carotenoids    - [ ] Peptides
- [ ] Fibre / β-glucan - [ ] Phytosterols   - [ ] Glucosinolates
- [ ] Fatty acids      - [ ] Alkaloids      - [ ] Terpenoids
- [ ] Organosulfur     - [ ] Live strains   - [ ] Postbiotics
- [ ] Vitamins / minerals

**Amounts given?** - [ ] Quantified - [ ] Presence only - [ ] Mixed

**Units seen:** ____________________________________________

**Compound identifiers:** - [ ] PubChem - [ ] ChEBI - [ ] ChEMBL - [ ] InChIKey
- [ ] SMILES - [ ] CAS - [ ] none

---

## 4. Other entities present  *(tick, then count in §6)*

- [ ] Nutrients   - [ ] Metabolites - [ ] Plants    - [ ] Microbes
- [ ] Genes       - [ ] Proteins    - [ ] Pathways  - [ ] Diseases
- [ ] Biomarkers  - [ ] Drugs       - [ ] Publications - [ ] Populations

---

## 5. Associations present  *(tick, then count in §6)*

- [ ] food – contains – compound
- [ ] compound – targets – gene / protein
- [ ] food or compound – associated with – disease
- [ ] food – interacts with – drug
- [ ] compound – metabolised to – metabolite
- [ ] food – hosts – microbe
- [ ] assertion – cited in – publication

**Each association carries:** - [ ] amount - [ ] dose - [ ] direction
- [ ] effect size - [ ] p-value - [ ] evidence type - [ ] population
- [ ] citation - [ ] nothing

---

## 6. Statistics

Write the number, then how you got it: `exact` (counted it), `stated` (the site
or paper says so), `?` (could not determine).

| What | Number | How |
|---|---|---|
| Foods |  |  |
| Compounds |  |  |
| Other entities (total) |  |  |
| Associations (total) |  |  |
| Publications referenced |  |  |

**Command or page used to count:** ____________________________________

---

## 7. Source of records

- [ ] Wet-lab experiments        - [ ] Curated from literature
- [ ] Text-mined                 - [ ] Computationally predicted
- [ ] Aggregated from other DBs  - [ ] Crowdsourced
- [ ] Product labels

**Evidence type (in vitro / animal / human) stored as a field?** - [ ] Yes - [ ] No
**Negative results recorded?** - [ ] Yes - [ ] No

---

## 8. Notes

Anything odd, broken, or that disagrees with the paper:

_______________________________________________________________
_______________________________________________________________

**Confidence:** - [ ] High - [ ] Medium - [ ] Low
