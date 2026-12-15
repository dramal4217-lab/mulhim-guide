# -*- coding: utf-8 -*-
"""Cinematic animated presentation «العقول الواعدة» (single self-contained HTML).
Live mode: auto-plays scene by scene (← → space to navigate, P to pause, F fullscreen).
Video mode (?video=1): window.seek(t) renders the exact frame at time t (used by record_cine.js).
usage: python3 cine.py <assets_dir> <fonts_dir> <out.html>"""
import sys, os, math, random, base64
A, FONTS, OUTF = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], A]
import assets as AS  # regenerates static assets into A and exposes drawing helpers
from content import *

D, K, C, G, I = AS.D, AS.K, AS.C, AS.G, AS.I
GL = AS.GL


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def img(name):
    return b64(os.path.join(A, name), "image/png" if name.endswith("png") else "image/jpeg")


FONTCSS = "".join(
    f"@font-face{{font-family:'Plex';src:url({b64(os.path.join(FONTS, f'IBMPlexSansArabic-{w}.ttf'), 'font/ttf')}) format('truetype');font-weight:{n}}}"
    for w, n in (("Regular", 400), ("SemiBold", 600), ("Bold", 700)))


# ------------------------------------------------------------------ animated tree
def anim_tree(x, y, scale, seed, depth, t0, grow=3.2, trunk="url(#trunk)", fruits=18, leaf_op=.9, fruit_r=11, parts=False):
    rng = random.Random(seed)
    out = {"br": [], "tips": []}
    AS.grow_tree(rng, x, y, math.pi / 2, 170 * scale, 30 * scale, depth, out)
    w0 = 30 * scale
    lvl_t = grow / (depth + 1)
    br, lv, fr = [], [], []
    for (x1, y1, cx, cy, x2, y2, w) in out["br"]:
        lvl = max(0, round(math.log(max(w, 1e-3) / w0) / math.log(.66)))
        d = t0 + lvl * lvl_t
        cls = "trunkp" if lvl <= 1 else "branchp"
        br.append(f'<path class="grow {cls}" pathLength="1" style="--d:{d:.2f}s;--g:{lvl_t*1.1:.2f}s" d="M{x1:.1f} {y1:.1f}Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" stroke="{trunk}" stroke-width="{max(w,1.2):.1f}" stroke-linecap="round" fill="none"/>')
    tend = t0 + grow
    for (tx, ty) in out["tips"]:
        for _ in range(rng.randint(4, 7)):
            lx = tx + rng.uniform(-26, 26) * scale
            ly = ty + rng.uniform(-22, 18) * scale
            rx = rng.uniform(14, 24) * scale
            ry = rx * rng.uniform(0.42, 0.55)
            rot = rng.uniform(0, 180)
            col = rng.choice([K, C, AS.LEAF3, C, K, "#5E8466"])
            d = tend - .6 + rng.uniform(0, 1.6) - (ty - y) / 1600
            lv.append(f'<g transform="translate({lx:.1f} {ly:.1f}) rotate({rot:.0f})"><ellipse class="pop" style="--d:{d:.2f}s" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{leaf_op*rng.uniform(.7,1):.2f}"/></g>')
    tips = out["tips"][:]
    rng.shuffle(tips)
    for (tx, ty) in tips[:fruits]:
        r = fruit_r * scale * rng.uniform(.8, 1.15)
        d = tend + 1.0 + rng.uniform(0, 1.4)
        fr.append(f'<g transform="translate({tx:.1f} {ty+8*scale:.1f})"><circle class="pop" style="--d:{d:.2f}s" r="{r*2.4:.1f}" fill="url(#glowSoft)"/><circle class="pop glowp" style="--d:{d:.2f}s" r="{r:.1f}" fill="url(#fruit)"/></g>')
    if parts:
        return "".join(br), "".join(lv), "".join(fr)
    return "".join(br) + "".join(lv) + "".join(fr)


def particles(n, seed, x0=0, y0=0, x1=1920, y1=1080, rmax=3):
    rng = random.Random(seed)
    s = []
    for _ in range(n):
        dur = rng.uniform(9, 20)
        s.append(f'<circle class="drift" style="--d:-{rng.uniform(0,dur):.1f}s;--t:{dur:.1f}s;--dx:{rng.uniform(-30,30):.0f}px;--dy:{rng.uniform(-60,-20):.0f}px" cx="{rng.uniform(x0,x1):.0f}" cy="{rng.uniform(y0,y1):.0f}" r="{rng.uniform(.8,rmax):.1f}" fill="{GL}" opacity="{rng.uniform(.2,.75):.2f}"/>')
    return "".join(s)


def svg(body, w=1920, h=1080, cls="", style=""):
    return f'<svg class="{cls}" style="{style}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{AS.DEFS}{body}</svg>'


def words(text, d0, step=.09, cls="w"):
    out = []
    for i, wd in enumerate(text.split(" ")):
        out.append(f'<span class="{cls}" style="--d:{d0+i*step:.2f}s">{wd}</span>')
    return " ".join(out)


def icon(name, col, size, sw=6):
    return f'<svg viewBox="0 0 100 100" width="{size}" height="{size}"><g fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{AS.ICONS[name]}</g></svg>'


SCENES = []


def scene(dur, html, theme="dark"):
    SCENES.append((dur, theme, html))


# =================================================================== 1 OPENING (15s)
cx, by = 600, 830
tree = anim_tree(cx, by + 4, 1.02, 11, 7, 2.0, grow=3.6, fruits=30)
rings = "".join(f'<circle class="ring" style="--d:{.2+k*.18:.2f}s" cx="{cx}" cy="{by}" r="{180+k*95}" fill="none" stroke="{G}" stroke-opacity="{.12-k*.01:.3f}" stroke-width="1.3"/>' for k in range(9))
med = ""
for (mx, my, ic, d) in [(cx - 340, 300, "search", 7.4), (cx, 96, "gear", 7.8), (cx + 340, 300, "child", 8.2)]:
    med += (f'<g class="pop" style="--d:{d}s;transform-origin:{mx}px {my}px"><circle cx="{mx}" cy="{my}" r="100" fill="url(#glowSoft)"/>'
            f'<circle cx="{mx}" cy="{my}" r="54" fill="{D}" stroke="{G}" stroke-width="3"/>'
            f'<g transform="translate({mx-30} {my-30}) scale(.6)"><g fill="none" stroke="{GL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{AS.ICONS[ic]}</g></g></g>')
book = f'<g class="bookin" style="--d:.6s;transform-origin:{cx}px {by+60}px">{AS.book_svg(cx, by, 860)}</g>'
s1 = svg(f'<rect width="1920" height="1080" fill="url(#bgDark)"/>{rings}<ellipse class="fade" style="--d:1.6s" cx="{cx}" cy="{by-260}" rx="560" ry="430" fill="url(#glowSoft)"/>{particles(120,1)}<ellipse class="fade" style="--d:1s" cx="{cx}" cy="{by+30}" rx="330" ry="60" fill="url(#glow)"/>{book}{tree}{med}')
scene(15, f'''{s1}
<div class="abs" style="right:110px;top:70px;width:820px;text-align:right">
 <div class="fu" style="--d:8.6s;font-size:22px;color:{GL};border-bottom:2px solid {G};display:inline-block;padding-bottom:8px">مبادرة مقدَّمة إلى {SCOPE}</div></div>
<div class="abs" style="right:110px;top:250px;width:900px;text-align:right">
 <div class="wipe" style="--d:9.0s;font-size:128px;font-weight:700;color:#fff;line-height:1.2">{NAME}</div>
 <div class="grow-x" style="--d:9.9s;width:320px;height:5px;background:{G};margin:18px 0 26px auto"></div>
 <div class="fu" style="--d:10.3s;font-size:42px;color:#EAF0EC;line-height:1.45">{SUBTITLE}</div>
 <div class="fu" style="--d:11.2s;font-size:33px;color:{GL};font-weight:700;margin-top:26px">«{SLOGAN}»</div>
 <div class="fu" style="--d:12.2s;margin-top:70px;border-top:1px solid #6F8A7C;padding-top:20px;font-size:21px;color:#C9D4CC">إعداد وابتكار<br><b style="font-size:38px;color:#fff">{OWNER}</b><br>{ROLE} · {ORG}</div>
</div>''')

# =================================================================== 2 QUESTION (12s)
rng = random.Random(5)
shelf = ""
xs, i = 210, 0
cols = [K, "#2C5A4B", C, "#355F50", K, "#5D7F62"]
while xs < 1700:
    w = rng.randint(34, 58); h = rng.randint(150, 230)
    if 860 < xs < 1060:
        xs = 1070; continue
    shelf += f'<g class="rise" style="--d:{.2+i*.05:.2f}s"><rect x="{xs}" y="{905-h}" width="{w}" height="{h}" rx="4" fill="{cols[i%6]}"/><rect x="{xs+6}" y="{905-h+18}" width="{w-12}" height="3" fill="{G}" opacity=".7"/></g>'
    xs += w + rng.randint(4, 10); i += 1
rays = "".join(f'<path class="ray" style="--d:{2.2+abs(k-6)*.06:.2f}s" d="M960 820 L{960+640*math.cos(math.radians(30+k*10)):.0f} {820-640*math.sin(math.radians(30+k*10)):.0f}" stroke="{GL}" stroke-opacity=".12" stroke-width="{14-abs(k-6)}" stroke-linecap="round"/>' for k in range(13))
qtree = anim_tree(960, 822, .5, 21, 5, 3.0, grow=2.2, fruits=8, fruit_r=12)
s2 = svg(f'<rect width="1920" height="1080" fill="url(#bgDark)"/>{particles(90,2)}<rect x="180" y="905" width="1560" height="10" rx="5" fill="{G}" opacity=".55"/>{shelf}<ellipse class="fade" style="--d:2s" cx="960" cy="700" rx="420" ry="300" fill="url(#glow)"/>{rays}<g class="bookin" style="--d:1.6s;transform-origin:960px 860px">{AS.book_svg(960, 820, 420, lines=False)}</g>{qtree}')
scene(12, f'''{s2}
<div class="abs" style="left:160px;right:160px;top:110px;text-align:center">
 <div class="fu" style="--d:.4s;font-size:26px;color:{GL};font-weight:700;letter-spacing:1px">السؤال المحوري</div>
 <div class="grow-x" style="--d:.7s;width:120px;height:3px;background:{G};margin:16px auto 30px"></div>
 <div style="font-size:68px;font-weight:700;color:#fff;line-height:1.5">{words("ماذا لو كانت حلولُ كثيرٍ من تحديات الميدان", 1.2, .16)}<br>
 <span class="hl">{words("موجودةً بالفعل", 2.6, .2)}</span> {words("في الرسائل العلمية لمنسوبات التعليم؟", 3.1, .16)}</div>
 <div class="fu" style="--d:6.4s;font-size:28px;color:#C9D4CC;margin-top:24px">معرفةٌ كامنة على الرفوف… تنتظر من يحوّلها إلى أثر</div>
</div>''')

# =================================================================== 3 IDENTITY BUILD (18s)
ex, ey = 960, 600
rng = random.Random(31)
tb, tl, tf = anim_tree(ex, ey + 150, .62, 31, 6, 0, grow=.01, trunk="#9AA49F", fruits=14, leaf_op=1, parts=True)
# grey base and coloured overlay of each part
def part(grey, colour, d):
    return f'<g>{grey}</g><g class="fade" style="--d:{d}s">{colour}</g>'
roots_g = "".join(f'<path d="M{ex} {ey+150} C{ex+(rx-ex)*.2} {ey+210} {rx+(ex-rx)*.35} {ry-40} {rx} {ry}" stroke="#D9D4C7" stroke-width="{w}" stroke-linecap="round" fill="none"/>' for (rx, ry, w) in [(ex-150, ey+262, 9), (ex-70, ey+290, 7), (ex+150, ey+262, 9), (ex+70, ey+290, 7), (ex, ey+300, 6)])
roots_c = roots_g.replace("#D9D4C7", K)
soil_g = f'<path d="M{ex-260} {ey+150} C{ex-100} {ey+138} {ex+100} {ey+138} {ex+260} {ey+150}" stroke="#D9D4C7" stroke-width="6" fill="none"/>' + f'<g opacity=".9">{AS.book_svg(ex, ey+140, 300, cover="#C8C2B2", edge="#C8C2B2", lines=False)}</g>'
soil_c = f'<path d="M{ex-260} {ey+150} C{ex-100} {ey+138} {ex+100} {ey+138} {ex+260} {ey+150}" stroke="{G}" stroke-width="6" fill="none"/>' + AS.book_svg(ex, ey + 140, 300, lines=False)
sun = lambda col: f'<circle cx="{ex+250}" cy="{ey-250}" r="40" fill="{col}"/>' + "".join(f'<path d="M{ex+250+56*math.cos(math.radians(k*30)):.0f} {ey-250+56*math.sin(math.radians(k*30)):.0f} L{ex+250+74*math.cos(math.radians(k*30)):.0f} {ey-250+74*math.sin(math.radians(k*30)):.0f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>' for k in range(12))
import re
def recolor(s, col):
    s = s.replace('class="grow trunkp"', '').replace('class="grow branchp"', '')
    return re.sub(r'stroke="#9AA49F"', f'stroke="{col}"', s)
trunk_paths = "".join(p for p in re.findall(r'<path[^>]*/>', tb) if "trunkp" in p)
branch_paths = "".join(p for p in re.findall(r'<path[^>]*/>', tb) if "branchp" in p)
leaves_g = re.sub(r'class="pop" style="--d:[^"]*"', '', tl)
leaves_grey = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="#DDD8CB"', leaves_g)
fruits_c = re.sub(r'class="pop( glowp)?" style="--d:[^"]*"', '', tf)
fruits_grey = re.sub(r'fill="url\(#fruit\)"', 'fill="#CFC9BA"', fruits_c).replace('fill="url(#glowSoft)"', 'fill="none"')
STEP = 2.3
stages = [("الجذور", "بنك الكفاءات العلمية", "عقولٌ باحثة تحمل المعرفة"),
          ("التربة", "بنك الإنتاج المعرفي", "رسائل وبحوث موثّقة ومصنّفة"),
          ("الضوء", "بنك التحديات الميدانية", "الاحتياج يوجّه اتجاه النمو"),
          ("الجذع", "المطابقة المعرفية الذكية", "قناة ربط بمعايير وقرار بشري"),
          ("الأغصان", "مختبر التحويل والتطبيق", "من الفكرة إلى المنتج"),
          ("الثمار", "مرصد الأثر المعرفي", "أثرٌ يُقاس… ثم يُعمَّم")]
t0 = 1.2
emb = (f'<circle cx="{ex}" cy="{ey}" r="330" fill="none" stroke="#DDD8CB" stroke-width="8"/>'
       f'<circle class="drawc" pathLength="1" style="--d:{t0+6*STEP:.1f}s" cx="{ex}" cy="{ey}" r="330" fill="none" stroke="{D}" stroke-width="8" transform="rotate(-90 {ex} {ey})"/>'
       + part(roots_g, roots_c, t0) + part(soil_g, soil_c, t0 + STEP) + part(sun("#DDD8CB"), sun(G), t0 + 2 * STEP)
       + part(recolor(trunk_paths, "#D2CDBF"), recolor(trunk_paths, D), t0 + 3 * STEP)
       + part(recolor(branch_paths, "#D2CDBF") + leaves_grey, recolor(branch_paths, K) + leaves_g, t0 + 4 * STEP)
       + part(fruits_grey, fruits_c, t0 + 5 * STEP))
heads = ""
for k, (w1, w2, w3) in enumerate(stages):
    d = t0 + k * STEP
    heads += (f'<div class="flash" style="--d:{d:.2f}s;--h:{STEP:.2f}s"><div style="font-size:104px;font-weight:700;color:{"#B5651D" if k%2 else D};line-height:1.1">{w1}</div>'
              f'<div style="font-size:30px;color:{D};font-weight:700;margin-top:6px">{w2}</div><div style="font-size:24px;color:#55635C">{w3}</div></div>')
pills = "".join(f'<div class="pill" style="--d:{t0+k*STEP:.2f}s;--e:{t0+(k+1)*STEP:.2f}s">{st[1].replace("بنك ","").replace(" العلمية","").replace(" المعرفي","").replace(" الميدانية","").replace(" المعرفية الذكية","").replace(" والتطبيق","")}</div>' for k, st in enumerate(stages))
fin = t0 + 6 * STEP + .4
scene(t0 + 6 * STEP + 4.2, f'''
<div class="abs" style="inset:0;background:{I}"></div>
<div class="abs" style="left:0;top:0">{svg(f'<g class="emb" style="--d:{fin:.1f}s;transform-origin:{ex}px {ey}px">{emb}</g>')}</div>
<div class="abs heads" style="left:0;right:0;top:60px;height:220px;text-align:center">{heads}</div>
<div class="abs fu" style="--d:{fin+.3:.1f}s;left:0;right:0;top:80px;text-align:center"><div style="font-size:118px;font-weight:700;color:{D}">{NAME}</div></div>
<div class="abs fu" style="--d:{fin+.9:.1f}s;left:0;right:0;top:240px;text-align:center;font-size:30px;color:#8A6B30;font-weight:700">{SUBTITLE}</div>
<div class="abs pills" style="left:0;right:0;bottom:70px;display:flex;justify-content:center;gap:16px;direction:rtl">{pills}</div>''', "light")

# =================================================================== 4 GAP → BRIDGE (13s)
gap = (f'<g class="slide-r" style="--d:.3s"><path d="M0 640 C120 600 300 590 520 610 L600 640 L640 1080 L0 1080Z" fill="{K}"/><path d="M0 640 C120 600 300 590 520 610 L600 640" stroke="{G}" stroke-width="4" fill="none"/>'
       f'<g transform="translate(150 430)"><path d="M0 180V70L120 0l120 70v110z" fill="{I}" stroke="{G}" stroke-width="4"/><rect x="96" y="110" width="48" height="70" rx="6" fill="{C}"/><circle cx="120" cy="58" r="22" fill="{G}"/><rect x="26" y="96" width="44" height="40" rx="6" fill="{K}" opacity=".6"/><rect x="170" y="96" width="44" height="40" rx="6" fill="{K}" opacity=".6"/></g></g>'
       f'<g class="slide-l" style="--d:.3s"><path d="M1920 640 C1800 600 1620 590 1400 610 L1320 640 L1280 1080 L1920 1080Z" fill="{D}"/><path d="M1920 640 C1800 600 1620 590 1400 610 L1320 640" stroke="{G}" stroke-width="4" fill="none"/>'
       + "".join(f'<rect x="{1460+k*50}" y="{612-h}" width="42" height="{h}" rx="4" fill="{c}"/>' for k, (h, c) in enumerate([(120, C), (150, K), (100, G), (135, "#2C5A4B"), (160, C)])) + '</g>')
planks = "".join(f'<rect class="drop" style="--d:{6.2+k*.12:.2f}s" x="{606+k*49}" y="{634+math.sin(k/14*math.pi)*38:.0f}" width="40" height="16" rx="3" fill="{G}"/>' for k in range(15))
cable = f'<path class="drawp" pathLength="1" style="--d:6s;--g:2s" d="M600 610 Q960 720 1320 610" stroke="{GL}" stroke-width="3" fill="none"/>'
qs = "".join(f'<g class="pop" style="--d:{1.2+j*.3}s;transform-origin:{x}px {y}px"><circle cx="{x}" cy="{y}" r="24" fill="{I}" stroke="{G}" stroke-width="3"/><text x="{x}" y="{y+10}" text-anchor="middle" font-family="Plex" font-weight="700" font-size="28" fill="{D}">؟</text></g>' for j, (x, y) in enumerate([(430, 380), (480, 300), (360, 320)]))
scene(13, f'''<div class="abs" style="inset:0;background:{I}"></div>{svg(gap + qs + cable + planks)}
<div class="abs" style="right:110px;left:110px;top:70px;text-align:right">
 <div class="fu" style="--d:.2s;font-size:22px;color:#8A6B30;font-weight:700">الفجوة التي تعالجها المبادرة</div>
 <div class="fu" style="--d:.5s;font-size:58px;font-weight:700;color:{D}">معرفةٌ متاحة… واحتياجٌ قائم…</div>
 <div class="swap" style="--d:.9s;--e:6s;font-size:58px;font-weight:700;color:#B5651D">ولا جسرَ بينهما</div>
 <div class="fu abs" style="--d:6.4s;right:0;top:174px;font-size:58px;font-weight:700;color:#8A6B30;white-space:nowrap">فجاءت «العقول الواعدة» جسرًا منظّمًا</div>
</div>
<div class="abs fu" style="--d:1.4s;right:110px;top:690px;width:440px;color:#fff;font-size:24px;line-height:1.7"><b style="color:{GL};font-size:32px">المعرفة البحثية المتاحة</b><br>رسائل ماجستير ودكتوراه<br>بحوث ودراسات محكّمة<br>حقائب وخبرات تخصصية</div>
<div class="abs fu" style="--d:1.8s;left:110px;top:690px;width:440px;color:#fff;font-size:24px;line-height:1.7;text-align:right"><b style="color:{GL};font-size:32px">احتياجات رياض الأطفال</b><br>تحديات تعليمية ونمائية<br>تحديات إدارية وتنظيمية<br>الشراكة مع الأسرة</div>
<div class="abs fu" style="--d:2.6s;left:700px;width:520px;top:720px;text-align:center;color:{D};font-size:23px;line-height:1.7"><b style="font-size:34px;color:#8A6B30">فجوة الربط</b><br>لا حصر · لا تصنيف · لا إحالة · لا تحويل</div>
<div class="abs fu tagx" style="--d:8.6s;left:0;right:0;bottom:46px;text-align:center"><span class="tg tg-h">فرضية عمل تُختبر ميدانيًا في التجربة الأولية</span></div>''', "light")

# =================================================================== 5 IDEA (13s)
ins = [("uni", "مؤهلات علمية عليا"), ("books", "رسائل وبحوث"), ("bulb", "خبرات تخصصية"), ("doc", "منتجات معرفية")]
outs = [("shield", "ذاكرة معرفية موثّقة"), ("flask", "حلول مجرّبة ميدانيًا"), ("cycle", "أدلة قابلة للتعميم"), ("target", "قرار مبني على الشواهد")]
inh = "".join(f'<div class="chip in fly-r" style="--d:{.8+j*.25:.2f}s;top:{300+j*130}px">{icon(ic, K, 46)}<span>{t}</span></div>' for j, (ic, t) in enumerate(ins))
outh = "".join(f'<div class="chip out fly-l" style="--d:{7.2+j*.3:.2f}s;top:{300+j*130}px">{icon(ic, GL, 46)}<span>{t}</span></div>' for j, (ic, t) in enumerate(outs))
procs = ["حصر", "تصنيف", "مطابقة", "تحويل", "قياس"]
orbit = "".join(f'<div class="orb pop" style="--d:{3.2+j*.35:.2f}s;left:{960+258*math.cos(math.radians(-90+j*72))-80:.0f}px;top:{590+258*math.sin(math.radians(-90+j*72))-30:.0f}px">{p}</div>' for j, p in enumerate(procs))
mt = anim_tree(300, 560, .78, 12, 5, 4.0, grow=2.0, fruits=12)
scene(13, f'''<div class="abs" style="inset:0;background:{I}"></div>
<div class="abs" style="right:110px;left:110px;top:70px;text-align:right">
 <div class="fu" style="--d:.2s;font-size:22px;color:#8A6B30;font-weight:700">فكرة المبادرة</div>
 <div style="font-size:60px;font-weight:700;color:{D}">{words("من رأس مالٍ فكريٍّ فردي…", .4, .14)} <span style="color:#8A6B30">{words("إلى رأس مالٍ معرفيٍّ مؤسسي", 6.6, .14)}</span></div></div>
<div class="abs pop" style="--d:2.4s;left:660px;top:290px;width:600px;height:600px;border-radius:50%;background:#EFE8D6;border:3px dashed {G}"></div>
<div class="abs pop" style="--d:2.7s;left:745px;top:375px;width:430px;height:430px;border-radius:50%;background:#fff"></div>
<div class="abs" style="left:790px;top:400px">{svg(AS.book_svg(300, 560, 420, lines=False).replace('<path', '<path class="fade" style="--d:3.4s"', 1) + mt, 600, 600, style="width:340px;height:340px")}</div>
{orbit}{inh}{outh}
<div class="abs fu" style="--d:9.2s;left:110px;right:110px;bottom:60px;background:{D};color:#fff;border-radius:24px;padding:24px;text-align:center;font-size:30px;font-weight:700">ليست مكتبةً رقمية تحفظ الملفات… <span style="color:{GL}">بل دورةُ تشغيل تحوّل المعرفة إلى أثر</span></div>''', "light")

# =================================================================== 6 TREE OF SIX (14s) – the system
st, _ = AS.tree_svg(960, 742, .86, seed=31, depth=6, trunk="url(#trunkG)", fruits=16, leaf_op=.75)
sys_tree = anim_tree(960, 742, .86, 31, 6, .8, grow=2.6, trunk="url(#trunkG)", fruits=16, leaf_op=.75)
roots = "".join(f'<path class="drawp" pathLength="1" style="--d:.3s;--g:1.4s" d="M960 742 C{960+(ex_-960)*.2} 832 {ex_+(960-ex_)*.35} {ey_-60} {ex_} {ey_}" stroke="{K}" stroke-opacity=".75" stroke-width="{w}" stroke-linecap="round" fill="none"/>' for (ex_, ey_, w) in [(600, 925, 14), (730, 975, 10), (1320, 925, 14), (1190, 980, 10), (870, 995, 8), (1050, 995, 8), (540, 860, 7), (1380, 860, 7)])
sunx = f'<g class="pop" style="--d:3.6s;transform-origin:1660px 330px"><circle cx="1660" cy="330" r="120" fill="url(#glow)"/>' + "".join(f'<path d="M{1660+70*math.cos(math.radians(k*30)):.0f} {330+70*math.sin(math.radians(k*30)):.0f} L{1660+96*math.cos(math.radians(k*30)):.0f} {330+96*math.sin(math.radians(k*30)):.0f}" stroke="{G}" stroke-width="4" stroke-linecap="round"/>' for k in range(12)) + f'<circle cx="1660" cy="330" r="54" fill="{G}"/></g>'
loop = f'<path class="drawp" pathLength="1" style="--d:9.6s;--g:1.6s" d="M700 330 C560 430 520 700 640 880" stroke="{G}" stroke-width="3" stroke-dasharray="6 10" fill="none"/>'
base = f'<path d="M300 742 C700 728 1220 728 1620 742" stroke="{G}" stroke-width="3" fill="none"/>'
labels = [(1420, 790, 1, "بنك الكفاءات العلمية", "الجذور", 4.4), (110, 790, 2, "بنك الإنتاج المعرفي", "الجذور", 5.2), (1440, 470, 3, "بنك التحديات الميدانية", "الضوء", 6.0),
          (1010, 560, 4, "المطابقة المعرفية", "الجذع", 6.8), (110, 230, 5, "مختبر التحويل والتطبيق", "الأغصان", 7.6), (110, 420, 6, "مرصد الأثر المعرفي", "الثمار · ثم تعود البذور", 8.4)]
lab = "".join(f'<div class="lab pop" style="--d:{d}s;left:{x}px;top:{y}px;{"background:"+D+";color:#fff" if n==4 else ""}"><b class="n">{n}</b><b>{h}</b><small>{m}</small></div>' for (x, y, n, h, m, d) in labels)
scene(14, f'''<div class="abs" style="inset:0;background:{I}"></div>{svg('<ellipse cx="960" cy="460" rx="460" ry="300" fill="url(#glowSoft)"/>' + base + roots + sys_tree + sunx + loop)}
<div class="abs" style="right:110px;top:56px;width:900px;text-align:right"><div class="fu" style="--d:.2s;font-size:22px;color:#8A6B30;font-weight:700">البنية المتكاملة</div><div class="fu" style="--d:.4s;font-size:52px;font-weight:700;color:{D}">شجرةُ معرفةٍ بستة مكونات</div></div>{lab}''', "light")

# =================================================================== 7 MATCHING (13s)
crit = [("التوافق الموضوعي", 35), ("الملاءمة النمائية", 25), ("الجاهزية التطبيقية", 20), ("توافر الكفاءة", 20)]
bars = "".join(f'<div class="crit"><span>{c_}</span><b>{w_}٪</b><i><em class="barx" style="--d:{2.2+j*.35:.2f}s;width:{w_/35*100:.0f}%"></em></i></div>' for j, (c_, w_) in enumerate(crit))
outs7 = [("books", "رسالة علمية", THESIS), ("people", "كفاءة متخصصة", "باحثة في أصول التربية والمنهجية الفكرية"), ("doc", "منتج تطبيقي محتمل", "بطاقات أنشطة «مختبر عقل الطفل»")]
o7 = "".join(f'<div class="ocard fly-l" style="--d:{4.6+j*.45:.2f}s;top:{290+j*180}px">{icon(ic, D, 52)}<div><small>{h}</small><b>{t}</b></div></div>' for j, (ic, h, t) in enumerate(outs7))
lines7 = svg("".join(f'<path class="drawp" pathLength="1" style="--d:{4.3+j*.45:.2f}s;--g:.6s" d="M760 520 C720 520 700 {360+j*180} 640 {360+j*180}" stroke="{G}" stroke-width="3" fill="none"/>' for j in range(3)) + f'<path class="drawp" pathLength="1" style="--d:1.4s;--g:.6s" d="M1430 520 L1330 520" stroke="{G}" stroke-width="4" fill="none"/>')
scene(13, f'''<div class="abs" style="inset:0;background:{I}"></div>{lines7}
<div class="abs" style="right:110px;top:56px;width:1700px;text-align:right"><div class="fu" style="--d:.2s;font-size:22px;color:#8A6B30;font-weight:700">المطابقة المعرفية الذكية</div><div class="fu" style="--d:.4s;font-size:52px;font-weight:700;color:{D}">معاييرُ موزونة… وقرارٌ بشري</div></div>
<div class="abs fly-r" style="--d:.8s;right:110px;top:370px;width:380px;background:{D};color:#fff;border-radius:26px;padding:30px">{icon("flag", GL, 54)}<div style="color:{GL};font-size:24px;font-weight:700;margin-top:8px">التحدي الميداني</div><div style="font-size:26px;font-weight:700;line-height:1.5;margin-top:8px">محدودية الأنشطة المنظمة لتنمية مهارات التفكير لدى أطفال المستوى الثالث</div></div>
<div class="abs pop" style="--d:1.6s;left:770px;top:290px;width:560px;background:#fff;border:2px solid {G};border-radius:28px;padding:30px 34px"><div style="font-size:32px;font-weight:700;color:{D}">محرك المطابقة</div><div style="font-size:19px;color:#55635C;margin-bottom:10px">تصنيف بكلمات مفتاحية موحّدة + معايير موزونة</div>{bars}</div>
{o7}
<div class="abs stamp" style="--d:7.2s;left:770px;top:800px;width:560px;text-align:center">{icon("eye", "#8A6B30", 46)} <b style="font-size:30px;color:{D};vertical-align:middle">مراجعة بشرية ✓</b><div style="font-size:21px;color:#55635C">تعتمد لجنة المعرفة المطابقة أو تعدّلها مع التسبيب</div></div>
<div class="abs fu" style="--d:8.6s;left:110px;bottom:60px"><span class="tg tg-h">مثال افتراضي لتوضيح آلية الربط</span></div>''', "light")

# =================================================================== 8 MIZAN (18s)
msteps = [("الرسالة العلمية", "المرجع المعرفي الأصلي"), ("استخراج الأسس", "التثبّت · طلب الدليل · التمييز بين العلم والظن*"),
          ("التكييف النمائي", "«أسأل قبل أن أحكم» · «أبحث عن الدليل»"), ("تصميم المنتجات", "دليل المعلمة · بطاقات · أداة ملاحظة · دليل الأسرة"),
          ("التحكيم", "تربوي ونمائي وتخصصي"), ("التجريب", "روضات محدودة بعد الموافقات"), ("قياس الأثر", "ملاحظة قبلية وبعدية"), ("التعميم", "حزمة معتمدة على مستوى القسم")]
ms = ""
for j, (h, t) in enumerate(msteps):
    row, col = j // 4, j % 4
    x = 1810 - 268 - col * 300
    y = 300 + row * 300
    d = 2.2 + j * 1.05
    dark = j in (0, 7)
    ms += f'<div class="mcard pop" style="--d:{d:.2f}s;left:{x}px;top:{y}px;{"background:"+D+";color:#fff" if dark else ""}"><b class="n">{j+1}</b><b class="h" style="{"color:#fff" if dark else ""}">{h}</b><span style="{"color:#D5DED8" if dark else ""}">{t}</span></div>'
prog = f'<div class="abs" style="left:640px;right:110px;top:270px;height:6px;background:#E9E2CF;border-radius:3px"><div class="barx" style="--d:2s;--g:8.4s;height:100%;width:100%;background:{G};border-radius:3px;transform-origin:right"></div></div>'
scene(18, f'''<div class="abs" style="inset:0;background:{I}"></div>
<div class="abs" style="right:110px;top:56px;width:1170px;text-align:right"><div class="fu" style="--d:.2s;font-size:22px;color:#8A6B30;font-weight:700">النموذج التطبيقي الأول</div><div class="fu" style="--d:.4s;font-size:56px;font-weight:700;color:{D}">«{MODEL}»</div></div>
<div class="abs book3" style="--d:.6s;left:110px;top:200px"><img src="{img('thesis.png')}" style="width:420px"></div>
<div class="abs fu" style="--d:1.2s;left:110px;top:720px;width:440px;text-align:center;font-size:22px;color:{D};font-weight:700">رسالة الدكتوراه – المرجع المعرفي<br><span class="tg tg-d" style="margin-top:10px">منجز قائم</span></div>
{prog}{ms}
<div class="abs fu" style="--d:11.4s;left:640px;right:110px;top:905px;font-size:26px;color:{D};font-weight:700;text-align:right"><span style="color:#8A6B30">الميزان:</span> رمزٌ للموازنة بين الأدلة قبل الحكم… وهو جوهر ما يتعلّمه الطفل.</div>
<div class="abs fu" style="--d:12.6s;left:110px;bottom:40px"><span class="tg tg-p">نموذج تحويل مقترح – لم يُجرَّب ميدانيًا بعد</span></div>
<div class="abs fu" style="--d:12.6s;right:110px;bottom:44px;font-size:17px;color:#55635C">* أمثلة توضيحية تُعتمد صياغتها من متن الرسالة بمراجعة الباحثة</div>''', "light")

# =================================================================== 9 PLATFORM (18s) – like a live app reveal
scene(18, f'''<div class="abs" style="inset:0;background:radial-gradient(1200px 800px at 30% 60%,#22584A,#0E2A23)"></div>{svg(particles(60, 9))}
<div class="abs swap" style="--d:0s;--e:6.4s;left:0;top:0;width:1px;height:1px"><div class="abs phone up" style="--d:.4s;left:170px;top:110px;width:380px"><img src="{img('screen_phone.png')}"></div></div>
<div class="abs laptop" style="--d:6.4s;left:110px;top:290px;width:860px"><img src="{img('screen_dashboard.png')}"></div>
<div class="abs swap" style="--d:.8s;--e:5.6s;right:110px;top:110px;width:820px;text-align:right;color:#fff">
 <div class="fu" style="--d:.8s;font-size:24px;color:{GL};font-weight:700">— ٠١ · الباحثة</div>
 <div class="fu" style="--d:1.0s;font-size:58px;font-weight:700;line-height:1.3">تنضمّ في دقائق… وتحفظ حقوقها</div>
 <ul class="bul">
  <li class="fu" style="--d:2.0s">ملف تعريفي بالمؤهل والتخصص والإنتاج</li>
  <li class="fu" style="--d:2.8s">مستوى إتاحة تختاره: ملخص أو نص كامل بإذنها</li>
  <li class="fu" style="--d:3.6s">دور تختاره: مطوِّرة · مستشارة · محكِّمة</li></ul>
</div>
<div class="abs fu" style="--d:6.4s;right:110px;top:110px;width:820px;text-align:right;color:#fff">
 <div style="font-size:24px;color:{GL};font-weight:700">— ٠٢ · القسم</div>
 <div style="font-size:58px;font-weight:700;line-height:1.3">يرى أين تقف المعرفة</div>
 <ul class="bul"><li class="fu" style="--d:7.6s">مسار المعرفة من الحصر إلى التعميم</li><li class="fu" style="--d:8.4s">قياس قبلي وبعدي لكل حل مجرَّب</li><li class="fu" style="--d:9.2s">مؤشرات تُقرأ في لوحة واحدة</li></ul>
</div>
<div class="abs fu" style="--d:1.4s;left:110px;bottom:44px"><span class="tg tg-m">نموذج تصوري – لا توجد منصة منفذة حاليًا</span></div>''')

# =================================================================== 10 NETWORK (13s) – from one kindergarten to a system
nodes = ""
cxn, cyn = 560, 580
for j in range(10):
    a = math.radians(-90 + j * 36 + 8)
    r = 300 if j % 2 else 230
    x, y = cxn + r * math.cos(a), cyn + r * math.sin(a)
    nodes += f'<path class="drawp" pathLength="1" style="--d:{4.6+j*.12:.2f}s;--g:.5s" d="M{cxn} {cyn} L{x:.0f} {y:.0f}" stroke="{G}" stroke-width="2.5"/>'
    nodes += f'<g class="pop" style="--d:{5.0+j*.12:.2f}s;transform-origin:{x:.0f}px {y:.0f}px"><circle cx="{x:.0f}" cy="{y:.0f}" r="20" fill="#2C5A4B" stroke="{GL}" stroke-width="3"/></g>'
orbits = "".join(f'<circle class="ring" style="--d:{4.4+k*.2:.1f}s" cx="{cxn}" cy="{cyn}" r="{230+k*140}" fill="none" stroke="{G}" stroke-opacity=".14" stroke-width="1.4"/>' for k in range(5))
hub = f'<g class="pop" style="--d:.8s;transform-origin:{cxn}px {cyn}px"><circle cx="{cxn}" cy="{cyn}" r="46" fill="#2C6A55" stroke="#fff" stroke-width="3"/></g>'
scene(13, f'''<div class="abs" style="inset:0;background:radial-gradient(1200px 800px at 30% 60%,#22584A,#0E2A23)"></div>{svg(orbits + nodes + hub)}
<div class="abs fu" style="--d:.2s;left:110px;top:120px"><span class="tg" style="background:{G};color:{D}">الخطوة التالية</span></div>
<div class="abs" style="right:110px;top:260px;width:900px;text-align:right;color:#fff">
 <div class="fu" style="--d:1.4s;font-size:60px;font-weight:700">من روضةٍ واحدة…</div>
 <div class="fu" style="--d:4.4s;font-size:72px;font-weight:700;color:{GL}">إلى منظومة.</div>
 <ul class="bul"><li class="fu" style="--d:6.6s">معرفة موحّدة تصل إلى كل الروضات</li><li class="fu" style="--d:7.4s">حلول مجرَّبة تُعمَّم بمعيار واحد</li><li class="fu" style="--d:8.2s">ذاكرة مؤسسية لا تضيع بانتقال الأفراد</li></ul>
</div>''')

# =================================================================== 11 PLAN + NUMBERS (14s)
weeks = ["التهيئة والاعتماد", "حصر الكفاءات والتحديات", "التصنيف والمطابقة", "نموذج «مِيزان» والتقرير"]
wk = "".join(f'<div class="wk pop" style="--d:{1.2+j*.5:.1f}s;right:{110+j*430}px"><small>الأسبوع {j+1}</small><b>{t}</b></div>' for j, t in enumerate(weeks))
phases = [("التأسيس والتوسع", "ش1–3", D), ("التحويل والتجريب", "ش4–6", K), ("القياس والتعميم", "ش7–9", "#9C7B3F")]
ph = "".join(f'<div class="ph grow-x" style="--d:{4.0+j*.5:.1f}s;right:{110+j*576}px;background:{c}"><b>{t}</b><small>{m}</small></div>' for j, (t, m, c) in enumerate(phases))
nums = [("6", "مكونات متكاملة"), ("7", "مؤشرات للأداء والأثر"), ("30", "يومًا للتجربة الأولية"), ("9", "أشهر لدورة التشغيل")]
nm = "".join(f'<div class="num pop" style="--d:{7.4+j*.3:.1f}s;right:{110+j*430}px"><b class="count" data-to="{n}" style="--d:{7.4+j*.3:.1f}s">{n}</b><small>{t}</small></div>' for j, (n, t) in enumerate(nums))
scene(14, f'''<div class="abs" style="inset:0;background:radial-gradient(1200px 800px at 70% 40%,#22584A,#0E2A23)"></div>
<div class="abs" style="right:110px;top:70px;text-align:right;color:#fff"><div class="fu" style="--d:.2s;font-size:24px;color:{GL};font-weight:700">— الخطة التنفيذية</div><div class="fu" style="--d:.4s;font-size:54px;font-weight:700">تجربةٌ أولية… ثم دورة تشغيل سنوية</div></div>
<div class="abs fu" style="--d:.8s;right:110px;top:226px;color:{GL};font-size:26px;font-weight:700">التجربة الأولية · 30 يومًا</div>{wk}
<div class="abs fu" style="--d:3.6s;right:110px;top:470px;color:{GL};font-size:26px;font-weight:700">دورة التشغيل السنوية · 9 أشهر</div>{ph}
{nm}
<div class="abs fu" style="--d:9.6s;left:110px;right:110px;bottom:40px;text-align:center;color:#C9D4CC;font-size:21px">لا توجد نتائج مقاسة بعد؛ تبدأ المؤشرات السبعة مع التجربة الأولية، ومستهدفاتها مقترحة تُعايَر بعد خط الأساس.</div>''')

# =================================================================== 12 CLOSING (16s)
ctree = anim_tree(420, 904, .95, 19, 6, .6, grow=3.0, fruits=26, fruit_r=12)
crings = "".join(f'<circle class="ring" style="--d:{.2+k*.15:.2f}s" cx="420" cy="900" r="{200+k*110}" fill="none" stroke="{G}" stroke-opacity="{.09-k*.011:.3f}" stroke-width="1.2"/>' for k in range(7))
s12 = svg(f'<rect width="1920" height="1080" fill="url(#bgDark)"/>{particles(140,12)}{crings}<ellipse class="fade" style="--d:1s" cx="420" cy="560" rx="440" ry="380" fill="url(#glowSoft)"/><ellipse cx="420" cy="930" rx="260" ry="50" fill="url(#glow)"/>{AS.book_svg(420, 900, 640)}{ctree}')
asks = ["تنفيذ تجربة أولية لمدة 30 يومًا في نطاق محدود من الروضات.", "تشكيل فريق عمل مصغّر بإشراف قسم رياض الأطفال.", "تقييم نتائج التجربة قبل قرار التوسع المؤسسي."]
ak = "".join(f'<li class="fu" style="--d:{8.2+j*.6:.1f}s"><b>{j+1}</b>{t}</li>' for j, t in enumerate(asks))
scene(16, f'''{s12}
<div class="abs" style="right:110px;top:140px;width:950px;text-align:right;color:#fff">
 <div style="font-size:60px;font-weight:700;line-height:1.5"><span class="w" style="--d:3.6s;color:{G}">«</span>{words("لا ينبغي أن تنتهي الرسالة العلمية عند منح الدرجة،", 3.7, .14)} <span class="hl">{words("بل أن تبدأ عندها رحلة الأثر", 5.2, .16)}</span><span class="w" style="--d:6.2s;color:{G}">»</span></div>
 <div class="grow-x" style="--d:7.0s;width:260px;height:4px;background:{G};margin:30px 0 26px auto"></div>
 <div class="fu" style="--d:7.6s;font-size:30px;color:{GL};font-weight:700">نتطلع إلى موافقتكم الكريمة على:</div>
 <ol class="asks">{ak}</ol>
 <div class="fu" style="--d:10.8s;margin-top:34px;font-size:40px;color:{GL};font-weight:700">شكرًا لكم</div>
 <div class="fu" style="--d:11.4s;font-size:22px;color:#C9D4CC;line-height:1.6">إعداد وابتكار: <b style="color:#fff;font-size:26px">{OWNER}</b><br>{ROLE} · {ORG}</div>
</div>''')

# ------------------------------------------------------------------ assemble
starts, t = [], 0.0
for dur, _, _ in SCENES:
    starts.append(t); t += dur
TOTAL = t
sec = "".join(f'<section class="scene {th}" data-start="{st:.2f}" data-dur="{d:.2f}">{h}</section>' for st, (d, th, h) in zip(starts, SCENES))

CSS = f"""{FONTCSS}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:#0B201A;overflow:hidden;font-family:'Plex',sans-serif}}
#wrap{{position:fixed;inset:0;display:grid;place-items:center}}
#stage{{width:1920px;height:1080px;position:relative;overflow:hidden;transform-origin:center;direction:rtl;background:#0E2A23}}
.scene{{position:absolute;inset:0;opacity:0;visibility:hidden}}
.scene.on{{visibility:visible;animation:sceneIn .7s both}}
.abs{{position:absolute}}
svg{{position:absolute;left:0;top:0;overflow:visible}}
.scene .abs svg,.chip svg,.ocard svg,.stamp svg{{position:static}}
@keyframes sceneIn{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes fu{{from{{opacity:0;transform:translateY(34px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.2)}}70%{{opacity:1;transform:scale(1.08)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes grow{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes wipe{{from{{clip-path:inset(0 0 0 100%)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes growx{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes ring{{from{{opacity:0;transform:scale(.6)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes drift{{0%{{transform:translate(0,0)}}50%{{transform:translate(var(--dx),var(--dy))}}100%{{transform:translate(0,0)}}}}
@keyframes bookin{{from{{opacity:0;transform:translateY(60px) scaleY(.2)}}to{{opacity:1;transform:none}}}}
@keyframes rise{{from{{transform:translateY(240px)}}to{{transform:none}}}}
@keyframes ray{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes flash{{0%{{opacity:0;transform:translateY(24px)}}12%{{opacity:1;transform:none}}88%{{opacity:1}}100%{{opacity:0}}}}
@keyframes pillOn{{to{{background:#B5651D;color:#fff;border-color:#B5651D}}}}
@keyframes pillDone{{to{{background:{D};color:#fff;border-color:{D}}}}}
@keyframes slideR{{from{{transform:translateX(-700px)}}to{{transform:none}}}}
@keyframes slideL{{from{{transform:translateX(700px)}}to{{transform:none}}}}
@keyframes drop{{from{{opacity:0;transform:translateY(-140px)}}to{{opacity:1;transform:none}}}}
@keyframes swap{{0%{{opacity:0;transform:translateY(30px)}}10%{{opacity:1;transform:none}}90%{{opacity:1}}100%{{opacity:0;transform:translateY(-20px)}}}}
@keyframes flyR{{from{{opacity:0;transform:translateX(260px)}}to{{opacity:1;transform:none}}}}
@keyframes flyL{{from{{opacity:0;transform:translateX(-260px)}}to{{opacity:1;transform:none}}}}
@keyframes stamp{{0%{{opacity:0;transform:scale(1.8)}}60%{{opacity:1;transform:scale(.95)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(300px)}}to{{opacity:1;transform:none}}}}
@keyframes lap{{from{{opacity:0;transform:translateY(120px) scale(.9)}}to{{opacity:1;transform:none}}}}
@keyframes book3{{from{{opacity:0;transform:perspective(900px) rotateY(-70deg)}}to{{opacity:1;transform:none}}}}
@keyframes embIn{{to{{transform:translateY(40px) scale(.62)}}}}
@keyframes glowp{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.35)}}}}
.on .fu{{animation:fu .9s var(--d,0s) both cubic-bezier(.2,.7,.2,1)}}
.on .fade{{animation:fade 1.2s var(--d,0s) both}}
.on .pop{{animation:pop .7s var(--d,0s) both cubic-bezier(.3,.8,.3,1.2);transform-box:fill-box;transform-origin:center}}
.on .grow{{stroke-dasharray:1;animation:grow var(--g,.8s) var(--d,0s) both ease-out}}
.on .drawp{{stroke-dasharray:1;animation:grow var(--g,1s) var(--d,0s) both ease-in-out}}
.on .drawc{{stroke-dasharray:1;animation:grow 1.2s var(--d,0s) both ease-in-out}}
.on .wipe{{animation:wipe 1.4s var(--d,0s) both cubic-bezier(.6,0,.2,1)}}
.on .grow-x{{animation:growx .9s var(--d,0s) both;transform-origin:right}}
.on .ring{{animation:ring 1.6s var(--d,0s) both;transform-box:view-box;transform-origin:center}}
.on .drift{{animation:drift var(--t) var(--d) infinite ease-in-out}}
.on .bookin{{animation:bookin 1.4s var(--d,0s) both cubic-bezier(.2,.7,.2,1)}}
.on .rise{{animation:rise 1s var(--d,0s) both cubic-bezier(.2,.7,.2,1)}}
.on .ray{{animation:ray 1.4s var(--d,0s) both}}
.on .w{{display:inline-block;animation:fu .7s var(--d,0s) both}}
.hl{{color:{GL}}}
.light .hl{{color:#8A6B30}}
.heads>div{{position:absolute;left:0;right:0;opacity:0}}
.on .flash{{animation:flash var(--h) var(--d) both}}
.pill{{font-size:24px;font-weight:600;padding:10px 26px;border-radius:40px;border:2px solid #C8C2B2;color:#8E958F;background:transparent}}
.on .pill{{animation:pillOn .3s var(--d) forwards,pillDone .3s var(--e) forwards}}
.on .emb{{animation:embIn 1.2s var(--d) both cubic-bezier(.5,0,.2,1)}}
.on .slide-r{{animation:slideR 1.3s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .slide-l{{animation:slideL 1.3s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .drop{{animation:drop .5s var(--d) both cubic-bezier(.3,.8,.3,1.2)}}
.on .swap{{animation:swap var(--e) var(--d) both}}
.on .fly-r{{animation:flyR .9s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .fly-l{{animation:flyL .9s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .stamp{{animation:stamp .7s var(--d) both}}
.on .up{{animation:up 1.3s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .laptop{{animation:lap 1.2s var(--d) both cubic-bezier(.2,.7,.2,1)}}
.on .book3{{animation:book3 1.4s var(--d) both cubic-bezier(.2,.7,.2,1);transform-origin:left}}
.on .barx{{animation:growx var(--g,1s) var(--d) both;transform-origin:right}}
.on .glowp{{animation:pop .7s var(--d) both,glowp 2.6s calc(var(--d) + .7s) infinite}}
.tg{{display:inline-block;font-size:20px;font-weight:700;padding:8px 22px;border-radius:30px}}
.tg-h{{border:2px dashed #9AA49F;color:#55635C}}.tg-p{{background:{C};color:#fff}}.tg-d{{background:{D};color:#fff}}.tg-m{{border:2px dashed {G};color:{GL}}}
.chip{{position:absolute;width:420px;height:104px;border-radius:20px;display:flex;align-items:center;gap:18px;padding:0 24px;font-size:26px;font-weight:700}}
.chip.in{{right:110px;background:#fff;border:1.5px solid #E3DCCB;color:{D}}}
.chip.out{{left:110px;background:{D};color:#fff}}
.orb{{position:absolute;width:160px;height:60px;border-radius:30px;background:{D};color:#fff;font-size:25px;font-weight:700;display:grid;place-items:center}}
.lab{{position:absolute;width:390px;background:#fff;border:1.5px solid #E3DCCB;border-radius:20px;padding:18px 70px 18px 22px;color:{D}}}
.lab b{{display:block;font-size:27px}}.lab small{{font-size:19px;color:#8A6B30;font-weight:600}}
.lab .n,.mcard .n{{position:absolute;right:16px;top:16px;width:42px;height:42px;border-radius:50%;background:{G};color:#fff;display:grid;place-items:center;font-size:22px}}
.crit{{display:grid;grid-template-columns:1fr 70px;gap:4px 10px;margin-top:16px;font-size:22px;color:#1D2E28;font-weight:600}}
.crit b{{color:#8A6B30;text-align:left}}.crit i{{grid-column:1/3;height:14px;background:#EEE8DA;border-radius:7px;display:flex;justify-content:flex-start}}
.crit em{{display:block;height:100%;background:{G};border-radius:7px}}
.ocard{{position:absolute;left:110px;width:560px;height:150px;background:#fff;border:1.5px solid #E3DCCB;border-radius:22px;display:flex;align-items:center;gap:20px;padding:0 26px}}
.ocard small{{display:block;color:#8A6B30;font-size:22px;font-weight:700}}.ocard b{{font-size:23px;color:#1D2E28;line-height:1.45}}
.mcard{{position:absolute;width:268px;height:250px;background:#fff;border:1.5px solid #E3DCCB;border-radius:22px;padding:22px 20px}}
.mcard .h{{display:block;font-size:27px;color:{D};margin:2px 0 14px;padding-right:52px;min-height:44px}}
.mcard span{{font-size:21px;color:#55635C;line-height:1.6}}
.phone{{width:400px;padding:14px;background:#0B0E0D;border-radius:56px;box-shadow:0 50px 100px rgba(0,0,0,.5)}}
.phone img{{width:100%;display:block;border-radius:44px}}
.laptop{{width:760px;padding:18px 18px 22px;background:#1b1f1d;border-radius:24px;box-shadow:0 50px 100px rgba(0,0,0,.5)}}
.laptop img{{width:100%;display:block;border-radius:6px}}
.bul{{list-style:none;margin-top:30px}}.bul li{{font-size:32px;margin:18px 0;padding-right:34px;position:relative;color:#EAF0EC}}
.bul li:before{{content:"";position:absolute;right:0;top:18px;width:14px;height:14px;border-radius:50%;background:{G}}}
.wk{{position:absolute;top:280px;width:410px;height:150px;border-radius:22px;background:rgba(255,255,255,.07);border:1.5px solid rgba(220,194,142,.35);padding:22px 26px;color:#fff}}
.wk small{{display:block;color:{GL};font-size:21px;font-weight:700}}.wk b{{font-size:29px;line-height:1.4}}
.ph{{position:absolute;top:530px;width:556px;height:96px;border-radius:48px;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 34px}}
.ph b{{font-size:30px}}.ph small{{font-size:22px;color:#E6EDE8}}
.num{{position:absolute;top:700px;width:410px;height:220px;border-radius:24px;background:rgba(255,255,255,.07);border:1.5px solid rgba(220,194,142,.35);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff}}
.num b{{font-size:110px;line-height:1.1}}.num small{{font-size:26px;color:{GL};font-weight:600}}
.asks{{list-style:none;margin-top:18px}}.asks li{{font-size:30px;margin:16px 0;display:flex;gap:18px;align-items:center;color:#EAF0EC}}
.asks li b{{flex:none;width:52px;height:52px;border-radius:50%;background:{G};color:{D};display:grid;place-items:center;font-size:26px}}
#ui{{position:fixed;left:0;right:0;bottom:0;height:5px;background:rgba(255,255,255,.08)}}#bar{{height:100%;width:0;background:{G}}}
#hint{{position:fixed;left:16px;bottom:14px;color:#9FB3A8;font:13px 'Plex';opacity:.7;direction:rtl}}
.video #ui,.video #hint{{display:none}}
"""

JS = f"""
const TOTAL={TOTAL:.2f};
const scenes=[...document.querySelectorAll('.scene')];
const stage=document.getElementById('stage');
function fit(){{const s=Math.min(innerWidth/1920,innerHeight/1080);stage.style.transform='scale('+s+')';}}
addEventListener('resize',fit);fit();
const VIDEO=new URLSearchParams(location.search).has('video');
if(VIDEO)document.body.classList.add('video');
let cur=-1;
function activate(i){{scenes.forEach((s,k)=>{{if(k!==i)s.classList.remove('on')}});const s=scenes[i];s.classList.remove('on');void s.offsetWidth;s.classList.add('on');s.style.opacity='';cur=i;}}
// counters
function counters(s,local){{s.querySelectorAll('.count').forEach(el=>{{const to=+el.dataset.to,d=parseFloat(getComputedStyle(el).getPropertyValue('--d'))||0;const p=Math.max(0,Math.min(1,(local-d)/1.4));el.textContent=Math.round(to*(1-Math.pow(1-p,3)));}});}}
// ---- video mode: deterministic seek
window.TOTAL=TOTAL;
window.seek=function(t){{let i=scenes.findIndex(s=>t>=+s.dataset.start&&t<+s.dataset.start+ +s.dataset.dur);if(i<0)i=scenes.length-1;
 const s=scenes[i];if(i!==cur){{activate(i);}}
 const local=t-(+s.dataset.start);const dur=+s.dataset.dur;
 s.getAnimations({{subtree:true}}).forEach(a=>{{a.pause();a.currentTime=local*1000;}});
 s.style.opacity=String(Math.min(1,Math.max(0,(dur-local)/0.6)));counters(s,local);}};
// ---- live mode
if(!VIDEO){{let i=0,t0=performance.now(),paused=false,pauseAt=0;
 function go(k){{i=(k+scenes.length)%scenes.length;activate(i);t0=performance.now();}}
 function tick(now){{if(!paused){{const local=(now-t0)/1000,s=scenes[i];counters(s,local);
  document.getElementById('bar').style.width=((+s.dataset.start+Math.min(local,+s.dataset.dur))/TOTAL*100)+'%';
  if(local>+s.dataset.dur&&i<scenes.length-1)go(i+1);}}requestAnimationFrame(tick);}}
 addEventListener('keydown',e=>{{if(['ArrowLeft','PageDown',' '].includes(e.key)){{e.preventDefault();go(i+1)}}else if(['ArrowRight','PageUp'].includes(e.key))go(i-1);
  else if(e.key==='p'||e.key==='P'||e.key==='ح'){{paused=!paused;scenes[i].getAnimations({{subtree:true}}).forEach(a=>paused?a.pause():a.play());if(paused)pauseAt=performance.now();else t0+=performance.now()-pauseAt;}}
  else if(e.key==='f'||e.key==='F'||e.key==='ب')document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen();
  else if(e.key==='Home')go(0);}});
 stage.addEventListener('click',()=>go(i+1));
 go(0);requestAnimationFrame(tick);}}
"""

html = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{NAME} – العرض السينمائي</title><style>{CSS}</style></head><body>
<div id="wrap"><div id="stage">{sec}</div></div><div id="ui"><div id="bar"></div></div>
<div id="hint">مسافة/← التالي · → السابق · P إيقاف مؤقت · F ملء الشاشة</div>
<script>{JS}</script></body></html>"""
open(OUTF, "w", encoding="utf-8").write(html)
print("cinematic written", OUTF, f"{TOTAL:.1f}s", f"{len(html)/1e6:.1f}MB", len(SCENES), "scenes")
