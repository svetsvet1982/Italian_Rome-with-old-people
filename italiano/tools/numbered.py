import sys,re
n=0;sc=False
for l in open(sys.argv[1],encoding='utf-8'):
    l=l.rstrip('\n')
    if l.startswith('# SCENE'): sc=True; print(l); continue
    if l.startswith('# '): sc=False
    if sc and re.match(r"^[A-ZÀ-Ý][A-ZÀ-Ý0-9' ]*: ",l): n+=1; print(f'{n} {l}')
