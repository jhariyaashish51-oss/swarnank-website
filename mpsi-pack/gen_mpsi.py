import json,os,sys,re,collections
d,out=sys.argv[1],sys.argv[2]
DEV=re.compile('[ऀ-ॿ]')
PART={'psihis':('Paper I','History & Indian Society'),'psipol':('Paper I','Governance, Constitution & Polity'),
      'psigs2':('Paper II','Current Affairs, S&T, Economy & Security'),'psirea':('Paper II','Reasoning & Numerical Interpretation')}
MOCKSEC={'a':('History & Indian Society','Governance, Constitution & Polity'),'b':('Current Affairs, S&T, Economy & Security','Reasoning & Numerical Interpretation')}
def conv(t):
    tid=t['id']; mock=t['kind']=='mock'
    if mock:
        side=tid[-1]; stage='Paper I' if side=='a' else 'Paper II'; secs=MOCKSEC[side]; subj=None
        n=int(re.findall(r'\d+',t.get('title_en') or t['title_hi'])[-1])
        title=f"MPSI Mains {stage} · Full Mock Test {n:02d}"; pt='mock'
    else:
        stage,subj=PART[t['subject']]; secs=None
        te=(t.get('title_en') or '').strip(); th=t['title_hi'].strip()
        pt='sectional' if t['kind']=='sectional' else 'topic'
        title=f"MPSI Mains {stage} · {subj} · {te or th}"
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
        if secs: x['subject']=secs[0] if i<=len(t['questions'])//2 else secs[1]
        qs.append(x); ak.append({'q':i,'answer':a,'subject':x.get('subject')})
    return {'title':title[:200],'paper_type':pt,'subject':subj,'stage':stage,'duration_minutes':int(t['duration_minutes']),
            'marks_per_question':t['marks_per_question'],'negative_marks':t['negative_marking'],'questions':qs,'answer_key':ak}
tests=[json.load(open(os.path.join(d,f))) for f in sorted(os.listdir(d))]
KO={'mock':0,'sectional':1,'subtopic':2}
papers=[conv(t) for t in sorted(tests,key=lambda t:(KO[t['kind']],t['id']))]
assert len({p['title'] for p in papers})==len(papers)
series={'title':'MPESB MPSI Mains Test Series 2026-27','description':'MP Police Subedar / Sub-Inspector (Upnirikshak) Mains 2026-27 — Paper I (History & Indian Society, Governance & Polity) aur Paper II (Current Affairs, S&T, Economy, Security, Reasoning) ke alag-alag full-length mock, sectional aur topic tests. Marking: +3 sahi, −1 galat (1/3 negative). Hindi + English, har sawal ki vyakhya.'}
path=f"{out}/mpsi-mains-2026-27.json"
json.dump({'format':'swarnank-test-pack-1','series':series,'papers':papers},open(path,'w'),ensure_ascii=False,separators=(',',':'))
print(os.path.basename(path),dict(collections.Counter((p['stage'],p['paper_type']) for p in papers)),sum(len(p['questions']) for p in papers),os.path.getsize(path)//1024,'KB')
bad=sum(1 for p in papers for q in p['questions'] if not q['text'].strip() or len(q['options'])!=4 or any(not o for o in q['options']))
print('bad',bad); [print(' ',p['title'],p['duration_minutes'],p['marks_per_question'],p['negative_marks']) for p in papers[:1]+papers[14:15]+papers[-1:]]
