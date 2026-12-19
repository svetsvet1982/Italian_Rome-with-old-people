#!/usr/bin/env python3
"""Mechanically split long turns into short sentence-level turns (speaking practice).
Usage: split_turns.py FILE [--dry]   (rewrites FILE in place; prints stats)
Only turn lines in SCENE sections are touched. Italian and Korean are split at
sentence boundaries; a turn is split only if both languages yield the same
number of sentences. Pieces are regrouped to <= MAXW Italian words, and pieces
shorter than MINW words are merged with a neighbour."""
import re, sys
MAXW, MINW = 20, 5
ABBR = ['Dott.ssa', 'Dott.', 'Sig.ra', 'Sig.', 'Avv.', 'Prof.ssa', 'Prof.', 'Ing.', 'Cap.', 'On.', 'dott.ssa',
        'dott.', 'avv.', 'ecc.', 'S.p.A.', 'S.r.l.', 'S.r.l.s.', 'a.m.', 'p.m.', 'es.', 'n.', 'art.', 'sig.', 'Dr.', 'Mr.', 'Mrs.', 'St.']

def protect(s):
    # protect text inside «» and abbreviations and decimals
    out = []
    depth = 0
    for ch in s:
        if ch == '«': depth += 1
        if ch == '»': depth = max(0, depth - 1)
        if depth > 0 and ch in '.!?…':
            out.append({'.': '\x01', '!': '\x02', '?': '\x03', '…': '\x04'}[ch])
        else:
            out.append(ch)
    s = ''.join(out)
    for a in ABBR:
        s = s.replace(a, a.replace('.', '\x01'))
    s = re.sub(r'(\d)\.(\d)', lambda m: m.group(1) + '\x01' + m.group(2), s)
    s = re.sub(r'\.\.\.', '\x05\x05\x05', s)
    return s

def unprotect(s):
    return (s.replace('\x01', '.').replace('\x02', '!').replace('\x03', '?').replace('\x04', '…')
             .replace('\x05', '.'))

def sentences(s):
    p = protect(s)
    parts = re.split(r'(?<=[.!?…])\s+', p)
    return [unprotect(x).strip() for x in parts if x.strip()]

def nwords(s): return len(s.split())

def group(its, kos):
    """Regroup aligned sentences into pieces <= MAXW words (Italian), merging tiny ones."""
    pieces = []
    cur_i, cur_k = [], []
    for i, k in zip(its, kos):
        if cur_i and nwords(' '.join(cur_i + [i])) > MAXW:
            pieces.append([cur_i, cur_k]); cur_i, cur_k = [], []
        cur_i.append(i); cur_k.append(k)
    if cur_i: pieces.append([cur_i, cur_k])
    # merge tiny pieces with previous/next
    merged = []
    for pc in pieces:
        if merged and nwords(' '.join(pc[0])) < MINW and nwords(' '.join(merged[-1][0] + pc[0])) <= MAXW + 8:
            merged[-1][0] += pc[0]; merged[-1][1] += pc[1]
        else:
            merged.append(pc)
    if len(merged) > 1 and nwords(' '.join(merged[0][0])) < MINW and nwords(' '.join(merged[0][0] + merged[1][0])) <= MAXW + 8:
        merged[1][0] = merged[0][0] + merged[1][0]; merged[1][1] = merged[0][1] + merged[1][1]; merged.pop(0)
    return [(' '.join(a), ' '.join(b)) for a, b in merged]

def split_turn(it, ko):
    if nwords(it) <= MAXW: return [(it, ko)], 'keep'
    si, sk = sentences(it), sentences(ko)
    if len(si) < 2: return [(it, ko)], 'nosplit'
    if len(si) != len(sk): return [(it, ko)], 'mismatch'
    return group(si, sk), 'split'

def main():
    path = sys.argv[1]
    dry = '--dry' in sys.argv
    lines = open(path, encoding='utf-8').read().split('\n')
    out, i, insc = [], 0, False
    stats = dict(split=0, mismatch=0, nosplit=0, keep=0, long_left=0)
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('# '):
            insc = ln[2:].startswith('SCENE'); out.append(ln); i += 1; continue
        m = re.match(r'^([A-ZÀ-Ý][A-ZÀ-Ý0-9\' ]*):\s*(.+)$', ln)
        if insc and m and i + 1 < len(lines) and lines[i + 1].startswith('>'):
            sp, it, ko = m.group(1).strip(), m.group(2).strip(), lines[i + 1][1:].strip()
            pcs, st = split_turn(it, ko)
            stats[st] += 1
            for a, b in pcs:
                if nwords(a) > 28: stats['long_left'] += 1
                out.append(f'{sp}: {a}'); out.append(f'> {b}')
            i += 2; continue
        out.append(ln); i += 1
    if not dry:
        open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, stats)

if __name__ == '__main__': main()
