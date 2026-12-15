import sys,os,re,glob,unicodedata
sys.path.insert(0,os.path.dirname(__file__))
from parse import parse
from build import run,para,NAVY,GREY,LG
from docx import Document
from docx.shared import Pt,Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
def key(s):
    s=re.sub(r'^[«»"\'\s¿¡…\.]+','',s).lower()
    return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode()
def main(part,out):
    ent={}
    for f in sorted(glob.glob(f'src/{part}부*화.txt'),key=lambda x:int(re.search(r'부(\d+)화',x).group(1))):
        meta,cast,scenes,expr=parse(f)
        for e in expr:
            k=key(e[0])
            if k in ent: ent[k][2].append(meta['ep'])
            else: ent[k]=[e[0],e[1],[meta['ep']],e[2] if len(e)>2 else '']
    d=Document();s=d.sections[0]
    s.page_width=Emu(7560310);s.page_height=Emu(10692130)
    s.left_margin=s.right_margin=Emu(899795);s.top_margin=s.bottom_margin=Emu(720090)
    run(para(d,AL.CENTER,6),'ROMA',15,True,color=LG)
    run(para(d,AL.CENTER,4),f'{part}부 A–Z 색인',20,True,color=NAVY)
    run(para(d,AL.CENTER,20),f'핵심 표현 {len(ent)}개 · 이탈리아어 알파벳순 · 출현 화 표시',10,color=GREY)
    cur=None
    for k in sorted(ent):
        it,ko,eps,note=ent[k]
        L=k[:1].upper() if k[:1].isalpha() else '#'
        if L!=cur:
            cur=L;p=para(d,after=4);p.paragraph_format.space_before=Pt(12);run(p,L,13,True,color=NAVY)
        p=para(d,after=3,indent=10);run(p,it,10.5,True);run(p,'  —  '+ko,10)
        run(p,'  ['+', '.join(f'{e}화' for e in eps)+']',8.5,color=GREY)
    d.save(out);print(len(ent),'entries')
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
