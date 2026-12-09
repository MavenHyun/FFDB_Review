"""Revision 1 (2026-11-30): build survey/cards_rev/ from the submitted cards (survey/cards) and the cards inspected at
revision (survey/cards_new), applying the recodings decided at revision. Every change is logged to
survey/cards_rev/_changes.tsv (key, field, old, new, reason). Tier is assigned to every card by one explicit content rule
(see tier_of). Run: python3 -I build_cards_rev.py <survey_dir>"""
import json, glob, os, sys, csv, copy
S = sys.argv[1]
OUT = os.path.join(S, 'cards_rev'); os.makedirs(OUT, exist_ok=True)
log = []
def setf(r, field, new, reason):
    old = r.get(field)
    if old != new:
        log.append([r['key'], field, json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False), reason]); r[field] = new

BIOACTIVE = ('polyphenol', 'peptide', 'glucosinolate', 'phytosterol', 'alkaloid', 'terpenoid', 'organosulfur', 'live strain', 'postbiotic')
HEALTH = ('disease', 'targets', 'drug')     # F/C-D, C-T, F-Dr
def tier_of(r):
    """Tier A = a functional dimension is present: an activity, health or interaction association (food or compound
    associated with disease, compound targets gene or protein, food interacts with drug), or a bioactive component class
    beyond the fields of a nutrient table (polyphenols, peptides, glucosinolates, phytosterols, alkaloids, terpenoids,
    organosulfur compounds, live strains or postbiotics) in a resource whose records assert content, or a supplement or
    regulatory-register resource. Tier B = none of these: nutrient composition tables and product labels (vitamins and
    minerals, fatty acids, fiber and carotenoids are nutrient-table fields), food vocabularies that assert no content,
    microbiome censuses and phenotype datasets. Excluded = no food entity at all. Caffeine declared on a product label does
    not make a label database bioactive-focused (Open Food Facts)."""
    if r.get('excluded'): return 'excluded'
    comps = ' '.join(str(c).lower() for c in (r.get('components') or []))
    assoc = ' '.join(str(a).lower() for a in (r.get('assoc') or []))
    if any(h in assoc for h in HEALTH): return 'A'
    if r.get('type') in ('Supplement', 'Regulatory register'): return 'A'
    if r.get('type') in ('Ontology', 'Product label', 'Microbiome', 'Exposure') and r['key'] not in ('phytohub', 'exposome-explorer-2-0'): return 'B'
    if any(b in comps for b in BIOACTIVE): return 'A'
    return 'B'

# ---------------------------------------------------------------- the 43 submitted cards
old = {}
for p in sorted(glob.glob(os.path.join(S, 'cards', '*.json'))):
    if os.path.basename(p).startswith('_'): continue
    r = json.load(open(p, encoding='utf8')); old[r['key']] = r
# per-resource fields from the stats agent (S5: food types, version; t5g: bioavail)
s5 = {x['key']: x for x in csv.DictReader(open(os.path.join(S, '..', 'work', 'stats', 'S5_resources.tsv'), encoding='utf8'), delimiter='\t')}
t5g = {x['key']: x for x in csv.DictReader(open(os.path.join(S, '..', 'work', 'stats', 't5g_bioavail.tsv'), encoding='utf8'), delimiter='\t')}
bcol = [c for c in next(iter(t5g.values())).keys() if 'bioavail' in c.lower() and 'evidence' not in c.lower()][0]
for k, r in old.items():
    r = copy.deepcopy(r)
    # R1 minor: barcodes are shared identifiers (verified: every Open Food Facts product carries a GTIN; DSLD API field upcSku on 92 percent of sampled labels)
    if k == 'open-food-facts': setf(r, 'food_id', 'GTIN (barcode)', 'R1 minor: barcode is a shared identifier; every product row carries one (stats t5a)')
    if k == 'nih-dietary-supplement-label-database-ds': setf(r, 'food_id', 'GTIN (barcode), partial', 'R1 minor: DSLD upcSku on 10 of 12 sampled labels and 551 of 600 browse hits (stats t5a)')
    # R1 minor: assay potencies and categorical activity labels are not effect sizes
    if k in ('biopep-uwm', 'biopepdb', 'dfbp', 'fermfoodb', 'mbpdb-milk-bioactive-peptide-database', 'mfppdb'):
        e = [x for x in r.get('edge', []) if x != 'effect size'] + ['assay potency or activity label']
        setf(r, 'edge', e, 'R1 minor: IC50/EC50 potencies or classifier labels recoded (stats t5b)')
    # R1 minor Table 2 checks
    if k == 'farfood':
        setf(r, 'amounts', 'not applicable', 'R1 minor: the released pair table holds similarity scores, no amount column in any held file (stats t5c)')
        setf(r, 'units', 'none in the released files (FooDB concentrations are shown in the web application only)', 'R1 minor (stats t5c)')
    if k == 'kg-dfi': setf(r, 'components', ['?'], 'R1 minor: compound classes are not encoded in the graph (stats t5d)')
    # R2-5 notation: none = absent and verified, ? = could not be established, not applicable = does not apply (stats t5f)
    NA = 'not applicable'
    if k in ('aodb', 'biopep-uwm', 'farfood', 'iracema', 'nutrigenomedb', 'probio-ichnos'): setf(r, 'food_id', NA, 'R2-5: no food entity (stats t5f)')
    if k in ('ai4fooddb', 'foodmicrobionet-v4', 'foodmicrodb', 'probio-ichnos'): setf(r, 'cmp_ids', [NA], 'R2-5: no compound records (stats t5f)')
    if k in ('ebasis', 'eplantlibra', 'phytofood'): setf(r, 'cmp_ids', ['?'], 'R2-5: not inspectable behind the login or no data file (stats t5f)')
    if k == 'fideo': setf(r, 'components', ['none'], 'R2-5: no food components, verified (stats t5f)')
    if k in ('foodmicrobionet-v4', 'foodmicrodb'): setf(r, 'components', [NA], 'R2-5: the component axis is microbial taxa (stats t5f)')
    if k == 'iracema': setf(r, 'components', [NA], 'R2-5 (stats t5f)')
    if k == 'phytofood': setf(r, 'entities', ['?'], 'R2-5: no data file (stats t5f)')
    if k == 'ai4fooddb': setf(r, 'edge', [NA], 'R2-5: no associations exist (stats t5f)')
    if k in ('farfood', 'food4healthkg', 'foodon', 'forestfoodkg', 'imppat-3-0', 'kg-dfi'): setf(r, 'pub_n', 'none', 'R2-5: no publication entity, verified (stats t5f)'); setf(r, 'pub_how', 'exact (no publication entity or per-record citation in the data)', 'R2-5')
    if k == 'nice-food-kg': setf(r, 'pub_n', NA, 'R2-5 (stats t5f)')
    if k in ('iracema', 'nutrigenomedb', 'tbc2health'): setf(r, 'foods_n', NA, 'R2-5: no food entity or food rows (stats t5f)'); setf(r, 'foods_how', NA, 'R2-5')
    if k == 'foodrugs': setf(r, 'cmp_n', NA, 'R2-5: no compound entity (stats t5f)'); setf(r, 'cmp_how', NA, 'R2-5')
    # R1-M2: IRACEMA leaves the surveyed set
    if k == 'iracema': setf(r, 'excluded', 'no food entity: a database of synthetic compounds made by Brazilian laboratories with no food, plant or composition data', 'R1-M2, R2-2')
    # R1-M7: bioavailability and metabolism field (stats t5g, from the .md cards)
    if k in t5g: setf(r, 'bioavail', t5g[k][bcol], 'R1-M7 seventh axis (stats t5g)')
    # R1-M4: per-resource fields for Supplementary Table S5
    if k in s5:
        setf(r, 'food_types', s5[k].get('food_types'), 'R1-M4 S5 (stats t2)'); setf(r, 'version', s5[k].get('version'), 'R1-M4 S5 (stats t2)')
    setf(r, 'tier', tier_of(r), 'R1-M2 content rule')
    json.dump(r, open(os.path.join(OUT, k + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- the cards inspected at revision
NEW_FOOD_ID = {'mfds-hff-functional-ingredients': 'none (register-assigned recognition or Code item number only)',
               'mfds-hff-product-notifications': 'none (register-assigned item report number only)',
               'japan-foods-with-function-claims-database': 'none (register-assigned notification number only)',
               'japan-foshu-permitted-product-list': 'none (register-assigned permit number only)',
               'foodkg': 'FoodOn, FDC'}
NEW_ACCESS = {'japan-foods-with-function-claims-database': 'web search only (the in-app CSV export needs a browser session)',
              'mfds-hff-functional-ingredients': 'bulk download (portal board XLS export); API key required',
              'mfds-hff-product-notifications': 'API key required; web search only',
              'foodkg': 'GitHub (construction scripts); the built graph is not distributed',
              'eu-register-of-nutrition-and-health-claims': 'bulk download; API'}
n_new = 0
for p in sorted(glob.glob(os.path.join(S, 'cards_new', '*.json'))):
    r = json.load(open(p, encoding='utf8')); k = r['key']; n_new += 1
    r['added_at_revision'] = True
    if k in NEW_FOOD_ID: setf(r, 'food_id', NEW_FOOD_ID[k], 'main session: one identifier scheme per cell, national codes named as such')
    if k in NEW_ACCESS: setf(r, 'access', NEW_ACCESS[k], 'main session: documented route first, scripted outcome in the probe column')
    if k.startswith('usda-'): setf(r, 'neg', 'no', 'main session: a measured zero content is a measurement, not a negative result, as coded for Phenol-Explorer')
    if k == 'phydgi':
        setf(r, 'edge', ['citation', 'evidence type', 'assay potency or activity label'], 'main session: the three-level pharmacokinetic strength grade is a categorical label, not a measured effect size')
        setf(r, 'bioavail', 'no', 'main session: a graded change in drug exposure is not bioavailability data of a food component')
        setf(r, 'route_cell', 'None', 'R1-M5'); setf(r, 'outcome_cell', 'no URL', 'R1-M5: no public interface exists')
    if k == 'peplab-platform': setf(r, 'route_cell', 'Bulk', 'R1-M5'); setf(r, 'outcome_cell', '200', 'R1-M5: all bulk files answered on 2026-11-30')
    if k == 'toxdp2': setf(r, 'route_cell', 'Query, stated', 'R1-M5'); setf(r, 'outcome_cell', 'cert', 'R1-M5: documented address redirects to a host with a self-signed expired certificate on 2026-11-30')
    if 'bioavail' not in r: setf(r, 'bioavail', '?', 'missing')
    setf(r, 'tier', tier_of(r), 'R1-M2 content rule')
    json.dump(r, open(os.path.join(OUT, k + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- probe outcomes of 30 November 2026 (R1-M5, R2-4)
# work/probes/summary.md: per-resource table with the proposed documented route and probe outcome (agent `probes`)
import re
NAME2KEY = {'AI4FoodDB': 'ai4fooddb', 'AODB': 'aodb', 'BASIL DB': 'basil-db', 'BIOPEP-UWM': 'biopep-uwm', 'BioPepDB': 'biopepdb', 'ChemFOnt': 'chemfont', 'DFBP': 'dfbp', 'DiaNat-DB-v2': 'dianat-db-v2', 'eBASIS': 'ebasis', 'Epi Food Chemical Database': 'epi-food-chemical-database', 'ePlantLIBRA': 'eplantlibra', 'Exposome-Explorer 2.0': 'exposome-explorer-2-0', 'FARFOOD': 'farfood', 'FermFooDb': 'fermfoodb', 'FIDEO': 'fideo', 'Food4healthKG': 'food4healthkg', 'FoodAtlas': 'foodatlas', 'FooDB': 'foodb', 'FoodMicrobionet': 'foodmicrobionet-v4', 'FoodMicroDB': 'foodmicrodb', 'FoodOn': 'foodon', 'FooDrugs': 'foodrugs', 'ForestFoodKG': 'forestfoodkg', 'GENA': 'gena', 'iDISK2.0': 'idisk2-0', 'IMPPAT 3.0': 'imppat-3-0', 'InterPAD': 'interpad', 'IRACEMA': 'iracema', 'K-FIND': 'k-find-db-mfds', 'KG-DFI': 'kg-dfi', 'KG4NH': 'kg4nh', 'MBPDB': 'mbpdb-milk-bioactive-peptide-database', 'MFPPDB': 'mfppdb', 'NICE-Food KG': 'nice-food-kg', 'NIH DSLD': 'nih-dietary-supplement-label-database-ds', 'NutriChem 2.0': 'nutrichem-2-0', 'NutriGenomeDB': 'nutrigenomedb', 'Open Food Facts': 'open-food-facts', 'Phenol-Explorer': 'phenol-explorer-3-0', 'Phenol-Explorer 3.0': 'phenol-explorer-3-0', 'FoodMicrobionet v4': 'foodmicrobionet-v4', 'K-FIND / 식품영양성분 통합 DB (MFDS)': 'k-find-db-mfds', 'MBPDB (Milk Bioactive Peptide Database)': 'mbpdb-milk-bioactive-peptide-database', 'NIH Dietary Supplement Label Database (DSLD)': 'nih-dietary-supplement-label-database-ds', 'PhInd': 'phind', 'PhytoFooD': 'phytofood', 'Probio-Ichnos': 'probio-ichnos', 'TBC2health': 'tbc2health'}
def outcome_code(txt):
    t = txt.lower()
    if t.startswith('reached'):
        m = re.search(r'\((\d{3})', t); return m.group(1) if m else '200'
    if 'blocked' in t: return 'blocked'
    if 'rate limited' in t: return '429'
    if 'server error' in t:
        m = re.search(r'(50\d)', t); return m.group(1) if m else '5xx'
    if 'certificate' in t: return 'cert'
    if 'unreachable' in t: return 'no reply'
    if 'no address' in t: return 'no URL'
    return '?'
summ = os.path.join(S, '..', 'work', 'probes', 'summary.md')
applied = 0
if os.path.exists(summ):
    intable = False
    for line in open(summ, encoding='utf8'):
        if line.startswith('| Resource |'): intable = True; continue      # the first table only (per resource)
        if intable and not line.startswith('|'): break
        if not intable or line.startswith('|---'): continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 9: continue
        name, route, outcome = cells[0], cells[7], cells[8]
        k = NAME2KEY.get(name)
        if not k: continue
        pth = os.path.join(OUT, k + '.json'); r = json.load(open(pth, encoding='utf8'))
        route_cell = route.replace(' (stated, unverified)', ', stated').replace(' (documented, not retrieved)', '')
        if k == 'nih-dietary-supplement-label-database-ds': oc = 'blocked, API 200'
        else: oc = outcome_code(outcome)
        setf(r, 'route_cell', route_cell, 'R1-M5: documented route (probes agent, summary.md)')
        setf(r, 'outcome_cell', oc, 'R1-M5: probe outcome of 2026-11-30, three passes (probes agent)')
        setf(r, 'live_status_20261130', outcome, 'R1-M5 (work/probes/summary.md)')
        json.dump(r, open(pth, 'w', encoding='utf8'), ensure_ascii=False, indent=1); applied += 1
print('probe outcomes applied to', applied, 'cards')
# PhytoHub answered 522 on every address on the only day probed: unavailable at the time of access
pth = os.path.join(OUT, 'phytohub.json'); r = json.load(open(pth, encoding='utf8'))
setf(r, 'access', 'broken (query interface when the host answers; HTTP 522 on every address on 2026-11-30)', 'R1-M5: unavailable at the time of access')
setf(r, 'route_cell', 'Query', 'R1-M5'); setf(r, 'outcome_cell', '522', 'R1-M5')
json.dump(r, open(pth, 'w', encoding='utf8'), ensure_ascii=False, indent=1)

with open(os.path.join(OUT, '_changes.tsv'), 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['key', 'field', 'old', 'new', 'reason']); w.writerows(log)
allc = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(OUT, '*.json')))]
from collections import Counter
print(len(old), 'submitted cards,', n_new, 'added at revision,', len(allc), 'in cards_rev;', len(log), 'field changes logged')
print('tiers:', Counter(c['tier'] for c in allc)); print('Tier B:', sorted(c['name'][:28] for c in allc if c['tier'] == 'B'))
print('types:', Counter(c['type'] for c in allc if c['tier'] != 'excluded'))
