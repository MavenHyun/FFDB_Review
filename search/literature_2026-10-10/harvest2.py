import json, time, urllib.parse, urllib.request, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'epmc_raw2.json')
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
QUERIES = [
 'TITLE:"FooDB" OR ABSTRACT:"FooDB"',
 'TITLE:"ChemFOnt"',
 'TITLE:"PhytoHub" OR ABSTRACT:"PhytoHub"',
 'TITLE:"Exposome-Explorer"',
 'TITLE:"FoodComEx"',
 'TITLE:"FlavorDB"',
 'TITLE:"BitterDB" OR TITLE:"SuperSweet" OR TITLE:"VirtualTaste"',
 'TITLE:"BioPepDB"',
 'TITLE:"PlantPepDB"',
 'TITLE:"MilkAMP" OR TITLE:"EROP-Moscow"',
 'TITLE:"SATPdb" OR TITLE:"StraPep" OR TITLE:"AHTPDB"',
 'TITLE:"IMPPAT"',
 'TITLE:"DietRx"',
 'TITLE:"FoodKG" OR ABSTRACT:"FoodKG"',
 'TITLE:"FoodMine" OR ABSTRACT:"FoodMine"',
 'TITLE:"FoodData Central"',
 'TITLE:"NutriChem"',
 'TITLE:"PCIDB" OR TITLE:"phytochemical interactions database"',
 'TITLE:"Dr. Duke" OR ABSTRACT:"Dr. Duke\'s Phytochemical and Ethnobotanical Database"',
 'TITLE:"KNApSAcK"',
 'TITLE:"TCMSP" OR TITLE:"HERB" AND TITLE:database',
 'TITLE:"SuperFood" OR TITLE:"Superfoods" AND TITLE:database',
 'ABSTRACT:"functional food" AND ABSTRACT:"database" AND TITLE:"web"',
 'TITLE:"peptide" AND TITLE:"database" AND ABSTRACT:"bioactive peptides"',
 'TITLE:"bioactive compounds" AND TITLE:"database"',
 'TITLE:"bioactive" AND TITLE:"knowledgebase"',
 'TITLE:"food" AND TITLE:"nutrient" AND TITLE:"knowledge"',
 'TITLE:"dietary" AND TITLE:"database" AND ABSTRACT:"bioactive"',
 'TITLE:"anthocyanin" AND TITLE:"database"',
 'TITLE:"isoflavone" AND TITLE:"database"',
 'TITLE:"phytosterol" OR TITLE:"phytoestrogen" AND TITLE:"database"',
 'TITLE:"saponin" OR TITLE:"alkaloid" AND TITLE:"database" AND ABSTRACT:food',
 'TITLE:"terpenoid" AND TITLE:"database" AND ABSTRACT:food',
 'TITLE:"essential oil" AND TITLE:"database"',
 'TITLE:"vitamin" AND TITLE:"database" AND ABSTRACT:"bioactive"',
 'TITLE:"omega-3" OR TITLE:"fatty acid" AND TITLE:"database" AND ABSTRACT:"functional food"',
 'TITLE:"antihypertensive peptide" OR TITLE:"ACE inhibitory peptide"',
 'TITLE:"peptide" AND TITLE:"predictor" AND ABSTRACT:"food"',
 'TITLE:"food" AND TITLE:"disease" AND TITLE:"network"',
 'TITLE:"diet" AND TITLE:"microbiome" AND TITLE:"database"',
 'TITLE:"gut microbiota" AND TITLE:"database" AND ABSTRACT:"food"',
 'TITLE:"lactic acid bacteria" AND TITLE:"database"',
 'TITLE:"starter culture" OR TITLE:"postbiotic" AND TITLE:"database"',
 'TITLE:"health functional food"',
 'TITLE:"botanical" AND TITLE:"database" AND ABSTRACT:"supplement"',
 'TITLE:"herbal" AND TITLE:"database" AND ABSTRACT:"food"',
 'TITLE:"large language model" AND ABSTRACT:"food" AND ABSTRACT:"database"',
 'TITLE:"deep learning" AND ABSTRACT:"food" AND ABSTRACT:"bioactive" AND ABSTRACT:"database"',
 'TITLE:"food" AND TITLE:"chemical" AND TITLE:"ontology"',
 'TITLE:"nutrition" AND TITLE:"ontology"',
 'TITLE:"food" AND TITLE:"text mining"',
 'TITLE:"literature" AND TITLE:"food" AND TITLE:"mining"',
 'ABSTRACT:"food-disease associations" AND ABSTRACT:database',
 'ABSTRACT:"food-compound" AND ABSTRACT:database',
 'TITLE:"NutriGenomeDB" OR TITLE:"NutriGenome"',
 'TITLE:"Nutri" AND TITLE:"DB"',
 'TITLE:"bioactivity" AND TITLE:"plant food"',
 'TITLE:"antidiabetic" AND TITLE:"database"',
 'TITLE:"anticancer" AND TITLE:"food" AND TITLE:"database"',
 'TITLE:"obesity" AND TITLE:"food" AND TITLE:"database"',
 'TITLE:"immunomodulatory" AND TITLE:"database"',
 'TITLE:"food protein" AND TITLE:"database"',
 'TITLE:"proteomics" AND TITLE:"food" AND TITLE:"database" AND ABSTRACT:"bioactive"',
 'TITLE:"encapsulation" OR TITLE:"delivery" AND TITLE:"database" AND ABSTRACT:"nutraceutical"',
 'TITLE:"Korean" AND TITLE:"functional food"',
 'TITLE:"EFSA" AND TITLE:"database" AND ABSTRACT:"bioactive"',
]
def fetch(q, size=100):
    params = {'query': q, 'format':'json', 'pageSize':str(size), 'resultType':'core'}
    url = BASE + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent':'ffdb-review/1.0'  # contact e-mail removed from the public copy})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
all_res={}
for i,q in enumerate(QUERIES):
    try:
        d=fetch(q); hits=d.get('resultList',{}).get('result',[])
        print(f"[{i+1}] {d.get('hitCount')} :: {q[:70]}", flush=True)
        for h in hits:
            key=h.get('doi') or h.get('id')
            if not key or key in all_res: continue
            all_res[key]={'doi':h.get('doi'),'pmid':h.get('pmid'),'pmcid':h.get('pmcid'),
              'title':h.get('title'),'year':h.get('pubYear'),
              'journal':(h.get('journalInfo') or {}).get('journal',{}).get('title'),
              'abstract':(h.get('abstractText') or '')[:4000],
              'isOpenAccess':h.get('isOpenAccess'),'_q':[q]}
    except Exception as e: print(f"ERR {q[:50]}: {e}", flush=True)
    time.sleep(0.4)
json.dump(list(all_res.values()), open(OUT,'w'), ensure_ascii=False, indent=1)
print("TOTAL:", len(all_res))
