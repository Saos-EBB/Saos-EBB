"""Rewrite the clickable commit-hour block in README.md: every bar links to the top song of that hour.

Usage: python hours_links.py [HOURS_JSON]   (default: kev-me's data/music/hours.json on GitHub)
Re-run when kev-me's hours.json changes. Stdlib only.
"""
import html
import json
import re
import sys
import urllib.request

SRC = 'https://raw.githubusercontent.com/Saos-EBB/kev-me/main/data/music/hours.json'
RAW = 'https://raw.githubusercontent.com/Saos-EBB/Saos-EBB/output/hours'
START, END = '<!-- hours:start -->', '<!-- hours:end -->'


def pic(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RAW}/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="{RAW}/{name}.svg">'
            f'<img alt="{alt}" src="{RAW}/{name}.svg"></picture>')


def block(hours):
    cells = []
    for h, songs in enumerate(hours):
        if songs:
            s = songs[0]
            t = html.escape(s['title'], quote=True)
            cells.append(f'<a href="https://www.youtube.com/watch?v={s["id"]}" target="_blank" title="{h:02d}:00 · {t}">'
                         + pic(f'{h:02d}', f'{h:02d}:00 · {t}') + '</a>')
        else:
            cells.append(pic(f'{h:02d}', f'{h:02d}:00'))
    return (f'{START}\n<p align="center">{pic("head", "commits by hour of day")}<br>'
            + ''.join(cells) + f'</p>\n{END}')


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SRC
    data = json.load(urllib.request.urlopen(src) if src.startswith('http') else open(src, encoding='utf-8'))
    readme = open('README.md', encoding='utf-8').read()
    new = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda _: block(data['hours']), readme, flags=re.S)
    if new == readme and START not in readme:
        sys.exit(f'{START} ... {END} not found in README.md')
    open('README.md', 'w', encoding='utf-8', newline='\n').write(new)
    print(f'README.md updated from {src} (stand {data.get("stand")})')


if __name__ == '__main__':
    main()
