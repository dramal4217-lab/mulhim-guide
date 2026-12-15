# -*- coding: utf-8 -*-
"""Builds the 22-slide RTL deck «العقول الواعدة» (16:9, editable text & shapes).
usage: python3 build_pptx.py <assets_dir> <out.pptx>"""
import sys, os, math
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from content import *

A = sys.argv[1]
OUTF = sys.argv[2]
FONT = "IBM Plex Sans Arabic"
D, K, C, G, I = "173F35", "476D55", "78966F", "BC9956", "F8F5EC"
D2, GL, INK, INK2, LINE, WHITE, PAPER = "0E2A23", "DCC28E", "1D2E28", "55635C", "E3DCCB", "FFFFFF", "FFFDF8"


def P(v):
    return Emu(int(round(v * 6350)))


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width, prs.slide_height = P(1920), P(1080)
BL = prs.slide_layouts[6]


def a(name):
    return os.path.join(A, name)


# ---------------------------------------------------------------- primitives
def _kill_style(sp):
    st = sp._element.find(qn("p:style"))
    if st is not None:
        sp._element.remove(st)


def box(s, x, y, w, h, fill=None, line=None, lw=1.5, shape=MSO_SHAPE.RECTANGLE, radius=None, dash=None, alpha=None):
    sp = s.shapes.add_shape(shape, P(x), P(y), P(w), P(h))
    _kill_style(sp)
    if fill:
        sp.fill.solid(); sp.fill.fore_color.rgb = rgb(fill)
        if alpha is not None:
            sf = sp.fill._xPr.find(qn("a:solidFill"))
            clr = sf[0]
            e = etree.SubElement(clr, qn("a:alpha")); e.set("val", str(int(alpha * 100000)))
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line); sp.line.width = Pt(lw * 0.5 * 1.5)
        if dash:
            ln = sp.line._get_or_add_ln()
            pd = etree.SubElement(ln, qn("a:prstDash")); pd.set("val", dash)
    else:
        sp.line.fill.background()
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sp.adjustments[0] = radius
    sp.text_frame.text = ""
    return sp


def rbox(s, x, y, w, h, fill=None, line=None, r=14, **kw):
    return box(s, x, y, w, h, fill, line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=min(.5, r / min(w, h)), **kw)


def circ(s, cx, cy, r, fill=None, line=None, lw=1.5, **kw):
    return box(s, cx - r, cy - r, 2 * r, 2 * r, fill, line, lw, shape=MSO_SHAPE.OVAL, **kw)


def ln(s, x1, y1, x2, y2, col=G, w=2, dash=None, arrow=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, P(x1), P(y1), P(x2), P(y2))
    c.line.color.rgb = rgb(col); c.line.width = Pt(w * .75)
    l = c.line._get_or_add_ln()
    if dash:
        pd = etree.SubElement(l, qn("a:prstDash")); pd.set("val", dash)
    if arrow:
        t = etree.SubElement(l, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return c


def img(s, name, x, y, w=None, h=None):
    return s.shapes.add_picture(a(name), P(x), P(y), P(w) if w else None, P(h) if h else None)


def T(s, x, y, w, h, paras, size=24, color=INK, bold=False, align="r", anchor="t", lh=1.3, sp_after=0):
    """paras: str | list of str | list of list of (text, {opts}) runs. size in px (pt = px/2)."""
    tb = s.shapes.add_textbox(P(x), P(y), P(w), P(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    bodyPr = tf._txBody.find(qn("a:bodyPr")); bodyPr.set("rtlCol", "1")
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"r": PP_ALIGN.RIGHT, "c": PP_ALIGN.CENTER, "l": PP_ALIGN.LEFT, "j": PP_ALIGN.JUSTIFY}[align]
        p.line_spacing = lh
        if sp_after:
            p.space_after = Pt(sp_after)
        pPr = p._p.get_or_add_pPr(); pPr.set("rtl", "1")
        runs = para if isinstance(para, list) else [(para, {})]
        runs = [(r_, {}) if isinstance(r_, str) else r_ for r_ in runs]
        for txt, o in runs:
            r = p.add_run(); r.text = txt
            f = r.font
            f.size = Pt(o.get("size", size) / 2)
            f.bold = o.get("bold", bold)
            f.color.rgb = rgb(o.get("color", color))
            f.name = FONT
            rPr = r._r.get_or_add_rPr()
            rPr.set("lang", "ar-SA")
            for tag in ("a:latin", "a:ea", "a:cs"):
                e = rPr.find(qn(tag))
                if e is None:
                    e = etree.SubElement(rPr, qn(tag))
                e.set("typeface", FONT)
    return tb


def notes(s, n):
    txt = notes_for(n)
    if txt:
        s.notes_slide.notes_text_frame.text = txt


# ---------------------------------------------------------------- slide furniture
def bg(s, dark=False, orn="orn_tr"):
    box(s, 0, 0, 1920, 1080, D if dark else I)
    if not dark and orn:
        img(s, orn + ".png", 0, 0, 1920, 1080)


def footer(s, n, dark=False):
    col = GL if dark else K
    sub = "C9D4CC" if dark else INK2
    ln(s, 110, 1012, 1810, 1012, G if not dark else "6F8A7C", 1)
    T(s, 1310, 1024, 500, 34, [[("العقول الواعدة", {"bold": True, "color": col}), ("  |  منظومة مؤسسية لاستثمار المعرفة البحثية", {"color": sub})]], 17)
    T(s, 660, 1024, 600, 34, OWNER_SHORT, 17, sub, align="c")
    T(s, 110, 1024, 200, 34, [[(f"{n:02d}", {"bold": True, "color": col}), (" / 22", {"color": sub})]], 18, align="l")


def kicker(s, x, y, w, txt, dark=False):
    T(s, x, y, w, 34, txt, 20, G if not dark else GL, bold=True)


def title(s, txt, y=78, x=110, w=1700, size=54, color=D, kick=None, dark=False):
    if kick:
        kicker(s, x, y - 40, w, kick, dark)
    T(s, x, y, w, 90, txt, size, color if not dark else WHITE, bold=True)
    img(s, "branch.png", x + w - 186, y + 92, 186, 48)


STATUS = {  # governance legend
    "done": ("منجز قائم", D, WHITE, None),
    "model": ("نموذج تصوري", None, "8A6B30", G),
    "prop": ("مقترح تطبيقي", C, WHITE, None),
    "target": ("مستهدف مستقبلي", G, WHITE, None),
    "hypo": ("مثال افتراضي", None, INK2, "9AA49F"),
    "fact": ("فرضية تحتاج إلى تحقق", None, "8A6B30", G),
}


def tag(s, x_right, y, kind, text=None, size=17):
    label, fill, fg, line = STATUS[kind]
    label = text or label
    w = len(label) * size * .52 + 44
    b = rbox(s, x_right - w, y, w, size * 2.1, fill, line, r=size * 1.05, dash="dash" if line else None, lw=1.6)
    T(s, x_right - w, y, w, size * 2.1, label, size, fg, bold=True, align="c", anchor="m")
    return x_right - w


def icon(s, name, x, y, sz, tone="g"):
    return img(s, f"ic_{name}_{tone}.png", x, y, sz, sz)


def numdot(s, cx, cy, n, r=24, fill=G, fg=WHITE, size=None):
    circ(s, cx, cy, r, fill)
    T(s, cx - r, cy - r, 2 * r, 2 * r, str(n), size or int(r * 1.1), fg, True, "c", "m")


def new(dark=False, orn="orn_tr"):
    s = prs.slides.add_slide(BL)
    bg(s, dark, orn)
    return s


# =============================================================== 01 COVER
s = prs.slides.add_slide(BL)
img(s, "cover.png", 0, 0, 1920, 1080)
box(s, 1400, 118, 410, 2, G)
T(s, 1010, 70, 800, 40, "مبادرة مقدَّمة إلى " + SCOPE, 21, GL, align="r")
T(s, 900, 270, 910, 180, NAME, 128, WHITE, True, lh=1.0)
box(s, 1500, 470, 310, 4, G)
T(s, 1010, 500, 800, 140, SUBTITLE, 42, "EAF0EC", lh=1.35)
T(s, 1010, 660, 800, 50, [[("❝ ", {"color": G}), (SLOGAN, {}), (" ❞", {"color": G})]], 32, GL, True)
box(s, 1220, 800, 590, 1, "6F8A7C")
T(s, 1010, 820, 800, 34, "إعداد وابتكار", 20, GL)
T(s, 1010, 856, 800, 56, OWNER, 38, WHITE, True)
T(s, 1010, 914, 800, 34, ROLE + "  |  " + ORG, 20, "C9D4CC")
T(s, 1010, 950, 800, 34, DEGREE, 20, "C9D4CC")
notes(s, 1)

# =============================================================== 02 QUESTION
s = prs.slides.add_slide(BL)
img(s, "question.png", 0, 0, 1920, 1080)
T(s, 360, 120, 1200, 40, "السؤال المحوري", 24, GL, True, "c")
box(s, 900, 170, 120, 3, G)
T(s, 200, 215, 1520, 260, [[("ماذا لو كانت حلولُ كثيرٍ من تحديات الميدان", {})],
                           [("موجودةً بالفعل", {"color": GL}), (" في الرسائل العلمية لمنسوبات التعليم؟", {})]], 66, WHITE, True, "c", lh=1.45)
T(s, 460, 490, 1000, 40, "معرفةٌ كامنة على الرفوف… تنتظر من يحوّلها إلى أثر", 26, "C9D4CC", align="c")
footer(s, 2, True)
notes(s, 2)

# =============================================================== 03 OWNER
s = new()
# identity panel (right)
rbox(s, 1290, 70, 520, 920, D, r=28)
img(s, "orn_bl.png", 1290, 70, 520, 920) if False else None
circ(s, 1550, 285, 150, WHITE, G, 3)
img(s, "owner_logo_round.png", 1405, 140, 290, 290)
T(s, 1320, 465, 460, 30, "صاحبة المبادرة", 20, GL, True, "c")
T(s, 1320, 500, 460, 60, OWNER, 34, WHITE, True, "c")
box(s, 1490, 570, 120, 3, G)
T(s, 1320, 592, 460, 100, [ROLE, ORG], 21, "D5DED8", align="c", lh=1.45)
T(s, 1320, 730, 460, 200, [[("«", {"color": G}), ("أؤمن بأن الرسالة العلمية مسؤوليةٌ تجاه الميدان، لا محطةٌ أكاديمية تنتهي بالمناقشة", {}), ("»", {"color": G})]], 23, GL, False, "c", lh=1.55)
# cards (left)
title(s, "خبرةٌ علمية وإدارية تقود الفكرة", x=110, w=1130, size=50)
cards = [
    ("uni", "المؤهل العلمي", ["دكتوراه في أصول التربية الإسلامية", "جامعة أم القرى"]),
    ("search", "التخصص البحثي", ["المنهجية الفكرية والمحكمات الشرعية", "وتطبيقاتها التربوية"]),
    ("gear", "الخبرة الإدارية والمؤسسية", ["مساعدة إدارية في روضة القاعدة الجوية", "سفيرة الثقافة المؤسسية"]),
    ("books", "منتجات معرفية ذات صلة", ["رسالة الدكتوراه · حقيبة «" + KIT + "»", "دليل إجرائي لتفعيل أسس المنهجية الفكرية"]),
]
for i, (ic, h, lines) in enumerate(cards):
    col, row = i % 2, i // 2
    x = 680 - col * 570 + 0
    y = 270 + row * 270
    rbox(s, x, y, 550, 240, WHITE, LINE, r=20)
    box(s, x + 546, y + 30, 4, 180, G)
    circ(s, x + 470, y + 70, 42, I, G, 1.5)
    icon(s, ic, x + 444, y + 44, 52, "d")
    T(s, x + 30, y + 46, 380, 46, h, 28, D, True)
    T(s, x + 30, y + 122, 490, 100, lines, 21, INK2, lh=1.45)
    tag(s, x + 410, y + 196 - 8, "done", size=14) if False else None
rbox(s, 110, 820, 1120, 120, "F1EBDC", None, r=18)
icon(s, "doc", 1140, 846, 64, "g")
T(s, 150, 838, 970, 90, [[("مشاركات علمية في ملتقيات وندوات تربوية", {"bold": True, "color": D})],
                         [("منها ملتقى الباحثات التربويات، وندوة قضايا المرأة في القرآن (وفق ملف الإنجاز، وتُرفق الشواهد).", {})]], 21, INK2, lh=1.5)
tag(s, 1230, 216, "done", "منجز قائم موثّق بملف الإنجاز", 15)
footer(s, 3)
notes(s, 3)

# =============================================================== 04 STORY
s = new(orn="orn_bl")
title(s, "قصة المبادرة: من تأمّل الواقع إلى منظومة مؤسسية", kick="04 | الرحلة")
# path
xs = [1650, 1310, 970, 630, 290]
for i in range(4):
    ln(s, xs[i] - 110, 470, xs[i + 1] + 110, 470, G, 3, "dash")
stages = [
    ("stage0.png", "تأمّل", "رسائل علمية متميزة لدى منسوبات التعليم، يتوقف كثير منها عند منح الدرجة."),
    ("stage1.png", "تساؤل", "هل تُستثمر هذه المعرفة في تحديات رياض الأطفال؟ وكيف نصل إليها؟"),
    ("stage2.png", "تجربة ذاتية", "تحويل رسالة الدكتوراه إلى حقيبة «" + KIT + "» كشف إمكان الانتقال من البحث إلى التطبيق."),
    ("stage3.png", "فكرة", "استقطاب الرسائل العلمية وربطها باحتياجات الروضات."),
    ("minitree.png", "منظومة", "إعادة هندسة الفكرة إلى منظومة لإدارة المعرفة بستة مكونات متكاملة."),
]
for i, (im, h, t) in enumerate(stages):
    cx = xs[i]
    circ(s, cx, 470, 112, WHITE, G if i < 4 else D, 2.5 if i < 4 else 5)
    img(s, im, cx - 85, 385, 170, 170)
    numdot(s, cx + 82, 380, i + 1, 22, D if i < 4 else G)
    T(s, cx - 160, 610, 320, 50, h, 32, D, True, "c")
    T(s, cx - 160, 664, 320, 150, t, 21, INK2, align="c", lh=1.5)
rbox(s, 360, 840, 1200, 86, D, r=43)
T(s, 360, 840, 1200, 86, [[("عقولٌ باحثةٌ واعدة… ", {"color": GL}), ("تصنع عقولَ أطفالٍ واعدة", {"color": WHITE})]], 34, WHITE, True, "c", "m")
# legend
T(s, 1440, 950, 370, 30, "مفتاح التصنيف في العرض:", 15, INK2, True)
xr = 1440
for k in ("done", "model", "prop", "target", "hypo"):
    xr = tag(s, xr, 946, k, size=13) - 12
footer(s, 4)
notes(s, 4)

# =============================================================== 05 GAP
s = new(orn=None)
img(s, "gap.png", 0, 0, 1920, 1080)
box(s, 0, 1000, 1920, 80, I)
title(s, "الفجوة: معرفةٌ متاحة… واحتياجٌ قائم… ولا جسرَ بينهما", kick="05 | الفجوة التي تعالجها المبادرة")
tag(s, 1810, 236, "fact", "فرضية عمل تُختبر ميدانيًا في التجربة الأولية", 17)
T(s, 1360, 680, 450, 50, "المعرفة البحثية المتاحة", 30, GL, True)
T(s, 1360, 740, 450, 220, ["رسائل ماجستير ودكتوراه", "بحوث ودراسات محكّمة", "حقائب وبرامج تدريبية", "خبرات تخصصية متراكمة"], 23, WHITE, lh=1.6)
T(s, 110, 680, 450, 50, "احتياجات رياض الأطفال", 30, GL, True)
T(s, 110, 740, 450, 220, ["تحديات تعليمية ونمائية", "تحديات إدارية وتنظيمية", "الشراكة مع الأسرة", "احتياجات التطوير المهني"], 23, WHITE, lh=1.6)
T(s, 700, 690, 520, 50, "فجوة الربط", 34, "8A6B30", True, "c")
T(s, 700, 748, 520, 230, ["غياب الحصر المنظم للكفاءات", "غياب تصنيف الإنتاج وفق الاحتياج", "غياب قناة إحالة بين الطرفين", "غياب آلية تحويل النتائج إلى تطبيق"], 22, D, align="c", lh=1.6)
T(s, 640, 300, 640, 120, "تُختبر الفرضية عبر: حصر أولي للكفاءات + رصد احتياجات عيّنة من الروضات + تحليل نسبة التحديات التي يوجد لها سند بحثي.", 19, INK2, align="c", lh=1.5)
footer(s, 5)
notes(s, 5)

# =============================================================== 06 IDEA
s = new()
title(s, "من رأس مالٍ فكريٍّ فردي… إلى رأس مالٍ معرفيٍّ مؤسسي", kick="06 | فكرة المبادرة")
# inputs right
T(s, 1390, 250, 420, 40, "المدخلات الفردية", 28, K, True)
ins = [("uni", "مؤهلات علمية عليا"), ("books", "رسائل وبحوث ودراسات"), ("bulb", "خبرات تخصصية"), ("doc", "منتجات معرفية")]
for i, (ic, t) in enumerate(ins):
    y = 310 + i * 128
    rbox(s, 1390, y, 420, 104, WHITE, LINE, r=18)
    circ(s, 1752, y + 52, 34, I, C)
    icon(s, ic, 1732, y + 32, 40, "k")
    T(s, 1410, y, 300, 104, t, 24, INK, True, anchor="m")
# center process
circ(s, 960, 570, 300, "EFE8D6", None)
circ(s, 960, 570, 300, None, G, 2, dash="dash")
circ(s, 960, 570, 215, WHITE, None)
img(s, "minitree_gold.png", 790, 380, 340, 340)
procs = ["حصر", "تصنيف", "مطابقة", "تحويل", "قياس"]
for i, p in enumerate(procs):
    ang = math.radians(-90 + i * 72)
    px, py = 960 + 258 * math.cos(ang), 570 + 258 * math.sin(ang)
    rbox(s, px - 72, py - 26, 144, 52, D, None, r=26)
    T(s, px - 72, py - 26, 144, 52, p, 22, WHITE, True, "c", "m")
for x1, x2 in ((1370, 1275), (645, 550)):
    ln(s, x1, 570, x2, 570, G, 4, arrow=True)
# outputs left
T(s, 110, 250, 420, 40, "المخرجات المؤسسية", 28, D, True)
outs = [("shield", "ذاكرة معرفية موثّقة"), ("flask", "حلول مجرَّبة ميدانيًا"), ("cycle", "أدلة قابلة للتعميم"), ("target", "قرار مبنيّ على الشواهد")]
for i, (ic, t) in enumerate(outs):
    y = 310 + i * 128
    rbox(s, 110, y, 420, 104, D, None, r=18)
    circ(s, 472, y + 52, 34, "24584A", G)
    icon(s, ic, 452, y + 32, 40, "g")
    T(s, 130, y, 300, 104, t, 24, WHITE, True, anchor="m")
rbox(s, 110, 870, 1700, 100, "F1EBDC", None, r=20)
T(s, 150, 870, 1620, 100, [[("القيمة الجوهرية: ", {"bold": True, "color": "8A6B30"}), ("ليست مكتبةً رقمية تحفظ الملفات، بل دورةُ تشغيل تحوّل المعرفة الكامنة إلى أثرٍ مؤسسي متجدد.", {"color": D, "bold": True})]], 27, D, align="c", anchor="m")
footer(s, 6)
notes(s, 6)

# =============================================================== 07 VMG
s = new(orn="orn_bl")
title(s, "الرؤية والرسالة والأهداف", kick="07 | التوجه الاستراتيجي")
rbox(s, 110, 220, 1700, 104, WHITE, LINE, r=20)
box(s, 1806, 240, 4, 64, G)
T(s, 1600, 220, 180, 104, "الرسالة", 28, "8A6B30", True, anchor="m")
T(s, 150, 220, 1440, 104, "بناء منظومة مؤسسية تحصر الكفاءات والإنتاج العلمي لمنسوبات التعليم، وتربطه بتحديات رياض الأطفال، وتحوّله إلى حلول مجرّبة يُقاس أثرها وتُعمَّم.", 23, INK, lh=1.5, anchor="m")
cx, cy, R = 960, 655, 255
circ(s, cx, cy, R + 40, None, G, 1.4, dash="dash")
circ(s, cx, cy, R - 70, D, None)
circ(s, cx, cy, R - 84, None, G, 1.2)
T(s, cx - 150, cy - 112, 300, 36, "الرؤية", 24, GL, True, "c")
T(s, cx - 160, cy - 70, 320, 170, "رياضُ أطفالٍ تُدار بالمعرفة، وتُبنى حلولها على البحث العلمي", 28, WHITE, True, "c", lh=1.45)
goals = [("people", "حصر الكفاءات العلمية لمنسوبات التعليم وتوثيقها"),
         ("books", "تصنيف الإنتاج المعرفي وفق احتياجات رياض الأطفال"),
         ("flag", "رصد التحديات الميدانية وترتيب أولوياتها"),
         ("match", "ربط التحديات بالحلول البحثية وفق معايير علمية"),
         ("flask", "تحويل المعرفة إلى منتجات قابلة للتجريب"),
         ("radar", "قياس الأثر وتعميم الحلول الناجحة")]
angs = [-40, 0, 40, -140, 180, 140]
for i, (ic, t) in enumerate(goals):
    ang = math.radians(angs[i])
    gx, gy = cx + (R + 40) * math.cos(ang), cy + (R + 40) * math.sin(ang)
    circ(s, gx, gy, 50, WHITE, G, 2.5)
    icon(s, ic, gx - 27, gy - 27, 54, "d")
    numdot(s, gx + (34 if i < 3 else -34), gy - 38, i + 1, 17, G, size=18)
    if i < 3:
        T(s, gx + 72, gy - 50, 480, 100, t, 22, INK, True, "r", "m", lh=1.4)
    else:
        T(s, gx - 72 - 480, gy - 50, 480, 100, t, 22, INK, True, "l", "m", lh=1.4)
footer(s, 7)
notes(s, 7)

# =============================================================== 08 ALIGNMENT
s = new()
title(s, "المواءمة الاستراتيجية مع التوجهات الوطنية", kick="08 | الاتساق الوطني")
cols = [
    ("users", "رؤية المملكة 2030", "برنامج تنمية القدرات البشرية",
     "تمكين المواطن من المنافسة عالميًا بتعزيز القيم وتطوير المهارات الأساسية ومهارات المستقبل وتنمية المعارف، والعناية بمرحلة رياض الأطفال.",
     "توظيف المعرفة البحثية في ممارسات تنمّي مهارات التفكير والقيم لدى طفل الروضة.",
     "hrsd.gov.sa · صفحة برنامج تنمية القدرات البشرية · vision2030.gov.sa"),
    ("bulb", "منظومة البحث والابتكار", "الأولويات الوطنية للبحث والتطوير والابتكار",
     "التوجه الوطني لتعظيم أثر البحث والتطوير والابتكار وتحويله إلى قيمة، بقيادة هيئة تنمية البحث والتطوير والابتكار.",
     "نموذج ميداني لتحويل البحث التربوي إلى حلول تطبيقية قابلة للقياس.",
     "rdia.gov.sa · الأولويات الوطنية المعلنة عام 2022م"),
    ("home", "جودة التعليم", "مبادرات منظومة التعليم في برامج تحقيق الرؤية",
     "مبادرات وزارة التعليم ضمن برامج تحقيق الرؤية، ومنها التوسع في رياض الأطفال وتحسين جودة التعلم.",
     "دعم القسم بحلول مبنية على الشواهد، واستثمار الكفاءات الوطنية داخل الإدارة.",
     "moe.gov.sa · مبادرات منظومة التعليم والتدريب في برامج تحقيق الرؤية"),
]
for i, (ic, h, sub, align_t, contrib, src) in enumerate(cols):
    x = 1810 - (i + 1) * 545 - i * 32 + 0
    x = 1265 - i * 577
    rbox(s, x, 240, 545, 660, WHITE, LINE, r=22)
    rbox(s, x, 240, 545, 170, D, None, r=22)
    box(s, x, 380, 545, 30, D)
    icon(s, ic, x + 455, 268, 62, "g")
    T(s, x + 30, 266, 410, 50, h, 31, WHITE, True)
    T(s, x + 30, 322, 410, 70, sub, 20, GL, lh=1.35)
    T(s, x + 30, 432, 485, 36, "مجال الاتساق", 20, "8A6B30", True)
    T(s, x + 30, 468, 485, 170, align_t, 21, INK, lh=1.55)
    box(s, x + 30, 650, 485, 1.5, LINE)
    T(s, x + 30, 666, 485, 36, "إسهام المبادرة", 20, K, True)
    T(s, x + 30, 702, 485, 110, contrib, 21, D, True, lh=1.55)
    T(s, x + 30, 838, 485, 50, "المصدر: " + src, 15, INK2, lh=1.35)
T(s, 110, 920, 1700, 70, "تقتصر المواءمة على التوجهات العامة المعلنة رسميًا، ولا تُنسب إلى المبادرة أي مستهدفات وطنية رقمية. ويُستكمل التوثيق بنصوص الوثائق الرسمية وتواريخ الاطلاع في الملف التفصيلي.", 17, INK2, align="c", lh=1.5)
footer(s, 8)
notes(s, 8)

# =============================================================== 09 SYSTEM TREE
s = new(orn=None)
img(s, "systree.png", 0, 0, 1920, 1080)
title(s, "البنية المتكاملة: شجرةُ معرفةٍ بستة مكونات", kick="09 | بنية المنظومة", x=860, w=950, size=50)


def lab(x, y, w, n, h, meta, fn, dark=False):
    rbox(s, x, y, w, 128, D if dark else WHITE, None if dark else LINE, r=18)
    numdot(s, x + w - 34, y + 36, n, 22, G)
    T(s, x + 20, y + 14, w - 80, 40, h, 25, WHITE if dark else D, True)
    T(s, x + 20, y + 52, w - 40, 30, meta, 16, GL if dark else "8A6B30", True)
    T(s, x + 20, y + 82, w - 40, 40, fn, 17, "D5DED8" if dark else INK2)


lab(1420, 790, 390, 1, "بنك الكفاءات العلمية", "الجذور · مصدر المعرفة الحيّ", "حصر حملة المؤهلات العليا وخبراتهن")
lab(110, 790, 390, 2, "بنك الإنتاج المعرفي", "الجذور · المعرفة الموثّقة", "رسائل وبحوث ومنتجات مصنّفة")
lab(1440, 470, 370, 3, "بنك التحديات الميدانية", "الضوء · يوجّه اتجاه النمو", "احتياجات الروضات مرتبة بالأولوية")
lab(1010, 560, 370, 4, "المطابقة المعرفية", "الجذع · قناة الربط", "ربط التحدي بالمعرفة والكفاءة المناسبة", True)
lab(110, 230, 400, 5, "مختبر التحويل والتطبيق", "الأغصان · من الفكرة إلى المنتج", "تحويل المعرفة إلى أدوات وأدلة وبرامج")
lab(110, 420, 400, 6, "مرصد الأثر المعرفي", "الثمار · ثم تعود البذور إلى التربة", "قياس الأثر وتوثيق الحلول وتعميمها")
footer(s, 9)
notes(s, 9)

# =============================================================== 10 COMPETENCY BANK
s = new()
title(s, "بنك الكفاءات والإنتاج المعرفي: لكل باحثةٍ بطاقة", kick="10 | المكوّنان الأول والثاني")
# card mock (right)
cx0 = 1010
rbox(s, cx0, 230, 800, 700, WHITE, LINE, r=26)
rbox(s, cx0, 230, 800, 190, D, None, r=26)
box(s, cx0, 390, 800, 30, D)
circ(s, cx0 + 700, 325, 62, K, G, 3)
T(s, cx0 + 638, 263, 124, 124, "أ", 56, WHITE, True, "c", "m")
T(s, cx0 + 40, 262, 580, 50, OWNER_SHORT, 36, WHITE, True)
T(s, cx0 + 40, 318, 580, 34, "دكتوراه · أصول التربية الإسلامية · جامعة أم القرى", 21, GL)
T(s, cx0 + 40, 354, 580, 34, ORG, 19, "C9D4CC")
rows = [("التخصص الدقيق", "المنهجية الفكرية والمحكمات الشرعية وتطبيقاتها التربوية"),
        ("الإنتاج المعرفي", "رسالة دكتوراه · حقيبة تدريبية · دليل إجرائي"),
        ("الصلة برياض الأطفال", "مهارات التفكير · القيم · الثقافة المؤسسية"),
        ("حدود الإتاحة", "الملخص متاح · النص الكامل بإذن الباحثة"),
        ("الأدوار المتاحة", "مطوِّرة منتجات · مستشارة · مدرِّبة")]
for i, (k_, v) in enumerate(rows):
    y = 446 + i * 80
    T(s, cx0 + 540, y, 230, 60, k_, 20, "8A6B30", True, anchor="m")
    T(s, cx0 + 40, y, 490, 60, v, 21, INK, anchor="m")
    if i < 4:
        box(s, cx0 + 40, y + 70, 720, 1, LINE)
tag(s, cx0 + 770, 862, "done", "ملف نموذجي ببيانات صاحبة المبادرة", 15)
# taxonomy (left)
T(s, 110, 236, 840, 44, "حقول التصنيف الموحّدة", 30, D, True)
tax = [("المجال", ["تعليمي", "نمائي", "إداري", "أسري", "قيمي"]),
       ("الفئة المستفيدة", ["الطفل", "المعلمة", "القيادة", "الأسرة"]),
       ("نوع الإنتاج", ["رسالة", "بحث", "حقيبة", "دليل", "أداة"])]
for i, (h, chips) in enumerate(tax):
    y = 300 + i * 118
    T(s, 750, y, 200, 50, h, 22, K, True, anchor="m")
    xr = 735
    for c_ in chips:
        w = len(c_) * 12 + 44
        rbox(s, xr - w, y + 3, w, 44, "EEF3EC", None, r=22)
        T(s, xr - w, y + 3, w, 44, c_, 19, K, True, "c", "m")
        xr -= w + 12
    box(s, 110, y + 74, 840, 1, LINE)
y = 654
T(s, 750, y, 200, 50, "جاهزية التطبيق", 22, K, True, anchor="m")
for j, lv in enumerate(["فكرة", "إطار", "نموذج", "جاهز للتجريب"]):
    x = 590 - j * 160
    rbox(s, x, y + 4, 148, 44, [ "E7E0CC", "D8C79F", "C9AE74", G][j], None, r=10)
    T(s, x, y + 4, 148, 44, f"{j+1} · {lv}", 17, D if j < 3 else WHITE, True, "c", "m")
rbox(s, 110, 760, 840, 170, "F1EBDC", None, r=20)
icon(s, "lock", 860, 790, 60, "g")
T(s, 140, 784, 700, 130, [[("حماية الملكية الفكرية", {"bold": True, "color": D, "size": 23})],
                          ["لا يُتاح النص الكامل إلا بموافقة الباحثة ووفق ضوابط الجهة المانحة، ويُنسب كل منتج مشتق إلى صاحبته."]], 19, INK2, lh=1.55)
footer(s, 10)
notes(s, 10)

# =============================================================== 11 CHALLENGE BANK
s = new(orn="orn_bl")
title(s, "بنك التحديات الميدانية: الاحتياج يقود المعرفة", kick="11 | المكوّن الثالث")
tag(s, 1810, 230, "hypo", "أمثلة افتراضية للتوضيح وليست بيانات ميدانية", 16)
chs = [("تربوي ونمائي", "child", "محدودية الأنشطة المنظمة لتنمية مهارات التفكير لدى أطفال المستوى الثالث", (3, 3, 2), "عالية"),
       ("إداري وتنظيمي", "gear", "فقدان الخبرات المتراكمة عند انتقال المنسوبات أو تقاعدهن", (3, 2, 2), "متوسطة"),
       ("أسري وتواصلي", "home", "ضعف استمرارية التواصل التربوي بين الروضة والأسرة", (2, 3, 2), "متوسطة")]
for i, (cat, ic, t, sc, pr) in enumerate(chs):
    x = 1810 - 520 - i * 550
    rbox(s, x, 300, 520, 500, WHITE, LINE, r=22)
    box(s, x, 300, 520, 8, [D, K, C][i])
    icon(s, ic, x + 430, 330, 60, "d")
    T(s, x + 30, 336, 390, 44, cat, 26, D, True)
    T(s, x + 30, 410, 460, 130, t, 23, INK, lh=1.5)
    for j, (lbl, v) in enumerate(zip(["الأثر", "الانتشار", "الإلحاح"], sc)):
        y = 560 + j * 48
        T(s, x + 380, y, 110, 36, lbl, 19, INK2, anchor="m")
        for q in range(3):
            rbox(s, x + 260 - q * 78, y + 8, 70, 20, G if q < v else "ECE5D3", None, r=10)
    pv = sc[0] * sc[1] * sc[2]
    rbox(s, x + 30, 722, 460, 56, "F6EDDA" if pr == "عالية" else "EEF3EC", None, r=14)
    T(s, x + 30, 722, 460, 56, [[("درجة الأولوية: ", {}), (f"{pv} من 27 · {pr}", {"bold": True, "color": D})]], 21, INK2, align="c", anchor="m")
# formula band
rbox(s, 110, 830, 1700, 140, D, None, r=22)
T(s, 1100, 846, 680, 110, [[("معادلة الأولوية", {"color": GL, "bold": True, "size": 22})], [("الأثر × الانتشار × الإلحاح (لكلٍّ من 1 إلى 3)", {"color": WHITE, "bold": True})]], 25, WHITE, lh=1.5, anchor="m")
T(s, 150, 846, 900, 110, [[("عالية: 18 فأكثر  ·  متوسطة: 8–17  ·  منخفضة: 7 فأقل", {"color": WHITE, "bold": True})], [("المسار: رفع الاحتياج ← التصنيف ← تقدير الأولوية ← الإحالة إلى المطابقة", {"color": "C9D4CC"})]], 21, WHITE, lh=1.6, anchor="m")
footer(s, 11)
notes(s, 11)

# =============================================================== 12 MATCHING
s = new()
title(s, "المطابقة المعرفية الذكية: معاييرُ موزونة وقرارٌ بشري", kick="12 | المكوّن الرابع")
# challenge (right)
rbox(s, 1430, 330, 380, 300, D, None, r=24)
icon(s, "flag", 1720, 356, 60, "g")
T(s, 1460, 360, 250, 40, "التحدي الميداني", 24, GL, True)
T(s, 1460, 430, 320, 170, "محدودية الأنشطة المنظمة لتنمية مهارات التفكير لدى أطفال المستوى الثالث", 23, WHITE, True, lh=1.5)
# engine (center)
rbox(s, 760, 250, 560, 470, WHITE, G, r=26, lw=2)
icon(s, "match", 1220, 276, 64, "d")
T(s, 790, 282, 410, 44, "محرك المطابقة", 30, D, True)
T(s, 790, 330, 500, 30, "تصنيف بكلمات مفتاحية موحّدة + معايير موزونة", 18, INK2)
crit = [("التوافق الموضوعي", 35), ("الملاءمة النمائية (3–6 سنوات)", 25), ("الجاهزية التطبيقية", 20), ("توافر الكفاءة واستعدادها", 20)]
for j, (cn, wv) in enumerate(crit):
    y = 384 + j * 76
    T(s, 960, y, 330, 34, cn, 20, INK, True)
    T(s, 790, y, 140, 34, f"{wv}٪", 22, "8A6B30", True, "l")
    rbox(s, 790, y + 40, 500, 14, "EEE8DA", None, r=7)
    rbox(s, 1290 - 500 * wv / 35 * .9, y + 40, 500 * wv / 35 * .9, 14, G, None, r=7)
ln(s, 1430, 480, 1328, 480, G, 4, arrow=True)
# outputs (left)
outs = [("books", "رسالة علمية", THESIS), ("people", "كفاءة متخصصة", "باحثة في أصول التربية والمنهجية الفكرية"), ("doc", "منتج تطبيقي محتمل", "بطاقات أنشطة «مختبر عقل الطفل»")]
for j, (ic, h, t) in enumerate(outs):
    y = 250 + j * 160
    rbox(s, 110, y, 560, 140, WHITE, LINE, r=20)
    circ(s, 616, y + 70, 36, I, G)
    icon(s, ic, 594, y + 48, 44, "d")
    T(s, 140, y + 16, 420, 36, h, 22, "8A6B30", True)
    T(s, 140, y + 54, 420, 80, t, 20, INK, True, lh=1.4)
    ln(s, 752, 485, 678, y + 70, G, 2.5, arrow=True)
# human review band
rbox(s, 110, 760, 1700, 120, "F1EBDC", None, r=22)
icon(s, "eye", 1700, 786, 66, "g")
T(s, 150, 760, 1520, 120, [[("المراجعة البشرية: ", {"bold": True, "color": D}), ("تعتمد لجنة المعرفة المطابقة أو تعدّلها أو ترفضها مع التسبيب، ويمكن لاحقًا الاستعانة بأدوات الذكاء الاصطناعي في الفرز الأولي فقط.", {})]], 23, INK, anchor="m", lh=1.5)
tag(s, 1810, 910, "hypo", "المثال المعروض افتراضي لتوضيح آلية الربط", 15)
footer(s, 12)
notes(s, 12)

# =============================================================== 13 LAB
s = new(orn="orn_bl")
title(s, "مختبر التحويل: من نتيجة بحثية إلى حلٍّ قابلٍ للتطبيق", kick="13 | المكوّن الخامس")
steps = [("search", "الاستخلاص", "النتائج والتوصيات القابلة للتطبيق"),
         ("doc", "الصياغة الإجرائية", "تحويلها إلى مبادئ وممارسات واضحة"),
         ("child", "التكييف النمائي", "مواءمتها لطفل 3–6 سنوات وبيئة الروضة"),
         ("bulb", "النمذجة", "تصميم نموذج أولي للمنتج"),
         ("scale", "التحكيم", "مراجعة تربوية ونمائية وتخصصية"),
         ("flask", "التجريب المحدود", "تطبيق مضبوط بعد الموافقات"),
         ("seed", "التحسين والاعتماد", "تعديل المنتج وفق الشواهد")]
n = len(steps)
step_w = 1700 / n
ln(s, 1810 - step_w / 2, 420, 110 + step_w / 2, 420, G, 3)
for i, (ic, h, t) in enumerate(steps):
    cx = 1810 - step_w / 2 - i * step_w
    cy = 420 + (0 if i % 2 == 0 else 0)
    circ(s, cx, cy, 82, D if i in (0, 6) else WHITE, G, 3)
    icon(s, ic, cx - 40, cy - 40, 80, "g" if i in (0, 6) else "d")
    numdot(s, cx + 58, cy - 62, i + 1, 20, G, size=20)
    T(s, cx - 118, 530, 236, 44, h, 25, D, True, "c")
    T(s, cx - 118, 580, 236, 110, t, 19, INK2, align="c", lh=1.5)
rbox(s, 110, 730, 1700, 220, WHITE, LINE, r=24)
box(s, 1806, 760, 4, 160, G)
T(s, 1300, 756, 480, 44, "معايير اعتماد المنتج المعرفي", 27, D, True)
crs = ["سند بحثي واضح وموثّق", "ملاءمة نمائية لطفل الروضة", "قابلية التطبيق بإمكانات الروضة", "أداة قياس مرافقة ومحكّمة", "حقوق ملكية محفوظة ومنسوبة", "خلوّه من أي بيانات تعرّف بالأطفال"]
for j, c_ in enumerate(crs):
    col, row = j % 3, j // 3
    x = 1250 - col * 560
    y = 820 + row * 60
    circ(s, x + 520, y + 20, 13, G)
    T(s, x, y, 500, 44, c_, 21, INK, True, anchor="m")
footer(s, 13)
notes(s, 13)

# =============================================================== 14 MIZAN
s = new()
title(s, "النموذج التطبيقي الأول: «" + MODEL + "»", kick="14 | من الرسالة العلمية إلى الروضة", x=640, w=1170, size=50)
img(s, "thesis.png", 110, 200, 420, 510)
T(s, 110, 720, 440, 40, "رسالة الدكتوراه – المرجع المعرفي", 21, D, True, "c")
T(s, 110, 756, 440, 60, OWNER_SHORT + " · جامعة أم القرى", 18, INK2, align="c")
tag(s, 420, 800, "done", "منجز قائم", 15)
steps = [("الرسالة العلمية", "المرجع المعرفي الأصلي للنموذج"),
         ("استخراج الأسس", "مثل: التثبّت، وطلب الدليل، والتمييز بين العلم والظن*"),
         ("التكييف النمائي", "«أسأل قبل أن أحكم» · «أبحث عن الدليل» · «أوازن بين خيارين»"),
         ("تصميم المنتجات", "دليل المعلمة · بطاقات الأنشطة · دليل الأسرة · أداة الملاحظة"),
         ("التحكيم", "لجنة تربوية ونمائية وتخصصية"),
         ("التجريب", "روضات محدودة بعد الموافقات المؤسسية"),
         ("قياس الأثر", "ملاحظة قبلية وبعدية لسلوكيات التفكير"),
         ("التعميم", "حزمة معتمدة على مستوى القسم")]
for i, (h, t) in enumerate(steps):
    row, col = i // 4, i % 4
    w_, gap = 268, 32
    x = 1810 - w_ - col * (w_ + gap)
    y = 250 + row * 290
    dark = i in (0, 7)
    rbox(s, x, y, w_, 250, D if dark else WHITE, None if dark else LINE, r=20)
    numdot(s, x + w_ - 36, y + 38, i + 1, 22, G)
    T(s, x + 20, y + 20, w_ - 80, 40, h, 24, WHITE if dark else D, True)
    T(s, x + 20, y + 80, w_ - 40, 160, t, 20, "D5DED8" if dark else INK2, lh=1.55)
    if col < 3:
        ln(s, x - 4, y + 125, x - gap + 4, y + 125, G, 3, arrow=True)
ln(s, 1810 - 268 * 4 - 32 * 3 + 134, 500, 1810 - 268 * 4 - 32 * 3 + 134, 540, G, 3, arrow=True) if False else None
# connector between rows (from step 4 at far left of row 1 down to step 5 at far right of row 2) shown as note
T(s, 640, 815, 1170, 50, [[("الميزان: ", {"bold": True, "color": "8A6B30"}), ("رمزٌ للموازنة بين الأدلة قبل الحكم، وهو جوهر ما يتعلّمه الطفل في المختبر.", {"color": D, "bold": True})]], 22, D, lh=1.4)
T(s, 640, 940, 1170, 40, "* أمثلة توضيحية للأسس تُعتمد صياغتها النهائية من متن الرسالة بمراجعة الباحثة.", 16, INK2)
tag(s, 1810, 872, "prop", "نموذج تحويل مقترح – لم يُجرَّب ميدانيًا بعد", 16)
footer(s, 14)
notes(s, 14)

# =============================================================== 15 PRODUCTS
s = new(orn="orn_bl")
title(s, "المنتجات المعرفية: ما هو قائم… وما هو مقترح", kick="15 | سلة المنتجات")
# existing band
rbox(s, 110, 220, 1700, 330, WHITE, LINE, r=24)
tag(s, 1780, 240, "done", "منتجات قائمة", 17)
img(s, "p_kit.png", 1310, 262, 300, 286)
T(s, 940, 300, 380, 44, "حقيبة «" + KIT + "»", 26, D, True)
T(s, 940, 350, 380, 160, "حقيبة تدريبية من إعداد صاحبة المبادرة؛ المدخل المباشر لنموذج «مِيزان».", 20, INK2, lh=1.55)
img(s, "p_guide_old.png", 560, 262, 270, 284)
T(s, 150, 300, 420, 44, "دليل إجرائي لتفعيل أسس المنهجية الفكرية", 24, D, True, lh=1.3)
T(s, 150, 380, 420, 150, "منتج سابق موجَّه لمعلمات المرحلة الثانوية؛ شاهدٌ على إمكان التحويل، ويُكيَّف لرياض الأطفال.", 20, INK2, lh=1.55)
# proposed band
tag(s, 1810, 580, "prop", "منتجات مقترحة ضمن «مِيزان»", 17)
props = [("p_guide_new.png", "دليل المعلمة «مِيزان»", "أنشطة يومية مقننة لبناء عادات التفكير"),
         ("p_cards.png", "بطاقات أنشطة", "مواقف ولعب تعليمي لطفل 3–6 سنوات"),
         ("p_tool.png", "بطاقة ملاحظة", "أداة قياس قبلي وبعدي تتطلب التحكيم والتقنين"),
         ("p_family.png", "دليل الأسرة", "امتداد التعلّم إلى المنزل")]
for i, (im, h, t) in enumerate(props):
    x = 1810 - 410 - i * 430
    img(s, im, x + 85, 610, 240, 232)
    T(s, x, 850, 410, 40, h, 24, D, True, "c")
    T(s, x, 890, 410, 60, t, 18, INK2, align="c")
T(s, 110, 960, 900, 40, "التصورات المرئية تمثيل تصميمي، وليست صورًا لمنتجات مطبوعة.", 15, INK2, align="l")
footer(s, 15)
notes(s, 15)

# =============================================================== 16 PLATFORM
s = new()
title(s, "المنصة الرقمية: واجهةٌ واحدة لدورة المعرفة", kick="16 | التصور الرقمي")
img(s, "mock_scene.png", 80, 250, 1210, 699)
tag(s, 1810, 234, "model", "نموذج تصوري – لا توجد منصة منفذة حاليًا", 16)
feats = [("users", "واجهة المستخدم", "تسجيل الباحثات ورفع الاحتياجات"),
         ("chart", "لوحة الإدارة", "متابعة الدورة والموافقات"),
         ("people", "بنك الكفاءات", "بطاقات وتصنيف وبحث"),
         ("flag", "بنك التحديات", "أولويات وحالة المطابقة"),
         ("doc", "المنتجات", "إصدارات محكّمة قابلة للتنزيل"),
         ("radar", "المؤشرات", "قياس قبلي وبعدي ومؤشرات الأداء")]
for i, (ic, h, t) in enumerate(feats):
    y = 310 + i * 96
    circ(s, 1770, y + 36, 32, D)
    icon(s, ic, 1750, y + 16, 40, "g")
    T(s, 1330, y + 2, 400, 36, h, 23, D, True)
    T(s, 1330, y + 38, 400, 34, t, 18, INK2)
rbox(s, 1320, 890, 490, 100, "F1EBDC", None, r=18)
T(s, 1340, 890, 450, 100, "في التجربة الأولية: نماذج إلكترونية وجداول بيانات متاحة مؤسسيًا، ثم تُبنى المنصة عند اعتماد التوسع.", 17, D, lh=1.45, anchor="m")
footer(s, 16)
notes(s, 16)

# =============================================================== 17 JOURNEY
s = new(orn="orn_bl")
title(s, "رحلة المستفيدة: مسارٌ واحد يلتقي فيه الجميع", kick="17 | تجربة المستخدم")
phases = ["الانضمام", "التوثيق", "المطابقة", "التحويل", "التطبيق", "التقييم", "التعميم"]
lanes = [("الباحثة", "people", K, ["تسجيل الملف التعريفي", "رفع الإنتاج وتحديد حدود الإتاحة", "ترشيحها لتحدٍّ مناسب", "المشاركة في تطوير المنتج", "دعم المعلمات أثناء التطبيق", "الاطلاع على النتائج", "شهادة إسهام ونشر باسمها"]),
         ("الروضة", "home", C, ["رفع الاحتياج الميداني", "استكمال بيانات التحدي", "استلام الحل المقترح", "إبداء الملاحظات الميدانية", "تنفيذ التجربة", "القياس القبلي والبعدي", "تبنّي الحل ومشاركته"]),
         ("القسم", "shield", D, ["اعتماد الدعوة ونشرها", "التصنيف والتحقق", "اعتماد المطابقة", "الإشراف على المختبر", "الموافقات وحماية البيانات", "تحكيم الشواهد", "قرار التعميم"])]
colw = 1480 / 7
for j, ph in enumerate(phases):
    x = 1590 - (j + 1) * colw
    rbox(s, x + 6, 230, colw - 12, 60, D if j in (0, 6) else "E9E2CF", None, r=30)
    T(s, x + 6, 230, colw - 12, 60, f"{j+1}. {ph}", 21, WHITE if j in (0, 6) else D, True, "c", "m")
for i, (ln_, ic, col, cells) in enumerate(lanes):
    y = 320 + i * 205
    rbox(s, 1610, y, 200, 185, col, None, r=20)
    icon(s, ic, 1680, y + 26, 60, "g" if col == D else "i")
    T(s, 1610, y + 100, 200, 50, ln_, 26, WHITE, True, "c")
    for j, c_ in enumerate(cells):
        x = 1590 - (j + 1) * colw
        rbox(s, x + 6, y, colw - 12, 185, WHITE, LINE, r=16)
        box(s, x + 6, y, colw - 12, 6, col)
        T(s, x + 18, y + 20, colw - 36, 150, c_, 19, INK, True, "c", "m", lh=1.45)
ln(s, 1590, 960, 110, 960, G, 3, arrow=True)
T(s, 110, 920, 900, 34, "تنتهي الرحلة بالاعتراف بالإسهام، وتبدأ دورة جديدة من بنك التحديات.", 17, INK2, align="l")
footer(s, 17)
notes(s, 17)

# =============================================================== 18 PLAN
s = new()
title(s, "الخطة التنفيذية: تجربة أولية ثم دورة تشغيل سنوية", kick="18 | التنفيذ")
T(s, 1210, 220, 600, 40, "التجربة الأولية · 30 يومًا", 28, D, True)
weeks = [("الأسبوع 1", "التهيئة", "عرض المبادرة واعتمادها، وتشكيل فريق مصغّر، واعتماد النماذج وضوابط الإتاحة والخصوصية.", "قرار اعتماد وفريق عمل"),
         ("الأسبوع 2", "الحصر", "إطلاق نموذج بنك الكفاءات ونموذج رصد التحديات في عيّنة محدودة من الروضات.", "قاعدة أولية للكفاءات والتحديات"),
         ("الأسبوع 3", "التصنيف والمطابقة", "تصنيف المدخلات، وإجراء أول المطابقات ومراجعتها بشريًا.", "مطابقات موثّقة ومسبّبة"),
         ("الأسبوع 4", "النموذج والتقرير", "إعداد النموذج الأولي لـ«مِيزان» للتحكيم، وتقرير التجربة وتوصية التوسع.", "نموذج أولي وتقرير تقييم")]
for i, (wk, h, t, outp) in enumerate(weeks):
    x = 1810 - 410 - i * 430
    rbox(s, x, 280, 410, 300, WHITE, LINE, r=22)
    rbox(s, x, 280, 410, 64, [D, K, C, G][i], None, r=22)
    box(s, x, 320, 410, 24, [D, K, C, G][i])
    T(s, x, 280, 410, 64, wk + " · " + h, 23, WHITE, True, "c", "m")
    T(s, x + 26, 362, 358, 140, t, 20, INK, lh=1.55)
    rbox(s, x + 20, 506, 370, 56, "F6EDDA", None, r=12)
    T(s, x + 30, 506, 350, 56, [[("المخرج: ", {"bold": True, "color": "8A6B30"}), (outp, {"bold": True, "color": D})]], 18, INK, align="c", anchor="m")
    if i < 3:
        ln(s, x - 2, 430, x - 18, 430, G, 3, arrow=True)
T(s, 1210, 610, 600, 40, "دورة التشغيل السنوية · 9 أشهر", 28, D, True)
# month ruler
mw = 1700 / 9
for m in range(9):
    x = 1810 - (m + 1) * mw
    T(s, x, 660, mw, 30, f"ش{m+1}", 18, INK2, True, "c")
    box(s, x + mw - 1, 690, 1, 14, LINE)
phs = [(0, 3, D, "التأسيس والتوسع", "تعميم الدعوة، واستكمال البنوك، واعتماد دليل التشغيل."),
       (3, 6, K, "التحويل والتجريب", "تطوير المنتجات وتحكيمها، وتجريبها بعد الموافقات."),
       (6, 9, G, "القياس والتعميم", "القياس البعدي، وتوثيق الحلول، وملتقى سنوي، وتحديث بنك التحديات.")]
for (m0, m1, col, h, t) in phs:
    x = 1810 - m1 * mw
    w = (m1 - m0) * mw
    rbox(s, x + 6, 712, w - 12, 70, col, None, r=35)
    T(s, x + 6, 712, w - 12, 70, h, 24, WHITE, True, "c", "m")
    T(s, x + 20, 796, w - 40, 100, t, 19, INK2, align="c", lh=1.5)
rbox(s, 110, 910, 1700, 70, "F1EBDC", None, r=35)
T(s, 110, 910, 1700, 70, "تُضبط المدد والمواعيد وفق الموافقات المؤسسية والتقويم الدراسي والإمكانات المتاحة.", 20, D, True, "c", "m")
footer(s, 18)
notes(s, 18)

# =============================================================== 19 GOVERNANCE
s = new(orn="orn_bl")
title(s, "الشراكات والحوكمة: أدوارٌ واضحة وضوابطُ صارمة", kick="19 | الحوكمة")
hx, hy = 640, 600
nodes = [("people", "فريق المبادرة · لجنة المعرفة", "التصنيف والمطابقة والتحكيم الأولي والتقارير"),
         ("home", "الروضات", "رفع الاحتياجات، وبيئة التجريب، وجمع البيانات بعد الموافقة"),
         ("users", "الباحثات", "إتاحة المعرفة، والمشاركة في التحويل والاستشارة"),
         ("uni", "الجامعات", "تحكيم علمي وإتاحة الرسائل وفق ضوابطها"),
         ("hand", "الجهات المساندة", "التدريب والتقنية والتخطيط بالإدارة")]
pos = []
for i in range(5):
    ang = math.radians(-90 + i * 72)
    pos.append((hx + 360 * math.cos(ang), hy + 300 * math.sin(ang)))
for (px, py) in pos:
    ln(s, hx, hy, px, py, G, 2, "dash")
circ(s, hx, hy, 140, D, G, 3)
icon(s, "shield", hx - 32, hy - 100, 64, "g")
T(s, hx - 120, hy - 28, 240, 44, "قسم رياض الأطفال", 25, WHITE, True, "c")
T(s, hx - 120, hy + 18, 240, 80, "المالك المؤسسي: الاعتماد والإشراف وقرار التعميم", 17, GL, align="c", lh=1.4)
for i, (ic, h, t) in enumerate(nodes):
    px, py = pos[i]
    w_, h_ = 330, 130
    rbox(s, px - w_ / 2, py - h_ / 2, w_, h_, WHITE, LINE, r=18)
    icon(s, ic, px + w_ / 2 - 62, py - h_ / 2 + 14, 46, "d")
    T(s, px - w_ / 2 + 16, py - h_ / 2 + 14, w_ - 90, 44, h, 21, D, True)
    T(s, px - w_ / 2 + 16, py - h_ / 2 + 62, w_ - 32, 64, t, 16, INK2, lh=1.4)
tag(s, 1160, 950, "prop", "أدوار مقترحة؛ لا توجد حاليًا شراكات أو اتفاقيات معتمدة", 15)
# principles panel
rbox(s, 1220, 230, 590, 700, D, None, r=26)
T(s, 1250, 258, 530, 44, "ضوابط الحوكمة", 30, GL, True)
prs_ = [("lock", "الملكية الفكرية", "نسبة كل منتج مشتق إلى صاحبته، وإتاحة النص بإذنها."),
        ("shield", "خصوصية بيانات الأطفال", "بيانات مجمّعة دون هوية، وموافقة أولياء الأمور عند الحاجة."),
        ("doc", "أخلاقيات البحث والموافقات", "لا تجريب قبل موافقة الإدارة ووفق أنظمتها."),
        ("scale", "تحكيم مستقل", "فصل جهة التطوير عن جهة التحكيم."),
        ("cycle", "الاعتماد قبل التعميم", "لا يُعمَّم حلٌّ إلا بشواهد أثر موثقة.")]
for j, (ic, h, t) in enumerate(prs_):
    y = 326 + j * 118
    icon(s, ic, 1720, y + 6, 50, "g")
    T(s, 1250, y, 450, 36, h, 22, WHITE, True)
    T(s, 1250, y + 38, 450, 70, t, 18, "C9D4CC", lh=1.4)
footer(s, 19)
notes(s, 19)

# =============================================================== 20 KPI DASHBOARD
s = new()
title(s, "مؤشرات الأداء والأثر: لوحةٌ قابلةٌ للقياس", kick="20 | مرصد الأثر")
kpis = [("people", "الكفاءات العلمية المستقطبة", "عدد الملفات المكتملة والمعتمدة", "سجل بنك الكفاءات", "شهرية", "15", "60"),
        ("books", "الرسائل والدراسات المصنفة", "عدد الأعمال المصنفة وفق دليل التصنيف", "سجل بنك الإنتاج", "شهرية", "10", "40"),
        ("match", "التحديات المرتبطة بحلول بحثية", "(تحديات ذات مطابقة معتمدة ÷ التحديات المصنفة) × 100", "سجل المطابقة", "فصلية", "خط أساس", "50٪"),
        ("doc", "المنتجات المعرفية المطوَّرة", "عدد المنتجات التي اجتازت التحكيم", "محاضر التحكيم", "فصلية", "1 نموذج أولي", "6"),
        ("flask", "الحلول المجرَّبة ميدانيًا", "عدد الحلول المطبقة بخطة تجريب معتمدة", "تقارير التجريب", "فصلية", "—", "3"),
        ("chart", "مقدار التحسن (قبلي/بعدي)", "((البعدي − القبلي) ÷ القبلي) × 100 مع حجم الأثر", "أدوات قياس محكّمة", "لكل تجربة", "—", "يُحدَّد بخطة التجريب"),
        ("cycle", "الحلول القابلة لإعادة التطبيق", "(حلول مستوفية لمعايير التعميم ÷ الحلول المجرَّبة) × 100", "تقرير مرصد الأثر", "سنوية", "—", "60٪")]
tw, th = 410, 345
for i, (ic, h, f, src, per, t1, t2) in enumerate(kpis):
    row, col = i // 4, i % 4
    x = 1810 - tw - col * (tw + 20)
    y = 220 + row * (th + 20)
    rbox(s, x, y, tw, th, WHITE, LINE, r=20)
    box(s, x + tw - 6, y + 24, 6, 70, G)
    circ(s, x + tw - 56, y + 56, 32, D)
    icon(s, ic, x + tw - 76, y + 36, 40, "g")
    T(s, x + 18, y + 22, tw - 110, 70, h, 21, D, True, lh=1.3, anchor="m")
    T(s, x + 18, y + 100, tw - 36, 30, [[("القيمة الحالية: ", {}), ("لم يبدأ القياس", {"bold": True, "color": "8A6B30"})]], 16, INK2)
    box(s, x + 18, y + 136, tw - 36, 1, LINE)
    T(s, x + 18, y + 146, tw - 36, 70, [[("الاحتساب: ", {"bold": True, "color": K}), (f, {})]], 16, INK, lh=1.4)
    T(s, x + 18, y + 220, tw - 36, 30, [[("المصدر: ", {"bold": True, "color": K}), (src, {}), ("  ·  الدورية: ", {"bold": True, "color": K}), (per, {})]], 16, INK)
    rbox(s, x + 18, y + 262, tw - 36, 64, "F6EDDA", None, r=12)
    T(s, x + 30, y + 262, tw - 60, 64, [[("المستهدف المقترح  ", {"bold": True, "color": "8A6B30"})], [("التجربة: ", {}), (t1, {"bold": True, "color": D}), ("   ·   السنوي: ", {}), (t2, {"bold": True, "color": D})]], 16, INK, lh=1.3, anchor="m")
x = 110
y = 220 + th + 20
rbox(s, x, y, tw, th, D, None, r=20)
icon(s, "target", x + tw - 80, y + 26, 56, "g")
T(s, x + 24, y + 30, tw - 120, 50, "قراءة اللوحة", 26, GL, True)
T(s, x + 24, y + 96, tw - 48, 240, ["جميع المستهدفات مقترحة، وتُعايَر بعد قياس خط الأساس في التجربة الأولية.", "لا توجد حتى الآن قيم مقاسة، ولن تُعرض نتائج إلا بشواهد موثقة."], 18, WHITE, lh=1.6, sp_after=6)
footer(s, 20)
notes(s, 20)

# =============================================================== 21 SUSTAINABILITY
s = new(orn="orn_bl")
title(s, "الاستدامة والقيمة المضافة: معرفةٌ لا تضيع", kick="21 | الاستدامة")
img(s, "cycle.png", 110, 240, 520, 520)
T(s, 110, 790, 520, 120, "دورة معرفة متجددة: كل حلٍّ مُعمَّم يصبح مدخلًا لدورة جديدة.", 21, D, True, "c", lh=1.5)
T(s, 700, 232, 1110, 40, "كيف تستدام المبادرة؟", 27, D, True)
mech = [("doc", "الدمج في الخطة التشغيلية للقسم"), ("books", "دليل تشغيل وإجراءات موحّدة"), ("shield", "ذاكرة مؤسسية لا ترتبط بالأفراد"),
        ("users", "تقدير معنوي ونسبة إسهام للباحثات"), ("cycle", "تحديث سنوي لبنك التحديات"), ("seed", "كلفة منخفضة تعتمد على الكفاءات القائمة")]
for j, (ic, t) in enumerate(mech):
    col, row = j % 3, j // 3
    w_ = 356
    x = 1810 - w_ - col * (w_ + 21)
    y = 286 + row * 116
    rbox(s, x, y, w_, 100, WHITE, LINE, r=16)
    icon(s, ic, x + w_ - 66, y + 26, 48, "d")
    T(s, x + 16, y, w_ - 96, 100, t, 20, INK, True, anchor="m", lh=1.35)
T(s, 700, 540, 1110, 40, "لمن القيمة؟", 27, D, True)
vals = [("shield", "القسم", "قرار مبني على الشواهد، وذاكرة معرفية محفوظة."),
        ("home", "الروضات", "حلول مجرّبة لتحدياتها الفعلية."),
        ("people", "الباحثات", "استثمار علمهن وتقدير إسهامهن."),
        ("child", "الطفل والأسرة", "ممارسات أجود تنمّي التفكير والقيم.")]
for j, (ic, h, t) in enumerate(vals):
    w_ = 262
    x = 1810 - w_ - j * (w_ + 21)
    rbox(s, x, 594, w_, 340, D if j == 0 else WHITE, None if j == 0 else LINE, r=20)
    icon(s, ic, x + w_ / 2 - 32, 618, 64, "g" if j == 0 else "d")
    T(s, x + 14, 706, w_ - 28, 44, h, 25, WHITE if j == 0 else D, True, "c")
    T(s, x + 18, 760, w_ - 36, 150, t, 21, "D5DED8" if j == 0 else INK2, align="c", lh=1.5)
footer(s, 21)
notes(s, 21)

# =============================================================== 22 CLOSING
s = prs.slides.add_slide(BL)
img(s, "closing.png", 0, 0, 1920, 1080)
T(s, 860, 150, 950, 300, [[("«", {"color": G}), ("لا ينبغي أن تنتهي الرسالة العلمية عند منح الدرجة، بل أن تبدأ عندها رحلة الأثر", {}), ("»", {"color": G})]], 56, WHITE, True, lh=1.45)
box(s, 1560, 470, 250, 4, G)
T(s, 860, 510, 950, 44, "نتطلع إلى موافقتكم الكريمة على:", 28, GL, True)
asks = ["تنفيذ تجربة أولية للمبادرة لمدة 30 يومًا في نطاق محدود من الروضات.",
        "تشكيل فريق عمل مصغّر بإشراف قسم رياض الأطفال.",
        "تقييم نتائج التجربة قبل اتخاذ قرار التوسع المؤسسي."]
for j, t in enumerate(asks):
    y = 580 + j * 92
    numdot(s, 1782, y + 32, j + 1, 26, G, D)
    T(s, 860, y, 880, 70, t, 26, WHITE, anchor="m")
T(s, 860, 880, 950, 50, "شكرًا لكم", 36, GL, True)
T(s, 860, 934, 950, 40, OWNER + "  |  " + NAME, 20, "C9D4CC")
footer(s, 22, True)
notes(s, 22)

# gentle fade transition on every slide
for sl in prs.slides:
    el = sl._element
    tr = etree.SubElement(el, qn("p:transition")); tr.set("spd", "slow")
    etree.SubElement(tr, qn("p:fade"))
    clr = el.find(qn("p:clrMapOvr"))
    anchor = clr if clr is not None else el.find(qn("p:cSld"))
    anchor.addnext(tr)
prs.save(OUTF)
print("saved", OUTF, len(prs.slides), "slides")
