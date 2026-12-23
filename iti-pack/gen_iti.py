import json,os,sys,re,collections
d,out=sys.argv[1],sys.argv[2]
# Agla pack: python3 gen_iti.py <tests_dir> <out_dir> <mock_start> <sectional_start>   (pehla pack: 21 aur 1; agla: 31 aur 5)
MOCK0=int(sys.argv[3]) if len(sys.argv)>3 else 21
SEC0=int(sys.argv[4]) if len(sys.argv)>4 else 1
DEV=re.compile('[ऀ-ॿ]')
GEN={'itogen01':'General Knowledge (India/World)','itogen02':'General Science','itogen03':'Computer Knowledge','itogen04':'Reasoning','itogen05':'Mathematics'}
CFG={'itofit':('13-iti-fitter-new70.json','MPESB ITI Training Officer — Fitter Test Series 2027','Fitter','Fitter trade',21),
     'itodsl':('15-iti-diesel-new39.json','MPESB ITI Training Officer — Diesel Mechanic Test Series 2027','Diesel Mechanic','Diesel Mechanic trade',21),
     'itoelc':('16-iti-electrician-new39.json','MPESB ITI Training Officer — Electrician Test Series 2027','Electrician','Electrician trade',21),
     'itocopa':('14-iti-copa-new70.json','MPESB ITI Training Officer — COPA Test Series 2027','COPA','COPA trade',21)}
tests=[json.load(open(os.path.join(d,f))) for f in sorted(os.listdir(d))]
def conv(t,pt,title,stage,subj):
    qs=[];ak=[]
    for i,q in enumerate(t['questions'],1):
        hi=(q.get('q_hi') or '').strip(); en=(q.get('q_en') or '').strip()
        ohi=[(o.get('hi') or o.get('en') or '').strip() for o in q['options']]
        oen=[(o.get('en') or o.get('hi') or '').strip() for o in q['options']]
        a='ABCD'[int(q['answer'])-1]
        x={'q':i,'text':en or hi,'options':oen if en else ohi,'answer':a}
        if hi and en: x['text_hi']=hi; x['options_hi']=ohi
        sol=(q.get('solution') or '').strip()
        if sol: x['explanation_hi' if DEV.search(sol) else 'explanation']=sol
        qs.append(x); ak.append({'q':i,'answer':a,'subject':None})
    return {'title':title[:200],'paper_type':pt,'subject':subj,'stage':stage,'duration_minutes':int(t.get('duration_minutes') or 30),
            'marks_per_question':t.get('marks_per_question') or 1,'negative_marks':t.get('negative_marking') or 0,'questions':qs,'answer_key':ak}
ONLY=os.environ.get('ITI_ONLY','').split(',') if os.environ.get('ITI_ONLY') else list(CFG)  # e.g. ITI_ONLY=itodsl,itoelc
for sub,(fn,stitle,stage,trade,start) in CFG.items():
    if sub not in ONLY: continue
    papers=[]
    mine=sorted([t for t in tests if t['subject']==sub],key=lambda t:({'subtopic':0,'sectional':1,'mock':2}[t['kind']],t['order']))
    for t in mine:
        th,te=t['title_hi'].strip(),(t.get('title_en') or '').strip(); n=int((re.findall(r'\d+',t['id'])[-1]))
        lab=th+(f" ({te})" if te and te!=th else '')
        if t['kind']=='subtopic': papers.append(conv(t,'topic',f"{trade} · {lab}",'Topic Practice',trade))
        elif t['kind']=='sectional': papers.append(conv(t,'sectional',f"{trade} · Sectional Test {SEC0+n-1:02d} (100 Q) — {th.split(':',1)[-1].strip()}"[:200],stage,f"Part B — {trade}"))
        else: papers.append(conv(t,'mock',f"ITI Training Officer — Full paper: {trade} — Mock Test {MOCK0+n-1:02d}",stage,None))
    if sub=='itofit':
        pass
    for g in [t for t in tests if t['subject']=='itogen']:
        th=g['title_hi'];te=g['title_en']
        papers.append(conv(g,'topic',f"Part A General · {th} ({te})",'Topic Practice',GEN[g['id']]))
    titles=[p['title'] for p in papers]; assert len(titles)==len(set(titles)),sub
    for p in papers:
        qs=p['questions']; assert qs and all(len(q['options'])==4 for q in qs); keys=[(q['text'],tuple(q['options'])) for q in qs]; assert len(set(keys))==len(keys),p['title']
    json.dump({'format':'swarnank-test-pack-1','series':{'title':stitle},'papers':papers},open(f"{out}/{fn}",'w'),ensure_ascii=False,separators=(',',':'))
    print(fn,dict(collections.Counter(p['paper_type'] for p in papers)),sum(len(p['questions']) for p in papers))
