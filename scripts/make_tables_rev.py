
# American spelling for generated LaTeX (author decision 2026-11-07); rules live beside jnhcheck.py
import importlib.util as _ilu
import os as _os
_spec=_ilu.spec_from_file_location('american',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'american.py')); _am=_ilu.module_from_spec(_spec); _spec.loader.exec_module(_am)
def americanize(text): return _am.convert_text(text,{})
"""Revision-1 generator (2026-11-30): cards/*.json (+ cards_new/*.json) -> survey_rev.tsv, tab_ffdb_coverage.tex
and tab_ffdb_evidence.tex. Run: python3 -I make_tables_rev.py <cards_dir> <tex_dir> [--new <cards_new_dir>]
[--exclude key,key] [--baseline <submitted_cards_dir>] [--out-tsv path]
With --baseline, every cell whose rendered text differs from the submitted tables is wrapped in \\revA{...}
(and an access cell that changed only in wording in \\revB{...}), so the marked copy highlights table changes."""
import json,sys,glob,os,csv,re
args=sys.argv[1:]
def opt(name,default=None):
    if name in args:
        i=args.index(name); v=args[i+1]; del args[i:i+2]; return v
    return default
NEWDIR=opt('--new'); EXCLUDE=set((opt('--exclude','') or '').split(',')) - {''}; BASE=opt('--baseline'); OUT_TSV=opt('--out-tsv')
D,T=args[0],args[1]
def load(d):
    out=[]
    for p in sorted(glob.glob(f'{d}/*.json')):
        if os.path.basename(p).startswith('_'): continue
        out.append(json.load(open(p,encoding='utf8')))
    return out
rows=[r for r in load(D) if r['key'] not in EXCLUDE and not r.get('excluded')]
NEWKEYS={r['key'] for r in rows if r.get('added_at_revision')}
if NEWDIR:
    new=load(NEWDIR); rows+=new; NEWKEYS|={r['key'] for r in new}
print(len(rows),'rows', f'({len(NEWKEYS)} added at revision, {len(EXCLUDE)} excluded)')
TYPE_ORDER=['Composition','Assertion store','Bioactive peptide','Interaction','Knowledge graph','Ontology','Supplement','Microbiome','Exposure','Product label','Regulatory register']  # the order of the prose subsubsections (author decision 2026-12-01)
rows.sort(key=lambda r:(TYPE_ORDER.index(r['type']) if r['type'] in TYPE_ORDER else 99, r.get('name','')))
# existing bib keys for databases already cited in Section 3 (reuse, do not duplicate)
# a value may hold several keys, comma-separated, cited together (2026-11-09: NutriChem's food and compound
# counts and two of its three relation counts come from the 1.0 paper; eBASIS's row is now FoodBioactivesDB)
SHARED={'forestfoodkg':'yan2025forest','foodon':'dooley2018','chemfont':'wishart2022','fideo':'azzi2024','nutrichem-2-0':'jensen2015nutrichem,ni2017','foodrugs':'lacruzpleguezuelos2023','gena':'dang2023','basil-db':'jackson2025','food4healthkg':'fu2023','kg4nh':'fu2025','foodatlas':'youn2024,li2026','nice-food-kg':'bindt2026','farfood':'nevadobulnes2025','idisk2-0':'hou2025','kg-dfi':'kang2026'}
EXEMPLAR={'phenol-explorer-3-0':'db_phenolexplorer30','ebasis':'db_ebasis,db_foodbioactivesdb','imppat-3-0':'db_imppat30','biopep-uwm':'minkiewicz2019','nih-dietary-supplement-label-database-ds':'db_nihdietarysupplement','foodmicrobionet-v4':'db_foodmicrobionetv4','exposome-explorer-2-0':'db_exposomeexplorer20','open-food-facts':'db_openfoodfacts'}
NEWCITED={'usda-flavonoid-db-3-3':'usda2022flavonoid','usda-isoflavone-db-2-1':'bhagwat2015isoflavone','usda-proanthocyanidin-db-2-1':'usda2015proanthocyanidin','usda-expanded-flavonoid-db-1-1':'bhagwat2015expanded','dietary-supplement-ingredient-database':'andrews2018','dr-dukes-phytochemical-ethnobotanical':'duke2016','about-herbs':'hou2019,db_aboutherbs','phytohub':'db_phytohub','eu-register-of-nutrition-and-health-claims':'eu2006,db_euregister','japan-foshu-permitted-product-list':'iwatani2019,db_foshu','japan-foods-with-function-claims-database':'iwatani2019,db_ffc','mfds-hff-functional-ingredients':'kang2026hff,db_mfdshff','mfds-hff-product-notifications':'kang2026hff,db_mfdshff','foodkg':'haussmann2019','flavordb':'garg2018,goel2024flavordb2','phydgi':'perrot2022','peplab-platform':'terziyski2023','toxdp2':'sinha2022'}
CITED={**SHARED,**EXEMPLAR,**NEWCITED}
FALLBACK={"epi-food-chemical-database": "db_epifoodchemicaldatab", "k-find-db-mfds": "db_kfinddb", "mbpdb-milk-bioactive-peptide-database": "db_mbpdb", "nih-dietary-supplement-label-database-ds": "db_nihdietarysupplement"}
def bibkey(r):
    # 2026-11-05, author decision (commit 37a0935): every row is cited.
    return CITED.get(r['key']) or FALLBACK.get(r['key']) or 'db_'+re.sub(r'[^a-z0-9]','',r['key'].lower())
ABBR_COMP={'not applicable':'n/a','polyphenols':'Pol','carotenoids':'Car','peptides':'Pep','fibre / β-glucan':'Fib','fibre':'Fib','phytosterols':'Pst','glucosinolates':'Glu','fatty acids':'FA','alkaloids':'Alk','terpenoids':'Ter','organosulfur':'OS','live strains':'Str','postbiotics':'Pos','vitamins / minerals':'VM','vitamins':'VM'}
ABBR_ASSOC={'food – contains – compound':'F-C','food-contains-compound':'F-C','compound – targets – gene / protein':'C-T','compound-targets-gene/protein':'C-T','food or compound – associated with – disease':'F/C-D','food/compound-associated_with-disease':'F/C-D','food – interacts with – drug':'F-Dr','food-interacts_with-drug':'F-Dr','compound – metabolised to – metabolite':'C-M','compound-metabolised_to-metabolite':'C-M','food – hosts – microbe':'F-Mi','food-hosts-microbe':'F-Mi','assertion – cited in – publication':'Cit','assertion-cited_in-publication':'Cit'}
ABBR_EDGE={'not applicable':'n/a','amount':'amt','dose':'dose','direction':'dir','effect size':'eff','assay potency or activity label':'pot','p-value':'p','evidence type':'ev','population':'pop','citation':'cit','nothing':'none'}
ABBR_SRC={'regulatory assessment':'Reg','wet-lab':'Lab','wet-lab experiments':'Lab','curated from literature':'Cur','text-mined':'TM','computationally predicted':'Pred','aggregated from other databases':'Agg','crowdsourced':'Crowd','product labels':'Label'}
ABBR_ACC={'login required':'Login','api key required':'Key','on request':'Request','broken':'Unavail.','bulk download':'Bulk','github':'Repo','api':'API','web search only':'Query','?':'?'}  # m() tests keys in this order, so 'api key required' precedes 'api'
def m(lst,ab):
    out=[]
    for x in lst or []:
        xl=str(x).strip().lower()
        if xl.startswith('?'): out.append('?'); continue
        hit=None
        for k,v in ab.items():
            if k.lower()==xl or k.lower() in xl: hit=v; break
        out.append(hit or str(x)[:8])
    seen=[];[seen.append(o) for o in out if o not in seen]
    return ', '.join(seen) if seen else '–'
def num(v):
    if v in (None,'','?'): return '?'
    if 'not applicable' in str(v).lower() or str(v).strip().lower() in ('n/a','na'): return 'n/a'
    s=str(v)
    mM=re.search(r'([\d][\d,\.]*)\s*M\b',s)
    if mM: return ('approx.\\ ' if s.strip().lower().startswith('approx') else '')+mM.group(1)+'M'
    mm=re.search(r'[\d][\d,\.]*',s.replace(' ',''))
    if not mm: return s[:10]
    n=mm.group(0).replace(',','')
    gt='>' if s.strip().startswith('>') else ''
    # approximate counts (author decision 2026-11-09: where the count changes with the counting rule)
    if s.strip().lower().startswith('approx'): gt='approx.\\ '
    try:
        f=float(n); 
        if f>=1e6:
            # three significant figures, keeping a trailing zero (10,039,294 is 10.0M, not 10M)
            x=f"{f/1e6:.3g}"
            if '.' not in x and len(x)<3: x=f"{f/1e6:.{3-len(x)}f}"
            return gt+x+"M"
        return gt+f"{int(f):,}"
    except: return n
def how(h):
    h=(h or '?').lower()
    return {'exact':'e','stated':'s'}.get(h.split()[0] if h else '?','?') if h!='?' else '?'
# Table 3 footnotes on single count cells (author decision 2026-11-09: keep the value, add a note;
# wording from the validator's sheet, prose changes 19 to 21, semicolons split into sentences)
FOOTNOTE={('forestfoodkg','cmp_n'):1,('forestfoodkg','assoc_n'):2,('exposome-explorer-2-0','assoc_n'):3}
FOOTNOTE_TEXT={1:'Unique compound-name nodes in the released relation CSVs. A few free-text fragments (e.g., ``etc.\'\') are included.',
 2:'All triples in the released relation CSVs, including 7,488 food-taxon links.',
 3:'Sum of rows in the correlation (8,898), cancer-association (1,356), metabolomic-association (415) and microbial-metabolite-identification (1,848) files of release 4.0. Concentration and reproducibility records are not counted.'}
def cnt(r,a,b):
    # a record may carry a ready-made cell, e.g. FoodOn's two class counts (author decision 2026-11-09)
    if r.get(a.replace('_n','_cell')): return r[a.replace('_n','_cell')]
    v=num(r.get(a)); hh=how(r.get(b))
    if v in ('?','n/a'): return v
    fn=FOOTNOTE.get((r['key'],a))
    return f"{v}\\textsuperscript{{{hh}{','+str(fn)+')' if fn else ''}}}"
def live(v):
    v=str(v or '')
    mm=re.search(r'\b([1-5]\d\d)\b',v)
    if mm: return mm.group(1)
    if 'no url' in v.lower() or 'on request' in v.lower(): return 'no URL'
    if 'no response' in v.lower() or 'timeout' in v.lower() or 'no http' in v.lower(): return 'no reply'
    return '?'
def foodid(v):
    v=str(v or '?')
    if 'national' in v.lower(): return 'national code'
    if v.startswith('GTIN'): return v.replace('GTIN (barcode)','GTIN').replace(', partial',' (partial)')
    if v.startswith('not applicable'): return 'n/a'
    return v.split(' (')[0]
def lx(s): return str(s).replace('&','\\&').replace('%','\\%').replace('_','\\_').replace('–','--').replace('—','--').replace('≥','$\\geq$').replace('µ','$\\mu$')
# --- TSV
cols=['key','name','type','year','scope','food_row','food_id','components','amounts','units','cmp_ids','entities','assoc','edge','source','ev_field','neg','access','live_status','formats','licence','foods_n','foods_how','cmp_n','cmp_how','assoc_n','assoc_how','pub_n','pub_how','confidence','adopted_from']
with open(OUT_TSV or f'{D}/survey_rev.tsv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',extrasaction='ignore'); w.writeheader()
    for r in rows: w.writerow({k:(', '.join(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False) for x in v) if isinstance(v,list) else v) for k,v in r.items()})
VERSION={'exposome-explorer-2-0':'Exposome-Explorer (release 4.0)','foodmicrobionet-v4':'FoodMicrobionet (v5.1)','foodatlas':'FoodAtlas (2026 graph)','phenol-explorer-3-0':'Phenol-Explorer (v3.6)','ebasis':'eBASIS \\mbox{(FoodBioactivesDB)}'}
def dname(r): return VERSION.get(r['key'], r['name'].split(' (')[0].split(' / ')[0])
LOWCONF={r['key'] for r in rows if str(r.get('confidence','')).lower().startswith('low')}
# addresses of uncited rows for the Table 3 footnote
cat={}
for _c in (os.path.join(os.path.dirname(D.rstrip('/')),'catalog.csv'), os.path.join(D,'catalog.csv')):
    if os.path.exists(_c):
        for rr in csv.DictReader(open(_c)): cat[rr['name']]=rr
        break
def addr(r):
    c=cat.get(r['name'],{})
    u=c.get('website') or c.get('repo') or ''
    return u.replace('%','\\%').replace('#','\\#')
ADDR='; '.join(f"{lx(dname(r))}, \\url{{{addr(r)}}}" if addr(r) else f"{lx(dname(r))}, no public address" for r in rows if not bibkey(r))
# --- Table A: coverage
head=r"""%% Generated by ffdb/reconciled/make_tables.py from the verified cards. Landscape longtable in the
%% journal's style (see tab_ai4ffdb.tex for the construction).
\begingroup
\makeatletter
\ifjnh@journal\addtolength{\textwidth}{\dimexpr\marginparwidth+\marginparsep-13.5pt\relax}\fi
\begin{landscape}
\setstretch{1.0}\setlength{\parskip}{0pt}
\ifjnh@journal
  \addtolength{\oddsidemargin}{-\dimexpr\marginparwidth+\marginparsep-13.5pt\relax}%
  \addtolength{\evensidemargin}{-\dimexpr\marginparwidth+\marginparsep-13.5pt\relax}%
  \fontsize{8pt}{10.235pt}\selectfont
  \arrayrulecolor{jnhgreen}\setlength{\arrayrulewidth}{0.7pt}%
  \setlength{\heavyrulewidth}{0.7pt}\setlength{\lightrulewidth}{0.7pt}%
\else \footnotesize \fi
\makeatother
\setlength{\LTcapwidth}{\linewidth}\setlength{\tabcolsep}{3.5pt}
\setlength{\LTpre}{4pt}\setlength{\LTpost}{2pt}
\newcolumntype{J}[1]{>{\RaggedRight\arraybackslash}p{\dimexpr#1\linewidth-2\tabcolsep\relax}}
"""

# baseline (submitted) cards for cell-level change marking in the marked copy
BASEROWS={}
if BASE:
    for b in load(BASE): BASEROWS[b['key']]=b
DROP=set((opt('--drop','') or '').split(',')) - {''}     # column names to leave to the supplement
def mark(cells, base_cells, r, header_cells):
    """Wrap changed cells for the marked copy. New rows: every cell red. Changed cells: red, except an
    access cell whose only change is the Dead -> Unavail. wording (blue)."""
    if r['key'] in NEWKEYS: return [f"\\revA{{{c}}}" for c in cells]
    if base_cells is None: return cells
    out=[]
    for c,b,h in zip(cells,base_cells,header_cells):
        if c==b: out.append(c)
        elif h.startswith('Access') and c==b.replace('Dead','Unavail.'): out.append(f"\\revB{{{c}}}")
        elif c.replace('n/a','not applicable')==b.replace('n/a','not applicable') or (b in ('–','none','?') and c in ('n/a','none','?','–')): out.append(f"\\revB{{{c}}}")
        else: out.append(f"\\revA{{{c}}}")
    return out
def table(fname,label,caption,colspec,header,rowfn,note):
    hc=[h.strip() for h in header.split('&')]
    keep=[i for i,h in enumerate(hc) if h not in DROP]
    specs=re.findall(r'J\{[0-9.]+\}',colspec)
    if len(specs)==len(hc): colspec=''.join(specs[i] for i in keep)
    header=' & '.join(hc[i] for i in keep); ncol=len(keep)
    L=[head.replace('%%','%'),f"\\begin{{longtable}}{{@{{}}{colspec}@{{}}}}",f"\\caption{{{caption}}}\\label{{{label}}}\\\\",r"\toprule",f"\\rowcolor{{jnhshade}}{header}\\\\",r"\midrule",r"\endfirsthead",r"\caption[]{(Continued)}\\",r"\toprule",f"\\rowcolor{{jnhshade}}{header}\\\\",r"\midrule",r"\endhead",r"\midrule",f"\\multicolumn{{{ncol}}}{{r@{{}}}}{{(continued to the next page)}}\\\\",r"\endfoot",r"\bottomrule",r"\endlastfoot"]
    cur=None
    for r in rows:
        if r['type']!=cur:
            cur=r['type']; L.append(f"\\rowcolor{{jnhshade}}\\multicolumn{{{ncol}}}{{@{{}}l}}{{\\textbf{{{cur}}}}}\\\\")
        cells=rowfn(r); base=rowfn(BASEROWS[r['key']]) if r['key'] in BASEROWS else None
        cells=mark(cells, base, r, hc)
        L.append(' & '.join(cells[i] for i in keep)+r"\\")
    L+=[r"\end{longtable}",f"\\jnhnote{{{note}}}",r"\end{landscape}",r"\endgroup"]
    open(f'{T}/{fname}','w').write(americanize("\n".join(L)+"\n"))
def name_cell(r):
    yr=f" ({r['year']})" if r.get('year') not in (None,'','?') else ''
    k=bibkey(r); c=f"~\\mbox{{\\cite{{{k}}}}}" if k else ''
    lc='\\jnhfn{1}' if r['key'] in LOWCONF else ''
    nw='\\jnhfn{2}' if r['key'] in NEWKEYS else ''
    return f"{lx(dname(r))}{yr}{c}{lc}{nw}"
NWORD={43:'Forty-three',42:'Forty-two',44:'Forty-four',45:'Forty-five',46:'Forty-six',47:'Forty-seven',48:'Forty-eight',49:'Forty-nine',50:'Fifty',51:'Fifty-one',52:'Fifty-two',53:'Fifty-three',54:'Fifty-four',55:'Fifty-five',56:'Fifty-six',57:'Fifty-seven',58:'Fifty-eight',59:'Fifty-nine',60:'Sixty',61:'Sixty-one',62:'Sixty-two',63:'Sixty-three',64:'Sixty-four',65:'Sixty-five'}
NW=NWORD.get(len(rows),str(len(rows)))
if len(rows)!=43: NW='\\revA{'+NW+'}'
NOTE_COV='Component classes: Alk, alkaloids; Car, carotenoids; FA, fatty acids; Fib, fibre and $\\beta$-glucans; Glu, glucosinolates; OS, organosulfur compounds; Pep, peptides; Pol, polyphenols; \\revA{Pos, postbiotics;} Pst, phytosterols; Str, live strains; Ter, terpenoids; VM, vitamins and minerals. Associations: F-C, food contains compound; C-T, compound targets gene or protein; F/C-D, food or compound associated with disease; F-Dr, food interacts with drug; C-M, compound metabolised to metabolite; F-Mi, food hosts microbe; Cit, assertion cited in publication. FDC, FoodData Central \\revA{(and the NDB numbers of its Standard Reference legacy)}; FoodEx2, the food classification system of the European Food Safety Authority; \\revA{GTIN, Global Trade Item Number (barcode);} NCBI, National Center for Biotechnology Information; CAS, Chemical Abstracts Service; ChEBI, Chemical Entities of Biological Interest; InChIKey, International Chemical Identifier key; SMILES, simplified molecular-input line-entry system; ChEMBL, chemical database of the European Bioinformatics Institute\\revA{; EU, European Union; FOSHU, Foods for Specified Health Uses; MFDS, Ministry of Food and Drug Safety; NIH, National Institutes of Health; USDA, United States Department of Agriculture}. Values reflect the version inspected between 1 and 9 November 2026\\revA{ for the submitted set and on 30 November 2026 for the resources added at revision}. \\revB{A cell reading \\textit{none} means the field was examined and is absent, a question mark means it could not be established, and n/a means it does not apply to the kind of record the resource holds.} \\jnhfn{1}Low confidence. The data could not be fully checked, and the entry rests largely on the describing paper or site.'
NOTE_EV='Edge qualifiers: amt, amount; dir, direction of effect; eff, effect size; \\revA{pot, assay potency or categorical activity label;} ev, evidence type; pop, population; cit, citation\\revB{; none, nothing attached}. Source of records: Lab, wet-laboratory measurement; Cur, curated from literature; \\revA{Reg, regulatory assessment of submitted dossiers;} TM, text-mined; Pred, computationally predicted; Agg, aggregated from other databases; Crowd, crowdsourced; Label, product labels. \\revA{Access gives the documented route first and the probe outcome in brackets. The route is the way the data are stated to be obtainable, Bulk for a documented bulk export, API for a programmatic interface, Repo for a public code repository, Query for a search interface without export, Login for registration, Key for an API key, Request for data available from the authors, and None where no interface exists, with \\textit{stated} where the route is documented but could not be verified. The outcome is the answer of the host to a plain HTTP request from our network, an HTTP status code where the host answered, \\textit{no reply} where it did not, \\textit{cert} where the host answered but its certificate did not verify, \\textit{blocked} where it returned a bot-protection challenge page that a browser passes, and \\textit{no URL} where no public address exists. Requests were made between 5 and 9 November 2026 and again in three passes on 30 November 2026 (Supplementary Table S6), and the outcome shown is that of 30 November. A route with the outcome \\textit{no reply}, \\textit{cert}, 502, 503 or 522 on every date tried counts as unavailable at the time of access in the text. FooDB\'s documented release is served to browsers and its downloads page was captured live by the Internet Archive on 17 July 2026, the programmatic interface of the NIH Dietary Supplement Label Database (DSLD) answered on 4 and 30 November 2026 although its web pages return a challenge page, and FIDEO\'s address answered on 5 November 2026 and the file we hold is dated 18 December 2023.} Evidence type: whether in vitro, animal or human study design is stored as a field. Negatives: whether null or negative results are recorded. Counts: \\textsuperscript{e}counted from a file by us; \\textsuperscript{s}stated by the site or the describing paper; approx., approximate, where the count changes with the counting rule; M, million; n/a, not applicable. For peptide and microbiome resources the compound column counts peptide sequences or taxa. For ontologies the food column counts classes, and the association column counts subclass links for FoodOn, interaction classes for FIDEO and the relations listed on the site for ChemFOnt. \\revB{Three symbols are used in both tables with one meaning each. A cell reading \\textit{none} means the field was examined and is absent, a question mark means it could not be established from the data, the site or the paper, and n/a means it does not apply to the kind of record the resource holds.} Other abbreviations: p, p-value; API, application programming interface; HTTP, hypertext transfer protocol\\revA{; EU, European Union; FOSHU, Foods for Specified Health Uses; MFDS, Ministry of Food and Drug Safety; NIH, National Institutes of Health; USDA, United States Department of Agriculture}.'
FOOT_NEW=' \\revA{\\jnhfn{2}Added at revision and inspected by one annotator.}' if NEWKEYS else ''
FOOT_NEW3=' \\revA{\\jnhfn{4}Added at revision and inspected by one annotator.}' if NEWKEYS else ''
def name3(r):
    return lx(dname(r))+('' if bibkey(r) else '\\jnhfn{5}')+('\\jnhfn{4}' if r['key'] in NEWKEYS else '')
table('tab_ffdb_coverage.tex','tab:ffdb-survey',
 f'{NW} functional food databases: what each holds, by resource type',
 'J{0.22}J{0.13}J{0.11}J{0.17}J{0.09}J{0.14}J{0.13}J{0.14}',
 'Database (year) & Unit of food record & Food identifier & Component classes & Amounts & Compound identifiers & Other entities & Associations',
 lambda r: [name_cell(r), lx(r.get('food_row','?')).replace('not applicable','n/a'), lx(foodid(r.get('food_id'))), m(r.get('components'),ABBR_COMP), lx(r.get('amounts','?')).replace('not applicable','n/a'), lx(', '.join(r.get('cmp_ids') or []) or '–').replace('not applicable','n/a'), lx(', '.join(r.get('entities') or []) or '–'), m(r.get('assoc'),ABBR_ASSOC)],
 NOTE_COV + FOOT_NEW)
table('tab_ffdb_evidence.tex','tab:ffdb-evidence',
 f'{NW} functional food databases: association qualifiers, provenance, access and scale',
 'J{0.17}J{0.13}J{0.11}J{0.07}J{0.075}J{0.125}J{0.125}J{0.11}J{0.11}J{0.10}',
 'Database & Edge qualifiers & Source of records & Evidence type & Negatives & Access (probe \\revA{outcome}) & Formats & Foods & Compounds & Assoc.',
 lambda r: [name3(r), m(r.get('edge'),ABBR_EDGE), m(r.get('source'),ABBR_SRC), lx(r.get('ev_field','?')), lx(r.get('neg','?')), (r['route_cell']+' ('+r['outcome_cell']+')') if r.get('route_cell') else (m([str(r.get('access','?')).split(';')[0]],ABBR_ACC).split(', ')[0]+' ('+live(r.get('live_status'))+')'), lx(', '.join(r.get('formats') or []) or '–'), cnt(r,'foods_n','foods_how'), cnt(r,'cmp_n','cmp_how'), cnt(r,'assoc_n','assoc_how')],
 NOTE_EV + ''.join(f' \\jnhfn{{{n}}}{t}' for n,t in sorted(FOOTNOTE_TEXT.items())) + FOOT_NEW3 + (' \\jnhfn{5}Not cited in the text; addresses: ' + ADDR if ADDR else ''))
print('tables written; uncited rows:',sum(1 for r in rows if not bibkey(r)),'; low confidence:',len(LOWCONF),'; new:',len(NEWKEYS))
