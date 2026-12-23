import json,os,sys,re,collections
d,out=sys.argv[1],sys.argv[2]
DEV=re.compile('[ऀ-ॿ]')
SEC=[(20,'Child Development & Pedagogy'),(15,'Hindi'),(15,'English'),(15,'Mathematics'),(20,'EVS / Science'),(15,'Social Science')]
SUBJ={'v3mock':None,'v3cdp':'Child Development & Pedagogy','v3hin':'Hindi','v3eng':'English','v3mat':'Mathematics','v3sci':'EVS / Science','v3sst':'Social Science','v3san':'Sanskrit'}
def sec_of(i,sec=None):
    n=0
    for k,name in (sec or SEC):
        n+=k
        if i<=n: return name
    return None
def conv(t,lang=None):
    mock=t['kind']=='mock'; qs=[];ak=[]
    # Varg 3 mocks carry 15 English and 15 Sanskrit (second-language) items: one paper per choice, 100 Q each.
    items=[q for q in t['questions'] if not q.get('lang_option') or lang is None or q['lang_option']==lang]
    if lang is None: items=[q for q in t['questions'] if not q.get('lang_option') or q['lang_option']=='english']
    SECL=[(k,('Sanskrit' if (lang=='sanskrit' and name=='English') else name)) for k,name in SEC]
    for i,q in enumerate(items,1):
        hi=(q.get('q_hi') or '').strip(); en=(q.get('q_en') or '').strip()
        ohi=[(o.get('hi') or o.get('en') or '').strip() for o in q['options']]
        oen=[(o.get('en') or o.get('hi') or '').strip() for o in q['options']]
        a='ABCD'[int(q['answer'])-1]
        x={'q':i,'text':en or hi,'options':oen if en else ohi,'answer':a}
        if hi and en: x['text_hi']=hi; x['options_hi']=ohi
        sol=(q.get('solution') or '').strip()
        if sol: x['explanation_hi' if DEV.search(sol) else 'explanation']=sol
        if t['subject']=='v3mock' and len(items)==100: x['subject']=sec_of(i,SECL)
        qs.append(x); ak.append({'q':i,'answer':a,'subject':x.get('subject')})
    th,te=t['title_hi'].strip(),(t.get('title_en') or '').strip()
    nm=SUBJ.get(t['subject'])
    if mock:
        n=int(re.findall(r'\d+',te or th)[0]); pt='mock'; subj=nm
        title=f"Varg-3 · Full Mock Test {n:02d}"+(' (Sanskrit option)' if lang=='sanskrit' else '') if nm is None else f"Varg-3 {nm} · Full Mock Test {n:02d}"
    elif t['kind']=='sectional':
        n=int(re.findall(r'\d+',th)[0]); pt='sectional'; subj=nm
        rng=th.split(':',1)[1].strip() if ':' in th else ''
        title=f"Varg-3 {nm} · Sectional Test {n:02d}"+(f" ({rng})" if rng else '')
    else:
        title=f"Varg-3 {nm} · {th}"+(f" ({te})" if te and te!=th else ''); pt='topic'; subj=nm
    return {'title':title[:200],'paper_type':pt,'subject':subj,'stage':None,'duration_minutes':int(t.get('duration_minutes') or 30),
            'marks_per_question':t.get('marks_per_question') or 1,'negative_marks':t.get('negative_marking') or 0,'questions':qs,'answer_key':ak}
tests=[json.load(open(os.path.join(d,f))) for f in sorted(os.listdir(d))]
ORD=list(SUBJ)
srt=sorted(tests,key=lambda t:({'mock':0,'sectional':1}.get(t['kind'],2),ORD.index(t['subject']),t['order']))
papers=[]
for t in srt:
    e=conv(t,None)
    if t.get('lang_options'):
        sk=conv(t,'sanskrit')
        alt=[a for a,b in zip(sk['questions'],e['questions']) if a!=b]
        assert len(alt)==15 and len(sk['questions'])==len(e['questions'])==100,t['id']
        # One paper; the student picks English or Sanskrit for these questions on the start screen.
        e['lang_options']=[{'lang':'sanskrit','label':'Sanskrit','label_hi':'संस्कृत','base_label':'English','base_label_hi':'अंग्रेज़ी','questions':alt}]
    papers.append(e)
assert len({p['title'] for p in papers})==len(papers)
series={'course_id':'fe85103a-c0df-4cdd-a8e2-ba73264ee84b','title':'MPESB Primary Teacher Varg 3 Test Series 2027'}
path=f"{out}/07-varg3-primary-teacher.json"
json.dump({'format':'swarnank-test-pack-1','series':series,'papers':papers},open(path,'w'),ensure_ascii=False,separators=(',',':'))
print(os.path.basename(path),dict(collections.Counter(p['paper_type'] for p in papers)),sum(len(p['questions']) for p in papers),os.path.getsize(path)//1024,'KB')
