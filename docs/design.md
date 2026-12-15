# Design

## Tokens
- Fonts: JetBrains Mono (embedded, `fonts/jetbrains-mono-latin.woff2`) in the panel; song cells use `ui-monospace` (embedding the font in 24 files would be too big).
- Sizes (px): 12 label (bold, letter-spacing 2) · 13 small · 14 row · 15 sub · 30 number · 34 title
- Colours: bg `#05070d` · panel `#0b0f1a` (88 % opacity over the rain) · line `#1e293b` · text `#f8fafc` · muted `#94a3b8` · blue `#38bdf8` · pink `#f472b6`
- Spacing: 16 px between boxes, 20–24 px inner padding

## Components
- **Panel** (`panel.py`, 880 px wide, always dark): the whole profile as one image. Matrix rain at 35 % behind everything, boxes with a 2 px border, 32 px margin, 24 px gaps, 140 px of rain at the bottom. The game is inlined as its own card.
- **Photo:** 196×297 (image proportions, never cropped). a blue, b pink, c black-and-white + blue frame + scanlines; rotates by UTC hour.
- **Pixel bars** (languages): 18 cells of 10 px, top language blue, the rest pink.
- **Hour chart:** peak hour pink, otherwise blue, opacity by value.
- **Song cells** (`assets/cells`, 24×40 px): hour + ♪, linked; no song = grey, no link. Always 2 rows of 12 (288 px wide, fits a 320 px phone).

## Decisions
- 2026-12-15: everything visual in one image, all links at the bottom (song links in 2 rows, website, mail). Reason: continuous rain background; links inside images don't work.
- 2026-12-15: README as one dark panel + song row + game + links (mockup B2). Reason: one look instead of 4 separate blocks.
- 2026-12-15: matrix rain as the main animation, plus the game (variant B).
- 2026-12-15: photo = drawn selfie from kev-me, cropped to Kevin only; rotating a/b/c every hour (true randomness on reload is not possible in a README image).
- 2026-12-15: links can't open in a new tab (GitHub removes `target`), and iframe/video/audio are blocked; tested via the rendered README.
