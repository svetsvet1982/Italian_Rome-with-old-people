import re,sys
def parse(path):
    meta={};cast=[];scenes=[];expr=[];sec=None;cur=None;pending=None
    for n,raw in enumerate(open(path,encoding='utf-8'),1):
        line=raw.rstrip('\n')
        if not line.strip(): continue
        if line.startswith('# '):
            h=line[2:].strip()
            if h=='META': sec='meta'
            elif h=='CAST': sec='cast'
            elif h=='EXPRESSIONS': sec='expr'
            elif h.startswith('SCENE'):
                sec='scene'; cur={'title':h[5:].strip(),'turns':[]}; scenes.append(cur)
            else: raise ValueError(f'{n}: unknown section {h}')
            continue
        if sec=='meta':
            k,v=line.split(':',1); meta[k.strip()]=v.strip()
        elif sec=='cast':
            a,b=line.split('|',1); cast.append((a.strip(),b.strip()))
        elif sec=='expr':
            p=[x.strip() for x in line.split('|')]
            if len(p)<2: raise ValueError(f'{n}: bad expr')
            expr.append(p)
        elif sec=='scene':
            if line.startswith('>'):
                if pending is None: raise ValueError(f'{n}: Korean line without Italian')
                cur['turns'].append((pending[0],pending[1],line[1:].strip())); pending=None
            else:
                if pending is not None: raise ValueError(f'{n}: missing Korean for previous line')
                m=re.match(r'^([A-ZÀ-Ý][A-ZÀ-Ý0-9\' ]*):\s*(.+)$',line)
                if not m: raise ValueError(f'{n}: bad turn line: {line[:60]}')
                pending=(m.group(1).strip(),m.group(2).strip())
    if pending: raise ValueError('dangling italian line at end')
    return meta,cast,scenes,expr
