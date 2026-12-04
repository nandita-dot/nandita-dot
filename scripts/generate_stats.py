"""Generates pixel-style GitHub stat cards (stats, top languages, contribution graph) as SVGs.
Usage: python scripts/generate_stats.py [live|mock|placeholder]
Needs GH_TOKEN (or GITHUB_TOKEN) for live mode. Standard library only."""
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


# ---- extra glyphs + safe text rendering --------------------------------
F.update({k: v.split() for k, v in {
    ',': "00000 00000 00000 00000 00100 00100 01000",
    '%': "11001 11010 00010 00100 01000 01011 10011",
    '+': "00000 00100 00100 11111 00100 00100 00000",
    '#': "01010 01010 11111 01010 11111 01010 01010",
}.items()})

def clean(s):
    return ''.join(c for c in str(s).upper() if c in F or c == ' ')

def tw(t, sp=1):
    return sum((3 if c == ' ' else 5) + sp for c in t) - sp if t else 0

def text(t, x, y, s, color, sp=1):
    t = clean(t)
    out, cx = [], 0
    for ch in t:
        if ch == ' ':
            cx += 3 + sp
            continue
        for r, row in enumerate(F[ch]):
            c = 0
            while c < 5:
                if row[c] == '1':
                    st = c
                    while c < 5 and row[c] == '1':
                        c += 1
                    out.append(f'<rect x="{x+(cx+st)*s}" y="{y+r*s}" width="{(c-st)*s}" height="{s}"/>')
                else:
                    c += 1
        cx += 5 + sp
    return f'<g fill="{color}">' + ''.join(out) + '</g>'

def rtext(t, xr, y, s, color):
    return text(t, xr - tw(clean(t)) * s, y, s, color)

# ---- theme ---------------------------------------------------------------
import os, sys, json, datetime, urllib.request
G, BG, BORDER, MUTED, WHITE, EMPTY = '#4ade80', '#141a22', '#232b36', '#7d8896', '#f0f6fc', '#1f2833'
USER = os.environ.get('GITHUB_USER', 'nandita-dot')
TOKEN = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
OUT = os.environ.get('OUT_DIR', 'assets')

def card(w, h, inner, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
            f'<g shape-rendering="crispEdges">{inner}</g></svg>')

def fmt(n):
    return '--' if n is None else f'{n:,}'

# ---- data ------------------------------------------------------------------
QUERY = """
query($login:String!){ user(login:$login){
  followers{totalCount}
  pullRequests{totalCount}
  issues{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100){
    totalCount
    nodes{ stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } }
  }
  contributionsCollection{
    totalCommitContributions
    restrictedContributionsCount
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount weekday } } }
  }
}}"""

def fetch():
    if not TOKEN:
        sys.exit('No GH_TOKEN / GITHUB_TOKEN set.')
    req = urllib.request.Request('https://api.github.com/graphql',
        data=json.dumps({'query': QUERY, 'variables': {'login': USER}}).encode(),
        headers={'Authorization': f'bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'profile-stats'})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if 'errors' in payload or not payload.get('data', {}).get('user'):
        sys.exit('GitHub API error: ' + json.dumps(payload.get('errors', payload))[:500])
    u = payload['data']['user']
    repos = u['repositories']['nodes']
    langs = {}
    for rp in repos:
        for e in rp['languages']['edges']:
            n = e['node']['name']
            langs.setdefault(n, [0, e['node']['color'] or G])
            langs[n][0] += e['size']
    total = sum(v[0] for v in langs.values()) or 1
    top = sorted(((n, v[0] / total * 100, v[1]) for n, v in langs.items()), key=lambda x: -x[1])[:6]
    cc = u['contributionsCollection']
    days = [d for w in cc['contributionCalendar']['weeks'] for d in w['contributionDays']]
    return {
        'stars': sum(rp['stargazerCount'] for rp in repos),
        'commits': cc['totalCommitContributions'] + cc['restrictedContributionsCount'],
        'prs': u['pullRequests']['totalCount'], 'issues': u['issues']['totalCount'],
        'repos': u['repositories']['totalCount'], 'followers': u['followers']['totalCount'],
        'langs': top, 'weeks': cc['contributionCalendar']['weeks'],
        'total': cc['contributionCalendar']['totalContributions'], 'days': days,
    }

def streaks(days):
    counts = [d['contributionCount'] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # today not over yet
    cur = 0
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    return cur, longest

def mock():
    import random
    random.seed(3)
    base = datetime.date.today() - datetime.timedelta(days=370)
    base -= datetime.timedelta(days=(base.weekday() + 1) % 7)
    weeks = []
    for w in range(53):
        weeks.append({'contributionDays': [
            {'date': str(base + datetime.timedelta(days=w * 7 + d)), 'weekday': d,
             'contributionCount': random.choice([0, 0, 0, 1, 2, 4, 7, 12])} for d in range(7)]})
    days = [d for w in weeks for d in w['contributionDays']]
    return {'stars': 4, 'commits': 612, 'prs': 21, 'issues': 5, 'repos': 8, 'followers': 9,
            'langs': [('Java', 34.2, '#b07219'), ('Python', 29.8, '#3572A5'), ('TypeScript', 17.5, '#3178c6'),
                      ('JavaScript', 9.1, '#f1e05a'), ('C++', 5.6, '#f34b7d'), ('HTML', 3.8, '#e34c26')],
            'weeks': weeks, 'total': sum(d['contributionCount'] for d in days), 'days': days}

# ---- cards -----------------------------------------------------------------
STAMP = 'UPDATED ' + datetime.date.today().isoformat()

def stats_svg(d):
    rows = [('STARS', 'stars'), ('COMMITS LAST YEAR', 'commits'), ('PULL REQUESTS', 'prs'),
            ('ISSUES', 'issues'), ('REPOSITORIES', 'repos'), ('FOLLOWERS', 'followers')]
    s = text('> GITHUB STATS', 32, 28, 3, G)
    for i, (lab, key) in enumerate(rows):
        y = 70 + i * 26
        s += text(lab, 32, y + 4, 2, MUTED) + rtext(fmt(d[key] if d else None), 408, y, 3, WHITE)
    s += rtext('' if d else 'AWAITING FIRST RUN', 408, 14, 1, MUTED)
    return card(440, 240, s, 'GitHub stats')

def langs_svg(d):
    s = text('> TOP LANGUAGES', 32, 28, 3, G)
    langs = d['langs'] if d else []
    for i in range(6):
        y = 70 + i * 26
        if i < len(langs):
            name, pct, col = langs[i]
            s += text(name[:10], 32, y + 2, 2, WHITE)
            filled = max(1, round(pct / langs[0][1] * 16))
            for k in range(16):
                s += f'<rect x="{160 + k*11}" y="{y}" width="9" height="16" fill="{col if k < filled else EMPTY}"/>'
            s += rtext(f'{pct:.1f}%', 408, y + 2, 2, MUTED)
        elif not d:
            for k in range(16):
                s += f'<rect x="{160 + k*11}" y="{y}" width="9" height="16" fill="{EMPTY}"/>'
            s += text('--', 32, y + 2, 2, MUTED)
    return card(440, 240, s, 'Top languages')

def contrib_svg(d):
    s = text('> CONTRIBUTIONS', 40, 28, 3, G) + rtext('LAST 12 MONTHS', 860, 36, 2, MUTED)
    weeks = d['weeks'] if d else [{'contributionDays': [{'weekday': k, 'contributionCount': 0} for k in range(7)]} for _ in range(53)]
    mx = max([x['contributionCount'] for w in weeks for x in w['contributionDays']] + [1])
    pal = [EMPTY, '#0e4429', '#006d32', '#26a641', G]
    for wi, w in enumerate(weeks):
        s += f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.2s" begin="{wi*0.025:.3f}s" fill="freeze"/>'
        for x in w['contributionDays']:
            c = x['contributionCount']
            lvl = 0 if c == 0 else min(4, -(-4 * c // mx))
            s += f'<rect x="{52 + wi*15}" y="{66 + x["weekday"]*15}" width="13" height="13" fill="{pal[lvl]}"/>'
        s += '</g>'
    cur, lng = streaks(d['days']) if d else (None, None)
    blocks = [('TOTAL', d['total'] if d else None), ('CURRENT STREAK', cur), ('LONGEST STREAK', lng)]
    for i, (lab, v) in enumerate(blocks):
        x = 52 + i * 280
        s += text(lab, x, 192, 2, MUTED) + text(fmt(v), x, 214, 3, G if i else WHITE)
    s += rtext(STAMP if d else 'AWAITING FIRST RUN', 860, 220, 1, MUTED)
    return card(900, 252, s, 'Contribution graph')

def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(svg)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'live'
    data = {'live': fetch, 'mock': mock, 'placeholder': lambda: None}[mode]()
    write('stats.svg', stats_svg(data))
    write('top-langs.svg', langs_svg(data))
    write('contributions.svg', contrib_svg(data))
    print('wrote stats.svg, top-langs.svg, contributions.svg to', OUT)
