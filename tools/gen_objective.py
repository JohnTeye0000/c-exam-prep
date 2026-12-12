import json,os,sys,subprocess,hashlib,random,tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tools')
from gen_specs import S
TMP=os.path.abspath('tmp'); os.makedirs(TMP,exist_ok=True)
HDR='#include <stdio.h>\n#include <stdint.h>\n#include <string.h>\n#include <math.h>\n'
def full(code):
    if 'int main' in code or 'void main' in code: return code if '#include' in code else HDR+code
    return HDR+'int main(void)\n{\n'+code+'\nreturn 0;\n}\n'
def run(code):
    src=full(code); h=hashlib.sha1(src.encode()).hexdigest()[:12]
    c=os.path.join(TMP,'g'+h+'.c'); e=os.path.join(TMP,'g'+h+'.exe')
    open(c,'w').write(src)
    import time
    for attempt in range(6):
        r=subprocess.run([sys.executable,'-m','ziglang','cc',c,'-o',e,'-std=gnu11','-fno-sanitize=undefined','-O0','-lm'],capture_output=True,text=True)
        if r.returncode==0: break
        if 'AccessDenied' in r.stderr or 'UnableToSpawn' in r.stderr: time.sleep(1.5); continue
        raise SystemExit('COMPILE FAIL\n'+code+'\n'+r.stderr)
    for attempt in range(8):
        try: o=subprocess.run([e],capture_output=True,text=True,timeout=5); break
        except PermissionError: time.sleep(1.0)
    return o.stdout.replace('\r','')
def work(sp):
    if sp['kind'] in('out',) or (sp['kind']=='num' and sp['code'] and sp['correct'] is None):
        sp['computed']=run(sp['code']).rstrip()
    return sp
with ThreadPoolExecutor(3) as ex: specs=list(ex.map(work,S))
rnd=random.Random(2026)
out=[]
for i,sp in enumerate(specs,1):
    k=sp['kind']
    correct=sp.get('computed') if sp.get('computed') is not None else sp['correct']
    norm=lambda t:' '.join(str(t).split())
    wrong=[(t.rstrip(),r) for t,r in sp['wrong'] if t is not None and r and norm(t)!=norm(correct)]
    q={'id':'G%03d'%i,'source':'Generated','topic':sp['topic'],'difficulty':sp['diff'],'stem':sp['stem'],'code':sp['code'] if k!='mc' and k!='tf' else '', 'explain':sp['explain']}
    if k in('out','mc'):
        # drop wrong entries equal to correct; keep up to 3
        wrong=wrong[:3]
        opts=[(str(correct).rstrip(),True,None)]+[(t,False,r) for t,r in wrong]
        rnd.shuffle(opts)
        q['type']='mcq'; q['opts']=[o[0] for o in opts]; q['ans']='ABCD'[[o[1] for o in opts].index(True)]
        q['why']={ 'ABCD'[j]:o[2] for j,o in enumerate(opts) if not o[1]}
        if len(opts)<3: print('WARN few opts',q['id'])
    elif k=='tf':
        q['type']='tf'; q['opts']=['True','False']; q['ans']='A' if correct=='True' else 'B'
    else:
        q['type']='num'; q['answer']=str(correct)
    if k=='out' or k=='num': q['code']=sp['code'] if 'int main' not in sp['code'] else sp['code']
    out.append(q)
json.dump(out,open('data/generated_obj.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
print(len(out))
for q in out:
    if q['type']=='mcq' and q['code']:
        print(q['id'],q['stem'][:40].replace('\n',' '),'| ANS',repr(q['opts']['ABCD'.index(q['ans'])]))
        for k,v in q['why'].items(): print('    ',k,repr(q['opts']['ABCD'.index(k)]),'-',v[:90])
    elif q['type']=='num': print(q['id'],'NUM',repr(q['answer']))
