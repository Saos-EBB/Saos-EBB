"""Render the profile panel (matrix rain, photo, stats, commits, languages, commit hours) as one dark SVG.

Usage: python panel.py OUT_DIR   reads OUT_DIR/card.json, hours.json, langs.json -> OUT_DIR/panel.svg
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


def render(card, hours, langs, photo, rng):
    H = 675
    img = base64.b64encode(open(os.path.join(HERE, 'assets', 'photo', f'{photo}.jpg'), 'rb').read()).decode()
    css = (font_css() +
           f'text{{font-family:jbm,ui-monospace,monospace;fill:{C["ink"]}}}'
           '.rn{font-size:16px;animation:fall linear infinite}'
           f'.lbl{{font-size:12px;font-weight:700;letter-spacing:2px;fill:{C["muted"]}}}'
           '.big{font-size:30px;font-weight:800}.h1{font-size:34px;font-weight:800;letter-spacing:4px}'
           f'.sub{{font-size:15px;fill:{C["muted"]}}}.sm{{font-size:13px;fill:{C["muted"]}}}.row{{font-size:14px}}'
           f'.rep{{font-weight:700;fill:{C["blue"]}}}rect.px{{shape-rendering:crispEdges}}'
           '@media (prefers-reduced-motion:reduce){.rn{animation:none}}')
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="SAOS, Kevin Schaberl: {card["commits"]} commits in {card["year"]}, {langs["repos"]} repos">',
         f'<style>{css}</style>', f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>', rain(H, rng)]

    # photo column (image proportions 392x594 = 196x297, nothing cropped)
    framed = photo == 'c'
    s.append(box(24, 24, 200, 301, C['blue'] if framed else C['line']).replace('fill-opacity=".88"', ''))
    s.append(f'<image href="data:image/jpeg;base64,{img}" x="26" y="26" width="196" height="297"/>')
    if framed:  # scanlines
        s.append('<defs><pattern id="sl" width="4" height="4" patternUnits="userSpaceOnUse">'
                 f'<rect width="4" height="2" fill="{C["bg"]}" fill-opacity=".35"/></pattern></defs>'
                 '<rect x="26" y="26" width="196" height="297" fill="url(#sl)"/>')

    # header
    s.append(box(240, 24, 616, 108))
    s.append(f'<text class="h1" x="264" y="74">SAOS</text>'
             f'<text class="sub" x="264" y="104">Kevin Schaberl · since hello world {escape(card["since"])}</text>'
             f'<text class="lbl" x="832" y="62" text-anchor="end">UPTIME</text>'
             f'<text class="big" x="832" y="100" text-anchor="end" fill="{C["blue"]}">{escape(card["uptime"])}</text>')

    # stat tiles
    # commits of the year over all repos (hours.py, private included); card.json only sees what the token can access
    commits = f'{hours["year_commits"]:,}' if 'year_commits' in hours else card['commits']
    stats = [(f'COMMITS {card["year"]}', commits, C['ink'], 'all repos' if 'year_commits' in hours else ''),
             ('THIS WEEK', card['week'], C['ink'], f'{card["trend"]} vs last' if card['trend'] else ''),
             ('STREAK', f'{card["streak"]}d', C['pink'], ''),
             ('REPOS', str(langs['repos']), C['ink'], f'{card["repos"]} public')]
    for i, (label, value, col, note) in enumerate(stats):
        x = 240 + i * 156
        s.append(box(x, 148, 144, 177))
        s.append(f'<text class="lbl" x="{x + 20}" y="178">{escape(label)}</text>'
                 f'<text class="big" x="{x + 20}" y="216" fill="{col}">{escape(value)}</text>'
                 + (f'<text class="sm" x="{x + 20}" y="296">{escape(note)}</text>' if note else ''))

    # latest commits
    s.append(box(24, 341, 408, 200))
    s.append('<text class="lbl" x="44" y="371">LATEST COMMITS</text>')
    for i, c in enumerate(card['latest'][:5]):
        y = 401 + i * 28
        repo = cut(c['repo'], 14)
        s.append(f'<text class="row" x="44" y="{y}"><tspan class="rep">{escape(repo)}</tspan> '
                 f'{escape(cut(c["msg"], 37 - len(repo)))}</text>'
                 f'<text class="sm" x="412" y="{y}" text-anchor="end">{escape(c["ago"])}</text>')

    # languages
    s.append(box(448, 341, 408, 200))
    s.append(f'<text class="lbl" x="468" y="371">LANGUAGES · ALL {langs["repos"]} REPOS</text>')
    items = langs['langs'][:6]
    top = items[0][1] if items else 1
    for i, (name, pct) in enumerate(items):
        y = 401 + i * 24
        lit = max(1, round(18 * pct / top))
        s.append(f'<text class="row" x="468" y="{y}">{escape(cut(name, 11))}</text>')
        s.extend(f'<rect class="px" x="{580 + c * 12}" y="{y - 10}" width="10" height="10" '
                 f'fill="{(C["blue"] if i == 0 else C["pink"]) if c < lit else C["line"]}"/>' for c in range(18))
        s.append(f'<text class="sm" x="836" y="{y}" text-anchor="end">{pct:.1f}%</text>')

    # commits by hour
    counts = hours['counts']
    mx = max(counts) or 1
    peak = counts.index(mx)
    s.append(box(24, 557, 832, 116 - 22))
    s.append(f'<text class="lbl" x="44" y="585">COMMITS BY HOUR · {escape(hours["tz"].upper())}</text>'
             f'<text class="lbl" x="836" y="585" text-anchor="end">PEAK {peak:02d}:00 · ♪ CLICK AN HOUR BELOW</text>')
    slot = 792 / 24
    for h, n in enumerate(counts):
        bh = max(2, 50 * n / mx)
        s.append(f'<rect x="{44 + h * slot + 4:.1f}" y="{643 - bh:.1f}" width="{slot - 8:.1f}" height="{bh:.1f}" '
                 f'fill="{C["pink"] if h == peak else C["blue"]}" fill-opacity="{.45 + .55 * n / mx:.2f}"/>')
    s.append('</svg>\n')
    return ''.join(s)


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python panel.py OUT_DIR')
    out = sys.argv[1]
    load = lambda n: json.load(open(os.path.join(out, n), encoding='utf-8'))
    photo = PHOTOS[datetime.now(timezone.utc).hour % 3]
    svg = render(load('card.json'), load('hours.json'), load('langs.json'), photo, random.Random())
    with open(os.path.join(out, 'panel.svg'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(f'panel.svg written, photo {photo}, {len(svg) // 1024} KiB')


if __name__ == '__main__':
    main()
