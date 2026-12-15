# -*- coding: utf-8 -*-
"""Original vector illustrations for «العقول الواعدة».
Writes SVG files; render_assets.js rasterises them with Chromium."""
import math, random, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

D, K, C, G, I = "#173F35", "#476D55", "#78966F", "#BC9956", "#F8F5EC"
D2, GL, LEAF3 = "#0E2A23", "#DCC28E", "#A7BE98"
FONT = "IBM Plex Sans Arabic"


def save(name, w, h, body, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'{DEFS}{rect}{body}</svg>')
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)


DEFS = f'''<defs>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{GL}" stop-opacity=".75"/><stop offset=".45" stop-color="{G}" stop-opacity=".22"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></radialGradient>
<radialGradient id="glowSoft" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{GL}" stop-opacity=".35"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></radialGradient>
<radialGradient id="fruit" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#F3E2B8"/><stop offset=".55" stop-color="{G}"/><stop offset="1" stop-color="#8C6E34"/></radialGradient>
<linearGradient id="trunk" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#9C7B3F"/><stop offset=".6" stop-color="{G}"/><stop offset="1" stop-color="{GL}"/></linearGradient>
<linearGradient id="trunkG" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{D}"/><stop offset="1" stop-color="{K}"/></linearGradient>
<linearGradient id="page" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFDF7"/><stop offset="1" stop-color="#E9E1CC"/></linearGradient>
<linearGradient id="bgDark" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1D4B3F"/><stop offset="1" stop-color="{D2}"/></linearGradient>
<linearGradient id="goldLine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{G}" stop-opacity="0"/><stop offset=".5" stop-color="{G}"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></linearGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#0B211B" flood-opacity=".28"/></filter>
<filter id="shadowS" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0B211B" flood-opacity=".22"/></filter>
</defs>'''

# ------------------------------------------------------------------ icons
ICONS = {
    "people": '<circle cx="50" cy="32" r="13"/><path d="M26 80c2-16 11-26 24-26s22 10 24 26"/><circle cx="22" cy="40" r="8"/><path d="M8 74c1-10 6-16 14-17"/><circle cx="78" cy="40" r="8"/><path d="M92 74c-1-10-6-16-14-17"/>',
    "books": '<rect x="14" y="22" width="16" height="60" rx="2"/><rect x="34" y="16" width="16" height="66" rx="2"/><path d="M58 26l14-4 16 58-14 4z"/><path d="M18 34h8M38 30h8M18 70h8M38 70h8"/>',
    "flag": '<path d="M24 88V14"/><path d="M24 18c14-8 26 6 40 0s18-4 18-4v34s-6-2-18 4-26-8-40 0"/>',
    "match": '<circle cx="20" cy="26" r="9"/><circle cx="20" cy="74" r="9"/><circle cx="80" cy="50" r="11"/><path d="M29 28l40 18M29 72l40-18"/><circle cx="50" cy="50" r="4"/>',
    "flask": '<path d="M38 12h24M42 12v26L18 80a6 6 0 0 0 5 9h54a6 6 0 0 0 5-9L58 38V12"/><path d="M28 64h44"/><circle cx="44" cy="74" r="3"/><circle cx="58" cy="70" r="2"/>',
    "radar": '<circle cx="50" cy="50" r="36"/><circle cx="50" cy="50" r="22"/><circle cx="50" cy="50" r="7"/><path d="M50 50L78 26"/><path d="M50 14v8M86 50h-8"/>',
    "search": '<circle cx="42" cy="42" r="24"/><path d="M60 60l24 24"/><path d="M32 40h20M32 50h14"/>',
    "gear": '<circle cx="50" cy="50" r="14"/><path d="M50 12v12M50 76v12M12 50h12M76 50h12M23 23l9 9M68 68l9 9M23 77l9-9M68 32l9-9"/><circle cx="50" cy="50" r="27"/>',
    "child": '<circle cx="50" cy="24" r="12"/><path d="M50 40v26M50 66l-14 22M50 66l14 22M28 36l22 12 22-12"/><path d="M78 14l3 6 6 1-5 4 1 6-5-3-5 3 1-6-5-4 6-1z"/>',
    "scale": '<path d="M50 12v72M30 88h40M18 30h64"/><path d="M18 30L6 58h24zM82 30L70 58h24z"/><circle cx="50" cy="20" r="5"/>',
    "shield": '<path d="M50 10l32 12v24c0 22-14 36-32 44C32 82 18 68 18 46V22z"/><path d="M36 50l10 10 20-22"/>',
    "seed": '<path d="M50 88V48"/><path d="M50 56c-18 0-28-12-28-28 18 0 28 12 28 28zM50 48c0-18 10-30 28-30 0 18-10 30-28 30z"/>',
    "tree": '<circle cx="50" cy="36" r="24"/><path d="M50 60v28M38 88h24M50 70l-10-8M50 64l10-8"/>',
    "doc": '<path d="M24 10h36l18 18v62H24z"/><path d="M60 10v18h18M34 46h32M34 58h32M34 70h20"/>',
    "lock": '<rect x="22" y="44" width="56" height="44" rx="6"/><path d="M34 44V32a16 16 0 0 1 32 0v12"/><circle cx="50" cy="64" r="5"/>',
    "chart": '<path d="M12 88h78M20 88V60M38 88V44M56 88V52M74 88V24"/><path d="M18 46l20-16 18 8 22-22"/>',
    "cycle": '<path d="M78 40A30 30 0 0 0 24 34"/><path d="M22 60a30 30 0 0 0 54 6"/><path d="M18 22v14h14M82 78V64H68"/>',
    "home": '<path d="M12 48L50 16l38 32"/><path d="M22 40v48h56V40"/><rect x="42" y="62" width="16" height="26"/>',
    "uni": '<path d="M8 36L50 16l42 20-42 20z"/><path d="M24 44v24c8 8 18 10 26 10s18-2 26-10V44"/><path d="M88 38v26"/>',
    "hand": '<path d="M10 52l18-16 16 6 12-8 18 4 16 14"/><path d="M28 36l22 26c4 4 10 0 7-5M44 56c4 4 10 0 6-5M38 62c4 4 9 1 6-4"/><path d="M90 60L70 76"/>',
    "target": '<circle cx="50" cy="50" r="36"/><circle cx="50" cy="50" r="22"/><circle cx="50" cy="50" r="8"/><path d="M50 50l34-34M74 16h10v10"/>',
    "eye": '<path d="M8 50s16-26 42-26 42 26 42 26-16 26-42 26S8 50 8 50z"/><circle cx="50" cy="50" r="12"/>',
    "bulb": '<path d="M36 64c-8-6-14-16-14-26a28 28 0 0 1 56 0c0 10-6 20-14 26v10H36z"/><path d="M38 84h24M42 92h16"/><path d="M50 38v16"/>',
    "users": '<circle cx="36" cy="34" r="12"/><path d="M12 80c2-16 12-24 24-24s22 8 24 24"/><circle cx="68" cy="30" r="10"/><path d="M64 50c12 0 22 8 24 24"/>',
}


def icon(name, color, sw=6, size=100):
    return (f'<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
            f'transform="scale({size/100})">{ICONS[name]}</g>')


for n in ICONS:
    for tag, col in (("g", G), ("d", D), ("i", I), ("k", K)):
        save(f"ic_{n}_{tag}", 100, 100, icon(n, col))

# ------------------------------------------------------------------ tree
def grow_tree(rng, x, y, ang, length, width, depth, out, gold=True):
    """Recursive organic tree. Collects branches, leaves and tips."""
    bend = rng.uniform(-0.18, 0.18)
    x2 = x + length * math.cos(ang)
    y2 = y - length * math.sin(ang)
    cx = (x + x2) / 2 + length * 0.18 * math.cos(ang + math.pi / 2) * bend * 4
    cy = (y + y2) / 2 - length * 0.18 * math.sin(ang + math.pi / 2) * bend * 4
    out["br"].append((x, y, cx, cy, x2, y2, width))
    if depth == 0:
        out["tips"].append((x2, y2))
        return
    n = 2 if depth > 1 else rng.choice([2, 3])
    spread = 0.42 + 0.08 * (5 - depth)
    for i in range(n):
        a = ang + spread * (i - (n - 1) / 2) * 1.2 + rng.uniform(-0.12, 0.12)
        grow_tree(rng, x2, y2, a, length * rng.uniform(0.68, 0.8), width * 0.66, depth - 1, out, gold)
    if depth <= 2:
        out["tips"].append((x2, y2))


def tree_svg(x, y, scale=1.0, seed=7, depth=6, trunk="url(#trunk)", fruits=18, leaf_op=0.9, fruit_r=11):
    rng = random.Random(seed)
    out = {"br": [], "tips": []}
    grow_tree(rng, x, y, math.pi / 2, 170 * scale, 30 * scale, depth, out)
    s = []
    # leaves first (behind branches tips slightly)
    leaves = []
    for (tx, ty) in out["tips"]:
        for _ in range(rng.randint(4, 7)):
            lx = tx + rng.uniform(-26, 26) * scale
            ly = ty + rng.uniform(-22, 18) * scale
            rx = rng.uniform(14, 24) * scale
            ry = rx * rng.uniform(0.42, 0.55)
            rot = rng.uniform(0, 180)
            col = rng.choice([K, C, LEAF3, C, K, "#5E8466"])
            leaves.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({rot:.0f} {lx:.1f} {ly:.1f})" fill="{col}" opacity="{leaf_op*rng.uniform(.7,1):.2f}"/>')
    for (x1, y1, cx, cy, x2, y2, w) in out["br"]:
        s.append(f'<path d="M{x1:.1f} {y1:.1f}Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" stroke="{trunk}" stroke-width="{max(w,1.2):.1f}" stroke-linecap="round" fill="none"/>')
    body = "".join(s) + "".join(leaves)
    tips = out["tips"][:]
    rng.shuffle(tips)
    fr = []
    for (tx, ty) in tips[:fruits]:
        r = fruit_r * scale * rng.uniform(.8, 1.15)
        fr.append(f'<circle cx="{tx:.1f}" cy="{ty+8*scale:.1f}" r="{r*2.4:.1f}" fill="url(#glowSoft)"/>'
                  f'<circle cx="{tx:.1f}" cy="{ty+8*scale:.1f}" r="{r:.1f}" fill="url(#fruit)"/>')
    return body + "".join(fr), out


def book_svg(cx, by, w=820, cover=D, edge=G, lines=True):
    h = w / 820
    L = []
    # cover slab
    L.append(f'<path d="M{cx} {by+96*h} C{cx-140*h} {by+56*h} {cx-300*h} {by+58*h} {cx-452*h} {by+92*h} L{cx-462*h} {by+108*h} C{cx-300*h} {by+76*h} {cx-140*h} {by+76*h} {cx} {by+118*h} C{cx+140*h} {by+76*h} {cx+300*h} {by+76*h} {cx+462*h} {by+108*h} L{cx+452*h} {by+92*h} C{cx+300*h} {by+58*h} {cx+140*h} {by+56*h} {cx} {by+96*h}Z" fill="{cover}" stroke="{edge}" stroke-width="2"/>')
    # page stack
    for k in range(5, 0, -1):
        o = k * 6 * h
        L.append(f'<path d="M{cx} {by+o} C{cx-110*h} {by-56*h+o} {cx-270*h} {by-66*h+o} {cx-430*h} {by-30*h+o} L{cx-440*h} {by+70*h+o} C{cx-290*h} {by+34*h+o} {cx-120*h} {by+40*h+o} {cx} {by+90*h+o} C{cx+120*h} {by+40*h+o} {cx+290*h} {by+34*h+o} {cx+440*h} {by+70*h+o} L{cx+430*h} {by-30*h+o} C{cx+270*h} {by-66*h+o} {cx+110*h} {by-56*h+o} {cx} {by+o}Z" fill="#E4DAC1" stroke="{edge}" stroke-opacity=".55" stroke-width="1.2"/>')
    # top pages
    L.append(f'<path d="M{cx} {by} C{cx-110*h} {by-56*h} {cx-270*h} {by-66*h} {cx-430*h} {by-30*h} L{cx-440*h} {by+70*h} C{cx-290*h} {by+34*h} {cx-120*h} {by+40*h} {cx} {by+90*h}Z" fill="url(#page)"/>')
    L.append(f'<path d="M{cx} {by} C{cx+110*h} {by-56*h} {cx+270*h} {by-66*h} {cx+430*h} {by-30*h} L{cx+440*h} {by+70*h} C{cx+290*h} {by+34*h} {cx+120*h} {by+40*h} {cx} {by+90*h}Z" fill="url(#page)"/>')
    L.append(f'<path d="M{cx} {by} L{cx} {by+90*h}" stroke="{edge}" stroke-opacity=".6" stroke-width="2"/>')
    if lines:
        for j in range(6):
            t = 14 + j * 11
            for sgn in (-1, 1):
                x0 = cx + sgn * 60 * h
                x1 = cx + sgn * 380 * h
                L.append(f'<path d="M{x0} {by+(t-6+ j*0.8)*h} Q{cx+sgn*220*h} {by+(t-38)*h} {x1} {by+(t-22-j*1.5)*h}" stroke="{K}" stroke-opacity=".18" stroke-width="2.2" fill="none"/>')
    return "".join(L)


def particles(rng, n, x0, y0, x1, y1, col=GL, rmax=3.2, op=.7):
    return "".join(f'<circle cx="{rng.uniform(x0,x1):.0f}" cy="{rng.uniform(y0,y1):.0f}" r="{rng.uniform(.8,rmax):.1f}" fill="{col}" opacity="{rng.uniform(.15,op):.2f}"/>' for _ in range(n))


def medallion(x, y, r, ic, ring=G, fill=D):
    return (f'<circle cx="{x}" cy="{y}" r="{r*1.9}" fill="url(#glowSoft)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{ring}" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y}" r="{r-8}" fill="none" stroke="{ring}" stroke-opacity=".45" stroke-width="1.4"/>'
            f'<g transform="translate({x-r*0.55} {y-r*0.55})">{icon(ic, GL, 6, r*1.1)}</g>')


# ------------------------------------------------------------------ COVER (full bleed 1920x1080)
rng = random.Random(3)
cx, by = 600, 830
tree, tout = tree_svg(cx, by + 4, 1.02, seed=11, depth=7, fruits=30)
cover = [f'<rect width="1920" height="1080" fill="url(#bgDark)"/>']
# subtle concentric arcs (knowledge rings)
for k in range(9):
    cover.append(f'<circle cx="{cx}" cy="{by}" r="{180+k*95}" fill="none" stroke="{G}" stroke-opacity="{.10-k*.009:.3f}" stroke-width="1.2"/>')
cover.append(f'<ellipse cx="{cx}" cy="{by-260}" rx="560" ry="430" fill="url(#glowSoft)"/>')
cover.append(particles(rng, 140, 80, 60, 1240, 900))
cover.append(f'<ellipse cx="{cx}" cy="{by+30}" rx="330" ry="60" fill="url(#glow)"/>')
cover.append(book_svg(cx, by, 860))
cover.append(tree)
# three emblem medallions on branch tips (research / institutional development / kindergarten)
cover.append(medallion(cx - 340, 300, 52, "search"))
cover.append(medallion(cx, 96, 56, "gear"))
cover.append(medallion(cx + 340, 300, 52, "child"))
cover.append(f'<path d="M{cx-340} 352 Q{cx-300} 440 {cx-230} 470" stroke="{G}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 7" fill="none"/>')
cover.append(f'<path d="M{cx+340} 352 Q{cx+300} 440 {cx+230} 470" stroke="{G}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 7" fill="none"/>')
cover.append(f'<path d="M{cx} 152 L{cx} 230" stroke="{G}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 7"/>')
save("cover", 1920, 1080, "".join(cover))

# ------------------------------------------------------------------ QUESTION (dark, row of thesis spines, one opens to light)
rng = random.Random(5)
q = [f'<rect width="1920" height="1080" fill="url(#bgDark)"/>', particles(rng, 120, 0, 0, 1920, 1080, rmax=2.4, op=.45)]
shelf_y = 905
q.append(f'<rect x="180" y="{shelf_y}" width="1560" height="10" rx="5" fill="{G}" opacity=".55"/>')
xs = 210
cols = [K, "#2C5A4B", C, "#355F50", K, "#5D7F62", "#2C5A4B", K]
spines = []
i = 0
while xs < 1700:
    w = rng.randint(34, 58)
    h = rng.randint(150, 230)
    if 880 < xs < 1040:
        xs = 1060
        continue
    col = cols[i % len(cols)]
    spines.append(f'<rect x="{xs}" y="{shelf_y-h}" width="{w}" height="{h}" rx="4" fill="{col}" opacity=".9"/>'
                  f'<rect x="{xs+6}" y="{shelf_y-h+18}" width="{w-12}" height="3" fill="{G}" opacity=".7"/>'
                  f'<rect x="{xs+6}" y="{shelf_y-26}" width="{w-12}" height="3" fill="{G}" opacity=".5"/>')
    xs += w + rng.randint(4, 10)
    i += 1
q += spines
q.append(f'<ellipse cx="960" cy="700" rx="420" ry="300" fill="url(#glow)" opacity=".9"/>')
for k in range(13):
    a = math.radians(30 + k * 10)
    q.append(f'<path d="M960 820 L{960+620*math.cos(a):.0f} {820-620*math.sin(a):.0f}" stroke="{GL}" stroke-opacity=".10" stroke-width="{14-abs(k-6)}" stroke-linecap="round"/>')
q.append(book_svg(960, 820, 420, lines=False))
t2, _ = tree_svg(960, 822, .5, seed=21, depth=5, fruits=8, fruit_r=12)
q.append(t2)
save("question", 1920, 1080, "".join(q))

# ------------------------------------------------------------------ SYSTEM TREE (slide 9)
rng = random.Random(9)
cx, gy = 960, 742
st = []
st.append(f'<ellipse cx="{cx}" cy="460" rx="460" ry="300" fill="url(#glowSoft)"/>')
st.append(f'<path d="M300 {gy} C700 {gy-14} 1220 {gy-14} 1620 {gy}" stroke="{G}" stroke-width="3" fill="none" opacity=".8"/>')
for (ex, ey, w) in [(600, 925, 14), (730, 975, 10), (1320, 925, 14), (1190, 980, 10), (870, 995, 8), (1050, 995, 8), (540, 860, 7), (1380, 860, 7)]:
    st.append(f'<path d="M{cx} {gy} C{cx+(ex-cx)*.2} {gy+90} {ex+(cx-ex)*.35} {ey-60} {ex} {ey}" stroke="{K}" stroke-opacity=".75" stroke-width="{w}" stroke-linecap="round" fill="none"/>')
tr, tout = tree_svg(cx, gy, .86, seed=31, depth=6, trunk="url(#trunkG)", fruits=16, leaf_op=.75)
st.append(tr)
st.append(f'<path d="M700 330 C560 430 520 700 640 880" stroke="{G}" stroke-width="3" stroke-dasharray="6 10" fill="none"/>')
st.append(f'<path d="M618 866 l20 16 4-26" stroke="{G}" stroke-width="3" fill="none" stroke-linecap="round"/>')
sx, sy = 1660, 330
st.append(f'<circle cx="{sx}" cy="{sy}" r="120" fill="url(#glow)"/>')
for k in range(12):
    a = math.radians(k * 30)
    st.append(f'<path d="M{sx+70*math.cos(a):.0f} {sy+70*math.sin(a):.0f} L{sx+96*math.cos(a):.0f} {sy+96*math.sin(a):.0f}" stroke="{G}" stroke-width="4" stroke-linecap="round"/>')
st.append(f'<circle cx="{sx}" cy="{sy}" r="54" fill="{G}"/>')
st.append(f'<path d="M1560 350 C1430 330 1330 320 1230 330" stroke="{G}" stroke-width="3" stroke-dasharray="6 10" fill="none"/>')
save("systree", 1920, 1080, "".join(st))

# ------------------------------------------------------------------ GAP (slide 5): two cliffs with a missing bridge
g = []
g.append(f'<path d="M0 640 C120 600 300 590 520 610 L600 640 L640 1080 L0 1080Z" fill="{K}"/>')
g.append(f'<path d="M0 640 C120 600 300 590 520 610 L600 640" stroke="{G}" stroke-width="4" fill="none"/>')
g.append(f'<path d="M1920 640 C1800 600 1620 590 1400 610 L1320 640 L1280 1080 L1920 1080Z" fill="{D}"/>')
g.append(f'<path d="M1920 640 C1800 600 1620 590 1400 610 L1320 640" stroke="{G}" stroke-width="4" fill="none"/>')
# bridge planks partially
for k in range(6):
    x = 610 + k * 46
    g.append(f'<rect x="{x}" y="{640+k*4}" width="34" height="14" rx="3" fill="{G}" opacity="{1-k*.13:.2f}"/>')
for k in range(6):
    x = 1276 - k * 46
    g.append(f'<rect x="{x}" y="{640+k*4}" width="34" height="14" rx="3" fill="{G}" opacity="{1-k*.13:.2f}"/>')
g.append(f'<path d="M600 610 Q960 760 1320 610" stroke="{G}" stroke-width="2.5" stroke-dasharray="8 12" fill="none" opacity=".8"/>')
# books on right cliff (knowledge) - Arabic RTL: knowledge on right
for k, (h, col) in enumerate([(120, C), (150, K), (100, G), (135, "#2C5A4B"), (160, C)]):
    x = 1460 + k * 50
    g.append(f'<rect x="{x}" y="{612-h}" width="42" height="{h}" rx="4" fill="{col}" stroke="{I}" stroke-opacity=".35"/>')
    g.append(f'<rect x="{x+6}" y="{612-h+16}" width="30" height="3" fill="{I}" opacity=".6"/>')
# kindergarten building on left cliff (needs)
g.append(f'<g transform="translate(150 430)"><path d="M0 180V70L120 0l120 70v110z" fill="{I}" stroke="{G}" stroke-width="4"/>'
         f'<rect x="96" y="110" width="48" height="70" rx="6" fill="{C}"/><circle cx="120" cy="58" r="22" fill="{G}"/>'
         f'<rect x="26" y="96" width="44" height="40" rx="6" fill="{K}" opacity=".6"/><rect x="170" y="96" width="44" height="40" rx="6" fill="{K}" opacity=".6"/></g>')
# question marks / needs bubbles
for (x, y) in [(430, 380), (480, 300), (360, 320)]:
    g.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{I}" stroke="{G}" stroke-width="3"/><text x="{x}" y="{y+10}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="28" fill="{D}">؟</text>')
save("gap", 1920, 1080, "".join(g))

# ------------------------------------------------------------------ Mini tree for idea / cycle slides
mt, _ = tree_svg(300, 560, .78, seed=4, depth=5, fruits=10, trunk="url(#trunkG)")
save("minitree", 600, 600, book_svg(300, 560, 420, lines=False) + mt)

mt2, _ = tree_svg(300, 560, .78, seed=12, depth=5, fruits=12)
save("minitree_gold", 600, 600, f'<ellipse cx="300" cy="300" rx="280" ry="260" fill="url(#glowSoft)"/>' + book_svg(300, 560, 420, lines=False) + mt2)

# seed / sprout / sapling / tree growth stages for story
def sprout(stage):
    s = [f'<ellipse cx="100" cy="182" rx="80" ry="12" fill="{G}" opacity=".35"/>']
    if stage == 0:
        s.append(f'<ellipse cx="100" cy="168" rx="20" ry="14" fill="{G}"/>')
    elif stage == 1:
        s.append(f'<path d="M100 178V128" stroke="{K}" stroke-width="7" stroke-linecap="round"/><path d="M100 140c-30 0-40-18-40-34 26 0 40 14 40 34zM100 132c0-26 14-40 40-40 0 22-14 40-40 40z" fill="{C}"/>')
    elif stage == 2:
        s.append(f'<path d="M100 178V92" stroke="{K}" stroke-width="9" stroke-linecap="round"/><path d="M100 120l-34-22M100 104l30-24" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
                 f'<circle cx="62" cy="92" r="22" fill="{C}"/><circle cx="134" cy="76" r="24" fill="{K}"/><circle cx="100" cy="66" r="26" fill="{C}"/>')
    else:
        t, _ = tree_svg(100, 180, .38, seed=8, depth=4, fruits=6, trunk="url(#trunkG)", fruit_r=14)
        s.append(t)
    return "".join(s)

for k in range(4):
    save(f"stage{k}", 200, 200, sprout(k))

# ------------------------------------------------------------------ Thesis book (3D)
def book3d(title_lines, sub, w=420, h=560, col=D, label=None):
    s = []
    s.append(f'<g filter="url(#shadow)">')
    s.append(f'<path d="M60 40 L{60+w} 40 L{60+w} {40+h} L60 {40+h}Z" fill="{col}"/>')
    s.append(f'<path d="M{60+w} 40 l26 18 v{h} l-26 -18z" fill="#E8DFC8"/>')
    s.append(f'<path d="M60 {40+h} l26 18 h{w} l-26 -18z" fill="#D9CFB4"/>')
    s.append('</g>')
    s.append(f'<rect x="60" y="40" width="22" height="{h}" fill="#000" opacity=".18"/>')
    s.append(f'<rect x="{100}" y="80" width="{w-80}" height="{h-80}" fill="none" stroke="{G}" stroke-width="2"/>')
    s.append(f'<rect x="{108}" y="88" width="{w-96}" height="{h-96}" fill="none" stroke="{G}" stroke-opacity=".45" stroke-width="1"/>')
    y = 200
    for ln in title_lines:
        s.append(f'<text x="{60+w/2+10}" y="{y}" text-anchor="middle" direction="rtl" font-family="{FONT}" font-weight="700" font-size="30" fill="{I}">{ln}</text>')
        y += 46
    s.append(f'<path d="M{60+w/2-50} {y+4} h120" stroke="{G}" stroke-width="2"/>')
    s.append(f'<text x="{60+w/2+10}" y="{y+52}" text-anchor="middle" direction="rtl" font-family="{FONT}" font-size="21" fill="{GL}">{sub}</text>')
    s.append(f'<g transform="translate({60+w/2-30} {40+h-130})">{icon("scale", G, 5, 80)}</g>')
    return "".join(s)

save("thesis", 560, 680, book3d(["أسس المنهجية الفكرية", "المستنبطة من المحكمات", "الشرعية وتطبيقاتها", "التربوية"], "رسالة دكتوراه · جامعة أم القرى"))

# ------------------------------------------------------------------ Product mockups (slide 15)
def box3d(title, sub, col, accent, w=300, h=230, d=90, ic="bulb"):
    """Training kit box (isometric-ish)."""
    s = [f'<g filter="url(#shadow)">',
         f'<path d="M40 {80+d*.5} L{40+w} {80+d*.5} L{40+w} {80+d*.5+h} L40 {80+d*.5+h}Z" fill="{col}"/>',
         f'<path d="M40 {80+d*.5} L{40+d*.6} 80 L{40+w+d*.6} 80 L{40+w} {80+d*.5}Z" fill="{accent}"/>',
         f'<path d="M{40+w} {80+d*.5} L{40+w+d*.6} 80 L{40+w+d*.6} {80+h} L{40+w} {80+d*.5+h}Z" fill="#0F2E26"/>', '</g>',
         f'<path d="M{40+w*.42} {80+d*.5} v{h}" stroke="{G}" stroke-width="10" opacity=".9"/>',
         f'<path d="M{40+w*.42+d*.6} 80 L{40+w*.42} {80+d*.5}" stroke="{G}" stroke-width="10" opacity=".7"/>',
         f'<rect x="{40+w*.5}" y="{80+d*.5+26}" width="{w*.44}" height="{h-52}" rx="8" fill="{I}" opacity=".96"/>',
         f'<g transform="translate({40+w*.62} {80+d*.5+40})">{icon(ic, D, 6, 60)}</g>',
         f'<text x="{40+w*.72}" y="{80+d*.5+128}" text-anchor="middle" direction="rtl" font-family="{FONT}" font-weight="700" font-size="17" fill="{D}">{title[0]}</text>',
         f'<text x="{40+w*.72}" y="{80+d*.5+150}" text-anchor="middle" direction="rtl" font-family="{FONT}" font-weight="700" font-size="17" fill="{D}">{title[1]}</text>',
         f'<text x="{40+w*.72}" y="{80+d*.5+174}" text-anchor="middle" direction="rtl" font-family="{FONT}" font-size="13" fill="{K}">{sub}</text>']
    return "".join(s)

def guide3d(title, sub, col, ic, w=230, h=310):
    s = [f'<g filter="url(#shadow)">',
         f'<path d="M70 50 L{70+w} 50 L{70+w} {50+h} L70 {50+h}Z" fill="{col}"/>',
         f'<path d="M{70+w} 50 l18 14 v{h} l-18 -14z" fill="#EDE5D0"/>',
         f'<path d="M70 {50+h} l18 14 h{w} l-18 -14z" fill="#DDD3B8"/></g>',
         f'<rect x="70" y="50" width="16" height="{h}" fill="#000" opacity=".16"/>',
         f'<rect x="100" y="78" width="{w-56}" height="{h-56}" fill="none" stroke="{G}" stroke-width="1.6"/>',
         f'<g transform="translate({70+w/2-30} 110)">{icon(ic, GL, 5.5, 64)}</g>',
         f'<text x="{78+w/2}" y="228" text-anchor="middle" direction="rtl" font-family="{FONT}" font-weight="700" font-size="22" fill="{I}">{title}</text>',
         f'<text x="{78+w/2}" y="258" text-anchor="middle" direction="rtl" font-family="{FONT}" font-size="15" fill="{GL}">{sub}</text>']
    return "".join(s)

def cards3d():
    s = []
    for k, (rot, col) in enumerate([(-16, C), (-6, K), (5, G), (15, D)]):
        s.append(f'<g transform="rotate({rot} 200 330)" filter="url(#shadowS)"><rect x="120" y="70" width="170" height="240" rx="16" fill="{I}" stroke="{col}" stroke-width="6"/>'
                 f'<rect x="136" y="86" width="138" height="96" rx="10" fill="{col}" opacity=".9"/>'
                 f'<g transform="translate(176 104)">{icon(["seed","search","scale","bulb"][k], I, 7, 60)}</g>'
                 f'<rect x="140" y="200" width="130" height="10" rx="5" fill="{col}" opacity=".5"/><rect x="152" y="222" width="106" height="8" rx="4" fill="{col}" opacity=".3"/><rect x="152" y="242" width="80" height="8" rx="4" fill="{col}" opacity=".3"/></g>')
    return "".join(s)

def clipboard3d():
    s = [f'<g filter="url(#shadow)"><rect x="90" y="60" width="230" height="300" rx="16" fill="{K}"/><rect x="108" y="84" width="194" height="258" rx="8" fill="{I}"/></g>',
         f'<rect x="160" y="44" width="90" height="34" rx="10" fill="{G}"/>',
         f'<text x="205" y="124" text-anchor="middle" direction="rtl" font-family="{FONT}" font-weight="700" font-size="17" fill="{D}">بطاقة ملاحظة</text>',
         f'<text x="205" y="140" text-anchor="middle" direction="rtl" font-family="{FONT}" font-size="14" fill="{K}">سلوكيات التفكير</text>']
    for k in range(5):
        y = 160 + k * 36
        s.append(f'<rect x="126" y="{y}" width="110" height="9" rx="4" fill="{C}" opacity=".55"/>')
        for j in range(3):
            fill = G if (j + k) % 3 == 0 else "none"
            s.append(f'<circle cx="{256+j*18}" cy="{y+4}" r="6" fill="{fill}" stroke="{G}" stroke-width="2"/>')
    return "".join(s)

save("p_kit", 440, 420, box3d(("كيف نبني","طفلًا مفكرًا؟"), "حقيبة تدريبية", D, K, ic="bulb"))
save("p_guide_old", 400, 420, guide3d("دليل إجرائي", "أسس المنهجية الفكرية", "#2C5A4B", "doc"))
save("p_guide_new", 400, 420, guide3d("دليل «مِيزان»", "للمعلمة في الروضة", K, "scale"))
save("p_family", 400, 420, guide3d("دليل الأسرة", "شريكة في بناء التفكير", C, "home"))
save("p_cards", 420, 400, cards3d())
save("p_tool", 420, 400, clipboard3d())

# ------------------------------------------------------------------ cycle (sustainability) ring
cyc = [f'<circle cx="400" cy="400" r="300" fill="none" stroke="{C}" stroke-opacity=".35" stroke-width="60"/>',
       f'<circle cx="400" cy="400" r="300" fill="none" stroke="{G}" stroke-width="3" stroke-dasharray="10 14"/>']
for k in range(6):
    a = math.radians(-90 + k * 60 + 30)
    x, y = 400 + 300 * math.cos(a), 400 + 300 * math.sin(a)
    rot = math.degrees(a) + 90
    cyc.append(f'<path d="M-14 -12 L10 0 L-14 12" transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})" fill="none" stroke="{G}" stroke-width="5" stroke-linecap="round"/>')
mt3, _ = tree_svg(400, 520, .62, seed=12, depth=5, fruits=10)
cyc.append(book_svg(400, 520, 330, lines=False) + mt3)
save("cycle", 800, 800, "".join(cyc))

# ------------------------------------------------------------------ closing (dark, large tree right side & seeds)
rng = random.Random(17)
cl = [f'<rect width="1920" height="1080" fill="url(#bgDark)"/>', particles(rng, 160, 0, 0, 1920, 1080, rmax=2.6, op=.5)]
for k in range(7):
    cl.append(f'<circle cx="420" cy="900" r="{200+k*110}" fill="none" stroke="{G}" stroke-opacity="{.09-k*.011:.3f}" stroke-width="1.2"/>')
cl.append(f'<ellipse cx="420" cy="560" rx="440" ry="380" fill="url(#glowSoft)"/>')
cl.append(f'<ellipse cx="420" cy="930" rx="260" ry="50" fill="url(#glow)"/>')
cl.append(book_svg(420, 900, 640))
t5, _ = tree_svg(420, 904, .95, seed=19, depth=6, fruits=26, fruit_r=12)
cl.append(t5)
save("closing", 1920, 1080, "".join(cl))

# ------------------------------------------------------------------ light background ornament (ivory slides)
orn = []
for k in range(7):
    orn.append(f'<circle cx="1920" cy="0" r="{160+k*90}" fill="none" stroke="{G}" stroke-opacity="{.16-k*.02:.3f}" stroke-width="1.4"/>')
save("orn_tr", 1920, 1080, "".join(orn))
orn = []
for k in range(7):
    orn.append(f'<circle cx="0" cy="1080" r="{160+k*90}" fill="none" stroke="{G}" stroke-opacity="{.16-k*.02:.3f}" stroke-width="1.4"/>')
save("orn_bl", 1920, 1080, "".join(orn))

# leaf branch ornament for headers
lb = [f'<path d="M10 40 C80 30 160 34 290 40" stroke="{G}" stroke-width="3" fill="none" stroke-linecap="round"/>']
rng = random.Random(2)
for k in range(7):
    x = 40 + k * 36
    up = k % 2 == 0
    lb.append(f'<ellipse cx="{x}" cy="{40 + (-12 if up else 12)}" rx="14" ry="6" transform="rotate({-30 if up else 30} {x} {40 + (-12 if up else 12)})" fill="{[K,C,G][k%3]}"/>')
lb.append(f'<circle cx="292" cy="40" r="8" fill="url(#fruit)"/>')
save("branch", 310, 80, "".join(lb))
print("assets written to", OUT)
