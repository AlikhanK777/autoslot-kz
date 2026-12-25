"""Builds the PA2 Word package from the markdown sections."""
import glob
import subprocess

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

cover = """---
title: "PA2. Project Plan, Requirements and Design"
subtitle: "AutoSlot KZ: online booking for tire fitting and car wash in Astana"
author: "Alikhan Kenzhebek, Azamat Oralkhan. Group SE-2408"
date: "Capstone Project (CP 2026), 6B06102 Software Engineering"
---
"""
text = cover + "\n\n".join(open(f).read() for f in sorted(glob.glob("[01][0-9]_*.md")))
open("/tmp/pa2.md", "w").write(text)
out = "../AutoSlotKZ_PA2.docx"
subprocess.run(["pandoc", "/tmp/pa2.md", "-o", out, "--resource-path=."], check=True)
d = Document(out)
s = d.sections[0]
s.page_width, s.page_height = Inches(8.27), Inches(11.69)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(s, side, Inches(0.8))
for st in d.styles:
    if st.type == 1 and st.element.rPr is not None or st.name in ("Normal", "Compact"):
        f = st.font
        f.name = "Calibri"
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), "Calibri")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            rf.attrib.pop(qn(a), None)
for n, size in (("Normal", 11), ("Compact", 9.5), ("Title", 20), ("Subtitle", 13), ("Heading 1", 15), ("Heading 2", 12.5)):
    st = next(x for x in d.styles if x.name and x.name.lower() == n.lower())
    st.font.size = Pt(size)
    if n.startswith(("Head", "Title", "Sub")):
        st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
for t in d.tables:
    pr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{e}")
        b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "4"); b.set(qn("w:color"), "999999")
        borders.append(b)
    pr.append(borders)
    # column widths follow the amount of text, with a minimum for short columns
    cols = list(zip(*[[c.text for c in r.cells] for r in t.rows]))
    mins = [min(1500, max(len(w) for x in c for w in (x.split() or [""])) * 100 + 240) for c in cols]
    avg = [min(90, sum(map(len, c)) / len(c)) for c in cols]
    spare = 9600 - sum(mins)
    widths = [int(m + spare * a_ / sum(avg)) for m, a_ in zip(mins, avg)]
    for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        g.set(qn("w:w"), str(w))
    for row in t.rows:
        for c, w in zip(row.cells, widths):
            c.width = w * 635
    head = t.rows[0]._tr.get_or_add_trPr()
    head.append(OxmlElement("w:tblHeader"))
    for c in t.rows[0].cells:
        sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "DCE6F0")
        c._tc.get_or_add_tcPr().append(sh)
d.save(out)
