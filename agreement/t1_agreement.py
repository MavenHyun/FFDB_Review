"""Task 1 (R1-M4). Recompute the per-field inter-inspector agreement with the definition in
survey/_agreement.json, confirm or correct the stored counts, and add Cohen's kappa (single-valued
fields), mean Jaccard (set-valued fields) and percent-within-10% (counts).
Run: python3 -I t1_agreement.py <cards_dir> <forms_dir> <out_dir>
Outputs: S4_agreement.tsv, t1_agreement_details.json, t1_stored_vs_recomputed.tsv
"""
import sys, os, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

cards_dir, forms_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
cards = C.load_cards(cards_dir)
A, B = C.load_forms(forms_dir)
agr = os.path.join(os.path.dirname(cards_dir.rstrip('/')), '_agreement.json')
if not os.path.exists(agr):  # deposit layout: the definition sits next to this script
    agr = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_agreement.json')
stored = json.load(open(agr, encoding='utf-8'))['fields']
names = sorted(A.keys())
assert set(A) == set(B) == {r['name'] for r in cards}, 'form keys and card names differ'

SINGLE = ['access', 'schema_doc', 'food_row', 'food_id', 'amounts', 'ev_field', 'neg']
SETS = ['foods', 'components', 'cmp_ids', 'entities', 'assoc', 'edge', 'source', 'formats']
COUNTS = ['s_foods', 's_cmp', 's_assoc', 's_other', 's_pub']

def kappa(pairs):
    """Cohen's kappa over (a,b) category pairs; None when pe == 1 (one category only)."""
    n = len(pairs)
    if n == 0:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] / n * cb[c] / n for c in set(ca) | set(cb))
    if abs(1 - pe) < 1e-12:
        return None
    return (po - pe) / (1 - pe)

details = {}
rows = []
cmp_rows = []

def record(field, compared, agree, stat_name, stat, note, disagreements):
    pct = round(100 * agree / compared, 1) if compared else ''
    st = stored.get(field, {})
    s_c, s_a = st.get('compared'), st.get('agree')
    status = 'matches stored' if (s_c == compared and s_a == agree) else f'stored {s_c}/{s_a}'
    rows.append([field, compared, agree, pct, '' if stat is None else (f'{stat:.2f}' if isinstance(stat, float) else stat), f'{stat_name}; {status}; {note}'.strip('; ')])
    cmp_rows.append([field, s_c, s_a, compared, agree, status])
    details[field] = {'compared': compared, 'agree': agree, 'percent': pct, stat_name: stat, 'stored': st, 'disagreements': disagreements}

# single-valued categorical
for f in SINGLE:
    pairs, dis = [], []
    for n in names:
        a, b = C.norm_str(A[n].get(f)), C.norm_str(B[n].get(f))
        if a is None or b is None:
            continue
        pairs.append((a, b))
        if a != b:
            dis.append({'resource': n, '01': a, '02': b})
    k = kappa(pairs)
    cats = sorted({x for p in pairs for x in p})
    record(f, len(pairs), sum(a == b for a, b in pairs), 'kappa', k,
           f'{len(cats)} categories seen' + ('; kappa undefined, one category only' if k is None and pairs else ''), dis)

# licence family (stats.py's licfam on both raw strings; variant B drops 'not stated' answers)
for variant in ('A', 'B', 'C'):
    pairs, dis = [], []
    for n in names:
        ra, rb = A[n].get('licence'), B[n].get('licence')
        if C.norm_str(ra) is None or C.norm_str(rb) is None:
            continue
        a, b = C.licfam(ra), C.licfam(rb)
        if variant == 'B' and ('not stated' in (a, b)):
            continue
        if variant == 'C' and ({a, b} & {'not stated', 'other terms'}):
            continue
        pairs.append((a, b))
        if a != b:
            dis.append({'resource': n, '01': f'{a} <- {ra}', '02': f'{b} <- {rb}'})
    fname = {'A': 'licence_family', 'B': 'licence_family_variantB', 'C': 'licence_family_variantC'}[variant]
    note = {'A': 'licfam() of stats.py applied to both raw strings where both are non-blank',
            'B': 'as A, but pairs where either family is "not stated" are dropped (unverified licences are not answers)',
            'C': 'as A, but only pairs where both inspectors named a licence instrument (families other than "not stated" and "other terms")'}[variant]
    record(fname, len(pairs), sum(a == b for a, b in pairs), 'kappa', kappa(pairs), note, dis)

# set-valued
for f in SETS:
    pairs, dis, jac = [], [], []
    for n in names:
        a, b = C.norm_set(A[n].get(f)), C.norm_set(B[n].get(f))
        if a is None or b is None:
            continue
        pairs.append((a, b))
        j = len(a & b) / len(a | b)
        jac.append(j)
        if a != b:
            dis.append({'resource': n, '01': sorted(a), '02': sorted(b), 'jaccard': round(j, 2)})
    mj = sum(jac) / len(jac) if jac else None
    record(f, len(pairs), sum(a == b for a, b in pairs), 'mean Jaccard', mj,
           'exact-set agreement in the agree column; Jaccard = |A and B| / |A or B| per resource', dis)

# counts: same leading number; within 10 percent of the larger value
for f in COUNTS:
    pairs, dis, w10 = [], [], 0
    for n in names:
        a, b = C.lead_num(A[n].get(f)), C.lead_num(B[n].get(f))
        if a is None or b is None:
            continue
        pairs.append((a, b))
        within = abs(a - b) / max(a, b) <= 0.10 if max(a, b) > 0 else a == b
        w10 += within
        if a != b:
            dis.append({'resource': n, '01': A[n].get(f), '02': B[n].get(f), 'within_10pct': within})
    st = stored.get(f, {})
    agree = sum(a == b for a, b in pairs)
    pct10 = round(100 * w10 / len(pairs), 1) if pairs else ''
    status = 'matches stored' if (st.get('compared') == len(pairs) and st.get('agree') == agree and st.get('within_10pct') == w10) else f"stored {st.get('compared')}/{st.get('agree')}/within10 {st.get('within_10pct')}"
    rows.append([f, len(pairs), agree, round(100 * agree / len(pairs), 1) if pairs else '', f'{w10} within 10% ({pct10}%)', f'leading-number equality; {status}'])
    cmp_rows.append([f, st.get('compared'), st.get('agree'), len(pairs), agree, status + f"; within10 recomputed {w10}"])
    details[f] = {'compared': len(pairs), 'agree': agree, 'within_10pct': w10, 'stored': st, 'disagreements': dis}

# thin forms (inspector gave almost nothing): count filled fields per inspector per resource
def filled(e):
    return sum(1 for k, v in e.items() if k not in ('inspector', 'minutes', 'date', 'cmd', 'notes') and C.norm_str(v if not isinstance(v, list) else ' '.join(map(str, v))) is not None)
thin = {'inspector_01_thin': [n for n in names if filled(A[n]) <= 3], 'inspector_02_thin': [n for n in names if filled(B[n]) <= 3]}
details['_thin_forms'] = thin

C.tsv(os.path.join(out, 'S4_agreement.tsv'), ['field', 'compared', 'agree', 'percent', 'kappa_or_jaccard', 'note'], rows)
C.tsv(os.path.join(out, 't1_stored_vs_recomputed.tsv'), ['field', 'stored_compared', 'stored_agree', 'recomputed_compared', 'recomputed_agree', 'status'], cmp_rows)
json.dump(details, open(os.path.join(out, 't1_agreement_details.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in rows:
    print('\t'.join(map(str, r)))
print('thin forms:', thin)
