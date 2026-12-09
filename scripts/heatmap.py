"""Revision 2, Figure 3 (the schema-coverage heatmap; Supplementary Figure S1 at revision 1) and the comprehensive-FFDB score.
Reads survey/cards_rev (excluded cards dropped), codes every resource on the 18 schema fields (0, 0.5, 1; rules below,
after work/stats/heatmap_legend.md), computes the eight-criterion score of a minimally adequate FFDB record, and draws
manuscript/figures/fig3_heatmap.pdf. Also writes work/scores_rev.tsv and work/heatmap_rev.tsv.
Run: python3 -I heatmap.py <survey_dir> <figures_dir> <work_dir>"""
import json, glob, os, sys, csv
S, F, W = sys.argv[1:4]
cards = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(S, 'cards_rev', '*.json')))]
cards = [c for c in cards if not c.get('excluded')]
def has(r, f, n): return any(n in str(x).lower() for x in (r.get(f) or []))
def base(v): return str(v or '?').split(' (')[0].strip().lower()
STRUCT = ['inchi', 'smiles', 'pubchem', 'chebi', 'cas', 'chembl']
BIO = ['polyphenol', 'carotenoid', 'peptide', 'glucosinolate', 'phytosterol', 'alkaloid', 'terpenoid', 'organosulfur', 'live strain', 'postbiotic']
NUTR = ['vitamin', 'fibre', 'fiber', 'fatty']
def units_ok(r):
    u = str(r.get('units') or '').strip().lower(); return not (u in ('', '?') or u.startswith('none') or u.startswith('no '))
def ntypes(r): 
    ft = r.get('food_types'); ft = ft if isinstance(ft, list) else [x.strip() for x in str(ft or '').split(';') if x.strip() and x.strip() != '?']
    return len(ft)
def code(r):
    c = {}
    c['stance'] = 1 if r.get('tier') == 'A' else 0.5
    n = ntypes(r); c['food_types'] = 1 if n >= 2 else (0.5 if n == 1 else 0)
    fr = base(r.get('food_row')); c['food_row'] = 0 if fr in ('not applicable', 'n/a', '?') else (0.5 if fr in ('peptide sequence', 'strain') else 1)
    fi = base(r.get('food_id')); c['food_id'] = 0 if fi in ('none', 'not applicable', 'n/a', '?') else (0.5 if fi == 'name only' else 1)
    comps = [str(x).lower() for x in (r.get('components') or [])]
    c['components'] = 1 if any(any(b in x for b in BIO) for x in comps) else (0.5 if any(any(k in x for k in NUTR) for x in comps) else 0)
    am = base(r.get('amounts')); c['amounts'] = 1 if am == 'quantified' else (0.5 if am == 'mixed' else 0)
    c['units'] = 1 if (am in ('quantified', 'mixed') and units_ok(r)) else (0.5 if units_ok(r) else 0)
    c['compound_ids'] = 1 if any(has(r, 'cmp_ids', x) for x in STRUCT) else 0
    ents = [x for x in (r.get('entities') or []) if str(x) not in ('?', '–', 'none')]; c['other_entities'] = 1 if len(ents) >= 3 else (0.5 if ents else 0)
    assoc = ' '.join(str(x).lower() for x in (r.get('assoc') or []))
    c['associations'] = 1 if any(k in assoc for k in ('disease', 'targets', 'drug', 'metabol', 'microbe')) else (0.5 if ('contains' in assoc or 'publication' in assoc) else 0)
    edge = ' '.join(str(x).lower() for x in (r.get('edge') or []))
    c['edge_qualifiers'] = 1 if any(k in edge for k in ('dose', 'direction', 'effect size', 'p-value', 'evidence type', 'population', 'assay potency')) else (0.5 if ('citation' in edge or 'amount' in edge) else 0)
    src = ' '.join(str(x).lower() for x in (r.get('source') or []))
    if 'text-mined' in src or 'predicted' in src:
        c['source_provenance'] = 1 if r['key'] in ('foodb', 'foodatlas', 'usda-expanded-flavonoid-db-1-1') else (0 if r['key'] == 'forestfoodkg' else 0.5)
    else: c['source_provenance'] = 1
    ev = base(r.get('ev_field')); c['evidence_type_field'] = 1 if ev == 'yes' else (0.5 if ev == 'partial' else 0)
    c['negatives'] = 1 if base(r.get('neg')) == 'yes' else 0
    a = str(r.get('access', '')).lower().split(';')[0].strip()
    c['access'] = 0 if ('broken' in a or a.startswith('none') or 'on request' in a) else (1 if (a.startswith('bulk') or a.startswith('github') or (a.startswith('api') and 'key' not in a)) else 0.5)
    fm = ' '.join(str(x).lower() for x in (r.get('formats') or []))
    c['format'] = 1 if any(k in fm for k in ('csv', 'json', 'sql', 'owl', 'xlsx', 'parquet', 'access')) else (0.5 if any(k in fm for k in ('sdf', 'fasta')) else 0)
    v = str(r.get('version') or '').strip().lower(); c['version'] = 0 if v in ('', '?', 'none') else (0.5 if any(k in v for k in ('commit', 'snapshot', 'update', 'paper', 'registry', 'accessed')) else 1)
    b = base(r.get('bioavail')); c['bioavailability'] = 1 if b == 'yes' else (0.5 if b == 'partial' else 0)
    return c
def score(r):
    s = {}
    s['shared food identifier'] = int(base(r.get('food_id')) not in ('name only', 'none', 'not applicable', 'n/a', '?'))
    s['resolvable compound identifier'] = int(any(has(r, 'cmp_ids', x) for x in STRUCT))
    s['quantified amount with units'] = int(base(r.get('amounts')) in ('quantified', 'mixed') and units_ok(r))
    s['dose'] = int(has(r, 'edge', 'dose')); s['direction'] = int(has(r, 'edge', 'direction'))
    s['study type'] = int(base(r.get('ev_field')) in ('yes', 'partial')); s['population'] = int(has(r, 'edge', 'population'))
    s['per-record provenance'] = int(has(r, 'edge', 'citation') or r['key'] in ('foodb', 'foodatlas'))
    return s
FIELDS = ['stance', 'food_types', 'food_row', 'food_id', 'components', 'amounts', 'units', 'compound_ids', 'other_entities', 'associations', 'edge_qualifiers', 'source_provenance', 'evidence_type_field', 'negatives', 'access', 'format', 'version', 'bioavailability']
LABELS = ['Definitional stance', 'Food types', 'Unit of food record', 'Food identifier', 'Component classes', 'Amounts', 'Units', 'Compound identifiers', 'Other entities', 'Associations', 'Edge qualifiers', 'Source of records', 'Evidence type field', 'Negative results', 'Access route', 'Format', 'Version', 'Bioavailability']
rows = []
for r in cards:
    c = code(r); s = score(r); rows.append((r, c, s, sum(s.values())))
rows.sort(key=lambda x: (-x[3], -sum(x[1].values()), x[0]['name'].lower()))
os.makedirs(W, exist_ok=True)
with open(os.path.join(W, 'scores_rev.tsv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['key', 'name', 'type', 'tier'] + list(rows[0][2].keys()) + ['score_of_8', 'missing'])
    for r, c, s, t in rows: w.writerow([r['key'], r['name'], r['type'], r.get('tier')] + list(s.values()) + [t, '; '.join(k for k, v in s.items() if not v)])
with open(os.path.join(W, 'heatmap_rev.tsv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['key', 'name', 'type', 'score_of_8'] + FIELDS)
    for r, c, s, t in rows: w.writerow([r['key'], r['name'], r['type'], t] + [c[k] for k in FIELDS])
from collections import Counter
dist = Counter(t for *_, t in rows); print('score distribution:', dict(sorted(dist.items())))
WORDS = {0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten',11:'eleven',12:'twelve',13:'thirteen',14:'fourteen',15:'fifteen',16:'sixteen',17:'seventeen',18:'eighteen',19:'nineteen',20:'twenty'}
NAMEW = ['Zero','One','Two','Three','Four','Five','Six','Seven','Eight']
SH = {'exposome-explorer-2-0': 'Exposome-Explorer', 'mfds-hff-functional-ingredients': 'the MFDS functional ingredient register', 'mfds-hff-product-notifications': 'the MFDS product notification register', 'eu-register-of-nutrition-and-health-claims': 'the EU Register', 'japan-foods-with-function-claims-database': "Japan's Foods with Function Claims database", 'japan-foshu-permitted-product-list': "Japan's FOSHU list", 'dr-dukes-phytochemical-ethnobotanical': "Dr. Duke's databases"}
L = ['% Generated by survey/heatmap.py: comprehensive-FFDB scores (eight criteria) for the prose. Do not edit by hand.']
for k in range(9):
    L.append(f'\\newcommand{{\\nScore{NAMEW[k]}}}{{{dist.get(k, 0)}}}\\newcommand{{\\nScore{NAMEW[k]}w}}{{{WORDS.get(dist.get(k, 0), str(dist.get(k, 0)))}}}')
top = max(t for *_, t in rows); L.append(f'\\newcommand{{\\nScoreMax}}{{{top}}}\\newcommand{{\\nScoreMaxw}}{{{WORDS[top]}}}')
def nm(r): return SH.get(r['key'], r['name'].split(' (')[0])
by = {}
for r, c, s, t in rows: by.setdefault(t, []).append(nm(r))
for t in sorted(by, reverse=True)[:3]:
    names = by[t]; txt = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
    L.append(f'\\newcommand{{\\ScoreNames{NAMEW[t]}}}{{{txt}}}')
L.append(f'\\newcommand{{\\nScoreAtLeastFour}}{{{sum(1 for *_, t in rows if t >= 4)}}}\\newcommand{{\\nScoreAtMostTwo}}{{{sum(1 for *_, t in rows if t <= 2)}}}')
# which criterion is missing most often among the top scorers (score >= 5)
missing = Counter(k for r, c, s, t in rows if t >= 5 for k, v in s.items() if not v)
L.append(f"\\newcommand{{\\ScoreMissingTop}}{{{missing.most_common(1)[0][0] if missing else '?'}}}")
open(os.path.join(F, '..', 'scores.tex'), 'w').write('\n'.join(L) + '\n')
print('top:', [(r['name'][:30], t) for r, c, s, t in rows[:8]])
# ---- figure
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.colors import ListedColormap, BoundaryNorm
SHORT = {'usda-flavonoid-db-3-3': 'USDA flavonoid database 3.3', 'usda-isoflavone-db-2-1': 'USDA isoflavone database 2.1', 'usda-proanthocyanidin-db-2-1': 'USDA proanthocyanidin database 2.1', 'usda-expanded-flavonoid-db-1-1': 'USDA expanded flavonoid database 1.1', 'dietary-supplement-ingredient-database': 'DSID', 'dr-dukes-phytochemical-ethnobotanical': "Dr. Duke's databases", 'eu-register-of-nutrition-and-health-claims': 'EU Register of health claims', 'japan-foshu-permitted-product-list': 'Japan FOSHU list', 'japan-foods-with-function-claims-database': 'Japan Foods with Function Claims', 'mfds-hff-functional-ingredients': 'MFDS HFF functional ingredients', 'mfds-hff-product-notifications': 'MFDS HFF product notifications', 'about-herbs': 'About Herbs (MSKCC)', 'k-find-db-mfds': 'K-FIND', 'mbpdb-milk-bioactive-peptide-database': 'MBPDB', 'nih-dietary-supplement-label-database-ds': 'NIH DSLD', 'exposome-explorer-2-0': 'Exposome-Explorer', 'foodmicrobionet-v4': 'FoodMicrobionet', 'phenol-explorer-3-0': 'Phenol-Explorer', 'nutrichem-2-0': 'NutriChem', 'imppat-3-0': 'IMPPAT 3.0', 'idisk2-0': 'iDISK2.0', 'dianat-db-v2': 'DiaNat-DB-v2', 'epi-food-chemical-database': 'Epi Food Chemical Database', 'nice-food-kg': 'NICE-Food KG'}
names = [SHORT.get(r['key'], r['name'].split(' (')[0]) for r, *_ in rows]
M = np.array([[c[k] for k in FIELDS] for r, c, s, t in rows])
fig, ax = plt.subplots(figsize=(5.2, 7.8))   # revision 2: drawn at the size of the JNH text column (Figure 3, 376 pt wide), so the labels keep their point size
cmap = ListedColormap(['#f2f2f2', '#9ecae1', '#2171b5']); norm = BoundaryNorm([-0.25, 0.25, 0.75, 1.25], cmap.N)
ax.imshow(M, cmap=cmap, norm=norm, aspect='auto')
ax.set_xticks(range(len(FIELDS))); ax.set_xticklabels(LABELS, rotation=60, ha='right', fontsize=6.3)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{n}  [{t}]" for n, (r, c, s, t) in zip(names, rows)], fontsize=5.8)
ax.set_xticks(np.arange(-0.5, len(FIELDS), 1), minor=True); ax.set_yticks(np.arange(-0.5, len(rows), 1), minor=True)
ax.grid(which='minor', color='white', linewidth=0.6); ax.tick_params(which='both', length=0)
for sp in ax.spines.values(): sp.set_visible(False)
ax.xaxis.tick_top(); ax.xaxis.set_label_position('top')
plt.setp(ax.get_xticklabels(), rotation=60, ha='left', rotation_mode='anchor')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color='#2171b5', label='field filled as an AI consumer needs it'), Patch(color='#9ecae1', label='partly filled or weaker form'), Patch(color='#f2f2f2', label='absent, not applicable or not established')],
          loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=1, fontsize=6.5, frameon=False)
plt.tight_layout(); plt.savefig(os.path.join(F, 'fig3_heatmap.pdf')); plt.savefig('/tmp/fig3.png', dpi=110)
print('figure written;', len(rows), 'rows x', len(FIELDS), 'fields')
