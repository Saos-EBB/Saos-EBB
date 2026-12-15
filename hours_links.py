"""Panel + song row under it (same paragraph, no gap): 24 cells (hour + note), each linked to the top song of that hour.

Usage: python hours_links.py [HOURS_JSON]   (default: kev-me's data/music/hours.json on GitHub)
Writes assets/cells/NN.svg + NN-off.svg and rewrites the block between the hours markers in README.md.
Re-run when kev-me's hours.json changes. Stdlib only.
"""
import html
import json
import os
import re
import sys
import urllib.request

SRC = 'https://raw.githubusercontent.com/Saos-EBB/kev-me/main/data/music/hours.json'
RAW = 'https://raw.githubusercontent.com/Saos-EBB/Saos-EBB/main/assets/cells'
START, END = '<!-- hours:start -->', '<!-- hours:end -->'
W, H = 880, 44
C = dict(bg='#05070d', line='#1e293b', blue='#38bdf8', pink='#f472b6', off='#475569', offnote='#334155')


def cell(h, on):
    x0, x1 = round(h * W / 24), round((h + 1) * W / 24)  # widths add up to exactly 880
    w = x1 - x0
    num, note = (C['blue'], C['pink']) if on else (C['off'], C['offnote'])
    edge = f'<rect x="{w - 1}" width="1" height="{H}" fill="{C["line"]}"/>' if h < 23 else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}">'
            f'<rect width="{w}" height="{H}" fill="{C["bg"]}"/>{edge}'
            f'<text x="{w / 2}" y="19" text-anchor="middle" font-family="ui-monospace,monospace" font-size="12" '
            f'font-weight="700" fill="{num}">{h:02d}</text>'
            f'<text x="{w / 2}" y="36" text-anchor="middle" font-family="ui-monospace,monospace" font-size="14" '
            f'fill="{note}">♪</text></svg>\n')


def block(hours):
    out = []
    for h, songs in enumerate(hours):
        if songs:
            t = html.escape(f'{h:02d}:00 · {songs[0]["title"]}', quote=True)
            out.append(f'<a href="https://www.youtube.com/watch?v={songs[0]["id"]}" title="{t}">'
                       f'<img src="{RAW}/{h:02d}.svg" alt="{t}"></a>')
        else:
            out.append(f'<img src="{RAW}/{h:02d}-off.svg" alt="{h:02d}:00 · no song">')
    panel = ('<img alt="SAOS, Kevin Schaberl: stats, latest commits, languages and commits by hour" '
             'src="https://raw.githubusercontent.com/Saos-EBB/Saos-EBB/output/panel.svg">')
    return f'{START}\n<p align="center">{panel}<br>{"".join(out)}</p>\n{END}'


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SRC
    data = json.load(urllib.request.urlopen(src) if src.startswith('http') else open(src, encoding='utf-8'))
    os.makedirs('assets/cells', exist_ok=True)
    for h in range(24):
        for on, sfx in ((True, ''), (False, '-off')):
            with open(f'assets/cells/{h:02d}{sfx}.svg', 'w', encoding='utf-8', newline='\n') as f:
                f.write(cell(h, on))
    readme = open('README.md', encoding='utf-8').read()
    if START not in readme:
        sys.exit(f'{START} ... {END} not found in README.md')
    new = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda _: block(data['hours']), readme, flags=re.S)
    open('README.md', 'w', encoding='utf-8', newline='\n').write(new)
    print(f'README.md + assets/cells updated from {src} (stand {data.get("stand")})')


if __name__ == '__main__':
    main()
