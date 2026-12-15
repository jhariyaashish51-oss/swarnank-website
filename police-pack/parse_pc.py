import fitz,re,sys,os,json,collections,warnings
warnings.filterwarnings('ignore')
root,out=sys.argv[1],sys.argv[2]
DEV=re.compile('[ऀ-ॿ]')
JUNK=re.compile(r'^(SWARNANK CAREER INSTITUTE|Behind Mehta Petrol Pump|MP CONSTABLE – 20 TEST SERIES|MP Constable 20 Test Series|Page \d+ of \d+|मध्य प्रदेश पुलिस आरक्षक भर्ती परीक्षा|MP Police Constable Recruitment Exam|सैंपल टेस्ट|कुल प्रश्न|कुल अंक|समय / Time)')
SEC=re.compile(r'^(.+?) / (.+?) \(प्रश्न / Q\. (\d+)\s*[–-]\s*(\d+)\)$')
QST=re.compile(r'^(\d{1,3})\.\s+(.*)$')
OPT=re.compile(r'^\(([A-D])\)\s*(.*)$')
def clean(s):
    s=re.sub(r'([ा-ौ])\1',r'\1',s)  # ीी → ी
    return s.strip()
def key_from_pdf(p):
    t=''.join(pg.get_text() for pg in fitz.open(p))
    k={}
    for m in re.finditer(r'(\d{1,3})-([A-D])\b',t): k[int(m.group(1))]=m.group(2)
    # Table wala format: "47\nC"
    for m in re.finditer(r'(?m)^(\d{1,3})\n([A-D])$',t): k.setdefault(int(m.group(1)),m.group(2))
    return k
def parse(sol):
    doc=fitz.open(sol); lines=[]; imgs=0
    for pg in doc:
        imgs+=len(pg.get_images())
        for l in pg.get_text().split('\n'):
            l=l.strip()
            if not l or JUNK.match(l): continue
            if lines and lines[-1].endswith('(प्रश्न /') and l.startswith('Q.'): lines[-1]+=' '+l; continue
            lines.append(l)
    qs=[]; cur=None; sec=None; mode=None
    for l in lines:
        m=SEC.match(l)
        if m: sec=(m.group(1).strip(),m.group(2).strip()); continue
        m=QST.match(l)
        if m and (cur is None or mode=='exp') and int(m.group(1))==(len(qs)+1 if cur is None else cur['n']+1):
            if cur: qs.append(cur)
            cur={'n':int(m.group(1)),'stem':[m.group(2)],'opts':{},'ans':None,'exp':[],'sec':sec}; mode='stem'; last=None; continue
        if cur is None: continue
        m=OPT.match(l)
        if m and mode in('stem','opt'):
            mode='opt'; last=m.group(1); cur['opts'][last]=m.group(2); continue
        if l.startswith('सही उत्तर'):
            mode='ans'; a=re.search(r'\(([A-D])\)',l); cur['ans']=a.group(1) if a else None; continue
        if l.startswith('व्याख्या'):
            mode='exp'; cur['exp'].append(re.sub(r'^व्याख्या\s*:\s*','',l)); continue
        if mode=='stem': cur['stem'].append(l)
        elif mode=='opt': cur['opts'][last]+=' '+l
        elif mode in('exp','ans'): mode='exp'; cur['exp'].append(l)
    if cur: qs.append(cur)
    return qs,imgs
def split_bi(s):
    if ' / ' in s:
        a,b=s.split(' / ',1)
        if DEV.search(a) and not DEV.search(b): return clean(a),clean(b)
    return clean(s),clean(s)
report=[]; packs=[]
for d in sorted(os.listdir(root)):
    n=int(d.split('_')[1]); base=os.path.join(root,d,f'MP_Constable_Test_{n:02d}')
    qs,imgs=parse(base+'_Detailed_Solution.pdf'); key=key_from_pdf(base+'_Answer_Key.pdf')
    probs=[]
    out_q=[];ak=[]
    for q in qs:
        hi=[x for x in q['stem'] if DEV.search(x)]; en=[x for x in q['stem'] if not DEV.search(x)]
        # Hindi lines pehle aate hain, phir English — kram se baanto
        k=0
        while k<len(q['stem']) and DEV.search(q['stem'][k]): k+=1
        hi=' '.join(q['stem'][:k]); en=' '.join(q['stem'][k:])
        if len(q['opts'])!=4: probs.append(f"Q{q['n']} options {len(q['opts'])}")
        if q['ans']!=key.get(q['n']): probs.append(f"Q{q['n']} ans sol={q['ans']} key={key.get(q['n'])}")
        oh=[];oe=[]
        for L in 'ABCD':
            a,b=split_bi(q['opts'].get(L,'')); oh.append(a); oe.append(b)
        x={'q':q['n'],'text':clean(en or hi),'options':oe if en else oh,'answer':key.get(q['n']) or q['ans']}
        if hi and en: x['text_hi']=clean(hi); x['options_hi']=oh
        exp=clean('\n'.join(q['exp']))
        if exp: x['explanation_hi' if DEV.search(exp) else 'explanation']=exp
        x['subject']=q['sec'][1] if q['sec'] else None
        if re.search(r'आकृति|figure|diagram|चित्र',x['text']+x.get('text_hi',''),re.I): probs.append(f"Q{q['n']} figure?")
        out_q.append(x); ak.append({'q':q['n'],'answer':x['answer'],'subject':x['subject']})
    if len(qs)!=100: probs.append(f'count {len(qs)}')
    report.append((d,len(qs),imgs,probs[:6],len(probs)))
    hdr=[l.strip() for l in fitz.open(base+'_Question_Paper.pdf')[0].get_text().split('\n') if 'Recruitment Exam' in l][0]
    mock=len(qs)==100
    if mock: title=f"Police Constable (GD) · Full Mock Test {n:02d}"; pt='mock'; subj=None; mins=120
    else:
        nm=hdr.split('Sectional · ')[-1].strip(); pt='sectional'; mins=60
        subj=re.sub(r'\s+(I|II)$','',nm); title=f"Police Constable (GD) · Sectional Test {n:02d} · {nm}"
        for x in out_q: x['subject']=subj
        for x in ak: x['subject']=subj
    packs.append({'title':title,'paper_type':pt,'subject':subj,'stage':None,'duration_minutes':mins,
        'marks_per_question':1,'negative_marks':0,'questions':out_q,'answer_key':ak})
for r in report: print(r)
json.dump(packs,open(out,'w'),ensure_ascii=False)
print('sections',collections.Counter(q['subject'] for q in packs[0]['questions']))
