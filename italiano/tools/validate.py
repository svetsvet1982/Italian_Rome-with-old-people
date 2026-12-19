import sys,re,os
sys.path.insert(0,os.path.dirname(__file__))
from parse import parse
HANGUL=re.compile('[가-힣]')
def validate(path,minturns=130):
    errs=[];warn=[]
    meta,cast,scenes,expr=parse(path)
    for k in ['part','ep','title_it','title_ko','subtitle','level','setting','technique','note','next']:
        if k not in meta: errs.append(f'missing meta {k}')
    names={c[0] for c in cast}
    turns=[t for s in scenes for t in s['turns']]
    if len(turns)<minturns: errs.append(f'turns {len(turns)} < {minturns}')
    if not 8<=len(scenes)<=12: errs.append(f'scenes {len(scenes)} not in 8..12')
    if len(expr)<12: errs.append(f'expressions {len(expr)} < 12')
    if not any('일상' in s['title'] for s in scenes): errs.append('no [일상] scene')
    words=[len(t[1].split()) for t in turns]
    short=sum(1 for w in words if w<4)
    if short>len(turns)*0.15: errs.append(f'{short} turns under 4 words (word-list risk)')
    avg=sum(words)/max(1,len(words))
    if avg<7: errs.append(f'avg words/turn {avg:.1f} < 7')
    long_=[w for w in words if w>30]
    if long_: errs.append(f'{len(long_)} turns over 30 words (speaking-practice limit)')
    for i,(sp,it,ko) in enumerate(turns,1):
        if sp not in names: errs.append(f'unknown speaker {sp} (turn {i})')
        if HANGUL.search(it): errs.append(f'hangul in Italian turn {i}')
        if not HANGUL.search(ko): errs.append(f'no hangul in Korean turn {i}')
        if re.match(r'^\(.*\)$',it): errs.append(f'stage direction turn {i}')
    for e in expr:
        if HANGUL.search(e[0]): errs.append(f'expr italian has hangul: {e[0]}')
    return errs,dict(turns=len(turns),scenes=len(scenes),expr=len(expr),avg=round(avg,1),short=short)
if __name__=='__main__':
    bad=0
    for p in sys.argv[1:]:
        e,s=validate(p); print(os.path.basename(p),s)
        for x in e[:15]: print('  ERR',x)
        bad+=bool(e)
    sys.exit(1 if bad else 0)
