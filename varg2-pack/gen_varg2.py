import json,sys,os,re,collections
d,out=sys.argv[1],sys.argv[2]
DEV=re.compile('[ऀ-ॿ]')
SERIES={
 'hindi':({'course_id':'2d08837c-4864-45a2-b045-5ec86530d0cf','title':'MPESB Madhyamik Shikshak — Hindi Test Series 2027'},'Hindi (Full Paper)','Hindi'),
 'english':({'course_id':'6cd9ee33-ee86-4d7b-b3c0-5debd30ef19f','title':'MPESB Madhyamik Shikshak — English Test Series 2027'},'English (Full Paper)','English'),
 'maths':({'course_id':'8dc15b02-df1a-405d-948c-bafe06301e77','title':'MPESB Madhyamik Shikshak — Mathematics Test Series 2027'},'Maths (Full Paper)','Mathematics'),
 'science':({'course_id':'fc80f408-4a76-4dc9-a951-da5b668103c8','title':'MPESB Madhyamik Shikshak — Science Test Series 2027'},'Science (Full Paper)','Science'),
 'sst':({'course_id':'b2060242-156f-4534-947e-d169c8faa36a','title':'MPESB Madhyamik Shikshak — Social Science Test Series 2027'},'Social Science (Full Paper)','Social Science'),
 'sanskrit':({'course_id':'8a333ae5-2078-443d-b994-7a5a0fc1f059','title':'MPESB Madhyamik Shikshak Varg 2 — Sanskrit Test Series 2027','description':'माध्यमिक शिक्षक (संस्कृत) — 2027. Is series me: Sanskrit ke unit-wise topic tests, sectional tests aur Child Development & Pedagogy (CDP) ke tests. Har test me 25 naye sawal, har sawal ka hal.'},'Sanskrit (Full Paper)','Sanskrit'),
}
NAME={'cdp':'Child Development & Pedagogy','hindi':'Hindi','english':'English','maths':'Mathematics','science':'Science','sst':'Social Science','sanskrit':'Sanskrit'}
tests=[json.load(open(os.path.join(d,f))) for f in sorted(os.listdir(d))]
def conv(t,stage,ptype):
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
        if ptype=='mock' and q.get('part'): x['subject']='Part A — Patrata (CDP & Pedagogy)' if q['part']=='A' else f"Part B — Chayan ({NAME[t['subject']]})"
        qs.append(x); ak.append({'q':i,'answer':a,'subject':x.get('subject')})
    th,te=(t.get('title_hi') or '').strip(),(t.get('title_en') or '').strip()
    nm=NAME[t['subject']]
    if ptype=='topic': title=f"Varg-2 {nm} · {th}" + (f" ({te})" if te and te!=th else '')
    elif ptype=='sectional':
        m=re.findall(r'\d+',th); n=int(m[0]) if m else int(t['order'])
        title=f"Varg-2 {nm} · Sectional Test {n:02d}"
    else:
        m=re.findall(r'\d+',te or th); n=int(m[0]) if m else int(t['order'])
        title=f"Varg-2 {nm} · Full Mock Test {n:02d}"
    return {'title':title[:200],'paper_type':ptype,'subject':None if ptype=='mock' else nm,'stage':stage,'duration_minutes':int(t.get('duration_minutes') or (120 if ptype=='mock' else 30)),
            'marks_per_question':t.get('marks_per_question') or 1,'negative_marks':t.get('negative_marking') or 0,'questions':qs,'answer_key':ak}
TYPE={'subtopic':'topic','sectional':'sectional','mock':'mock'}
cdp=[t for t in tests if t['subject']=='cdp']
for i,(sub,(series,full,_)) in enumerate(SERIES.items(),1):
    papers=[]
    for t in sorted([t for t in tests if t['subject']==sub],key=lambda t:(t['kind'],t['order'])):
        pt=TYPE[t['kind']]; papers.append(conv(t,'Topic Practice' if pt=='topic' else full,pt))
    for t in sorted(cdp,key=lambda t:(t['kind'],t['order'])):
        pt=TYPE[t['kind']]; papers.append(conv(t,'Topic Practice' if pt=='topic' else 'Part A (General)',pt))
    titles=[p['title'] for p in papers]; assert len(titles)==len(set(titles)),sub
    path=f"{out}/{i:02d}-varg2-{sub}.json"
    json.dump({'format':'swarnank-test-pack-1','series':series,'papers':papers},open(path,'w'),ensure_ascii=False,separators=(',',':'))
    print(os.path.basename(path),dict(collections.Counter(p['paper_type'] for p in papers)),sum(len(p['questions']) for p in papers),os.path.getsize(path)//1024,'KB')
