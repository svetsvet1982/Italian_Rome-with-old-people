#!/usr/bin/env python3
"""src/*.src 대본을 낭독용 docx로 만든다.  사용: python3 build_docx.py src/S1E01.src 출력.docx"""
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

NAVY, GREY = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x59, 0x59, 0x59)


def parse(path):
    meta, cast, scenes, exprs, in_expr = {}, [], [], [], False
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line:
            continue
        if line == "@expressions":
            in_expr = True
        elif in_expr:
            exprs.append(line.split("|"))
        elif line.startswith("@cast "):
            cast.append(line[6:].split("|"))
        elif line.startswith("@"):
            key, value = line[1:].split(" ", 1)
            meta[key] = value
        elif line.startswith("## "):
            scenes.append((line[3:], []))
        else:
            speaker, rest = line.split(": ", 1)
            it, ko = rest.split(" || ")
            scenes[-1][1].append((speaker, it, ko))
    return meta, cast, scenes, exprs


def check(meta, cast, scenes, exprs):
    turns = [t for _, lines in scenes for t in lines]
    text = " ".join(t[1] for t in turns).lower()
    errors = []
    if not 130 <= len(turns) <= 150:
        errors.append(f"turns={len(turns)}")
    if not 8 <= len(scenes) <= 12:
        errors.append(f"scenes={len(scenes)}")
    errors += [f"same speaker twice: {b[1]}" for a, b in zip(turns, turns[1:]) if a[0] == b[0]]
    errors += [f"over 35 words: {t[1]}" for t in turns if len(t[1].split()) > 35]
    errors += [f"one-person scene: {n}" for n, l in scenes if len({t[0] for t in l}) < 2]
    errors += [f"expression not in dialogue: {e[1]}" for e in exprs if e[1].lower() not in text]
    names = {c[0] for c in cast}
    errors += [f"not in cast: {s}" for s in {t[0].upper() for t in turns} - names]
    if len(exprs) < 12:
        errors.append(f"expressions={len(exprs)}")
    print(f"turns={len(turns)} scenes={len(scenes)} expressions={len(exprs)}")
    if errors:
        sys.exit("\n".join(errors))


def para(doc, *runs, center=False, before=0, after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, size, color, bold in runs:
        r = p.add_run(text)
        r.font.size, r.bold = Pt(size), bold
        if color is not None:
            r.font.color.rgb = color
    return p


def build(meta, cast, scenes, exprs, out):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Mm(20)
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "맑은 고딕")
    turns = sum(len(l) for _, l in scenes)
    season = meta["season"].split(" ")[0]

    para(doc, ("LA REDAZIONE", 15, GREY, True), center=True, before=120, after=8)
    para(doc, ("이탈리아어 낭독 교재", 13, GREY, False), center=True)
    para(doc, (f"시즌 {season} · {meta['ep']}화", 12, NAVY, True), center=True, before=30)
    title, ko_title = re.match(r"(.*) \((.*)\)", meta["title"]).groups()
    para(doc, (title, 20, NAVY, True), center=True)
    para(doc, (f"{ko_title} · {meta['place']}", 11, GREY, False), center=True, after=30)
    para(doc, (f"대사 {turns}턴 · 난이도 {meta['level']} · 말하기 기술: {meta['skill']}", 9, GREY, False), center=True)
    para(doc, (meta["summary"], 9, GREY, False), center=True)
    para(doc, ("등장인물", 10, NAVY, True), center=True, before=25, after=8)
    for name, role in cast:
        para(doc, (name + "  ", 10, None, True), (role, 9, GREY, False), center=True)
    doc.add_page_break()

    for heading, lines in scenes:
        para(doc, (heading, 12, NAVY, True), before=14, after=8).paragraph_format.keep_with_next = True
        for speaker, it, ko in lines:
            p = para(doc, (speaker.upper() + "   ", 9.5, NAVY, True), (it, 11, None, False), after=0)
            p.paragraph_format.keep_with_next = True
            para(doc, (ko, 9, GREY, False), after=7)

    para(doc, ("핵심 표현", 13, NAVY, True), before=20, after=8)
    for level, it, ko in exprs:
        para(doc, (f"[{level}]  ", 9, GREY, False), (it, 10.5, None, True), ("  —  " + ko, 9.5, GREY, False), after=4)
    doc.save(out)


if __name__ == "__main__":
    data = parse(sys.argv[1])
    check(*data)
    build(*data, sys.argv[2])
