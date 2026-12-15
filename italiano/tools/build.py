import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
from parse import parse
from docx import Document
from docx.shared import Pt,RGBColor,Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml.ns import qn
NAVY=RGBColor(0x1f,0x38,0x64);GREY=RGBColor(0x59,0x59,0x59);LG=RGBColor(0x80,0x80,0x80)
PAL=[(0x7f,0x60,0x00),(0x0b,0x53,0x94),(0x99,0x00,0x00),(0x38,0x76,0x1d),(0x74,0x1b,0x47),(0x13,0x4f,0x5c),(0xb4,0x5f,0x06),(0x4c,0x11,0x30),(0x20,0x12,0x4d)]
def run(p,text,size,bold=None,italic=None,color=None,font=None):
    r=p.add_run(text);r.font.size=Pt(size)
    if bold is not None:r.bold=bold
    if italic is not None:r.italic=italic
    if color is not None:r.font.color.rgb=color
    r.font.name=font or 'Malgun Gothic'
    r._element.rPr.rFonts.set(qn('w:eastAsia'),'Malgun Gothic')
    return r
def para(d,al=None,after=None,indent=None):
    p=d.add_paragraph()
    if al is not None:p.alignment=al
    if after is not None:p.paragraph_format.space_after=Pt(after)
    if indent is not None:p.paragraph_format.left_indent=Pt(indent)
    return p
def build(src,out):
    meta,cast,scenes,expr=parse(src)
    d=Document();s=d.sections[0]
    s.page_width=Emu(7560310);s.page_height=Emu(10692130)
    s.left_margin=s.right_margin=Emu(899795);s.top_margin=s.bottom_margin=Emu(720090)
    C=AL.CENTER
    run(para(d,C,10),'ROMA',15,True,color=LG)
    run(para(d,C,5),'이탈리아어 낭독 교재',13,color=LG)
    run(para(d,C,5),f"{meta['part']}부 · {meta['ep']}화",12,True,color=NAVY)
    run(para(d,C,2),meta['title_it'],20,True,True,NAVY)
    run(para(d,C,2),meta['title_ko'],12,color=GREY)
    run(para(d,C,30),meta['subtitle'],12,color=RGBColor(0x40,0x40,0x40))
    nt=sum(len(x['turns']) for x in scenes)
    run(para(d,C,2),f"대사 {nt}턴 · 난이도 {meta['level']} · 배경: {meta['setting']}",9,color=GREY)
    run(para(d,C,2),f"오늘의 첩보 기술: {meta['technique']}",9,color=GREY)
    run(para(d,C,12),'지문 없이 대사만으로 구성 · 이탈리아어 본문 + 한국어 대역',9,color=GREY)
    run(para(d,C,7),'등장인물',10,True,color=NAVY)
    col={}
    for i,(n,desc) in enumerate(cast):
        col[n]=RGBColor(*PAL[i%len(PAL)])
        p=para(d,C,2);run(p,n+'  ',10,True);run(p,desc,9,color=GREY)
    para(d)
    p=para(d,after=12);run(p,'※ '+meta['note'],9,color=GREY)
    for sc in scenes:
        p=para(d,after=12);p.paragraph_format.space_before=Pt(14);p.paragraph_format.keep_with_next=True
        run(p,sc['title'].replace('[일상]','· 일상 대화').strip(),12,True,color=NAVY)
        for sp,it,ko in sc['turns']:
            p=para(d,after=1,indent=10);p.paragraph_format.keep_with_next=True
            run(p,sp,10,True,color=col.get(sp));run(p,'   '+it,11,color=RGBColor(0x1a,0x1a,0x1a))
            p=para(d,after=6,indent=10);run(p,ko,9,italic=True,color=LG)
    p=para(d,after=8);p.paragraph_format.space_before=Pt(18);run(p,'핵심 표현',11,True,color=NAVY)
    for e in expr:
        p=para(d,after=3,indent=10);run(p,e[0],10.5,True);run(p,'  —  '+e[1],10)
        if len(e)>2 and e[2]: run(p,'  ('+e[2]+')',9,color=GREY)
    p=para(d,after=8);p.paragraph_format.space_before=Pt(14);run(p,'다음 화 예고',11,True,color=NAVY)
    run(para(d,after=8),meta['next'],10)
    d.save(out)
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2])
