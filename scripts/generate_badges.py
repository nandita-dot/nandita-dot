"""Generates the pixel-style tech and social badges as local SVGs (no external services).
Usage: python scripts/generate_badges.py   (edit GROUPS to add/remove badges)"""
import random
F = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11110 10001 10001 10001 10001 10001 11110",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 11011 10001",'X':"10001 10001 01010 00100 01010 10001 10001",
'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'/':"00001 00010 00010 00100 01000 01000 10000",'.':"00000 00000 00000 00000 00000 00000 00100",
'-':"00000 00000 00000 11111 00000 00000 00000",'>':"10000 01000 00100 00010 00100 01000 10000",
'_':"00000 00000 00000 00000 00000 00000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00010 00100 01000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
}
F = {k: v.split() for k, v in F.items()}

def tw(t, sp=1):
    return sum((3 if c == ' ' else 5) + sp for c in t) - sp

def text(t, x, y, s, color, sp=1, extra=''):
    out, cx = [], 0
    for ch in t:
        if ch == ' ':
            cx += 3 + sp; continue
        for r, row in enumerate(F[ch]):
            c = 0
            while c < 5:
                if row[c] == '1':
                    st = c
                    while c < 5 and row[c] == '1': c += 1
                    out.append(f'<rect x="{x+(cx+st)*s}" y="{y+r*s}" width="{(c-st)*s}" height="{s}"/>')
                else: c += 1
        cx += 5 + sp
    return f'<g fill="{color}" {extra}>' + ''.join(out) + '</g>'

def ctext(t, W, y, s, color, sp=1, extra=''):
    return text(t, (W - tw(t, sp) * s) // 2, y, s, color, sp, extra)

def sprite(rows, pal, x, y, s):
    out = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in pal:
                out.append(f'<rect x="{x+c*s}" y="{y+r*s}" width="{s}" height="{s}" fill="{pal[ch]}"/>')
    return ''.join(out)


F['+'] = "00000 00100 00100 11111 00100 00100 00000".split()
F[','] = "00000 00000 00000 00000 00100 00100 01000".split()

def clean(s):
    return ''.join(c for c in str(s).upper() if c in F or c == ' ')

def tw(t, sp=1):
    return sum((3 if c == ' ' else 5) + sp for c in t) - sp if t else 0

def text(t, x, y, s, color, sp=1):
    t = clean(t); out, cx = [], 0
    for ch in t:
        if ch == ' ':
            cx += 3 + sp; continue
        for r, row in enumerate(F[ch]):
            c = 0
            while c < 5:
                if row[c] == '1':
                    st = c
                    while c < 5 and row[c] == '1': c += 1
                    out.append(f'<rect x="{x+(cx+st)*s}" y="{y+r*s}" width="{(c-st)*s}" height="{s}"/>')
                else: c += 1
        cx += 5 + sp
    return f'<g fill="{color}">' + ''.join(out) + '</g>'

import os
G, BG, BORDER, WHITE = '#4ade80', '#141a22', '#232b36', '#f0f6fc'
OUT = 'assets'

def lighten(h, t=0.35):
    r, g, b = (int(h[i:i+2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(int(c + (255 - c) * t) for c in (r, g, b))

def badge(x, y, label, color):
    w = 10 + 12 + 8 + tw(clean(label)) * 2 + 12
    s = (f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="26" rx="6" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
         f'<rect x="{x+10}" y="{y+8}" width="12" height="12" fill="{color}"/>'
         f'<rect x="{x+10}" y="{y+8}" width="12" height="4" fill="{lighten(color)}"/>'
         + text(label, x + 30, y + 7, 2, WHITE))
    return s, w

def group(name, items, W=880):
    # lay out centered rows
    GAP = 10
    sizes = [10 + 12 + 8 + tw(clean(l)) * 2 + 12 for l, _ in items]
    rows, cur, curw = [], [], 0
    for it, w in zip(items, sizes):
        if cur and curw + GAP + w > W:
            rows.append((cur, curw)); cur, curw = [], 0
        cur.append((it, w)); curw += w + (GAP if len(cur) > 1 else 0)
    rows.append((cur, curw))
    body, y = '', 2
    for r, rw in rows:
        x = (W - rw) // 2
        for (l, c), w in r:
            b, _ = badge(x, y, l, c); body += b; x += w + GAP
        y += 36
    H = y
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" '
           f'aria-label="{name}: ' + ', '.join(l for l, _ in items) + f'">{body}</svg>').replace(' & ', ' and ')
    return svg

GROUPS = {
    'tech-languages': ('Languages', [('Java', '#ED8B00'), ('Python', '#3776AB'), ('C++', '#00599C'), ('C', '#A8B9CC'), ('SQL', '#4479A1')]),
    'tech-ai-ml': ('AI / ML', [('TensorFlow', '#FF6F00'), ('scikit-learn', '#F7931E'), ('BERTopic', '#6E56CF'), ('NLP', '#8B5CF6'), ('LangChain', '#1C8C6E')]),
    'tech-backend': ('Backend', [('Spring Boot', '#6DB33F'), ('Hibernate', '#8aa0ab'), ('REST APIs', '#38bdf8')]),
    'tech-infra': ('Data & Infra', [('MySQL', '#4479A1'), ('Docker', '#2496ED'), ('Linux', '#FCC624'), ('Git', '#F05032')]),
}
os.makedirs(OUT, exist_ok=True)
for fn, (name, items) in GROUPS.items():
    open(f'{OUT}/{fn}.svg', 'w').write(group(name, items))

def social(fn, label, value, color):
    lw = tw(clean(label)) * 2; vw = tw(clean(value)) * 2
    w = 12 + 14 + 8 + lw + 14 + 4 + vw + 14
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" shape-rendering="crispEdges" role="img" aria-label="{label} {value}">'
         f'<rect x="1" y="1" width="{w-2}" height="34" rx="8" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
         f'<rect x="12" y="11" width="14" height="14" fill="{color}"/><rect x="12" y="11" width="14" height="5" fill="{lighten(color)}"/>'
         + text(label, 34, 11, 2, WHITE)
         + f'<rect x="{34 + lw + 10}" y="9" width="2" height="18" fill="{BORDER}"/>'
         + text(value, 34 + lw + 20, 11, 2, G) + '</svg>')
    open(f'{OUT}/{fn}.svg', 'w').write(s)

social('badge-linkedin', 'LinkedIn', 'CONNECT', '#0A66C2')
social('badge-leetcode', 'LeetCode', '300+ SOLVED', '#F7A41D')
social('badge-github', 'GitHub', 'NANDITA-DOT', '#f0f6fc')
print('badges written')
