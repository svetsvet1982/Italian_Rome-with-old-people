#!/usr/bin/env python3
"""add_reactions.py FILE JSON — insert listener-reaction turns.
JSON: [{"after":N,"speaker":"LUCA","it":"...","ko":"..."}] ; N = 1-based turn ordinal in SCENE sections
(turn = 'SPEAKER: it' line + following '> ko' line). Inserted after turn N, in descending order."""
import sys,re,json
f,j=sys.argv[1:3]
L=open(f,encoding='utf-8').read().split('\n')
ins=json.load(open(j,encoding='utf-8'))
cast=set(re.findall(r"^([A-ZÀ-Ý][A-ZÀ-Ý0-9' ]*) \|",'\n'.join(L),re.M))
in_sc=False;n=0;end={}
for i,l in enumerate(L):
    if l.startswith('# SCENE'): in_sc=True; continue
    if l.startswith('# ') and not l.startswith('# SCENE'): in_sc=False
    if in_sc and re.match(r"^[A-ZÀ-Ý][A-ZÀ-Ý0-9' ]*: ",l):
        n+=1; end[n]=i+1 if i+1<len(L) and L[i+1].startswith('>') else i
ok=0
by={}
for r in ins:
    if r['speaker'] not in cast or not re.search('[가-힣]',r['ko']) or re.search('[가-힣]',r['it']) or r['after'] not in end: continue
    by.setdefault(r['after'],[]).append(r)
for a in sorted(by,reverse=True):
    new=[]
    for r in by[a]: new+= [f"{r['speaker']}: {r['it']}",f"> {r['ko']}"]; ok+=1
    L[end[a]+1:end[a]+1]=new
open(f,'w',encoding='utf-8').write('\n'.join(L))
print(f,'inserted',ok,'of',len(ins))
