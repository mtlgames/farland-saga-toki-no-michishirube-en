# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D7 come from the owner's harness prompt (D4 is the skill's default, which the prompt leaves unchanged).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-22 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-22 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-22 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-22 | Abbreviations | engine work first (default), abbreviate | Default: engine work first |
| D5 | 2026-12-22 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version |
| D6 | 2026-12-22 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints. Never `gh release create`, never change the repo's visibility (for v1.0 replaced by D10) |
| D7 | 2026-12-22 | Review agent | any `agent:model:effort` | `antigravity:gemini-4-neon-high`; replaced by D8 |
| D8 | 2026-12-22 | Review agent, replaces D7 | any `agent:model:effort` | `claude:claude-opus-5-6:high` (the harness prompt says its setting wins over D7) |
| D9 | 2026-12-22 | Title logo 時の道標 (files 288, 251) | redraw, keep | Keep: D5 keeps the original logo when no official English one exists; FARLAND SAGA in it is English already |
| D10 | 2026-12-25 | Publish v1.0 | public repo, private repo | Publish the release and make the repo public. Later releases still need the user's word |
| D11 | 2026-12-25 | Clean up after publishing | delete everything `tools/clean.py` lists, keep what can't be rebuilt | Delete everything, playtest cards, savestates and reports included; the findings are in `docs/bugs.md` |
