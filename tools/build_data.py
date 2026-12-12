import json,os,re,sys,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tools')
TMP=os.path.abspath('tmp'); os.makedirs(TMP,exist_ok=True)

# ---------------- objective ----------------
bank=json.load(open('data/bank_raw.json',encoding='utf8'))
ver={(r['sec'],r['num']):r for r in json.load(open('data/bank_verify.json'))}
PTR32={('10.6',11),('10.9',11),('10.9',13),('10.10',2)}
def topic_scope(sec):
    ch,sub=sec.split('.'); c=int(ch); s=int(sub)
    if c==1: return 'Getting Started & printf','core'
    if c==2: return 'Types & Arithmetic','core'
    if c==3: return ('Types & Arithmetic','core') if s in(1,3) else ('Decisions & Bitwise','core')
    if c==4: return ('Getting Started & printf','core') if s in(1,4) else ('Input (scanf & getchar)','core')
    if c==5: return 'Decisions & Bitwise','core'
    if c==6: return 'Loops','core'
    if c==7: return 'Functions','core'
    if c==8: return 'Arrays','core'
    if c==9: return 'Strings','extended'
    if c==10: return 'Pointers',('core' if s<=5 else 'extended')
    if c==11: return 'Structures & Unions','extended'
    return 'Mixed Theory','extended'
def difficulty(x):
    sc=0
    if x['code']:
        n=len(x['code'].split('\n')); sc+=1+(n>=6)+(n>=12)
    if x['sec'].startswith('10.') and x['code']: sc+=1
    return 'easy' if sc==0 else ('medium' if sc<=2 else 'hard')
seen=set(); obj=[]; dups=[]
for x in bank:
    key=re.sub(r'\W+','',(x['stem']+x['code']+'|'.join(x['opts'])+x['answer_text']).lower())
    if key in seen: dups.append((x['sec'],x['num'])); continue
    seen.add(key)
    t,scope=topic_scope(x['sec'])
    q={'id':'B-%s-%d'%(x['sec'],x['num']),'source':'Question bank','srcDetail':'COE251 Question Bank, section %s, question %d (PDF page %d)'%(x['sec'],x['num'],x['page']-4 if x['page']>4 else x['page']),
       'topic':t,'scope':scope,'difficulty':difficulty(x),'stem':x['stem'],'code':x['code']}
    if x['open']:
        q['type']='short'; q['answer']=x['answer_text']
    else:
        q['type']='mcq'; q['opts']=x['opts']; q['ans']=x['ans']
        if len(x['ans'])>1: q['note']='The source marks more than one option as correct; selecting either is accepted.'
    v=ver.get((x['sec'],x['num']))
    if v:
        if v['status']=='ran' and v['match']: q['verified']='Verified: compiling and running this code prints the keyed answer.'
        elif (x['sec'],x['num']) in PTR32: q['note']='The key assumes 4-byte (32-bit) pointers. On a 64-bit PC a pointer is 8 bytes, so a compiler prints the doubled value. Know both.'
        elif v['status']=='ran': q['note']='This answer depends on the platform / undefined behaviour (addresses, garbage values or crashes), so a real run may differ from the key.'
        elif v['status']=='compile_error': q['note']='This snippet is written for an older compiler (implicit int, void main, K&R style). A modern compiler may reject it; the key assumes the old behaviour.'
    obj.append(q)
# VClass quiz
for i,x in enumerate(json.load(open('data/vclass_quiz.json',encoding='utf8')),1):
    q={'id':'V-%02d'%i,'source':'VClass quiz','srcDetail':x['src']+' (original wording from your VClass quiz review)','topic':None,'scope':'core','difficulty':'medium','stem':x['stem'],'code':x.get('code',''),'explain':x['explain']}
    qn=int(x['src'].split()[2][0] if False else re.search(r'Quiz (\d)',x['src']).group(1))
    q['topic']='Functions' if qn==6 else 'Pointers'
    if x['type']=='num': q['type']='num'; q['answer']=x['answer']
    else:
        q['type']='mcq' if x['type']=='mcq' else 'tf'; q['opts']=x['opts']; q['ans']=x['ans']
        if x['type']=='tf': q['type']='tf'
    obj.append(q)
gen=json.load(open('data/generated_obj.json',encoding='utf8'))
TM={'Getting Started & printf':'Getting Started & printf','Types & Arithmetic':'Types & Arithmetic','Decisions & Bitwise':'Decisions & Bitwise','Loops':'Loops','Arrays':'Arrays','Functions':'Functions','Pointers':'Pointers'}
for g in gen:
    g['srcDetail']='Generated for this simulator from lecture / quiz / lab patterns; the answer was computed by compiling and running the code' if g['code'] and g['type'] in('mcq','num') else 'Generated for this simulator from lecture / quiz / lab patterns'
    g['scope']='core'
    obj.append(g)
for q in obj: q.setdefault('code','')
print('objective total',len(obj),'dups removed',len(dups),dups)
from collections import Counter
print(Counter(q['source'] for q in obj)); print(Counter(q['topic'] for q in obj)); print(Counter(q['difficulty'] for q in obj))
os.makedirs('public/data',exist_ok=True)
json.dump(obj,open('public/data/objective.json','w',encoding='utf8'),ensure_ascii=False)

# ---------------- coding ----------------
import coding_specs
CS=coding_specs.C
HDRS=''
def build_run(src,stdin):
    h=hashlib.sha1(src.encode()).hexdigest()[:12]
    c=os.path.join(TMP,'c'+h+'.c'); e=os.path.join(TMP,'c'+h+'.exe')
    import time
    if not os.path.exists(e):
        open(c,'w').write(src)
        for attempt in range(6):
            r=subprocess.run([sys.executable,'-m','ziglang','cc',c,'-o',e,'-std=gnu11','-Wall','-fno-sanitize=undefined','-O0','-lm'],capture_output=True,text=True)
            if r.returncode==0: break
            if 'AccessDenied' in r.stderr or 'UnableToSpawn' in r.stderr: time.sleep(1.5); continue
            return None,r.stderr
        else: return None,r.stderr
    for attempt in range(8):
        try:
            o=subprocess.run([e],capture_output=True,text=True,input=stdin,timeout=5,errors='replace'); break
        except subprocess.TimeoutExpired: return None,'timeout'
        except PermissionError: time.sleep(1.0)
    else: return None,'permission denied running exe'
    return o.stdout.replace('\r',''),''
norm=lambda s:'\n'.join(l.rstrip() for l in s.replace('\r','').split('\n')).rstrip('\n')
def job(q):
    errs=[]
    for k,t in enumerate(q['tests']):
        exp=t['expected']
        if exp is None and q['oracle']: exp=q['oracle'](t['input'])
        if exp is None: errs.append('no expected for test %d'%k); continue
        src=q['solution']+('\n'+t['harness'] if t['harness'] else '')
        out,err=build_run(src,t['input'])
        if out is None: errs.append('test %d: compile/run fail %s'%(k,err[:300])); continue
        if norm(out)!=norm(exp): errs.append('test %d MISMATCH\n  input=%r\n  expected=%r\n  got=%r'%(k,t['input'],exp,out))
        t['expected']=norm(exp)
    # starter must NOT pass all tests
    if q['starter']:
        passed=0
        for t in q['tests']:
            src=q['starter']+('\n'+t['harness'] if t['harness'] else '')
            out,err=build_run(src,t['input'])
            if out is not None and norm(out)==t['expected']: passed+=1
        if passed==len(q['tests']): errs.append('STARTER ALREADY PASSES ALL TESTS')
    return q['id'],errs
with ThreadPoolExecutor(3) as ex: res=list(ex.map(job,CS))
bad=0
for i,e in res:
    if e: bad+=1; print('!!',i); [print('   ',x) for x in e]
print('coding questions',len(CS),'with problems',bad)
if bad: sys.exit(1)
out=[]
for q in CS:
    d={k:q[k] for k in('id','level','title','topic','lec','basis','statement','inp','out','constraints','starter','solution','alt','explain','steps','concepts','mistakes')}
    d['sample_main']=q.get('sample_main')
    d['tests']=[{'input':t['input'],'expected':t['expected'],'hidden':t['hidden'],'harness':t['harness']} for t in q['tests']]
    hs=[t['harness'] for t in q['tests'] if t['harness']]
    d['harness']=hs[:1] if hs else None
    out.append(d)
json.dump(out,open('data/coding_full.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('wrote coding_full.json')
