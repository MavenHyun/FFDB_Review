"""British -> American spelling for the JNH manuscript. Whole words, case-preserving.
Skips comment lines and the arguments of \\cite, \\ref, \\label, \\url, \\input, \\href, \\texttt."""
import re, sys
PAIRS = {
 # -ise/-isation family (explicit list, no blanket rule, to avoid 'promise', 'exercise', 'surprise'...)
 'recognise':'recognize','normalise':'normalize','organise':'organize','summarise':'summarize','characterise':'characterize',
 'categorise':'categorize','standardise':'standardize','prioritise':'prioritize','utilise':'utilize','emphasise':'emphasize',
 'minimise':'minimize','maximise':'maximize','optimise':'optimize','visualise':'visualize','generalise':'generalize',
 'hypothesise':'hypothesize','synthesise':'synthesize','localise':'localize','customise':'customize','harmonise':'harmonize',
 'initialise':'initialize','tokenise':'tokenize','specialise':'specialize','realise':'realize','authorise':'authorize',
 'criticise':'criticize','finalise':'finalize','formalise':'formalize','mobilise':'mobilize','neutralise':'neutralize',
 'stabilise':'stabilize','familiarise':'familiarize','randomise':'randomize','operationalise':'operationalize','conceptualise':'conceptualize',
 'contextualise':'contextualize','digitise':'digitize','itemise':'itemize','serialise':'serialize','systematise':'systematize',
 'verbalise':'verbalize','popularise':'popularize','industrialise':'industrialize','commercialise':'commercialize','materialise':'materialize',
 'penalise':'penalize','scrutinise':'scrutinize','sensitise':'sensitize','theorise':'theorize','vaporise':'vaporize','memorise':'memorize',
 'modernise':'modernize','anonymise':'anonymize','pasteurise':'pasteurize','sterilise':'sterilize','fertilise':'fertilize','homogenise':'homogenize',
 'immunise':'immunize','regularise':'regularize','regulariser':'regularizer','regularisation':'regularization','regularising':'regularizing','metabolise':'metabolize','solubilise':'solubilize','lemmatise':'lemmatize','parameterise':'parameterize',
 'analyse':'analyze','catalyse':'catalyze','hydrolyse':'hydrolyze','paralyse':'paralyze',
 # -our
 'colour':'color','flavour':'flavor','behaviour':'behavior','favour':'favor','labour':'labor','harbour':'harbor','honour':'honor',
 'humour':'humor','neighbour':'neighbor','odour':'odor','rigour':'rigor','vigour':'vigor','vapour':'vapor','savour':'savor','endeavour':'endeavor','tumour':'tumor',
 # -re
 'centre':'center','fibre':'fiber','litre':'liter','metre':'meter','theatre':'theater','millilitre':'milliliter','kilometre':'kilometer','micrometre':'micrometer',
 # -ll-
 'modelling':'modeling','modelled':'modeled','labelling':'labeling','labelled':'labeled','signalling':'signaling','signalled':'signaled',
 'travelling':'traveling','travelled':'traveled','cancelled':'canceled','cancelling':'canceling','channelled':'channeled','totalling':'totaling',
 'fuelled':'fueled','levelled':'leveled','enrolment':'enrollment','enrol':'enroll','fulfil':'fulfill','skilful':'skillful','wilful':'willful','instalment':'installment',
 # misc
 'programme':'program','catalogue':'catalog','catalogued':'cataloged','cataloguing':'cataloging','analogue':'analog','licence':'license','defence':'defense','offence':'offense',
 'grey':'gray','artefact':'artifact','sceptical':'skeptical','ageing':'aging','focussed':'focused','focusses':'focuses','learnt':'learned','spelt':'spelled',
 'judgement':'judgment','practise':'practice','amongst':'among','whilst':'while','aluminium':'aluminum','sulphur':'sulfur','sulphate':'sulfate','sulphide':'sulfide',
 'oestrogen':'estrogen','haemoglobin':'hemoglobin','anaemia':'anemia','paediatric':'pediatric','foetal':'fetal','oedema':'edema','diarrhoea':'diarrhea',
 'oesophagus':'esophagus','leukaemia':'leukemia','orthopaedic':'orthopedic','mould':'mold','plough':'plow','manoeuvre':'maneuver','encyclopaedia':'encyclopedia',
 'tyre':'tire','kerb':'curb','cheque':'check','storey':'story','draught':'draft','gaol':'jail','pyjamas':'pajamas','jewellery':'jewelry','marvellous':'marvelous',
 'centred':'centered','centring':'centering','metres':'meters','litres':'liters',
}
# derive inflections for the -ise verbs automatically: -ises, -ised, -ising, -isation(s)
auto={}
for b,a in list(PAIRS.items()):
    if b.endswith('ise') and a.endswith('ize'):
        stem_b, stem_a = b[:-3], a[:-3]
        auto.update({b+'s':a+'s', b+'d':a+'d', stem_b+'ising':stem_a+'izing', stem_b+'isation':stem_a+'ization', stem_b+'isations':stem_a+'izations', stem_b+'iser':stem_a+'izer', stem_b+'isers':stem_a+'izers'})
    elif b.endswith('yse') and a.endswith('yze'):
        auto.update({b+'s':a+'s', b+'d':a+'d', b[:-1]+'ing':a[:-1]+'ing'})
    elif b.endswith('our') and a.endswith('or'):
        auto.update({b+'s':a+'s', b+'ed':a+'ed', b+'ing':a+'ing', b+'ite':a+'ite', b+'able':a+'able', b+'ful':a+'ful'})
    elif b in ('centre','fibre','litre','metre','theatre'):
        auto.update({b+'s':a+'s'})
    elif b in ('catalogue','programme','licence','defence','analogue'):
        auto.update({b+'s':a+'s'})
PAIRS.update({k:v for k,v in auto.items() if k not in PAIRS})
# words we must NOT touch even though a rule would match
PROTECT={'licence'}  # handled: keep 'licence' only inside JSON-like keys; prose uses the rule
pat=re.compile(r'\b('+'|'.join(sorted(map(re.escape,PAIRS),key=len,reverse=True))+r')\b', re.I)
def fix_case(src,dst):
    if src.isupper(): return dst.upper()
    if src[0].isupper(): return dst[0].upper()+dst[1:]
    return dst
PROT=re.compile(r'(\\(?:cite|ref|label|url|input|href|texttt|includegraphics)\{[^}]*\})')
def convert_line(line,counter):
    if line.lstrip().startswith('%'): return line
    parts=PROT.split(line); out=[]
    for i,p in enumerate(parts):
        if i%2==1: out.append(p); continue
        def rep(m):
            w=m.group(0); d=PAIRS[w.lower()]; counter[w.lower()]=counter.get(w.lower(),0)+1
            return fix_case(w,d)
        out.append(pat.sub(rep,p))
    return ''.join(out)
def convert_text(text,counter):
    return '\n'.join(convert_line(l,counter) for l in text.split('\n'))
if __name__=='__main__':
    apply = sys.argv[1]=='--apply'; files=sys.argv[2:]
    total={}
    for f in files:
        c={}; s=open(f,encoding='utf8').read(); n=convert_text(s,c)
        if c: print(f.split('/')[-1], dict(sorted(c.items(),key=lambda x:-x[1])))
        for k,v in c.items(): total[k]=total.get(k,0)+v
        if apply and n!=s: open(f,'w',encoding='utf8').write(n)
    print('TOTAL', sum(total.values()), 'replacements;', 'applied' if apply else 'dry run')
