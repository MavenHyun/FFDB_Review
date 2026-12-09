import json, time, urllib.parse, urllib.request, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'oa_raw.json')
QS=[
 'functional food database','bioactive compound database','food bioactive database',
 'bioactive peptide database food','nutraceutical database','phytochemical database',
 'food drug interaction database','dietary supplement database','food knowledge graph',
 'nutrition knowledge graph','food ontology','food microbiome database',
 'precision nutrition database','polyphenol database','food composition bioactive database',
 'functional ingredient database','health functional food database','edible plant database bioactive',
 'food peptide web server','food compound disease database','food health database text mining',
 'antioxidant compound database food','probiotic genome database','food metabolite database',
]
def oa(q):
    url='https://api.openalex.org/works?'+urllib.parse.urlencode({
      'filter':'title_and_abstract.search:'+q,'per-page':'50',  # the mailto parameter (contact e-mail) was removed from the public copy
      'select':'id,doi,display_name,publication_year,primary_location,open_access,type'})
    req=urllib.request.Request(url, headers={'User-Agent':'ffdb-review/1.0'})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
res={}
for q in QS:
    try:
        d=oa(q); print(d['meta']['count'],'::',q, flush=True)
        for w in d['results']:
            res[w['id']]={'id':w['id'],'doi':w.get('doi'),'title':w.get('display_name'),
              'year':w.get('publication_year'),
              'venue':((w.get('primary_location') or {}).get('source') or {}).get('display_name'),
              'oa':(w.get('open_access') or {}).get('oa_status'),'type':w.get('type')}
    except Exception as e: print('ERR',q,e, flush=True)
    time.sleep(0.4)
json.dump(list(res.values()),open(OUT,'w'),ensure_ascii=False,indent=1)
print('TOTAL',len(res))
