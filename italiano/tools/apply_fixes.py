import json,sys,re,glob
for jf in sys.argv[1:]:
    for r in json.load(open(jf,encoding='utf-8')):
        p,e=r['ep'].split('-'); f=f'src/{p}부{e}화.txt'
        s=open(f,encoding='utf-8').read().split('\n')
        old=f"{r['speaker']}: {r['old']}"; hits=[i for i,l in enumerate(s) if l==old]
        if len(hits)!=1: print('SKIP',r['ep'],r['old'][:50],len(hits)); continue
        i=hits[0]
        if r['new']!=r['old']: s[i]=f"{r['speaker']}: {r['new']}"
        if r.get('ko_new'): s[i+1]='> '+r['ko_new']
        open(f,'w',encoding='utf-8').write('\n'.join(s)); print('OK',r['ep'],r['new'][:60],'|',(r.get('ko_new') or '')[:40])
