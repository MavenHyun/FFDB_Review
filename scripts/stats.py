"""Summary statistics over reconciled/*.json for the Section 2.3/2.4 prose."""
import json,glob,os,re,sys
from collections import Counter
D=sys.argv[1]
rows=[json.load(open(p)) for p in sorted(glob.glob(f'{D}/*.json')) if not os.path.basename(p).startswith('_')]
n=len(rows); print('n =',n)
def has(r,field,needle): return any(needle in str(x).lower() for x in (r.get(field) or []))
def acc(r):
    a=str(r.get('access','')).lower()
    if 'broken' in a or ('none' in a and 'on request' in a): return 'unreachable or no release'
    if 'login' in a or 'key required' in a: return 'registration or key wall'
    if 'bulk' in a or 'github' in a or a.startswith('api'): return 'obtainable (bulk, repository or API)'
    if 'web search' in a: return 'query interface only'
    return 'other: '+a
print('type:',Counter(r['type'] for r in rows))
print('year:',Counter(str(r.get('year'))[:4] for r in rows))
yrs=[int(str(r['year'])[:4]) for r in rows if str(r.get('year'))[:4].isdigit()]
print('  with year',len(yrs),'; >=2022:',sum(y>=2022 for y in yrs),'; <2020:',sum(y<2020 for y in yrs))
print('scope:',Counter(r.get('scope') for r in rows))
print('food_row:',Counter(r.get('food_row') for r in rows))
print('food_id:',Counter(str(r.get('food_id')).split(' (')[0] for r in rows))
print('amounts:',Counter(str(r.get('amounts')).split(' (')[0] for r in rows))
print('cmp_ids any structure id (InChIKey/SMILES/PubChem/ChEBI/CAS/ChEMBL):',sum(1 for r in rows if any(has(r,'cmp_ids',x) for x in ['inchi','smiles','pubchem','chebi','cas','chembl'])),'; none:',sum(1 for r in rows if has(r,'cmp_ids','none')))
print('assoc F-C:',sum(has(r,'assoc','contains') for r in rows),' F/C-D:',sum(has(r,'assoc','disease') for r in rows),' C-T:',sum(has(r,'assoc','targets') for r in rows),' F-Dr:',sum(has(r,'assoc','drug') for r in rows),' F-Mi:',sum(has(r,'assoc','microbe') for r in rows),' C-M:',sum(has(r,'assoc','metabol') for r in rows),' Cit:',sum(has(r,'assoc','publication') for r in rows))
for q in ['amount','dose','direction','effect size','p-value','evidence type','population','citation','nothing']:
    print(f'  edge {q}:',sum(has(r,'edge',q) for r in rows))
print('ev_field:',Counter(str(r.get('ev_field')).split(' (')[0] for r in rows)); print('neg:',Counter(str(r.get('neg')).split(' (')[0] for r in rows))
for s in ['curated','aggregated','text-mined','predicted','wet-lab','label','crowd']: print(f'  source {s}:',sum(has(r,'source',s) for r in rows))
print('access class:',Counter(acc(r) for r in rows)); print('  walls:',[r['name'] for r in rows if acc(r).startswith('registration')])
print('live status:',Counter(re.sub(r'\D.*','',str(r.get('live_status'))) or str(r.get('live_status'))[:14] for r in rows))
def licfam(v):
    l=str(v or '').lower()
    if l.strip() in ('','?') or l.startswith('not stated') or l.startswith('not independently'): return 'not stated'
    # an article's own licence says nothing about the data, so drop those clauses first
    l='; '.join(c for c in re.split(r'[;,]',l) if 'article' not in c) or l
    if 'conflict' in l: return 'conflicting statements'
    if 'all rights' in l: return 'all rights reserved'
    if 'cc0' in l or 'public domain' in l: return 'public domain (CC0)'
    if re.search(r'cc[- ]by[- ]nc|non-?commercial|academic',l): return 'non-commercial (CC BY-NC family or terms)'
    if re.search(r'cc[- ]by[- ]sa|odbl',l): return 'share-alike (CC BY-SA, ODbL)'
    if re.search(r'cc[- ]by',l): return 'attribution (CC BY)'
    if re.search(r'\bmit\b|apache|eupl',l): return 'code licence only'
    return 'other terms'
lic=Counter(licfam(r.get('licence')) for r in rows)
print('licence:',lic); print('  by name:',sorted((r['name'],licfam(r.get('licence'))) for r in rows if licfam(r.get('licence'))!='not stated'))
print('confidence:',Counter(r.get('confidence') for r in rows))
print('exact counts available (foods|cmp|assoc):',sum(str(r.get('foods_how')).startswith('exact') for r in rows),sum(str(r.get('cmp_how')).startswith('exact') for r in rows),sum(str(r.get('assoc_how')).startswith('exact') for r in rows))
print('FoodOn as food id:',[r['name'] for r in rows if 'foodon' in str(r.get('food_id')).lower()])
print('dose anywhere:',[r['name'] for r in rows if has(r,'edge','dose')])
print('evidence type field yes/partial:',[(r['name'],r['ev_field']) for r in rows if str(r.get('ev_field')).startswith(('yes','partial'))])
print('negatives yes:',[r['name'] for r in rows if str(r.get('neg')).startswith('yes')])
print('unreachable:',[(r['name'],r.get('live_status')) for r in rows if acc(r).startswith('unreach')])
print('predicted:',[r['name'] for r in rows if has(r,'source','predicted')])
