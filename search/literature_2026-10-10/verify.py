import json, time, urllib.parse, urllib.request, os, re, sys
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
def epmc(q, size=5):
    params={'query':q,'format':'json','pageSize':str(size),'resultType':'core'}
    req=urllib.request.Request(BASE+'?'+urllib.parse.urlencode(params),
        headers={'User-Agent':'ffdb-review/1.0'  # contact e-mail removed from the public copy})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)

TITLES = json.load(open(sys.argv[1]))
out=[]
URLRE = re.compile(r'https?://[^\s,;"\)\]<>]+')
for t in TITLES:
    try:
        d=epmc('TITLE:"%s"' % t.replace('"',''), 5)
        hits=d.get('resultList',{}).get('result',[])
        if not hits:
            d=epmc(t,5); hits=d.get('resultList',{}).get('result',[])
        rec=[]
        for h in hits[:3]:
            ab=h.get('abstractText') or ''
            rec.append({'title':h.get('title'),'year':h.get('pubYear'),'doi':h.get('doi'),
              'pmid':h.get('pmid'),'pmcid':h.get('pmcid'),
              'journal':(h.get('journalInfo') or {}).get('journal',{}).get('title'),
              'oa':h.get('isOpenAccess'),'urls':sorted(set(URLRE.findall(ab))),
              'abstract':re.sub('<[^>]+>','',ab)[:1200]})
        out.append({'query':t,'hits':rec})
        print('OK', t[:60], '->', len(rec), flush=True)
    except Exception as e:
        out.append({'query':t,'error':str(e)}); print('ERR',t[:50],e, flush=True)
    time.sleep(0.4)
json.dump(out, open(sys.argv[2],'w'), ensure_ascii=False, indent=1)
