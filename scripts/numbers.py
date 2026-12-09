"""Revision 2 (revision 1 pipeline): every survey figure used in the prose, computed from survey/cards_rev (excluded cards dropped).
Writes manuscript/numbers.tex (LaTeX macros), work/numbers.json (all sets) and supplement/S1_sensitivity.tex.
Statistic definitions reproduce survey/stats.py (substring tests on the card fields).
Run: python3 -I numbers.py <survey_dir> <manuscript_dir> <supplement_dir> <work_dir>"""
import json, glob, os, sys, re
from collections import Counter, OrderedDict
S, M, SUP, W = sys.argv[1:5]
cards = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(S, 'cards_rev', '*.json')))]
cards = [c for c in cards if not c.get('excluded')]
sub = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(S, 'cards', '*.json'))) if not os.path.basename(p).startswith('_')]
def has(r, field, needle): return any(needle in str(x).lower() for x in (r.get(field) or []))
def base(v): return str(v or '?').split(' (')[0].strip().lower()
def acc(r):
    """Access class from the DOCUMENTED route, the first route named in the card when several are listed."""
    a = str(r.get('access', '')).lower().split(';')[0].strip()
    if 'broken' in a or a.startswith('none') or 'on request' in a: return 'unreachable or no release'
    if a.startswith('bulk') or a.startswith('github') or (a.startswith('api') and 'key' not in a): return 'obtainable (bulk, repository or API)'
    if 'login' in a or 'key required' in a: return 'registration or key wall'
    if 'web search' in a: return 'query interface only'
    return 'other'
STRUCT = ['inchi', 'smiles', 'pubchem', 'chebi', 'cas', 'chembl']
def stats(rows):
    n = len(rows); d = OrderedDict()
    d['n'] = n
    d['types'] = len(set(r['type'] for r in rows))
    d['composition'] = sum(r['type'] == 'Composition' for r in rows)
    d['comp_measured'] = sum(r['type'] == 'Composition' and base(r.get('amounts')) in ('quantified', 'mixed') for r in rows)
    for t in ['Composition', 'Assertion store', 'Bioactive peptide', 'Interaction', 'Knowledge graph', 'Ontology', 'Microbiome', 'Supplement', 'Exposure', 'Product label', 'Regulatory register']:
        d['type_' + re.sub(r'\W', '', t)] = sum(r['type'] == t for r in rows)
    sc = Counter(base(r.get('scope')) for r in rows)
    d['stance_plain'] = sc.get('includes plain foods', 0); d['stance_formulated'] = sc.get('modified or formulated only', 0)
    d['stance_gated'] = sc.get('evidence-gated', 0); d['stance_none'] = sc.get('compositional, no functional-food concept', 0); d['stance_mixed'] = sc.get('mixed', 0)
    # revision 2 (Reviewer 1): how the definitional stance relates to the tiers
    d['stance_none_tier_a'] = sum(base(r.get('scope')) == 'compositional, no functional-food concept' and r.get('tier') == 'A' for r in rows)
    d['stance_none_tier_b'] = sum(base(r.get('scope')) == 'compositional, no functional-food concept' and r.get('tier') == 'B' for r in rows)
    d['stance_plain_tier_b'] = sum(base(r.get('scope')) == 'includes plain foods' and r.get('tier') == 'B' for r in rows)
    fid = [base(r.get('food_id')) for r in rows]
    d['food_id_shared'] = sum(f not in ('name only', 'none', 'not applicable', '?', 'n/a') for f in fid)
    d['food_id_name'] = sum(f == 'name only' for f in fid); d['food_id_none'] = sum(f == 'none' for f in fid); d['food_id_na'] = sum(f in ('not applicable', 'n/a') for f in fid)
    d['cmp_id_struct'] = sum(1 for r in rows if any(has(r, 'cmp_ids', x) for x in STRUCT))
    d['cmp_id_none'] = sum(1 for r in rows if has(r, 'cmp_ids', 'none')); d['cmp_id_unknown'] = sum(1 for r in rows if has(r, 'cmp_ids', '?'))
    d['cmp_id_na'] = sum(1 for r in rows if has(r, 'cmp_ids', 'not applicable'))
    for name, needle in [('assoc_fc', 'contains'), ('assoc_fcd', 'disease'), ('assoc_ct', 'targets'), ('assoc_fdr', 'drug'), ('assoc_fmi', 'microbe'), ('assoc_cm', 'metabol'), ('assoc_cit', 'publication')]:
        d[name] = sum(has(r, 'assoc', needle) for r in rows)
    for name, needle in [('edge_amount', 'amount'), ('edge_dose', 'dose'), ('edge_direction', 'direction'), ('edge_effect', 'effect size'), ('edge_potency', 'assay potency'), ('edge_p', 'p-value'), ('edge_evidence', 'evidence type'), ('edge_population', 'population'), ('edge_citation', 'citation'), ('edge_nothing', 'nothing')]:
        d[name] = sum(has(r, 'edge', needle) for r in rows)
    d['edge_dose_reg'] = sum(has(r, 'edge', 'dose') and r['type'] == 'Regulatory register' for r in rows)
    d['edge_population_reg'] = sum(has(r, 'edge', 'population') and r['type'] == 'Regulatory register' for r in rows)
    d['ev_field_yes'] = sum(base(r.get('ev_field')) == 'yes' for r in rows); d['ev_field_partial'] = sum(base(r.get('ev_field')) == 'partial' for r in rows)
    d['neg_yes'] = sum(base(r.get('neg')) == 'yes' for r in rows)
    tm = {r['key'] for r in rows if has(r, 'source', 'text-mined')}; pr = {r['key'] for r in rows if has(r, 'source', 'predicted')}
    d['src_tm'] = len(tm); d['src_pred'] = len(pr); d['src_both'] = len(tm & pr); d['src_tm_or_pred'] = len(tm | pr)
    ac = Counter(acc(r) for r in rows)
    d['acc_obtainable'] = ac.get('obtainable (bulk, repository or API)', 0); d['acc_query'] = ac.get('query interface only', 0)
    d['acc_wall'] = ac.get('registration or key wall', 0); d['acc_unreachable'] = ac.get('unreachable or no release', 0); d['acc_other'] = ac.get('other', 0)
    b = [base(r.get('bioavail')) for r in rows]
    d['bioavail_yes'] = sum(x == 'yes' for x in b); d['bioavail_partial'] = sum(x == 'partial' for x in b); d['bioavail_any'] = d['bioavail_yes'] + d['bioavail_partial']
    d['low_conf'] = sum(str(r.get('confidence', '')).lower().startswith('low') for r in rows)
    d['tier_b'] = sum(r.get('tier') == 'B' for r in rows); d['added'] = sum(bool(r.get('added_at_revision')) for r in rows)
    d['version_stated'] = sum(1 for r in rows if str(r.get('version') or '').strip() not in ('', '?', 'none', 'None'))
    return d
low = {r['key'] for r in cards if str(r.get('confidence', '')).lower().startswith('low')}
SETS = OrderedDict([
    ('submitted43', sub),
    ('all', cards),
    ('tierA', [r for r in cards if r.get('tier') == 'A']),
    ('noLow', [r for r in cards if r['key'] not in low]),
    ('tierAnoLow', [r for r in cards if r.get('tier') == 'A' and r['key'] not in low]),
    ('original42', [r for r in cards if not r.get('added_at_revision')]),
])
res = OrderedDict((k, stats(v)) for k, v in SETS.items())
os.makedirs(W, exist_ok=True); json.dump(res, open(os.path.join(W, 'numbers.json'), 'w'), indent=1)
WORDS = {0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten',11:'eleven',12:'twelve',13:'thirteen',14:'fourteen',15:'fifteen',16:'sixteen',17:'seventeen',18:'eighteen',19:'nineteen',20:'twenty'}
def word(n): return WORDS.get(n, str(n))
def camel(s): return ''.join(p.capitalize() for p in s.split('_'))
L = ['% Generated by survey/numbers.py from survey/cards_rev on the date below. Do not edit by hand.', '% \\nX = digits, \\nXw = word (for numbers up to twenty), \\tA... = Tier A only, \\sub... = the submitted 43.']
for setname, prefix in [('all', 'n'), ('tierA', 'tA'), ('submitted43', 'sub'), ('noLow', 'nL')]:
    for k, v in res[setname].items():
        L.append(f'\\newcommand{{\\{prefix}{camel(k)}}}{{{v}}}')
        L.append(f'\\newcommand{{\\{prefix}{camel(k)}w}}{{{word(v)}}}')
        L.append(f'\\newcommand{{\\{prefix}{camel(k)}W}}{{{word(v).capitalize()}}}')
# derived figures used in the prose
a = res['all']
L.append(f"\\newcommand{{\\nRes}}{{{a['n']}}}\\newcommand{{\\nResw}}{{{word(a['n'])}}}\\newcommand{{\\tARes}}{{{res['tierA']['n']}}}\\newcommand{{\\tAResw}}{{{word(res['tierA']['n'])}}}\\newcommand{{\\subRes}}{{{res['submitted43']['n']}}}")
L.append(f"\\newcommand{{\\nCmpIdNoneOrUnknown}}{{{a['cmp_id_none'] + a['cmp_id_unknown']}}}")
L.append(f"\\newcommand{{\\nStudyTypeAny}}{{{a['ev_field_yes'] + a['ev_field_partial']}}}")
L.append(f"\\newcommand{{\\nResWordCap}}{{{word(a['n']).capitalize()}}}")
open(os.path.join(M, 'numbers.tex'), 'w').write('\n'.join(L) + '\n')
# S7 sensitivity table
rowsdef = [('Resources', 'n'), ('Resource types', 'types'), ('Composition databases', 'composition'), ('Shared food identifier', 'food_id_shared'), ('Name string only', 'food_id_name'),
 ('Structure-resolvable compound identifier', 'cmp_id_struct'), ('No compound identifier (verified)', 'cmp_id_none'), ('Compound identifier could not be established', 'cmp_id_unknown'),
 ('Food contains compound', 'assoc_fc'), ('Citation on the association', 'edge_citation'), ('Amount', 'edge_amount'), ('Direction of effect', 'edge_direction'), ('Effect size', 'edge_effect'),
 ('Assay potency or activity label', 'edge_potency'), ('Dose', 'edge_dose'), ('Evidence type', 'edge_evidence'), ('Population', 'edge_population'), ('p-value', 'edge_p'), ('Nothing on the association', 'edge_nothing'),
 ('Study type stored (yes)', 'ev_field_yes'), ('Study type stored (partial)', 'ev_field_partial'), ('Negative results recorded', 'neg_yes'), ('Text-mined content', 'src_tm'), ('Predicted content', 'src_pred'), ('Both', 'src_both'), ('Text-mined or predicted', 'src_tm_or_pred'),
 ('Obtainable (bulk, repository or API)', 'acc_obtainable'), ('Query interface only', 'acc_query'), ('Registration or key wall', 'acc_wall'), ('Unavailable or no public release', 'acc_unreachable'),
 ('Bioavailability or metabolism data (yes)', 'bioavail_yes'), ('Bioavailability or metabolism data (partial)', 'bioavail_partial'), ('Low confidence', 'low_conf')]
cols = [('submitted43', 'Submitted (43)'), ('all', 'Revised, all'), ('tierA', 'Revised, Tier A'), ('noLow', 'Revised, without low confidence'), ('tierAnoLow', 'Tier A without low confidence')]
T = ['\\begin{longtable}{@{}J{70mm}' + 'J{30mm}' * len(cols) + '@{}}', '\\caption{Every headline figure of the survey for the submitted set and the revised set, for all resources and for Tier A only, with and without the low-confidence entries}\\\\', '\\toprule', 'Figure & ' + ' & '.join(c[1] for c in cols) + '\\\\', '\\midrule', '\\endfirsthead', '\\toprule', 'Figure & ' + ' & '.join(c[1] for c in cols) + '\\\\', '\\midrule', '\\endhead', '\\bottomrule', '\\endlastfoot']
for lab, k in rowsdef:
    T.append(lab + ' & ' + ' & '.join(('not coded' if (c[0] == 'submitted43' and k.startswith('bioavail')) else str(res[c[0]][k])) for c in cols) + '\\\\')
T.append('\\end{longtable}')
T.append('\\footnotesize Tier A resources have a functional dimension (an association with a biological activity, a health effect or an interaction, a bioactive component class beyond nutrient-table fields, or the status of a supplement resource or regulatory register). The submitted set includes IRACEMA; the revised set excludes it and adds the resources inspected at revision. The bioavailability axis did not exist at submission, so its rows read not coded for the submitted set. Access classes follow the documented route and the probe outcome recorded in the cards.')
open(os.path.join(SUP, 'S1_sensitivity.tex'), 'w').write('\n'.join(T) + '\n')
for setname in res: print(setname, {k: res[setname][k] for k in ['n', 'types', 'composition', 'food_id_shared', 'food_id_name', 'cmp_id_struct', 'cmp_id_none', 'cmp_id_unknown', 'edge_citation', 'edge_amount', 'edge_direction', 'edge_effect', 'edge_potency', 'edge_dose', 'edge_evidence', 'edge_population', 'edge_p', 'edge_nothing', 'ev_field_yes', 'ev_field_partial', 'neg_yes', 'src_tm', 'src_pred', 'src_both', 'src_tm_or_pred', 'acc_obtainable', 'acc_query', 'acc_wall', 'acc_unreachable', 'acc_other', 'bioavail_yes', 'bioavail_partial', 'low_conf', 'tier_b']})
