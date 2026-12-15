"""Render a 'most used languages' bar (bytes over all own repos, private included) as light and dark SVG.

Usage: python langs.py OUT_DIR   -> OUT_DIR/langs.svg, OUT_DIR/langs-dark.svg
Env:   STATS_TOKEN (or GITHUB_TOKEN), GITHUB_REPOSITORY_OWNER (default Saos-EBB),
       LANGS_TOP (default 8), LANGS_IGNORE (comma list, default "HTML,CSS"). Stdlib only.
"""
import json
import os
import sys
import urllib.error

from hours import API, THEMES, font_css, list_repos, _request

# same palette as card.template.svg (paper/ink/panel/pink/yel), light then dark
VARS = {
    'light': dict(paper='#fff8ef', ink='#111111', panel='#ffffff', dot='#111111', muted='#555555', pink='#c026d3', yel='#facc15'),
    'dark': dict(paper='#0d1117', ink='#f5f5f5', panel='#161b22', dot='#c026d3', muted='#9aa4b2', pink='#f0abfc', yel='#fde047'),
}
W = 840
CELLS, CELL, GAP = 36, 10, 2          # pixel bar: 36 squares per row
ROW_H, TOP = 30, 92


def collect(login, token, ignore):
    repos = [r for r in list_repos(login, token) if not r.get('fork') and r['owner']['login'] == login]
    total = {}
    for repo in repos:
        try:
            langs, _ = _request(f'{API}/repos/{repo["full_name"]}/languages', token)
        except urllib.error.HTTPError as e:
            if e.code in (409, 404, 403, 451):
                continue
            raise
        for name, size in langs.items():
            if name.lower() not in ignore:
                total[name] = total.get(name, 0) + size
    return len(repos), total


def render(items, rest, theme, font, n_repos):
    v = VARS[theme]
    whole = sum(sz for _, sz in items) + rest or 1
    parts = items + ([('Other', rest)] if rest else [])
    biggest = max((sz for _, sz in parts), default=1)

    rows = []
    for i, (name, size) in enumerate(parts):
        y = TOP + i * ROW_H
        lit = max(1, round(CELLS * size / biggest))  # bar length relative to the top language
        fill = 'var(--yel)' if i == 0 else 'var(--pink)'
        cells = ''.join(
            f'<rect x="{270 + c * (CELL + GAP)}" y="{y - CELL}" width="{CELL}" height="{CELL}" '
            + (f'fill="{fill}" class="px" style="animation-delay:{i * 80 + c * 15}ms"/>' if c < lit else 'class="off"/>')
            for c in range(CELLS))
        rows.append(f'<text class="nm" x="52" y="{y}">{name.upper()}</text>{cells}'
                    f'<text class="pc" x="788" y="{y}" text-anchor="end">{100 * size / whole:.3f}%</text>')

    h = TOP + len(parts) * ROW_H + 24
    css = (font +
           'text{font-family:jbm,ui-monospace,monospace;fill:var(--ink)}'
           'rect{shape-rendering:crispEdges}'
           '.ttl{font-size:13px;font-weight:800;letter-spacing:3px;fill:var(--paper)}'
           '.sml{font-size:11px;font-weight:700;letter-spacing:1px;fill:var(--muted)}'
           '.nm{font-size:13px;font-weight:800;letter-spacing:1px}'
           '.pc{font-size:13px;font-weight:800;fill:var(--muted)}'
           '.off{fill:var(--muted);opacity:.15}'
           '.px{animation:on .3s steps(1) both}'
           '@keyframes on{from{opacity:0}to{opacity:1}}'
           '@media (prefers-reduced-motion:reduce){.px{animation:none}}')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'role="img" aria-label="most used languages, private repos included">'
            f'<style>{css}</style>'
            '<defs><pattern id="ht" width="10" height="10" patternUnits="userSpaceOnUse">'
            '<rect x="4" y="4" width="3" height="3" fill="var(--dot)"/></pattern></defs>'
            f'<rect width="{W}" height="{h}" fill="var(--paper)"/>'
            f'<rect width="{W}" height="{h}" fill="url(#ht)" opacity=".12"/>'
            f'<rect x="30" y="30" width="788" height="{h - 44}" fill="var(--ink)"/>'
            f'<rect x="22" y="22" width="788" height="{h - 44}" fill="var(--panel)" stroke="var(--ink)" stroke-width="4"/>'
            f'<rect x="22" y="22" width="300" height="30" fill="var(--ink)"/>'
            f'<text class="ttl" x="36" y="42">MOST USED LANGUAGES</text>'
            f'<text class="sml" x="788" y="42" text-anchor="end">{n_repos} REPOS · INCL. PRIVATE</text>'
            + ''.join(rows) + '</svg>\n')
    for k, c in v.items():  # plain colours: one file per theme, works in every SVG viewer
        svg = svg.replace(f'var(--{k})', c)
    return svg


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python langs.py OUT_DIR')
    out = sys.argv[1]
    token = os.environ.get('STATS_TOKEN') or os.environ.get('GITHUB_TOKEN')
    login = os.environ.get('GITHUB_REPOSITORY_OWNER') or 'Saos-EBB'
    top = int(os.environ.get('LANGS_TOP') or 8)
    ignore = {s.strip().lower() for s in (os.environ.get('LANGS_IGNORE', 'HTML,CSS')).split(',') if s.strip()}

    n_repos, total = collect(login, token, ignore)
    ranked = sorted(total.items(), key=lambda kv: kv[1], reverse=True)
    items, rest = ranked[:top], sum(s for _, s in ranked[top:])

    os.makedirs(out, exist_ok=True)
    font = font_css()
    for theme, name in (('light', 'langs.svg'), ('dark', 'langs-dark.svg')):
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(render(items, rest, theme, font, n_repos))

    whole = sum(total.values()) or 1
    with open(os.path.join(out, 'langs.json'), 'w', encoding='utf-8') as f:  # raw values for panel.py
        json.dump({'repos': n_repos, 'langs': [[n, 100 * s / whole] for n, s in ranked[:top]]}, f)

    print(f'login {login} | repos {n_repos} | ignored {sorted(ignore)}')
    print(' '.join(f'{n}:{100 * s / whole:.3f}%' for n, s in ranked[:top]))


if __name__ == '__main__':
    main()
