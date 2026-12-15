"""Render the whole profile (matrix rain, photo, stats, commits, languages, commit hours, game) as one dark SVG.

Usage: python panel.py OUT_DIR   reads OUT_DIR/card.json, hours.json, langs.json, game-dark.svg -> OUT_DIR/panel.svg
The photo rotates a -> b -> c by UTC hour (assets/photo/*.jpg). Stdlib only.
"""
import base64
import json
import os
import random
import sys
from datetime import datetime, timezone
from html import escape

from hours import font_css

HERE = os.path.dirname(os.path.abspath(__file__))
C = dict(bg='#05070d', panel='#0b0f1a', ink='#f8fafc', muted='#94a3b8', blue='#38bdf8', pink='#f472b6', line='#1e293b')
W = 880
GLYPHS = '01アイウエオカキクケコサシスセソタチツテト<>/{}=+*#$%ABCDEF'
PHOTOS = 'abc'


def rain(h, rng):
    cols = []
    for x in range(6, W, 20):
        n = rng.randint(10, 26)
        dur = rng.uniform(7, 16)
        col = C['pink'] if rng.random() < .3 else C['blue']
        spans = ''.join(
            f'<tspan x="{x}" dy="20" fill="{C["ink"] if j == n - 1 else col}" fill-opacity="{(j + 1) / n:.2f}">'
            f'{escape(rng.choice(GLYPHS))}</tspan>' for j in range(n))
        cols.append(f'<text class="rn" style="animation-duration:{dur:.1f}s;animation-delay:{-rng.uniform(0, dur):.1f}s" '
                    f'y="{-n * 20}">{spans}</text>')
    return (f'<style>@keyframes fall{{to{{transform:translateY({h + 600}px)}}}}</style>'
            f'<g opacity=".35">{"".join(cols)}</g>')


def box(x, y, w, h, stroke=C['line']):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C["panel"]}" fill-opacity=".88" '
            f'stroke="{stroke}" stroke-width="2"/>')


def cut(s, n):
    return s if len(s) <= n else s[:n - 1] + '…'


def game_markup(path, x, y, w):
    """Inline the game SVG (an <image> would freeze its CSS animation)."""
    import re
    g = open(path, encoding='utf-8').read()
    m = re.match(r'\s*<svg([^>]*)>(.*)</svg>\s*$', g, re.S)
    attrs, body = m.group(1), m.group(2)
    body = re.sub(r'@font-face\{[^}]*\}', '', body)  # the panel already declares jbm; a second one breaks its text
    vb = re.search(r'viewBox="([^"]+)"', attrs).group(1)
    vw, vh = [float(v) for v in vb.split()[2:]]
    h = w * vh / vw
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h:.1f}" viewBox="{vb}" overflow="hidden">{body}</svg>', h


def render(card, hours, langs, photo, rng, game=None):
    M, G = 32, 24                     # outer margin, gap between cards
    IW = W - 2 * M                    # inner width 816
    PW, PH = 200, 301                 # photo box (image 196x297)
    HX = M + PW + G                   # header/tiles x
    HW = W - M - HX                   # header/tiles width
    HH = 108
    TY, TH = M + HH + G, PH - HH - G  # tiles
    TW = (HW - 3 * G) / 4
    R2 = M + PH + G                   # commits / languages row
    CW = (IW - G) / 2
    R3 = R2 + 200 + G                 # hours
    R4 = R3 + 104 + G                 # game
    gsvg, gh = game_markup(game, M + 8, R4 + 40, IW - 16) if game else ('', 0)
    H = ((R4 + 48 + gh + 8) if game else (R3 + 104)) + M + 140  # extra rain at the bottom before the links
    img = base64.b64encode(open(os.path.join(HERE, 'assets', 'photo', f'{photo}.jpg'), 'rb').read()).decode()
    css = (font_css() +
           f'text{{font-family:jbm,ui-monospace,monospace;fill:{C["ink"]}}}'
           '.p-rn{font-size:16px;animation:fall linear infinite}'
           f'.p-lbl{{font-size:12px;font-weight:700;letter-spacing:2px;fill:{C["muted"]}}}'
           '.p-big{font-size:30px;font-weight:800}.p-h1{font-size:34px;font-weight:800;letter-spacing:4px}'
           f'.p-sub{{font-size:15px;fill:{C["muted"]}}}.p-sm{{font-size:13px;fill:{C["muted"]}}}.p-row{{font-size:14px}}'
           f'.p-rep{{font-weight:700;fill:{C["blue"]}}}rect.p-px{{shape-rendering:crispEdges}}'
           '@media (prefers-reduced-motion:reduce){.p-rn{animation:none}}')
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" role="img" '
         f'aria-label="SAOS, Kevin Schaberl: {card["commits"]} commits in {card["year"]}, {langs["repos"]} repos">',
         f'<style>{css}</style>', f'<rect width="{W}" height="{H:.0f}" fill="{C["bg"]}"/>', rain(H, rng).replace('class="rn"', 'class="p-rn"')]

    framed = photo == 'c'
    s.append(f'<rect x="{M}" y="{M}" width="{PW}" height="{PH}" fill="{C["panel"]}" stroke="{C["blue"] if framed else C["line"]}" stroke-width="2"/>')
    s.append(f'<image href="data:image/jpeg;base64,{img}" x="{M + 2}" y="{M + 2}" width="196" height="297"/>')
    if framed:
        s.append('<defs><pattern id="sl" width="4" height="4" patternUnits="userSpaceOnUse">'
                 f'<rect width="4" height="2" fill="{C["bg"]}" fill-opacity=".35"/></pattern></defs>'
                 f'<rect x="{M + 2}" y="{M + 2}" width="196" height="297" fill="url(#sl)"/>')

    s.append(box(HX, M, HW, HH))
    s.append(f'<text class="p-h1" x="{HX + 24}" y="{M + 50}">SAOS</text>'
             f'<text class="p-sub" x="{HX + 24}" y="{M + 80}">Kevin Schaberl · since hello world {escape(card["since"])}</text>'
             f'<text class="p-lbl" x="{W - M - 24}" y="{M + 38}" text-anchor="end">UPTIME</text>'
             f'<text class="p-big" x="{W - M - 24}" y="{M + 76}" text-anchor="end" fill="{C["blue"]}">{escape(card["uptime"])}</text>')

    yc = hours.get('last365')  # all repos, private included (hours.py)
    stats = [('COMMITS 365D', f'{yc:,}', C['ink'], 'last 365 days') if yc is not None
             else (f'COMMITS {card["year"]}', card['commits'], C['ink'], ''),
             ('THIS WEEK', card['week'], C['ink'], f'{card["trend"]} vs last' if card['trend'] else ''),
             ('STREAK', f'{card["streak"]}d', C['pink'], ''),
             ('REPOS', str(langs['repos']), C['ink'], f'{card["repos"]} public')]
    for i, (label, value, col, note) in enumerate(stats):
        x = HX + i * (TW + G)
        s.append(box(f'{x:.1f}', TY, f'{TW:.1f}', TH))
        s.append(f'<text class="p-lbl" x="{x + 16:.1f}" y="{TY + 30}">{escape(label)}</text>'
                 f'<text class="p-big" x="{x + 16:.1f}" y="{TY + 70}" fill="{col}">{escape(value)}</text>'
                 + (f'<text class="p-sm" x="{x + 16:.1f}" y="{TY + TH - 18}">{escape(note)}</text>' if note else ''))

    s.append(box(M, R2, f'{CW:.0f}', 200))
    s.append(f'<text class="p-lbl" x="{M + 20}" y="{R2 + 30}">LATEST COMMITS</text>')
    for i, c in enumerate(card['latest'][:5]):
        y = R2 + 60 + i * 28
        repo = cut(c['repo'], 14)
        s.append(f'<text class="p-row" x="{M + 20}" y="{y}"><tspan class="p-rep">{escape(repo)}</tspan> '
                 f'{escape(cut(c["msg"], 36 - len(repo)))}</text>'
                 f'<text class="p-sm" x="{M + CW - 20:.0f}" y="{y}" text-anchor="end">{escape(c["ago"])}</text>')

    LX = M + CW + G
    s.append(box(f'{LX:.0f}', R2, f'{CW:.0f}', 200))
    s.append(f'<text class="p-lbl" x="{LX + 20:.0f}" y="{R2 + 30}">LANGUAGES · ALL {langs["repos"]} REPOS</text>')
    items = langs['langs'][:6]
    top = items[0][1] if items else 1
    for i, (name, pct) in enumerate(items):
        y = R2 + 60 + i * 24
        lit = max(1, round(17 * pct / top))
        s.append(f'<text class="p-row" x="{LX + 20:.0f}" y="{y}">{escape(cut(name, 11))}</text>')
        s.extend(f'<rect class="p-px" x="{LX + 128 + c * 12:.0f}" y="{y - 10}" width="10" height="10" '
                 f'fill="{(C["blue"] if i == 0 else C["pink"]) if c < lit else C["line"]}"/>' for c in range(17))
        s.append(f'<text class="p-sm" x="{LX + CW - 20:.0f}" y="{y}" text-anchor="end">{pct:.1f}%</text>')

    counts = hours['counts']
    mx = max(counts) or 1
    peak = counts.index(mx)
    s.append(box(M, R3, IW, 104))
    s.append(f'<text class="p-lbl" x="{M + 20}" y="{R3 + 30}">COMMITS BY HOUR · {escape(hours["tz"].upper())}</text>'
             f'<text class="p-lbl" x="{W - M - 20}" y="{R3 + 30}" text-anchor="end">PEAK {peak:02d}:00 · ♪ SONG PER HOUR BELOW</text>')
    slot = (IW - 40) / 24
    for h, n in enumerate(counts):
        bh = max(2, 50 * n / mx)
        s.append(f'<rect x="{M + 20 + h * slot + 4:.1f}" y="{R3 + 90 - bh:.1f}" width="{slot - 8:.1f}" height="{bh:.1f}" '
                 f'fill="{C["pink"] if h == peak else C["blue"]}" fill-opacity="{.45 + .55 * n / mx:.2f}"/>')

    if game:
        s.append(box(M, R4, IW, f'{48 + gh:.0f}'))
        s.append(f'<text class="p-lbl" x="{M + 20}" y="{R4 + 30}">CONTRIBUTIONS · LAST 12 MONTHS</text>')
        s.append(gsvg)
    s.append('</svg>\n')
    return ''.join(s)


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python panel.py OUT_DIR')
    out = sys.argv[1]
    load = lambda n: json.load(open(os.path.join(out, n), encoding='utf-8'))
    photo = PHOTOS[datetime.now(timezone.utc).hour % 3]
    game = os.path.join(out, 'game-dark.svg')
    svg = render(load('card.json'), load('hours.json'), load('langs.json'), photo, random.Random(),
                 game=game if os.path.exists(game) else None)
    with open(os.path.join(out, 'panel.svg'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(f'panel.svg written, photo {photo}, {len(svg) // 1024} KiB')


if __name__ == '__main__':
    main()
