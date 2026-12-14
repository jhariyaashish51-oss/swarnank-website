import json,os,sys,collections,re
d,out=sys.argv[1],sys.argv[2]
papers=[]
files=sorted(f for f in os.listdir(d) if f!='catalog.json')
# Mahine wale pehle (naya mahina upar), phir set
def key(f):
    m=re.search(r'MONTH-(\d{4})-(\d{2})',f)
    return (0,-int(m.group(1)+m.group(2))) if m else (1,f)
for f in sorted(files,key=key):
    j=json.load(open(os.path.join(d,f)))
    qs=[];ak=[];n=0
    for s in j['sections']:
        for q in s['qs']:
            n+=1; en=(q.get('qe') or '').strip(); hi=(q.get('qh') or '').strip()
            x={'q':n,'text':en or hi,'options':q.get('oe') or q['oh'],'answer':'ABCD'[q['a']]}
            if hi and en: x['text_hi']=hi; x['options_hi']=q.get('oh') or x['options']
            if q.get('ee'): x['explanation']=q['ee']
            if q.get('eh'): x['explanation_hi']=q['eh']
            qs.append(x); ak.append({'q':n,'answer':x['answer'],'subject':None})
    s0=j['sections'][0]
    subj='Monthly Current Affairs' if 'MONTH' in f else ('Madhya Pradesh' if '-2026-MP-' in f else 'India, World & Sports')
    papers.append({'title':j['title_e'],'paper_type':'current_affairs','subject':subj,'stage':None,'duration_minutes':j.get('minutes') or 10,
      'marks_per_question':s0.get('marks',1),'negative_marks':s0.get('neg',0),'questions':qs,'answer_key':ak})
series={'course_id':'69bb3bc2-c67d-48a2-8708-7d596a3b9b24','title':'Current Affairs 2026 — Free Test Series'}
json.dump({'format':'swarnank-test-pack-1','series':series,'papers':papers},open(out,'w'),ensure_ascii=False,separators=(',',':'))
bad=sum(1 for p in papers for q in p['questions'] if not q['text'] or len(q['options'])!=4 or any(not o for o in q['options']))
print(len(papers),collections.Counter(p['subject'] for p in papers),sum(len(p['questions']) for p in papers),'bad',bad)
for p in papers[:2]+papers[-1:]: print(' ',p['title'],p['duration_minutes'])
