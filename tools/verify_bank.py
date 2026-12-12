import json,re,os,sys,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
TMP=os.path.abspath('tmp')
q=json.load(open('data/bank_raw.json',encoding='utf8'))
cand=[x for x in q if not x['open'] and 'main' in x['code'] and re.search(r'output|print|display|result',x['stem'],re.I)]
HDR='#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <math.h>\n#include <ctype.h>\n#include <stdint.h>\n'
def one(x):
    code=x['code']
    src=(HDR if '#include' not in code else '')+code+'\n'
    h=hashlib.sha1(src.encode()).hexdigest()[:12]
    c=os.path.join(TMP,'v'+h+'.c'); e=os.path.join(TMP,'v'+h+'.exe'); open(c,'w').write(src)
    r=subprocess.run([sys.executable,'-m','ziglang','cc',c,'-o',e,'-std=gnu89','-w','-fno-sanitize=undefined','-O0','-lm'],capture_output=True,text=True)
    res={'sec':x['sec'],'num':x['num']}
    if r.returncode: res['status']='compile_error'; res['detail']=r.stderr[:200]
    else:
        try:
            o=subprocess.run([e],capture_output=True,text=True,timeout=3,input='',errors='replace'); res['status']='ran'; res['out']=o.stdout.replace('\r','')[:300]; res['rc']=o.returncode
        except subprocess.TimeoutExpired: res['status']='timeout'
    ans=x['opts']['ABCDEF'.index(x['ans'][0])] if x['ans'] else ''
    res['key']=ans
    norm=lambda t:re.sub(r'\s+','',t.lower())
    if res['status']=='ran':
        res['match']= norm(res['out'])==norm(ans)
        res['any']=[ 'ABCDEF'[i] for i,o in enumerate(x['opts']) if norm(o)==norm(res['out'])]
    return res
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,cand))
json.dump(R,open('data/bank_verify.json','w'),indent=1)
import collections
print(collections.Counter((r['status'],r.get('match')) for r in R))
