"""Build an editable Word (.docx) version of the detailed dossier from its HTML.

usage: python3 docx_dossier.py <doc.html> <cover.png|-> <out.docx> [dossier|summary|qa]

Walks the dossier HTML (sections, headings, paragraphs, tables, cards, boxes,
lists, images, governance tags) and writes the same content as native Word
elements, right-to-left, in the initiative's visual identity.
"""
import base64, copy, io, math, re, sys

from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

SRC, COVER, OUT = sys.argv[1:4]

FONT = "IBM Plex Sans Arabic"
D, K, C, G, GD = "173F35", "476D55", "78966F", "BC9956", "8A6B30"
IVORY, INK, INK2, LINE, CELL = "F8F5EC", "1D2E28", "55635C", "E3DCCB", "FBF9F3"
GOLDBOX, GOLDLT = "F6EDDA", "DCC28E"

PAGE_W, MARGIN = 210, 18
CONTENT_W = PAGE_W - 2 * MARGIN  # mm

TAG_STYLE = {  # fill, text colour, dashed border colour
    "t-done": (D, "FFFFFF", None),
    "t-prop": (C, "FFFFFF", None),
    "t-target": (G, "FFFFFF", None),
    "t-model": (None, GD, G),
    "t-hypo": (None, INK2, "9AA49F"),
}

BLOCK = {"section", "h2", "h3", "h4", "p", "table", "div", "ul", "ol", "img"}


# ---------------------------------------------------------------- XML helpers
def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def set_child(parent, tag, **attrs):
    for old in parent.findall(qn(tag)):
        parent.remove(old)
    e = el(tag, **attrs)
    parent.append(e)
    return e


def rtl_par(p, align=None, before=0, after=4, line=1.25, keep=False, size=None):
    pPr = p._p.get_or_add_pPr()
    pPr.insert(0, el("w:bidi"))
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if keep:
        pf.keep_with_next = True
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "both":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if size:  # paragraph-mark size so empty/short lines don't inherit 11pt
        rPr = pPr.get_or_add_rPr() if hasattr(pPr, "get_or_add_rPr") else None
    return p


RUNKEYS = {"size", "bold", "color", "fill", "border", "ltr", "italic"}


def run(p, text, size=10.5, bold=False, color=INK, fill=None, border=None, ltr=False, italic=False):
    r = p.add_run(text)
    rPr = r._r.get_or_add_rPr()
    fonts = set_child(rPr, "w:rFonts")
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn("w:" + a), FONT)
    if bold:
        rPr.append(el("w:b")); rPr.append(el("w:bCs"))
    if italic:
        rPr.append(el("w:i")); rPr.append(el("w:iCs"))
    rPr.append(el("w:color", val=color))
    sz = int(round(size * 2))
    rPr.append(el("w:sz", val=sz)); rPr.append(el("w:szCs", val=sz))
    if border:
        rPr.append(el("w:bdr", val="dashed", sz=4, space=0, color=border))
    if fill:
        rPr.append(el("w:shd", val="clear", color="auto", fill=fill))
    if not ltr:
        rPr.append(el("w:rtl"))
    rPr.append(el("w:lang", val="ar-SA", bidi="ar-SA"))
    return r


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    set_child(tcPr, "w:shd", val="clear", color="auto", fill=fill)


def cell_borders(cell, **sides):  # side=(val, sz, color)
    tcPr = cell._tc.get_or_add_tcPr()
    b = set_child(tcPr, "w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        val, sz, color = sides.get(side, ("nil", 0, "auto"))
        b.append(el("w:" + side, val=val, sz=sz, space=0, color=color))


def cell_margins(cell, top=60, bottom=60, side=110):
    tcPr = cell._tc.get_or_add_tcPr()
    m = set_child(tcPr, "w:tcMar")
    for s, v in (("top", top), ("left", side), ("bottom", bottom), ("right", side)):
        m.append(el("w:" + s, w=v, type="dxa"))


def table_base(tbl, widths_mm, borders=False):
    tblPr = tbl._tbl.tblPr
    tblPr.append(el("w:bidiVisual"))
    set_child(tblPr, "w:tblW", w=int(sum(widths_mm) * 56.7), type="dxa")
    set_child(tblPr, "w:tblLayout", type="fixed")
    b = set_child(tblPr, "w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if borders and side in ("bottom", "insideH"):
            b.append(el("w:" + side, val="single", sz=4, space=0, color=LINE))
        else:
            b.append(el("w:" + side, val="nil"))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    grid = tbl._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths_mm):
        gc.set(qn("w:w"), str(int(w * 56.7)))
    for row in tbl.rows:
        for c, w in zip(row.cells, widths_mm):
            c.width = Mm(w)


def no_split(row, header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(el("w:cantSplit"))
    if header:
        trPr.append(el("w:tblHeader"))


def clean_cell(cell):
    """Drop the empty paragraph a new cell starts with, if content followed it."""
    ps = cell.paragraphs
    if len(cell._tc) > 2 and ps and not ps[0].text and not ps[0]._p.findall(".//" + qn("w:drawing")):
        first = ps[0]._p
        nxt = first.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            first.getparent().remove(first)
        elif nxt is not None:
            first.getparent().remove(first)
    # Word requires a cell to end with a paragraph
    if cell._tc[-1].tag != qn("w:p"):
        cell._tc.append(OxmlElement("w:p"))


# ---------------------------------------------------------------- numbering
class Lists:
    def __init__(self, doc):
        self.doc = doc
        self.numbering = doc.part.numbering_part.numbering_definitions._numbering
        self.bullet_abs = self._abstract("bullet", "•")
        self.number_abs = self._abstract("decimal", "%1.")
        self.bullet_num = self._num(self.bullet_abs)

    def _abstract(self, fmt, text):
        ids = [int(a.get(qn("w:abstractNumId"))) for a in self.numbering.findall(qn("w:abstractNum"))]
        aid = max(ids + [0]) + 1
        a = el("w:abstractNum", abstractNumId=aid)
        a.append(el("w:multiLevelType", val="singleLevel"))
        lvl = el("w:lvl", ilvl=0)
        lvl.append(el("w:start", val=1))
        lvl.append(el("w:numFmt", val=fmt))
        lvl.append(el("w:lvlText", val=text))
        lvl.append(el("w:lvlJc", val="left"))
        pPr = el("w:pPr")
        pPr.append(el("w:bidi"))
        pPr.append(el("w:ind", right=360, hanging=300))
        lvl.append(pPr)
        rPr = el("w:rPr")
        f = el("w:rFonts"); [f.set(qn("w:" + x), FONT) for x in ("ascii", "hAnsi", "cs")]
        rPr.append(f); rPr.append(el("w:color", val=G if fmt == "bullet" else D)); rPr.append(el("w:b")); rPr.append(el("w:bCs"))
        lvl.append(rPr)
        a.append(lvl)
        first_num = self.numbering.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(a)
        else:
            self.numbering.append(a)
        return aid

    def _num(self, aid, restart=False):
        ids = [int(n.get(qn("w:numId"))) for n in self.numbering.findall(qn("w:num"))]
        nid = max(ids + [0]) + 1
        n = el("w:num", numId=nid)
        n.append(el("w:abstractNumId", val=aid))
        if restart:
            o = el("w:lvlOverride", ilvl=0)
            o.append(el("w:startOverride", val=1))
            n.append(o)
        self.numbering.append(n)
        return nid

    def new_ordered(self):
        return self._num(self.number_abs, restart=True)

    @staticmethod
    def apply(p, num_id):
        pPr = p._p.get_or_add_pPr()
        numPr = el("w:numPr")
        numPr.append(el("w:ilvl", val=0))
        numPr.append(el("w:numId", val=num_id))
        pPr.insert(0, numPr)
        pPr.append(el("w:ind", right=360, hanging=300))


# ---------------------------------------------------------------- converter
def norm(s):
    return re.sub(r"\s+", " ", s)


def classes(t):
    return t.get("class", []) if isinstance(t, Tag) else []


class Builder:
    def __init__(self, doc):
        self.doc = doc
        self.lists = Lists(doc)
        self.img_n = 0
        self.line = 1.25   # paragraph line spacing
        self.pad = 1.0     # scale for cell padding
        self.tsize = 9.5   # table body text size

    # ---- inline content -> runs
    def inline(self, p, node, st):
        if isinstance(node, NavigableString):
            txt = norm(str(node))
            if txt:
                run(p, txt, **{k: v for k, v in st.items() if k in RUNKEYS})
            return
        if not isinstance(node, Tag):
            return
        cl = classes(node)
        if node.name == "br":
            p.add_run().add_break()
            return
        if node.name == "span" and "tag" in cl:
            k = next((c for c in cl if c.startswith("t-")), "t-prop")
            fill, color, border = TAG_STYLE[k]
            run(p, " " + norm(node.get_text()).strip() + " ", size=max(st.get("size", 10) - 2.5, 7.5),
                bold=True, color=color, fill=fill, border=border)
            return
        if node.name == "span" and "num" in cl:
            run(p, " " + node.get_text().strip() + " ", size=st.get("size", 10) - 1, bold=True,
                color="FFFFFF", fill=G)
            run(p, " ", size=st.get("size", 10))
            return
        s = dict(st)
        if node.name == "b":
            s["bold"] = True
        if node.name == "span" and "note" in cl:
            s.update(size=st.get("size", 10) - 1.5, color=INK2)
        if node.name == "span" and node.get("dir") == "ltr":
            s["ltr"] = True
        for ch in node.children:
            self.inline(p, ch, s)

    def para(self, parent, nodes, st, **pf):
        pf.setdefault("line", self.line)
        p = parent.add_paragraph()
        rtl_par(p, **pf)
        for n in nodes:
            self.inline(p, n, st)
        # trim leading/trailing spaces
        rs = p.runs
        if rs and rs[0].text:
            rs[0].text = rs[0].text.lstrip(" ")
        if rs and rs[-1].text:
            rs[-1].text = rs[-1].text.rstrip(" ")
        return p

    # ---- block content
    def blocks(self, parent, node, st, width):
        buf = []

        def flush():
            if any(not isinstance(n, NavigableString) or norm(str(n)).strip() for n in buf):
                self.para(parent, buf, st, after=st.get("after", 4))
            buf.clear()

        for ch in node.children:
            if isinstance(ch, Tag) and ch.name in BLOCK:
                flush()
                self.block(parent, ch, st, width)
            else:
                buf.append(ch)
        flush()

    def block(self, parent, t, st, width):
        cl = classes(t)
        name = t.name
        if name == "section":
            self.blocks(parent, t, st, width)
        elif name == "h2":
            small = t.find("small")
            num = small.get_text().strip() if small else ""
            if small:
                small.extract()
            p = parent.add_paragraph()
            rtl_par(p, before=14, after=8, keep=True)
            p.style = self.doc.styles["Heading 1"]
            rtl_par(p, before=14, after=8, keep=True)
            if num:
                run(p, num + "  ", size=12, bold=True, color=G)
            for ch in t.children:
                self.inline(p, ch, dict(size=17, bold=True, color=D))
            pPr = p._p.get_or_add_pPr()
            bdr = el("w:pBdr")
            bdr.append(el("w:bottom", val="single", sz=10, space=4, color=G))
            pPr.append(bdr)
        elif name in ("h3", "h4"):
            dark = st.get("dark")
            size = 13 if name == "h3" else 11.5
            color = GOLDLT if dark else (D if name == "h3" else D)
            p = parent.add_paragraph()
            if name == "h3" and not st.get("in_cell"):
                p.style = self.doc.styles["Heading 2"]
            rtl_par(p, before=8 if name == "h3" and not st.get("in_cell") else 0, after=3, keep=True)
            for ch in t.children:
                self.inline(p, ch, dict(size=size, bold=True, color=color))
        elif name == "p":
            s = dict(st)
            if "lead" in cl:
                s.update(size=12, bold=True, color=D)
            if "note" in cl or "muted" in cl:
                s.update(size=9, color=INK2)
            style = t.get("style", "")
            align = "center" if "text-align:center" in style else ("both" if not st.get("in_cell") else None)
            if "font-size:13pt" in style:
                s.update(size=14, bold=True)
            self.para(parent, list(t.children), s, align=align, after=st.get("after", 5))
        elif name in ("ul", "ol"):
            num_id = self.lists.new_ordered() if name == "ol" else self.lists.bullet_num
            s = dict(st)
            if "note" in cl:
                s.update(size=9, color=INK2)
            for li in t.find_all("li", recursive=False):
                p = self.para(parent, list(li.children), s, after=2)
                Lists.apply(p, num_id)
        elif name == "img":
            self.image(parent, t, width)
        elif name == "table":
            self.table(parent, t, st, width)
        elif name == "div":
            if "grid" in cl:
                self.grid(parent, t, st, width)
            elif "card" in cl or "box" in cl:
                self.boxed(parent, t, st, width)
            else:
                self.blocks(parent, t, st, width)

    def image(self, parent, t, width):
        src = t.get("src", "")
        if not src.startswith("data:"):
            return
        data = base64.b64decode(src.split(",", 1)[1])
        style = t.get("style", "")
        m = re.search(r"width:(\d+)mm", style)
        w = min(width, float(m.group(1))) if m else width
        p = parent.add_paragraph()
        rtl_par(p, align="center", before=2, after=4)
        p.add_run().add_picture(io.BytesIO(data), width=Mm(w))

    def boxed(self, parent, t, st, width):
        cl = classes(t)
        dark = "dark" in cl
        fill = D if dark else (GOLDBOX if "gold" in cl else (IVORY if "box" in cl else "FFFFFF"))
        tbl = parent.add_table(rows=1, cols=1)
        table_base(tbl, [width])
        cell = tbl.cell(0, 0)
        shade_cell(cell, fill)
        cell_margins(cell, top=int(110 * self.pad), bottom=int(110 * self.pad), side=170)
        if "card" in cl:
            cell_borders(cell, top=("single", 4, LINE), bottom=("single", 4, LINE), left=("single", 4, LINE),
                         right=("single", 18, G))
        elif "gold" in cl:
            cell_borders(cell, right=("single", 18, G))
        no_split(tbl.rows[0])
        s = dict(st, in_cell=True, after=2, dark=dark)
        if dark:
            s.update(color="FFFFFF")
        if "card" in cl:
            s.update(size=9.5)
        if "gold" in cl:
            s.update(bold=True, color=GD)
        self.blocks(cell, t, s, width - 7)
        clean_cell(cell)
        if not hasattr(parent, "_tc"):  # no extra gap when the box sits in a grid cell
            self.spacer(parent)

    def grid(self, parent, t, st, width):
        kids = [c for c in t.children if isinstance(c, Tag)]
        style = t.get("style", "")
        m = re.search(r"grid-template-columns:(\d+)mm", style)
        fr = re.search(r"grid-template-columns:([\d.]+)fr ([\d.]+)fr", style)
        if m:  # image + text layout
            widths = [float(m.group(1)) + 6, width - float(m.group(1)) - 6]
        elif fr:
            a, b2 = float(fr.group(1)), float(fr.group(2))
            widths = [width * a / (a + b2), width * b2 / (a + b2)]
        elif "g3" in classes(t):
            widths = [width / 3] * 3
        else:
            widths = [width / 2] * 2
        ncol = len(widths)
        rows = math.ceil(len(kids) / ncol)
        tbl = parent.add_table(rows=rows, cols=ncol)
        table_base(tbl, widths)
        for i, k in enumerate(kids):
            cell = tbl.cell(i // ncol, i % ncol)
            cell_margins(cell, top=int(40 * self.pad), bottom=int(40 * self.pad), side=60)
            if k.name == "div" and ("card" in classes(k) or "box" in classes(k)):
                self.boxed(cell, k, st, widths[i % ncol] - 2.5)
            elif k.name == "img":
                self.image(cell, k, widths[i % ncol] - 4)
            else:
                self.blocks(cell, k, dict(st, in_cell=True), widths[i % ncol] - 3)
            clean_cell(cell)
        for r in tbl.rows:
            no_split(r)
        self.spacer(parent)

    def table(self, parent, t, st, width):
        trs = t.find_all("tr", recursive=False) or t.find_all("tr")
        ncols = max(sum(int(c.get("colspan", 1)) for c in tr.find_all(["td", "th"], recursive=False)) for tr in trs)
        # column widths: explicit % on header cells, else weighted by text length
        lens = [[] for _ in range(ncols)]
        fixed = [None] * ncols
        for tr in trs:
            for j, c in enumerate(tr.find_all(["td", "th"], recursive=False)[:ncols]):
                lens[j].append(len(norm(c.get_text())))
                m = re.search(r"width:(\d+)%", c.get("style", ""))
                if m:
                    fixed[j] = float(m.group(1)) / 100 * width
        weights = [max(4.5, math.sqrt(max(l) if l else 1)) for l in lens]
        free = width - sum(f for f in fixed if f)
        wsum = sum(w for w, f in zip(weights, fixed) if not f)
        widths = [f if f else free * w / wsum for w, f in zip(weights, fixed)]
        tbl = parent.add_table(rows=len(trs), cols=ncols)
        table_base(tbl, widths, borders=True)
        small = ncols >= 5
        for i, tr in enumerate(trs):
            cells = tr.find_all(["td", "th"], recursive=False)
            header = all(c.name == "th" for c in cells)
            no_split(tbl.rows[i], header=header)
            for j, c in enumerate(cells[:ncols]):
                cell = tbl.cell(i, j)
                cell_margins(cell, top=int(50 * self.pad), bottom=int(50 * self.pad), side=90)
                if header:
                    shade_cell(cell, D)
                    s = dict(size=9 if small else 9.5, bold=True, color="FFFFFF")
                else:
                    shade_cell(cell, CELL)
                    s = dict(size=8.5 if small else self.tsize, color=INK)
                s.update(in_cell=True, after=1)
                self.blocks(cell, c, s, widths[j] - 3)
                clean_cell(cell)
        self.spacer(parent)

    def spacer(self, parent):
        p = parent.add_paragraph()
        rtl_par(p, before=0, after=0, line=1.0)
        pPr = p._p.get_or_add_pPr()
        rPr = el("w:rPr"); rPr.append(el("w:sz", val=8)); rPr.append(el("w:szCs", val=8))
        pPr.append(rPr)


# ---------------------------------------------------------------- schema order
ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
           "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
           "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection "
           "textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid "
           "vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl "
           "cs em lang eastAsianLayout specVanish oMath",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing "
             "tblInd tblBorders shd tblLayout tblCellMar tblLook",
    "sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType "
              "pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid printerSettings",
}


def reorder(root):
    for parent, order in ORDER.items():
        rank = {qn("w:" + n): i for i, n in enumerate(order.split())}
        for node in root.iter(qn("w:" + parent)):
            kids = list(node)
            kids.sort(key=lambda k: rank.get(k.tag, 999))
            # keep only the last occurrence of each property element
            last = {}
            for k in kids:
                last[k.tag] = k
            for k in list(node):
                node.remove(k)
            for k in kids:
                if last[k.tag] is k or k.tag in (qn("w:headerReference"), qn("w:footerReference")):
                    node.append(k)


# ---------------------------------------------------------------- document
def setup(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(10.5)
    rPr = st.element.get_or_add_rPr()
    f = rPr.find(qn("w:rFonts"))
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        f.set(qn("w:" + a), FONT)
    rPr.append(el("w:szCs", val=21))
    rPr.append(el("w:rtl"))
    rPr.append(el("w:lang", val="ar-SA", bidi="ar-SA"))
    st.element.get_or_add_pPr().append(el("w:bidi"))
    for name, size in (("Heading 1", 17), ("Heading 2", 13)):
        h = doc.styles[name]
        h.font.name = FONT
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor.from_string(D)
        hr = h.element.get_or_add_rPr()
        hf = hr.find(qn("w:rFonts"))
        if hf is None:
            hf = el("w:rFonts"); hr.insert(0, hf)
        for a in ("ascii", "hAnsi", "cs", "eastAsia"):
            hf.set(qn("w:" + a), FONT)
        for a in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
            if hf.get(qn("w:" + a)) is not None:
                del hf.attrib[qn("w:" + a)]
        h.paragraph_format.keep_with_next = True


def sect_rtl(section):
    section._sectPr.append(el("w:bidi"))


def footer(section, label):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    rtl_par(p, after=0)
    pPr = p._p.get_or_add_pPr()
    bdr = el("w:pBdr"); bdr.append(el("w:top", val="single", sz=4, space=4, color=G)); pPr.append(bdr)
    tabs = el("w:tabs"); tabs.append(el("w:tab", val="left", pos=int(CONTENT_W * 56.7))); pPr.append(tabs)
    run(p, "العقول الواعدة", size=8.5, bold=True, color=D)
    run(p, "  ·  د. أمل سعد سعيد القرني  ·  " + label, size=8.5, color=INK2)
    run(p, "\t", size=8.5)
    r = run(p, "", size=8.5, bold=True, color=G)
    for kind, text in (("begin", None), (None, " PAGE "), ("separate", None), (None, "1"), ("end", None)):
        if kind:
            r._r.append(el("w:fldChar", fldCharType=kind))
        elif text.strip() == "PAGE":
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text; r._r.append(it)
        else:
            tt = OxmlElement("w:t"); tt.text = text; r._r.append(tt)


def page_setup(sec, margin=MARGIN, label=None, number=True):
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, side, Mm(margin))
    sec.bottom_margin = Mm(margin + 2)
    sec.footer_distance = Mm(8)
    sect_rtl(sec)
    if label:
        footer(sec, label)
    if number:
        sec._sectPr.append(el("w:pgNumType", start=1))


def dossier(doc, b, soup):
    s0 = doc.sections[0]
    page_setup(s0, margin=0, number=False)
    s0.header_distance = s0.footer_distance = Mm(0)
    p = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
    rtl_par(p, align="center", after=0, line=1.0)
    p.add_run().add_picture(COVER, height=Mm(296))
    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    page_setup(s1, label="الملف التفصيلي للمبادرة")
    for i, sec in enumerate(soup.body.find_all("section", recursive=False)):
        if i and sec.find("h2") and ("ملحق" in sec.find("h2").get_text()):
            p = doc.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE)
        b.block(doc, sec, dict(size=10.5, color=INK), CONTENT_W)


def first_par(doc):
    p = doc.paragraphs[0] if doc.paragraphs else doc.add_paragraph()
    return p


def qa(doc, b, soup):
    page_setup(doc.sections[0], margin=16, label="أسئلة لجنة التحكيم المتوقعة والإجابات المقترحة")
    body = soup.body
    hdr = body.find("div", class_="hdr")
    if hdr:
        hdr.decompose()
    doc.element.body.remove(first_par(doc)._p)
    for card in body.find_all("div", class_="card"):
        card["style"] = ""
    b.blocks(doc, body, dict(size=10.5, color=INK), 210 - 32)


def summary(doc, b, soup):
    W = 210 - 28
    b.line, b.pad, b.tsize = 1.08, 0.3, 8.5
    sec = doc.sections[0]
    page_setup(sec, margin=12, number=False)
    sec.left_margin = sec.right_margin = Mm(14)
    sec.top_margin, sec.bottom_margin = Mm(8), Mm(15)
    # footer: author line (as in the PDF's bottom band)
    sec.footer.is_linked_to_previous = False
    fp = sec.footer.paragraphs[0]
    rtl_par(fp, after=0)
    bdr = el("w:pBdr"); bdr.append(el("w:top", val="single", sz=6, space=4, color=G)); fp._p.get_or_add_pPr().append(bdr)
    run(fp, "د. أمل سعد سعيد القرني", size=8.5, bold=True, color=D)
    run(fp, "  ·  مساعدة إدارية – سفيرة الثقافة المؤسسية · روضة القاعدة الجوية للبنات بالطائف · دكتوراه في أصول التربية الإسلامية – جامعة أم القرى",
        size=8, color=INK2)
    doc.element.body.remove(first_par(doc)._p)
    page = soup.body.find("div")
    band, content = [c for c in page.find_all("div", recursive=False)][:2]
    # header band: dark cell with the band's text lines + the mini tree image
    tbl = doc.add_table(rows=1, cols=2)
    table_base(tbl, [W - 46, 46])
    c_txt, c_img = tbl.cell(0, 0), tbl.cell(0, 1)
    for c in (c_txt, c_img):
        shade_cell(c, D)
        cell_margins(c, top=90, bottom=70, side=200)
    sizes = [(8.5, False, GOLDLT), (26, True, "FFFFFF"), (11.5, False, "EAF0EC"), (10, True, GOLDLT)]
    for line, (sz, bold, col) in zip([d for d in band.find_all("div", recursive=False)], sizes):
        p = c_txt.add_paragraph()
        rtl_par(p, after=1, line=1.1)
        run(p, norm(line.get_text()).strip(), size=sz, bold=bold, color=col)
    img = band.find("img")
    if img:
        b.image(c_img, img, 30)
    clean_cell(c_txt); clean_cell(c_img)
    b.spacer(doc)
    for t in content.find_all(["table"]):
        for td in t.find_all("td"):
            td["style"] = ""
    b.blocks(doc, content, dict(size=9.4, color=INK, after=1), W)
    # the trailing paragraphs after the last table: keep them tiny so the page holds
    body = doc.element.body
    for pel in body.findall(qn("w:p"))[-2:]:
        if not "".join(t.text or "" for t in pel.iter(qn("w:t"))):
            pPr = pel.get_or_add_pPr()
            sp = el("w:spacing", before=0, after=0, line=20, lineRule="exact"); pPr.append(sp)
            rPr = el("w:rPr"); rPr.append(el("w:sz", val=2)); rPr.append(el("w:szCs", val=2)); pPr.append(rPr)


KIND = sys.argv[4] if len(sys.argv) > 4 else "dossier"
TITLES = {"dossier": "الملف التفصيلي للمبادرة", "summary": "الملخص التنفيذي", "qa": "أسئلة اللجنة المتوقعة والإجابات المقترحة"}


def main():
    soup = BeautifulSoup(open(SRC, encoding="utf-8").read(), "lxml")
    doc = Document()
    setup(doc)
    props = doc.core_properties
    props.title = "العقول الواعدة – " + TITLES[KIND]
    props.subject = "المنظومة المؤسسية لاستثمار المعرفة البحثية وتطوير رياض الأطفال"
    props.author = "د. أمل سعد سعيد القرني"
    props.language = "ar-SA"
    b = Builder(doc)
    {"dossier": dossier, "summary": summary, "qa": qa}[KIND](doc, b, soup)

    for z in doc.settings.element.findall(qn("w:zoom")):
        z.set(qn("w:percent"), "100")
    reorder(doc.element)
    reorder(doc.styles.element)
    reorder(b.lists.numbering)
    for sec in doc.sections:
        reorder(sec.footer._element)
    doc.save(OUT)


if __name__ == "__main__":
    main()
