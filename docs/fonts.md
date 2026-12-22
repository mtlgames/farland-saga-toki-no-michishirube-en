# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tbl/font_en.txt` | drawn for this project | MIT, same as repo | yes | dialogue, names, descriptions, day cards (`tools/font.py`) | - |
| `fonts/LiberationSans-Bold.ttf`, `fonts/LiberationSerif-Regular.ttf` | https://github.com/liberationfonts/liberation-fonts 2.1.5 | SIL OFL 1.1 (`fonts/LICENSE-Liberation.txt`) | yes, as rendered pixels | profile cards, ending lines, company line, game over (`tools/art.py`, `tools/gfx_over.py`) | drawn at 1 bit or softened, some words slanted |
