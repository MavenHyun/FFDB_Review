import json, time, urllib.parse, urllib.request, os, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'epmc_raw.json')
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

QUERIES = [
 '(TITLE:"functional food" AND TITLE:database)',
 '(TITLE:"bioactive" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"bioactive peptide" AND TITLE:database)',
 '(TITLE:"food-derived peptide" OR TITLE:"food derived peptides") AND TITLE:database',
 '(TITLE:phytochemical AND TITLE:database)',
 '(TITLE:nutraceutical AND TITLE:database)',
 '(TITLE:"food composition" AND TITLE:database)',
 '(TITLE:"dietary supplement" AND TITLE:database)',
 '(TITLE:"food" AND TITLE:"knowledge graph")',
 '(TITLE:nutrition AND TITLE:"knowledge graph")',
 '(TITLE:"food ontology") OR (TITLE:FoodOn)',
 '(TITLE:"food microbiome" AND TITLE:database)',
 '(TITLE:"precision nutrition" AND TITLE:database)',
 '(TITLE:"food-drug interaction" OR TITLE:"food drug interactions")',
 '(TITLE:"herb" AND TITLE:database AND ABSTRACT:bioactive)',
 '(TITLE:polyphenol AND TITLE:database)',
 '(TITLE:flavonoid AND TITLE:database)',
 '(TITLE:"antioxidant peptide" AND TITLE:database)',
 '(TITLE:"antimicrobial peptide" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"milk" AND TITLE:peptide AND TITLE:database)',
 '(TITLE:"probiotic" AND TITLE:database)',
 '(TITLE:"prebiotic" AND TITLE:database)',
 '(TITLE:"traditional Chinese medicine" AND TITLE:"food" AND TITLE:database)',
 '(TITLE:"medicinal plant" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"food safety" AND TITLE:database AND ABSTRACT:bioactive)',
 '(TITLE:"foodomics")',
 '(TITLE:"metabolome" AND TITLE:food AND TITLE:database)',
 '(TITLE:"food metabolome") OR (TITLE:FooDB)',
 '(TITLE:"health claim" AND TITLE:database)',
 '(TITLE:"text mining" AND ABSTRACT:food AND ABSTRACT:database AND ABSTRACT:bioactive)',
 '(TITLE:"diet" AND TITLE:"disease" AND TITLE:database)',
 '(TITLE:"food" AND TITLE:"bioactivity" AND TITLE:database)',
 '(TITLE:"plant" AND TITLE:"metabolite" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"edible" AND TITLE:database)',
 '(TITLE:"spice" OR TITLE:"herbs") AND TITLE:database AND ABSTRACT:bioactive',
 '(TITLE:"carotenoid" AND TITLE:database)',
 '(TITLE:"glucosinolate" AND TITLE:database)',
 '(TITLE:"dietary fiber" AND TITLE:database)',
 '(TITLE:"anti-inflammatory" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"peptide" AND TITLE:database AND ABSTRACT:"food protein")',
 '(TITLE:"natural product" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"food" AND TITLE:database AND TITLE:"machine learning")',
 '(TITLE:"nutrient" AND TITLE:"gene" AND TITLE:database)',
 '(TITLE:nutrigenomics AND TITLE:database)',
 '(TITLE:"bioavailability" AND TITLE:database AND ABSTRACT:food)',
 '(TITLE:"food allergen" AND TITLE:database)',
 '(TITLE:"fermented food" AND TITLE:database)',
 '(TITLE:"seaweed" OR TITLE:"algae") AND TITLE:database AND ABSTRACT:bioactive',
 '(TITLE:"mushroom" AND TITLE:database AND ABSTRACT:bioactive)',
 '(TITLE:"honey" OR TITLE:"propolis") AND TITLE:database',
 '(TITLE:"insect" AND TITLE:database AND ABSTRACT:"food")',
 '(TITLE:"phenol-explorer") OR (TITLE:"Phenol Explorer")',
 '(TITLE:"food" AND TITLE:"compound" AND TITLE:database)',
 '(ABSTRACT:"functional food database")',
 '(ABSTRACT:"database of bioactive compounds")',
 '(ABSTRACT:"bioactive peptide database")',
 '(ABSTRACT:"nutraceutical database")',
 '(ABSTRACT:"food-bioactive")',
 '(TITLE:"food" AND TITLE:"repository" AND ABSTRACT:bioactive)',
 '(TITLE:"webserver" OR TITLE:"web server" OR TITLE:"web-based platform") AND ABSTRACT:"food" AND ABSTRACT:"bioactive"',
]

def fetch(q, page=1, size=100):
    params = {'query': q, 'format':'json', 'pageSize':str(size), 'resultType':'core'}
    if page>1: params['page']=str(page)
    url = BASE + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent':'ffdb-review/1.0'  # contact e-mail removed from the public copy})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

all_res = {}
for i,q in enumerate(QUERIES):
    try:
        d = fetch(q)
        hits = d.get('resultList',{}).get('result',[])
        print(f"[{i+1}/{len(QUERIES)}] {d.get('hitCount')} :: {q[:70]}", flush=True)
        for h in hits:
            key = h.get('doi') or h.get('id')
            if not key: continue
            if key in all_res:
                all_res[key].setdefault('_q',[]).append(q)
                continue
            all_res[key] = {
              'doi': h.get('doi'), 'pmid': h.get('pmid'), 'pmcid': h.get('pmcid'),
              'title': h.get('title'), 'year': h.get('pubYear'),
              'journal': (h.get('journalInfo') or {}).get('journal',{}).get('title'),
              'abstract': (h.get('abstractText') or '')[:4000],
              'isOpenAccess': h.get('isOpenAccess'),
              'fullTextUrls': [u.get('url') for u in (h.get('fullTextUrlList') or {}).get('fullTextUrl',[])][:3],
              '_q':[q],
            }
    except Exception as e:
        print(f"ERR {q[:50]}: {e}", flush=True)
    time.sleep(0.5)

json.dump(list(all_res.values()), open(OUT,'w'), ensure_ascii=False, indent=1)
print("TOTAL unique:", len(all_res), "->", OUT)
