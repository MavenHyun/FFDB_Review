# Counting help

Optional. Open this when a count is awkward.

## Counting — the part that must be reproducible

Every count is `<number>|<method>`. Methods: `exact`, `stated`, `estimated`,
`nd`. Record the command in `count_command_used`.

### If you have a bulk file (method `exact`)

```bash
# TSV/CSV: subtract the header
wc -l file.tsv            # then -1

# gzipped
zcat file.csv.gz | wc -l  # then -1

# OWL named classes — see the trap below
grep -o '<owl:Class rdf:about="[^"]*"' file.owl | sort -u | wc -l

# SDF molecule count
grep -c '^\$\$\$\$' file.sdf

# SQL dump: load it, then COUNT(*). Streaming the dump is an upper bound.
```

**Never use a CSV reader-free line count on BASIL** — its fields contain
embedded newlines. Use:
```python
import csv; csv.field_size_limit(10**7)
print(sum(1 for _ in csv.reader(open("BASIL_final.csv"))) - 1)
```

### Five counting traps, each verified

1. **`grep -c "<owl:Class"` over-counts FoodOn by 13 %** — 45,594 against
   40,107 real named classes. Anonymous restriction classes have no
   `rdf:about`. Use the `sort -u` form above.
2. **`AUTO_INCREMENT` is not a row count.** FooDrugs' `sample` table declares
   7779 and holds 4,559.
3. **Rows are not pairs.** IMPPAT's 196,220 phytochemical–plant rows are not
   196,220 distinct pairs — `Plant_part` multiplies them. Count distinct pairs
   separately and say which you reported.
4. **Do not add `_contains` + `_belongs_to` for ForestFoodKG** — its
   `_relations.csv` is already their concatenation. You would double-count.
5. **A BioPortal export is not the ontology.** GENA's bundled `FOODON.csv` has
   83,592 rows against FoodOn's 40,107 real classes; it includes obsoletes and
   imports.

### If the resource is query-only

Look for a total in: a "browse all" page footer, pagination (`1–20 of 4,312`),
an API response field (`row_count`, `total`, `numFound`), or a statistics page.
That is `stated` or `estimated`. If none exists, the answer is `nd|nd` — and
whatever figure the *paper* claims goes in `count_notes` attributed to the
authors, never in the count column.

---

## If the database is dead or query-only

Fill the form anyway. Access = broken or websearch-only, every count `?`, and
put whatever figure the *paper* claims in Notes, attributed to the authors.
A dead database is a result, not a missing row.
