import json,subprocess,sys,re
lang,name=sys.argv[1],{'fr':'French','de':'German','es':'Spanish','it':'Italian','pt':'European Portuguese','nl':'Dutch'}[sys.argv[1]]
d=json.load(open('content_en.json'))
cases=list(d['cases'].items())
chunks=[{'ui':d['ui']},{'cases':dict(cases[:3])},{'cases':dict(cases[3:6])},{'cases':dict(cases[6:])}]
out={}
for i,c in enumerate(chunks):
    p=f"Translate the values of this JSON into natural {name}, as a native technical writer would write for website owners. Keep keys, structure, arrays and numbers (299 EUR, 49 EUR) unchanged. Keep WordPress, Google, Chrome, Search Console, .htaccess, wp-config.php, Stripe untranslated. No em dashes, no semicolons. Output ONLY valid JSON in a code block.\n\n"+json.dumps(c,ensure_ascii=False)
    import os
    cf=f'cache_{lang}_{i}.json'
    if os.path.exists(cf):
        j=json.load(open(cf))
    else:
      j=None
    for t in range(0 if j else 3):
        r=subprocess.run(['python3','/mnt/c/Users/lerer/Desktop/Orch/outils/lechat_web.py',p],capture_output=True,text=True,timeout=280)
        m=re.search(r'\{.*\}',r.stdout,re.S)
        try:
            j=json.loads(m.group(0)); json.dump(j,open(cf,'w'),ensure_ascii=False); break
        except Exception as e:
            j=None; sys.stderr.write(f'{lang} chunk{i} try{t} rc{r.returncode} fail\n')
    if j is None: sys.exit(3)
    if 'ui' in j: out['ui']=j['ui']
    if 'cases' in j: out.setdefault('cases',{}).update(j['cases'])
json.dump(out,open(f'content_{lang}.json','w'),ensure_ascii=False,indent=1)
print(lang,'ok')
