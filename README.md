# Farland Saga: Toki no Michishirube English translation

Unofficial English fan translation of **Farland Saga: Toki no Michishirube** (PlayStation, TGL, 1999): the source text
and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Screenshots

<p>
  <img src="docs/screenshots/01-title.png" alt="Title screen" width="49%">
  <img src="docs/screenshots/02-dialogue.png" alt="Dialogue" width="49%">
  <img src="docs/screenshots/03-town.png" alt="Town map" width="49%">
  <img src="docs/screenshots/04-shop.png" alt="Weapon shop" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Dialogue / story (all chapters, town talk, ending) | Translated |
| Menus, items, spells, enemies, battle and memory card messages | Translated |
| Profile cards, goals, day cards, other pictures with text | Translated |
| Credits | Translated; some staff names are guessed readings |
| Title logo | 時の道標 kept, the rest is English in the original |
| Voices and songs | Japanese (the text of the story's voiced lines is translated) |

Known issues: none known. See [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | unittest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/farland-saga-toki-no-michishirube-en
cd farland-saga-toki-no-michishirube-en
# copy your dump to: rom/Farland Saga - Toki no Michishirube (Japan).bin and .cue
#   (.bin: 281875440 bytes, SHA-1 6645833cacb1301d585b1428df94487c99e9bb34; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/farland-saga_en.cue + .bin
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is TGL's and is included only so
the translation can be checked against it. Farland Saga is (c) TGL; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
