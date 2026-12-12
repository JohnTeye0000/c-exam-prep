import json,re
raw=json.load(open('data/quiz_reviews.json',encoding='utf8'))
out=[]
for qn,items in raw.items():
    for i,t in enumerate(items,1):
        t=t.replace('\r','')
        m=re.search(r'Question text(.*?)Question \d+\s*(Select one:|Answer:|AnswerTrue False)(.*)$',t,re.S) or re.search(r'Question text(.*?)Question \d+ Answer(True False)(.*)$',t,re.S)
        body=t.split('Question text',1)[1]
        correct=re.search(r"The correct answer is:? '?(.*?)'?\s*\.?$",body,re.S).group(1).strip().rstrip("'.") if False else None
        ca=re.search(r"The correct answer (?:is:|is) (.*)$",body,re.S).group(1).strip()
        fb=re.search(r'Feedback\n?(.*?)The correct answer',body,re.S).group(1).strip()
        fb=re.sub(r'^Correct\.\s*','',fb)
        if 'Select one:' in body:
            stem,rest=body.split('Select one:',1)
            stem=re.sub(r'Question \d+\s*$','',stem.strip()).strip()
            opts_txt=rest.split('Feedback')[0]
            opts=[re.sub(r'\s+$','',o) for o in re.split(r'\n?[a-d]\. ',('\n'+opts_txt.strip()))[1:]]
            opts=[o.strip() for o in opts]
            q={'type':'mcq','stem':stem,'opts':opts,'ans':'ABCD'[opts.index(ca.strip().strip("'"))] }
        elif 'AnswerTrue False' in body or 'Answer\nTrue False' in body.replace('Question %d '%i,''):
            stem=re.split(r'Question \d+ Answer',body)[0].strip()
            q={'type':'tf','stem':stem,'opts':['True','False'],'ans':'A' if ca.strip("'. ")=='True' else 'B'}
        else:
            stem=re.split(r'Answer: Question \d+',body)[0].strip()
            q={'type':'num','stem':stem,'answer':ca.strip()}
        q['explain']=fb; q['src']='VClass Quiz %s Q%d'%(qn,i)
        out.append(q)
json.dump(out,open('data/vclass_quiz.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
print(len(out))
for q in out[:3]+out[6:8]+out[11:13]: print(json.dumps(q,ensure_ascii=False)[:500])
