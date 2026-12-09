"""Shared helpers for the stats agent's scripts (revision1/work/stats).
Read-only inputs: survey/cards/*.json, survey/forms/inspector_0?.json.
Import with: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common
"""
import json, glob, os, re

# ---------- loading ----------
def load_cards(cards_dir):
    rows = []
    for p in sorted(glob.glob(os.path.join(cards_dir, '*.json'))):
        if os.path.basename(p).startswith('_'):
            continue
        rows.append(json.load(open(p, encoding='utf-8')))
    return rows

def load_forms(forms_dir):
    a = json.load(open(os.path.join(forms_dir, 'inspector_01.json'), encoding='utf-8'))
    b = json.load(open(os.path.join(forms_dir, 'inspector_02.json'), encoding='utf-8'))
    return a, b

def load_md(cards_dir, key):
    p = os.path.join(cards_dir, key + '.md')
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''

# ---------- normalisation (the _agreement.json definition) ----------
def norm_str(v):
    """lower-cased stripped string; None for blank, '?' or missing (= no answer)."""
    if v is None:
        return None
    s = str(v).strip()
    if s in ('', '?'):
        return None
    return s.lower()

def norm_set(v):
    """set of lower-cased stripped elements, dropping blanks and '?'; None if nothing is left."""
    if v is None:
        return None
    if isinstance(v, str):
        v = [v]
    s = {str(x).strip().lower() for x in v if str(x).strip() not in ('', '?')}
    return s or None

_NUM = re.compile(r'(\d[\d,]*(?:\.\d+)?)')
def lead_num(v):
    """the leading number of a count string (commas allowed); None if there is none."""
    if v is None:
        return None
    s = str(v).strip()
    if s in ('', '?'):
        return None
    m = _NUM.search(s)
    if not m:
        return None
    try:
        return float(m.group(1).replace(',', ''))
    except ValueError:
        return None

# ---------- vocabularies from stats.py (copied verbatim so the numbers reproduce) ----------
def licfam(v):
    l = str(v or '').lower()
    if l.strip() in ('', '?') or l.startswith('not stated') or l.startswith('not independently'):
        return 'not stated'
    # an article's own licence says nothing about the data, so drop those clauses first
    l = '; '.join(c for c in re.split(r'[;,]', l) if 'article' not in c) or l
    if 'conflict' in l: return 'conflicting statements'
    if 'all rights' in l: return 'all rights reserved'
    if 'cc0' in l or 'public domain' in l: return 'public domain (CC0)'
    if re.search(r'cc[- ]by[- ]nc|non-?commercial|academic', l): return 'non-commercial (CC BY-NC family or terms)'
    if re.search(r'cc[- ]by[- ]sa|odbl', l): return 'share-alike (CC BY-SA, ODbL)'
    if re.search(r'cc[- ]by', l): return 'attribution (CC BY)'
    if re.search(r'\bmit\b|apache|eupl', l): return 'code licence only'
    return 'other terms'

def acc(r):
    """stats.py's access class."""
    a = str(r.get('access', '')).lower()
    if 'broken' in a or ('none' in a and 'on request' in a): return 'unreachable or no release'
    if 'login' in a or 'key required' in a: return 'registration or key wall'
    if 'bulk' in a or 'github' in a or a.startswith('api'): return 'obtainable (bulk, repository or API)'
    if 'web search' in a: return 'query interface only'
    return 'other: ' + a

def has(r, field, needle):
    return any(needle in str(x).lower() for x in (r.get(field) or []))

def base(v):
    """the vocabulary token before any bracketed qualifier, e.g. 'quantified (intake ...)' -> 'quantified'."""
    return str(v if v is not None else '?').split(' (')[0].strip()

STRUCT_IDS = ['inchi', 'smiles', 'pubchem', 'chebi', 'cas', 'chembl']
def has_struct_id(r):
    return any(has(r, 'cmp_ids', x) for x in STRUCT_IDS)

TIER_B_SCOPE = 'compositional, no functional-food concept'
def tier(r):
    s = str(r.get('scope', ''))
    if s.startswith('not applicable'):
        return 'excluded'
    if s.startswith(TIER_B_SCOPE):
        return 'B'
    return 'A'

BIOACTIVE_CLASSES = ['polyphenols', 'carotenoids', 'peptides', 'glucosinolates', 'phytosterols', 'alkaloids', 'terpenoids', 'organosulfur']
HEALTH_ASSOC = ['disease', 'targets', 'drug']   # F/C-D, C-T, F-Dr

def tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join('' if x is None else str(x).replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
