#!/usr/bin/env python3
"""Generate the animated profile header and research dashboard SVGs.

Self-contained SVG: no scripts, no external fonts or images, so it renders
inside a GitHub README <img>. Colors follow mehrdadshoeibi.me.
Every number comes from the CV (Nov 2026).
"""
import math, random, sys, pathlib
from string import Template
from html import escape as esc

MONO = "'IBM Plex Mono',ui-monospace,SFMono-Regular,'SF Mono',Menlo,'Cascadia Mono',Consolas,'Liberation Mono',monospace"
SERIF = "Newsreader,'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif"

PAL = {
    # values read from the :root variables of mehrdadshoeibi.me
    'dark': dict(bg0='#060b09', bg1='#0a1210', bg2='#0f1a16', ink='#ece6d8', ink2='#b9bdb3', ink3='#8a918a',
                 acc='#6fe4df', accdim='#2e7f7c', lav='#b6a6ee', lavdim='#5e4fa0',
                 rule='#ece6d8', ro=0.14, ro2=0.26, onacc='#060b09', glow=0.42, hl=0.13),
    # paper variant for GitHub light theme: same hues, inverted values
    'light': dict(bg0='#f1ecdf', bg1='#f8f5ec', bg2='#ebe5d6', ink='#0a1210', ink2='#39443e', ink3='#69736c',
                  acc='#17706c', accdim='#7db9b5', lav='#5e4fa0', lavdim='#ab9fda',
                  rule='#060b09', ro=0.16, ro2=0.30, onacc='#f8f5ec', glow=0.22, hl=0.11),
}

CSS = Template('''
text{font-family:$mono}
.sf{font-family:$serif}
.pn{animation:up .8s cubic-bezier(.2,.7,.2,1) backwards}
@keyframes up{from{opacity:0;transform:translateY(8px)}}
.fd{animation:fade .7s ease backwards}
@keyframes fade{from{opacity:0}}
.bar{transform-box:fill-box;transform-origin:left center;animation:grow 1.2s cubic-bezier(.2,.7,.2,1) backwards}
.barn{transform-box:fill-box;transform-origin:right center;animation:grow 1.2s cubic-bezier(.2,.7,.2,1) backwards}
@keyframes grow{from{transform:scaleX(0)}}
.col{transform-box:fill-box;transform-origin:center bottom;animation:growy 1s cubic-bezier(.2,.7,.2,1) backwards}
@keyframes growy{from{transform:scaleY(0)}}
.arc{animation:arc 1.4s cubic-bezier(.2,.7,.2,1) backwards}
@keyframes arc{from{stroke-dashoffset:var(--len)}}
.od{animation:od 1.7s cubic-bezier(.2,.7,.2,1) .5s backwards}
@keyframes od{from{transform:translateY(0)}}
.cov{transform-box:fill-box;transform-origin:right center;transform:scaleX(0);animation:cov 2.2s backwards}
@keyframes cov{from{transform:scaleX(1)}}
.tc{animation:tc 2.2s backwards}
@keyframes tc{from{transform:translateX(var(--tw))}}
.cur{animation:blink 1.1s steps(1) infinite}
@keyframes blink{0%{opacity:1}50%{opacity:0}100%{opacity:1}}
.lit{opacity:0;animation:act 20s linear infinite backwards}
@keyframes act{0%{opacity:0}.8%{opacity:1}11.7%{opacity:1}12.5%{opacity:0}100%{opacity:0}}
.stp{opacity:0;animation:stp 10s linear infinite backwards}
@keyframes stp{0%{opacity:0}1.5%{opacity:1}18.5%{opacity:1}20%{opacity:0}100%{opacity:0}}
.ring{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring 4s ease-out infinite}
@keyframes ring{0%{transform:scale(.5);opacity:.8}100%{transform:scale(2.5);opacity:0}}
.tw{animation:tw 5s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.12}50%{opacity:.8}}
.flow{stroke-dasharray:2 6;animation:flow 1.4s linear infinite}
@keyframes flow{to{stroke-dashoffset:-16}}
.draw{stroke-dasharray:1;animation:draw 2.2s cubic-bezier(.2,.7,.2,1) .2s backwards}
@keyframes draw{from{stroke-dashoffset:1}}
.mo{opacity:0;animation:on 1ms linear .9s forwards}
@keyframes on{to{opacity:1}}
.dot{transform-box:fill-box;transform-origin:center;animation:dot 2s ease-in-out infinite}
@keyframes dot{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.65)}}
.shim{animation:shim 2.8s cubic-bezier(.4,0,.6,1) infinite}
@keyframes shim{from{transform:translateX(-80px)}to{transform:translateX(300px)}}
.scan{animation:scan 10s linear infinite}
@keyframes scan{from{transform:translateX(0)}to{transform:translateX(${scanw}px)}}
.r1{animation:r1 12s infinite}
.r2{opacity:0;animation:r2 12s infinite}
.r3{opacity:0;animation:r3 12s infinite}
@keyframes r1{0%,30%{opacity:1}33.3%,96.7%{opacity:0}100%{opacity:1}}
@keyframes r2{0%,30%{opacity:0}33.3%,63.3%{opacity:1}66.6%,100%{opacity:0}}
@keyframes r3{0%,63.3%{opacity:0}66.6%,96.7%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.mo{display:none}}
''')


class B:
    """Small SVG builder bound to one palette."""

    def __init__(self, theme):
        self.p = PAL[theme]
        self.theme = theme
        self.o = []

    def add(self, s):
        self.o.append(s)

    # monospace text on a fixed grid: textLength pins the width in any fallback font
    def t(self, x, y, s, size=10, fill=None, anchor='start', track=0.0, weight=400, cls='', op=1, style=''):
        fill = fill or self.p['ink2']
        n = len(s)
        tl = n * 0.6 * size + n * track
        a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
        c = f' class="{cls}"' if cls else ''
        w = f' font-weight="{weight}"' if weight != 400 else ''
        o = f' opacity="{op}"' if op != 1 else ''
        st = f' style="{style}"' if style else ''
        fit = f' textLength="{tl:.1f}" lengthAdjust="spacing"' if n > 1 else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{w}{c}{o}{st}{fit}>{esc(s)}</text>')
        return tl

    def rule(self, x1, y1, x2, y2, o=None, w=1):
        o = self.p['ro'] if o is None else o
        self.add(f'<path d="M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}" stroke="{self.p["rule"]}" stroke-opacity="{o}" stroke-width="{w}"/>')

    def check(self, x, y, color, s=1.0):
        self.add(f'<path d="M{x:.1f},{y:.1f}l{2.6*s:.1f},{2.8*s:.1f}l{5.2*s:.1f},-6.2" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')

    def panel_open(self, x, y, w, h, num, title, meta='', delay=0.0):
        p = self.p
        self.add(f'<g class="pn" style="animation-delay:{delay}s">')
        self.add(f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="3" fill="{p["bg1"]}" stroke="{p["rule"]}" stroke-opacity="{p["ro"]}"/>')
        # corner ticks
        for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
            self.add(f'<path d="M{cx+dx*.5},{cy+dy*9}V{cy+dy*.5}H{cx+dx*9}" fill="none" stroke="{p["acc"]}" stroke-opacity=".7"/>')
        self.rule(x + 1, y + 30.5, x + w - 1, y + 30.5)
        self.add(f'<rect x="{x+12}" y="{y+9}" width="22" height="13" rx="2" fill="{p["acc"]}"/>')
        self.t(x + 23, y + 19, num, 9, p['onacc'], 'middle', weight=700)
        self.t(x + 43, y + 19.5, title, 10, p['ink'], track=1.3, weight=600)
        if meta:
            self.t(x + w - 13, y + 19.5, meta, 9, p['ink3'], 'end')

    def panel_close(self):
        self.add('</g>')

    def typed(self, x, y, s, size, fill, bg, delay, weight=400, cursor=None, cur_h=None):
        """Text revealed character by character, with a block cursor."""
        n = len(s)
        w = self.t(x, y, s, size, fill, weight=weight)
        h = cur_h or size * 1.15
        top = y - size * 0.88
        self.add(f'<rect class="cov" style="animation-delay:{delay}s;animation-timing-function:steps({n},end)" x="{x-1:.1f}" y="{top-2:.1f}" width="{w+3:.1f}" height="{h+5:.1f}" fill="{bg}"/>')
        cw = size * 0.52
        self.add(f'<g class="tc" style="--tw:{-w:.1f}px;animation-delay:{delay}s;animation-timing-function:steps({n},end)">'
                 f'<rect class="cur" x="{x+w+3:.1f}" y="{top:.1f}" width="{cw:.1f}" height="{h:.1f}" fill="{cursor or self.p["acc"]}"/></g>')
        return w

    def defs(self):
        p = self.p
        g = p['glow']
        return (f'<defs>'
                f'<radialGradient id="gA"><stop offset="0" stop-color="{p["acc"]}" stop-opacity="{g}"/><stop offset="1" stop-color="{p["acc"]}" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="gL"><stop offset="0" stop-color="{p["lav"]}" stop-opacity="{g}"/><stop offset="1" stop-color="{p["lav"]}" stop-opacity="0"/></radialGradient>'
                f'</defs>')

    def svg(self, w, h, title, desc, scanw=0):
        css = CSS.substitute(mono=MONO, serif=SERIF, scanw=scanw)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
                f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
                f'<style>{css}</style>{self.defs()}' + ''.join(self.o) + '</svg>')


# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
def build_header(theme):
    b = B(theme)
    p = b.p
    W, H = 880, 168
    b.add(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="3" fill="{p["bg0"]}" stroke="{p["rule"]}" stroke-opacity="{p["ro"]}"/>')
    b.add(f'<circle cx="640" cy="78" r="120" fill="url(#gA)" opacity=".55"/>')
    b.add(f'<circle cx="800" cy="84" r="95" fill="url(#gL)" opacity=".6"/>')
    for cx, cy, dx, dy in ((0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)):
        b.add(f'<path d="M{cx+dx*.5},{cy+dy*11}V{cy+dy*.5}H{cx+dx*11}" fill="none" stroke="{p["acc"]}" stroke-opacity=".8"/>')

    b.add('<g class="fd" style="animation-delay:.1s">')
    b.t(30, 40, 'MACHINE LEARNING × BIOMEDICAL DATA SCIENCE', 10, p['acc'], track=1.45)
    b.add('</g>')

    # >>> name, typed like a Python REPL
    b.t(30, 88, '>>>', 30, p['ink3'], weight=400)
    b.typed(98, 88, 'Mehrdad Shoeibi', 30, p['ink'], p['bg0'], 0.5, weight=500, cur_h=31)

    # rotating research lines (serif, like the site)
    b.add('<g class="fd" style="animation-delay:2.9s">')
    lines = ['Reliable machine learning for biomedical data science',
             'Weak supervision · Distribution shift · Robust representations',
             'Foundation models for gene regulation and single-cell data']
    for i, s in enumerate(lines):
        b.add(f'<text class="sf r{i+1}" x="30" y="126" font-size="18" fill="{p["ink2"]}">{esc(s)}</text>')
    b.add('</g>')
    b.t(30, 150, 'mehrdadshoeibi.me', 9, p['ink3'], track=1.0)

    # right: sequence -> representation -> discovery (echo of the site hero art)
    x0, cy, A, lam, L = 548, 80, 20, 76, 156
    def strand(sign, phase=0.0):
        pts = []
        for i in range(0, L + 1, 3):
            y = cy + sign * A * math.sin(2 * math.pi * i / lam + phase)
            pts.append(f'{x0+i:.1f},{y:.1f}')
        return 'M' + 'L'.join(pts)
    s1, s2 = strand(1), strand(-1)
    for i in range(6, L, 9):
        y1 = cy + A * math.sin(2 * math.pi * i / lam)
        y2 = cy - A * math.sin(2 * math.pi * i / lam)
        if abs(y1 - y2) > 7:
            b.add(f'<path d="M{x0+i},{y1:.1f}V{y2:.1f}" stroke="{p["ink3"]}" stroke-opacity=".38" stroke-width="1"/>')
    b.add(f'<path class="draw" pathLength="1" d="{s1}" fill="none" stroke="{p["acc"]}" stroke-width="1.6" stroke-linecap="round"/>')
    b.add(f'<path class="draw" pathLength="1" d="{s2}" fill="none" stroke="{p["lav"]}" stroke-width="1.6" stroke-linecap="round" style="animation-delay:.5s"/>')
    b.add('<g class="mo">')
    b.add(f'<circle r="2.4" fill="{p["acc"]}"><animateMotion dur="3.2s" repeatCount="indefinite" path="{s1}"/></circle>')
    b.add(f'<circle r="2.4" fill="{p["lav"]}"><animateMotion dur="3.2s" begin="-1.6s" repeatCount="indefinite" path="{s2}"/></circle>')
    b.add('</g>')
    # arrow into network
    b.add(f'<path d="M712,{cy}H732" stroke="{p["ink3"]}" stroke-opacity=".7" stroke-dasharray="2 3"/>')
    b.add(f'<path d="M729,{cy-3}l4,3l-4,3" fill="none" stroke="{p["ink3"]}" stroke-opacity=".8"/>')
    nodes = [(752, 62, 3.2, 'a'), (770, 92, 2.6, 'l'), (786, 56, 2.4, 'a'), (798, 82, 4.0, 'a'), (814, 104, 2.4, 'l'),
             (822, 60, 2.8, 'l'), (838, 84, 3.0, 'a'), (776, 114, 2.0, 'a'), (806, 40, 2.0, 'l'), (848, 110, 2.0, 'a'), (760, 38, 1.8, 'l')]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (5, 6), (4, 6), (1, 7), (2, 8), (5, 8), (6, 9), (0, 10), (4, 7), (3, 6)]
    for a, c in links:
        b.add(f'<path d="M{nodes[a][0]},{nodes[a][1]}L{nodes[c][0]},{nodes[c][1]}" stroke="{p["ink2"]}" stroke-opacity=".3"/>')
    for i, (x, y, r, k) in enumerate(nodes):
        col = p['acc'] if k == 'a' else p['lav']
        b.add(f'<circle cx="{x}" cy="{y}" r="{r*3.2:.1f}" fill="url(#g{"A" if k=="a" else "L"})"/>')
        b.add(f'<circle class="tw" style="animation-delay:{-(i*0.61)%5:.2f}s;animation-duration:{3.6+(i%4)*0.7:.1f}s" cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
        b.add(f'<circle cx="{x}" cy="{y}" r="{r*0.45:.1f}" fill="{p["ink"]}" opacity=".9"/>')
    b.t(700, 146, 'SEQUENCE → REPRESENTATION → DISCOVERY', 8, p['ink3'], 'middle', track=1.2)
    return b.svg(W, H, 'Mehrdad Shoeibi. Reliable machine learning for biomedical data science.',
                 'Header: name typed at a Python prompt, with rotating research lines and a sequence to representation to discovery illustration.')


# ----------------------------------------------------------------------------
# DASHBOARD
# ----------------------------------------------------------------------------
def build_dashboard(theme):
    b = B(theme)
    p = b.p
    W = 880
    G = 12
    hA, hB, hC = 400, 300, 250
    yA, yB, yC = 0, hA + G, hA + G + hB + G
    H = yC + hC
    ACC, LAV = p['acc'], p['lav']

    # ---------------- 01 RESEARCH MAP ----------------
    x, y, w, h = 0, yA, 566, hA
    b.panel_open(x, y, w, h, '01', 'RESEARCH MAP', 'topics → selected papers', 0.05)
    b.add(f'<rect x="{x+176.5}" y="{y+38.5}" width="{w-176-9}" height="314" rx="2" fill="{p["bg0"]}" stroke="{p["rule"]}" stroke-opacity="{p["ro"]}"/>')
    b.t(x + 14, y + 52, 'research/', 9.5, p['ink3'])
    b.t(x + 166, y + 52, '8', 9.5, p['ink3'], 'end')
    topics = ['weak-supervision', 'distribution-shift', 'supervision-drift', 'foundation-models',
              'single-cell', 'perturbation-screens', 'pre-registration', 'healthcare-ai']
    papers = {  # id: (x, y, color, label, sublabel)
        'A': (300, 100, 'a', 'arXiv:2604.05002', 'supervision drift'),
        'B': (408, 196, 'a', 'arXiv:2608.26170', 'FM evaluation'),
        'C': (300, 292, 'a', 'arXiv:2608.00152', 'response magnitude'),
        'D': (478, 88, 'l', 'Front. Bioinform. 2026', 'BIOGEN'),
        'E': (478, 304, 'l', 'AMCIS 2024', 'wound-image review'),
    }
    links = {0: 'A', 1: 'ABC', 2: 'A', 3: 'B', 4: 'BC', 5: 'ABC', 6: 'B', 7: 'DE'}
    ry = [y + 76 + 31 * i for i in range(8)]

    def edge(i, k):
        px, py = papers[k][0] + x, papers[k][1] + y
        sx, sy = x + 168, ry[i]
        dx = (px - sx) * 0.5
        return f'M{sx},{sy}C{sx+dx:.1f},{sy} {px-dx*.8:.1f},{py} {px},{py}'

    # ambient constellation
    rnd = random.Random(7)
    dots = []
    while len(dots) < 54:
        dx_, dy_ = rnd.uniform(188, 548), rnd.uniform(48, 344)
        if all(math.hypot(dx_ - q[0], dy_ - q[1]) > 16 for q in papers.values()) and all(math.hypot(dx_ - d[0], dy_ - d[1]) > 12 for d in dots):
            dots.append((dx_, dy_, rnd.uniform(0.7, 1.5), rnd.random()))
    for i, d in enumerate(dots):
        near = sorted(dots, key=lambda q: math.hypot(q[0] - d[0], q[1] - d[1]))[1:3]
        for q in near[: 1 + (i % 2)]:
            b.add(f'<path d="M{x+d[0]:.1f},{y+d[1]:.1f}L{x+q[0]:.1f},{y+q[1]:.1f}" stroke="{p["ink3"]}" stroke-opacity=".13" stroke-width=".7"/>')
    for i, d in enumerate(dots):
        col = LAV if d[3] > .72 else (ACC if d[3] > .3 else p['ink2'])
        b.add(f'<circle class="tw" style="animation-delay:{-d[3]*5:.2f}s;animation-duration:{3.5+d[3]*4:.1f}s" cx="{x+d[0]:.1f}" cy="{y+d[1]:.1f}" r="{d[2]:.1f}" fill="{col}" opacity=".3"/>')

    # base edges (dim)
    for i, ks in links.items():
        for k in ks:
            b.add(f'<path d="{edge(i,k)}" fill="none" stroke="{p["ink3"]}" stroke-opacity=".22" stroke-width=".9"/>')
    # paper-to-paper relation and satellites
    b.add(f'<path d="M{x+300},{y+292}Q{x+372},{y+262} {x+408},{y+196}" fill="none" stroke="{p["accdim"]}" stroke-opacity=".7" stroke-dasharray="2 4"/>')
    sats = [(366, 128, 'Cas13d', 'A'), (366, 262, 'CRISPRi', 'C'), (486, 166, 'Geneformer', 'B'), (500, 197, 'scGPT', 'B'), (486, 228, 'UCE', 'B')]
    for sx, sy, lab, k in sats:
        px, py = papers[k][0], papers[k][1]
        b.add(f'<path d="M{x+px},{y+py}L{x+sx},{y+sy}" stroke="{p["ink3"]}" stroke-opacity=".45" stroke-width=".8"/>')
        b.add(f'<circle cx="{x+sx}" cy="{y+sy}" r="2.6" fill="{p["bg0"]}" stroke="{p["ink2"]}" stroke-width="1"/>')
        b.t(x + sx + 7, y + sy + 3, lab, 8.5, p['ink3'])

    # topic list (base)
    for i, s in enumerate(topics):
        b.add(f'<rect x="{x+16}" y="{ry[i]-2.5}" width="5" height="5" fill="{p["ink3"]}" opacity=".7"/>')
        b.t(x + 29, ry[i] + 3.5, s, 10, p['ink2'])

    # paper nodes
    for n_, (k, (px, py, c, lab, sub)) in enumerate(papers.items()):
        col = ACC if c == 'a' else LAV
        gx, gy = x + px, y + py
        b.add(f'<circle cx="{gx}" cy="{gy}" r="26" fill="url(#g{"A" if c=="a" else "L"})"/>')
        b.add(f'<circle class="ring" style="animation-delay:{n_*0.8}s" cx="{gx}" cy="{gy}" r="6" fill="none" stroke="{col}" stroke-width="1"/>')
        b.add(f'<circle cx="{gx}" cy="{gy}" r="5.5" fill="{col}"/>')
        b.add(f'<circle cx="{gx}" cy="{gy}" r="2.2" fill="{p["bg0"]}"/>')
        b.t(gx, gy - 14, lab, 9, p['ink'], 'middle', weight=500)
        b.t(gx, gy + 22, sub, 8.5, p['ink3'], 'middle')

    # lit overlays, one per topic, cycling every 2.5 s
    for i, s in enumerate(topics):
        b.add(f'<g class="lit" style="animation-delay:{i*2.5}s">')
        b.add(f'<rect x="{x+8}" y="{ry[i]-11}" width="162" height="22" rx="2" fill="{ACC}" opacity="{p["hl"]+.03}"/>')
        b.add(f'<rect x="{x+8}" y="{ry[i]-11}" width="2" height="22" fill="{ACC}"/>')
        b.add(f'<rect x="{x+16}" y="{ry[i]-2.5}" width="5" height="5" fill="{ACC}"/>')
        b.t(x + 29, ry[i] + 3.5, s, 10, p['ink'], weight=600)
        for k in links[i]:
            px, py, c = papers[k][0] + x, papers[k][1] + y, papers[k][2]
            col = ACC if c == 'a' else LAV
            d = edge(i, k)
            b.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.3" stroke-opacity=".9"/>')
            b.add(f'<circle cx="{px}" cy="{py}" r="11" fill="none" stroke="{col}" stroke-width="1.2"/>')
            for beg in (0, -0.7):
                b.add(f'<circle r="2.3" fill="{p["ink"]}"><animateMotion dur="1.4s" begin="{beg}s" repeatCount="indefinite" path="{d}"/></circle>')
        b.add('</g>')

    # terminal line
    b.rule(x + 9, y + 361.5, x + w - 9, y + 361.5)
    b.t(x + 14, y + 382, '>', 10, ACC, weight=700)
    b.typed(x + 28, y + 382, 'goal = "works in practice, not only on benchmarks"', 10, p['ink2'], p['bg1'], 1.4)
    b.panel_close()

    # ---------------- 02 OUTPUT ----------------
    x, y, w, h = 578, yA, 302, hA
    b.panel_open(x, y, w, h, '02', 'OUTPUT', 'n = 13', 0.15)
    b.t(x + 14, y + 54, 'PUBLICATIONS', 9, p['ink3'], track=1.3)
    # odometer "13"
    DH, bx, by = 66, x + 14, y + 118
    b.add(f'<clipPath id="odc"><rect x="{bx-2}" y="{by-54}" width="92" height="64"/></clipPath>')
    b.add('<g clip-path="url(#odc)">')
    for ci, d in enumerate((1, 3)):
        b.add(f'<g class="od" style="transform:translateY({-d*DH}px);animation-delay:{.5+ci*.15}s">')
        for k in range(d + 1):
            b.add(f'<text x="{bx+20+ci*40}" y="{by+k*DH}" font-size="62" font-weight="500" fill="{p["ink"]}" text-anchor="middle">{k}</text>')
        b.add('</g>')
    b.add('</g>')
    b.t(x + 108, y + 98, 'peer-reviewed articles,', 9.5, p['ink2'])
    b.t(x + 108, y + 113, 'preprints, 2023 → 2026', 9.5, p['ink3'])

    rows = [('journal articles', 9, ACC), ('arXiv preprints', 3, ACC), ('conference · AMCIS TREO', 1, ACC), ('first author', 8, LAV)]
    bw = w - 28
    for i, (lab, v, col) in enumerate(rows):
        yy = y + 152 + i * 33
        if i == 3:
            b.rule(x + 14, yy - 16.5, x + w - 14, yy - 16.5, p['ro'])
            yy += 6
        b.t(x + 14, yy, lab, 10, p['ink2'])
        b.t(x + w - 14, yy, f'{v}' if i < 3 else '8 / 13', 10, p['ink'], 'end', weight=600)
        b.add(f'<rect x="{x+14}" y="{yy+7}" width="{bw}" height="4" rx="2" fill="{p["bg2"]}"/>')
        b.add(f'<rect class="bar" style="animation-delay:{.7+i*.12}s" x="{x+14}" y="{yy+7}" width="{bw*v/13:.1f}" height="4" rx="2" fill="{col}"/>')

    # by year
    b.rule(x + 9, y + 296.5, x + w - 9, y + 296.5)
    b.t(x + 14, y + 314, 'BY YEAR', 9, p['ink3'], track=1.3)
    b.t(x + w - 14, y + 314, '1 + 4 + 4 + 4', 9, p['ink3'], 'end')
    years = [(2023, 1), (2024, 4), (2025, 4), (2026, 4)]
    base, mh, cw = y + 372, 38, 66
    for i, (yr, v) in enumerate(years):
        cx = x + 14 + i * 72
        hh = mh * v / 4
        b.add(f'<rect class="col" style="animation-delay:{1.0+i*.12}s" x="{cx}" y="{base-hh:.1f}" width="{cw-8}" height="{hh:.1f}" rx="1.5" fill="{ACC}" opacity="{.45 + .18*i:.2f}"/>')
        b.t(cx + (cw - 8) / 2, base - hh - 5, str(v), 9, p['ink'], 'middle', weight=600)
        b.t(cx + (cw - 8) / 2, base + 13, str(yr), 8.5, p['ink3'], 'middle')
    b.rule(x + 14, base + .5, x + w - 14, base + .5, p['ro2'])
    b.panel_close()

    # ---------------- 03 EVALUATION PROTOCOL ----------------
    x, y, w, h = 0, yB, 536, hB
    b.panel_open(x, y, w, h, '03', 'EVALUATION PROTOCOL', 'arXiv:2608.26170', 0.25)
    b.t(x + 14, y + 51, 'pre-registered · test-once · frozen transcriptomic foundation models', 9.5, p['ink3'])
    steps = [('LOCK', 'outcome rule'), ('FIX', 'random seeds'), ('SPLIT', 'by target gene'), ('SCORE', 'vs controls'), ('TEST', 'once')]
    sw, sg, sx0, sy0, sh = 95, 8.25, x + 14, y + 62, 56
    for i, (v, dsc) in enumerate(steps):
        bx_ = sx0 + i * (sw + sg)
        b.add(f'<rect x="{bx_+.5:.1f}" y="{sy0+.5}" width="{sw-1}" height="{sh-1}" rx="2" fill="{p["bg2"]}" stroke="{p["rule"]}" stroke-opacity="{p["ro"]}"/>')
        b.add(f'<g class="stp" style="animation-delay:{i*2}s"><rect x="{bx_+.5:.1f}" y="{sy0+.5}" width="{sw-1}" height="{sh-1}" rx="2" fill="{ACC}" fill-opacity="{p["hl"]}" stroke="{ACC}"/></g>')
        b.t(bx_ + 9, sy0 + 16, f'0{i+1}', 8.5, p['ink3'])
        b.t(bx_ + 9, sy0 + 33, v, 11.5, ACC, track=1.2, weight=700)
        b.t(bx_ + 9, sy0 + 47, dsc, 9, p['ink2'])
        if i < 4:
            ax = bx_ + sw + 1.6
            b.add(f'<path d="M{ax:.1f},{sy0+sh/2-3}l3.4,3l-3.4,3" fill="none" stroke="{p["ink3"]}" stroke-width="1"/>')
    # scanner
    scanw = 4 * (sw + sg) + sw
    b.add(f'<rect x="{sx0}" y="{sy0+sh+6}" width="{scanw:.1f}" height="1" fill="{p["rule"]}" opacity="{p["ro2"]}"/>')
    b.add(f'<g class="mo"><g class="scan"><circle cx="{sx0}" cy="{sy0+sh+6.5}" r="7" fill="url(#gA)"/><circle cx="{sx0}" cy="{sy0+sh+6.5}" r="2.4" fill="{ACC}"/></g></g>')

    # result matrix
    ty = y + 148
    cols = [(x + 214, 'shuffle control'), (x + 338, 'Gaussian control'), (x + 462, 'expression baseline')]
    b.t(x + 14, ty, 'MODEL', 8.5, p['ink3'], track=1.2)
    for cx, lab in cols:
        b.t(cx, ty, lab.upper(), 8.5, p['ink3'], 'middle', track=.9)
    b.rule(x + 9, ty + 8.5, x + w - 9, ty + 8.5, p['ro2'])
    for r, m in enumerate(['Geneformer', 'scGPT', 'UCE']):
        yy = ty + 27 + r * 25
        b.add(f'<circle cx="{x+17}" cy="{yy-3.5}" r="2.5" fill="{ACC}"/>')
        b.t(x + 27, yy, m, 10.5, p['ink'], weight=500)
        for c, (cx, lab) in enumerate(cols):
            dl = 1.2 + (r * 3 + c) * 0.14
            b.add(f'<g class="fd" style="animation-delay:{dl:.2f}s">')
            if c < 2:
                b.add(f'<rect x="{cx-39}" y="{yy-12.5}" width="78" height="17" rx="2" fill="{ACC}" fill-opacity="{p["hl"]}" stroke="{ACC}" stroke-opacity=".55"/>')
                b.check(cx - 30, yy - 4, ACC)
                b.t(cx + 7, yy, 'cleared', 9.5, ACC, 'middle', weight=600)
            else:
                b.add(f'<rect x="{cx-45}" y="{yy-12.5}" width="90" height="17" rx="2" fill="{LAV}" fill-opacity="{p["hl"]}" stroke="{LAV}" stroke-opacity=".6"/>')
                b.add(f'<path d="M{cx-36},{yy-4}h7" stroke="{LAV}" stroke-width="1.6" stroke-linecap="round"/>')
                b.t(cx + 7, yy, 'not beaten', 9.5, LAV, 'middle', weight=600)
            b.add('</g>')
        if r < 2:
            b.rule(x + 9, yy + 9.5, x + w - 9, yy + 9.5)
    b.rule(x + 9, y + 249.5, x + w - 9, y + 249.5, p['ro2'])
    b.t(x + 14, y + 268, '3 / 3 clear both controls · 0 / 3 reliably beat the baseline', 10, p['ink'], weight=500)
    b.t(x + 14, y + 284, 'two external Perturb-seq datasets · RPE1 · K562', 9, p['ink3'])
    b.panel_close()

    # ---------------- 04 SUPERVISION DRIFT ----------------
    x, y, w, h = 548, yB, 332, hB
    b.panel_open(x, y, w, h, '04', 'SUPERVISION DRIFT', 'arXiv:2604.05002', 0.35)
    b.t(x + 14, y + 51, 'CRISPR-Cas13d RNA-seq · two cell lines', 9.5, p['ink3'])
    zx, S = x + 100, 372.0
    groups = [('IN-DOMAIN', 'ridge', ACC, [('R²', 0.356), ('ρ', 0.442)], y + 78),
              ('TEMPORAL TRANSFER', 'XGBoost', LAV, [('R²', -0.155), ('ρ', 0.056)], y + 146)]
    b.add(f'<path d="M{zx},{y+66}V{y+200}" stroke="{p["rule"]}" stroke-opacity="{p["ro2"]}" stroke-dasharray="2 3"/>')
    b.t(zx, y + 211, '0', 8.5, p['ink3'], 'middle')
    k = 0
    for name, model, col, vals, gy in groups:
        tl = b.t(x + 14, gy, name, 9, col, track=1.2, weight=700)
        b.t(x + 14 + tl + 8, gy, '· ' + model, 9, p['ink3'])
        for j, (lab, v) in enumerate(vals):
            yy = gy + 9 + j * 19
            b.t(x + 14, yy + 9, lab, 9.5, p['ink2'])
            bl = abs(v) * S
            dl = 0.9 + k * 0.16
            if v >= 0:
                b.add(f'<rect class="bar" style="animation-delay:{dl:.2f}s" x="{zx}" y="{yy}" width="{bl:.1f}" height="11" rx="1.5" fill="{col}"/>')
                b.add(f'<g class="fd" style="animation-delay:{dl+.7:.2f}s">')
                b.t(zx + bl + 7, yy + 9.5, f'{v:.3f}', 10, p['ink'], weight=600)
                b.add('</g>')
            else:
                b.add(f'<rect class="barn" style="animation-delay:{dl:.2f}s" x="{zx-bl:.1f}" y="{yy}" width="{bl:.1f}" height="11" rx="1.5" fill="{col}"/>')
                b.add(f'<g class="fd" style="animation-delay:{dl+.7:.2f}s">')
                b.t(zx + 7, yy + 9.5, f'−{abs(v):.3f}', 10, col, weight=700)
                b.add('</g>')
            k += 1
    b.t(x + w - 14, y + 211, 'R² and Spearman ρ', 8.5, p['ink3'], 'end')
    b.rule(x + 9, y + 222.5, x + w - 9, y + 222.5, p['ro2'])
    b.t(x + 14, y + 242, 'in-domain learning holds,', 10, p['ink'], weight=500)
    b.t(x + 14, y + 257, 'temporal transfer collapses.', 10, p['ink'], weight=500)
    b.t(x + 14, y + 280, 'diagnostic: feature stability before deployment', 9, p['ink3'])
    b.panel_close()

    # ---------------- 05 PEER REVIEW ----------------
    x, y, w, h = 0, yC, 536, hC
    b.panel_open(x, y, w, h, '05', 'PEER REVIEW', 'journals · conferences', 0.45)
    cx, cy, R, SW = x + 84, y + 128, 45, 9
    C = 2 * math.pi * R
    gap = 5
    a1 = C * 36 / 49 - gap
    a2 = C * 13 / 49 - gap
    b.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{p["bg2"]}" stroke-width="{SW}"/>')
    b.add(f'<circle class="arc" style="--len:{a1:.1f};animation-delay:.9s" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{ACC}" stroke-width="{SW}" stroke-dasharray="{a1:.1f} {C:.1f}" transform="rotate(-90 {cx} {cy})"/>')
    rot2 = -90 + 360 * 36 / 49
    b.add(f'<circle class="arc" style="--len:{a2:.1f};animation-delay:1.5s" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LAV}" stroke-width="{SW}" stroke-dasharray="{a2:.1f} {C:.1f}" transform="rotate({rot2:.2f} {cx} {cy})"/>')
    b.t(cx, cy + 5, '49+', 22, p['ink'], 'middle', weight=600)
    b.t(cx, cy + 20, 'reviews', 8.5, p['ink3'], 'middle', track=1.0)
    b.t(cx, y + 206, 'journal reviews logged', 8.5, p['ink3'], 'middle')

    lx, rw = x + 172, w - 172 - 14
    b.t(lx, y + 54, 'JOURNALS', 9, p['ink3'], track=1.3)
    for i, (nm, v, col) in enumerate([('Applied Soft Computing', 36, ACC), ('Knowledge-Based Systems', 13, LAV)]):
        yy = y + 74 + i * 29
        b.t(lx, yy, nm, 10, p['ink'])
        b.t(lx + rw, yy, str(v), 10, p['ink'], 'end', weight=700)
        b.add(f'<rect x="{lx}" y="{yy+6}" width="{rw}" height="4" rx="2" fill="{p["bg2"]}"/>')
        b.add(f'<rect class="bar" style="animation-delay:{1.0+i*.15}s" x="{lx}" y="{yy+6}" width="{rw*v/36:.1f}" height="4" rx="2" fill="{col}"/>')
    chx = lx
    for nm in ['Scientific Reports', 'Discover IoT', 'Computers & Electrical Eng.']:
        cwid = len(nm) * 5.1 + 14
        b.add(f'<rect x="{chx+.5:.1f}" y="{y+125.5}" width="{cwid-1:.1f}" height="17" rx="2" fill="none" stroke="{p["rule"]}" stroke-opacity="{p["ro2"]}"/>')
        b.t(chx + cwid / 2, y + 137.5, nm, 8.5, p['ink2'], 'middle')
        chx += cwid + 6
    b.rule(lx, y + 156.5, lx + rw, y + 156.5)
    b.t(lx, y + 174, 'CONFERENCES', 9, p['ink3'], track=1.3)
    confs = [('ACM SAC 2027', 'Program Committee, Bioinformatics track'),
             ('NeurIPS 2026 workshops', 'TAE · ICBINB-BIO'),
             ('HICSS', 'reviewer')]
    for i, (nm, role) in enumerate(confs):
        yy = y + 193 + i * 17
        b.add(f'<rect x="{lx}" y="{yy-6.5}" width="4" height="4" fill="{ACC}"/>')
        tl = b.t(lx + 11, yy, nm, 9.5, p['ink'], weight=500)
        b.t(lx + 11 + tl + 8, yy, role, 9.5, p['ink3'])
    b.panel_close()

    # ---------------- 06 NOW ----------------
    x, y, w, h = 548, yC, 332, hC
    b.panel_open(x, y, w, h, '06', 'NOW', 'in progress', 0.55)
    items = [('pre-registered evaluation', 'transcriptomic foundation models'),
             ('supervision drift', 'CRISPR-Cas13d screens'),
             ('program committee', 'ACM SAC 2027 · Bioinformatics track')]
    b.add(f'<clipPath id="shc"><rect x="{x+34}" y="{y+30}" width="{w-48}" height="{h-30}"/></clipPath>')
    for i, (a, s) in enumerate(items):
        yy = y + 58 + i * 46
        col = ACC if i < 2 else LAV
        b.add(f'<circle cx="{x+20}" cy="{yy-3.5}" r="7" fill="url(#g{"A" if i<2 else "L"})"/>')
        b.add(f'<circle class="dot" style="animation-delay:{i*.5}s" cx="{x+20}" cy="{yy-3.5}" r="3" fill="{col}"/>')
        b.t(x + 34, yy, a, 10.5, p['ink'], weight=500)
        b.t(x + 34, yy + 15, s, 9.5, p['ink3'])
        b.add(f'<rect x="{x+34}" y="{yy+23}" width="{w-48}" height="2" rx="1" fill="{p["bg2"]}"/>')
        b.add(f'<g class="mo" clip-path="url(#shc)"><rect class="shim" style="animation-delay:{i*.55}s" x="{x+34}" y="{yy+23}" width="70" height="2" rx="1" fill="{col}"/></g>')
    b.rule(x + 9, y + 195.5, x + w - 9, y + 195.5, p['ro2'])
    for i, (k_, v) in enumerate([('role', 'Ph.D. student · IEMS · UCF'), ('base', 'Orlando, Florida')]):
        yy = y + 214 + i * 17
        b.t(x + 14, yy, k_, 9.5, p['ink3'])
        b.t(x + 56, yy, v, 9.5, p['ink2'])
    b.panel_close()

    return b.svg(W, H, 'Research dashboard for Mehrdad Shoeibi',
                 'Six panels. 01 Research map linking eight topics to selected papers. 02 Output: 13 publications, 9 journal articles, 3 arXiv preprints, '
                 '1 conference abstract, 8 as first author. 03 Evaluation protocol: Geneformer, scGPT and UCE clear the shuffle and Gaussian controls and do not reliably '
                 'beat the expression baseline on RPE1 and K562. 04 Supervision drift: in-domain ridge R2 0.356 and Spearman 0.442, temporal transfer XGBoost R2 -0.155 and Spearman 0.056. '
                 '05 Peer review: Applied Soft Computing 36, Knowledge-Based Systems 13, plus Scientific Reports, Discover IoT, Computers and Electrical Engineering; '
                 'ACM SAC 2027 program committee, NeurIPS 2026 workshops, HICSS. 06 Current work.',
                 scanw=f'{scanw:.1f}')


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    out.mkdir(parents=True, exist_ok=True)
    for th in ('dark', 'light'):
        (out / f'header-{th}.svg').write_text(build_header(th), encoding='utf-8')
        (out / f'dashboard-{th}.svg').write_text(build_dashboard(th), encoding='utf-8')
        print(th, (out / f'header-{th}.svg').stat().st_size, (out / f'dashboard-{th}.svg').stat().st_size)
