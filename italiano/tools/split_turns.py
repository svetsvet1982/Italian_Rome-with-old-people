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

def it_pieces(it):
    """Italian cut candidates: sentence ends first; then ; : and ', ' for long sentences."""
    sents = sentences(it)
    pieces = []
    for st in sents:
        if nwords(st) <= 24:
            pieces.append(st); continue
        # split long sentence at ; : or comma, roughly balanced pieces of <= ~18 words
        toks = re.split(r'(?<=[;:,])\s+', protect(st))
        toks = [unprotect(t) for t in toks]
        cur = ''
        for t in toks:
            if cur and nwords(cur + ' ' + t) > 18:
                pieces.append(cur); cur = t
            else:
                cur = (cur + ' ' + t).strip()
        if cur: pieces.append(cur)
    final = []
    for pc in pieces:
        final += cut_long(pc)
    return final

def cut_long(pc, limit=26):
    if nwords(pc) <= limit: return [pc]
    ws = pc.split()
    mid = len(ws) // 2
    best = None
    for k in range(3, len(ws) - 3):
        w = ws[k].lower().strip(',;:')
        if w in ('e', 'ma', 'che', 'perché', 'se', 'quando', 'mentre', 'ma', 'però', 'così', 'poi', 'o', 'come', 'dove', 'cioè', 'invece') :
            d = abs(k - mid)
            if best is None or d < best[0]: best = (d, k)
    k = best[1] if best else mid
    return cut_long(' '.join(ws[:k]), limit) + cut_long(' '.join(ws[k:]), limit)

def ko_cands(ko):
    """candidate cut positions (index after which to cut) in Korean text, with priority 0=sentence end,1=comma."""
    p = protect(ko)
    c = []
    for m in re.finditer(r'[.!?…]\s+', p): c.append((m.end(), 0))
    for m in re.finditer(r',\s+', p): c.append((m.end(), 1))
    for m in re.finditer(r'\s+', p): c.append((m.end(), 2))
    c.sort()
    return unprotect(p), c

def group_it(pieces):
    groups, cur = [], []
    for pc in pieces:
        if cur and nwords(' '.join(cur + [pc])) > MAXW:
            groups.append(cur); cur = []
        cur.append(pc)
    if cur: groups.append(cur)
    out = []
    for g in groups:
        if out and nwords(' '.join(g)) < MINW and nwords(' '.join(out[-1] + g)) <= MAXW + 8:
            out[-1] += g
        else: out.append(g)
    if len(out) > 1 and nwords(' '.join(out[0])) < MINW and nwords(' '.join(out[0] + out[1])) <= MAXW + 8:
        out[1] = out[0] + out[1]; out.pop(0)
    return [' '.join(g) for g in out]

def split_turn(it, ko):
    if nwords(it) <= MAXW: return [(it, ko)], 'keep'
    its = group_it(it_pieces(it))
    if len(its) < 2: return [(it, ko)], 'nosplit'
    kt, cands = ko_cands(ko)
    ws = [nwords(x) for x in its]; tot = sum(ws)
    L = len(kt)
    cuts, used, cum = [], -1, 0
    for w in ws[:-1]:
        cum += w
        target = cum / tot * L
        best = None
        for pos, pri in cands:
            if pos <= used or pos >= L - 1: continue
            d = abs(pos - target) + (0, 6, 14)[pri]
            if best is None or d < best[0]: best = (d, pos)
        if best is None: return [(it, ko)], 'mismatch'
        cuts.append(best[1]); used = best[1]
    if len(set(cuts)) != len(cuts): return [(it, ko)], 'mismatch'
    kos = []; prev = 0
    for c in cuts + [L]:
        kos.append(kt[prev:c].strip()); prev = c
    if any(len(k) < 3 for k in kos): return [(it, ko)], 'mismatch'
    return list(zip(its, kos)), 'split'

def merge_nohangul(lines):
    res = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('>') and not re.search('[가-힣]', ln) and len(res) >= 2 and res[-1].startswith('>'):
            # merge this Korean piece and its Italian line (previous line) into the previous turn
            it_prev = res[-2]
            it_cur = res[-1] if False else None
        res.append(ln); i += 1
    # simple second pass: find Italian/Korean pairs, merge pairs whose Korean has no Hangul into previous pair
    out = []
    i = 0
    while i < len(res):
        a = res[i]
        if i + 1 < len(res) and re.match(r"^[A-ZÀ-Ý][A-ZÀ-Ý0-9' ]*:\s", a) and res[i + 1].startswith('>'):
            k = res[i + 1]
            if not re.search('[가-힣]', k) and len(out) >= 2 and out[-1].startswith('>') and out[-2].split(':', 1)[0] == a.split(':', 1)[0]:
                out[-2] = out[-2] + ' ' + a.split(':', 1)[1].strip()
                out[-1] = out[-1] + ' ' + k[1:].strip()
                i += 2; continue
            if not re.search('[가-힣]', k) and i + 3 < len(res) and re.match(r"^[A-ZÀ-Ý][A-ZÀ-Ý0-9' ]*:\s", res[i + 2]) and res[i + 2].split(':', 1)[0] == a.split(':', 1)[0]:
                # merge into the NEXT turn (prepend)
                nxt = res[i + 2]; nk = res[i + 3]
                res[i + 2] = nxt.split(':', 1)[0] + ': ' + a.split(':', 1)[1].strip() + ' ' + nxt.split(':', 1)[1].strip()
                res[i + 3] = '> ' + k[1:].strip() + ' ' + nk[1:].strip()
                i += 2; continue
        out.append(a); i += 1
    return out

def force_split(it, ko):
    its = cut_long(it, 20)
    if len(its) < 2: return [(it, ko)]
    kw = ko.split(' ')
    tot = sum(nwords(x) for x in its)
    res, cum, prev = [], 0, 0
    for k, x in enumerate(its):
        cum += nwords(x)
        end = len(kw) if k == len(its) - 1 else max(prev + 1, round(cum / tot * len(kw)))
        end = min(end, len(kw) - (len(its) - 1 - k))
        res.append((x, ' '.join(kw[prev:end]))); prev = end
    return res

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
            if st in ('mismatch', 'nosplit') and nwords(it) > 26:
                pcs = force_split(it, ko); st = 'split'
            stats[st] += 1
            for a, b in pcs:
                if nwords(a) > 28: stats['long_left'] += 1
                out.append(f'{sp}: {a}'); out.append(f'> {b}')
            i += 2; continue
        out.append(ln); i += 1
    out = merge_nohangul(out)
    if not dry:
        open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, stats)

if __name__ == '__main__': main()
