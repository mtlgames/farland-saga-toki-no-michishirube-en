# Translator brief - Farland Saga: Toki no Michishirube (PlayStation, 1999)

You translate part of the Japanese script of Farland Saga: Toki no Michishirube into English for a fan patch. It is a
light, fully voiced comedy strategy RPG that turns sincere from day 12; the heroine is Karin, a tomboy fire mage.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - voices, forms of address, running gags, shared pictures, example pairs. Match this voice.
2. `glossary.md` - rulings and binding terms (`build/terms_<batch>.txt` lists the rows your batch uses).
3. `docs/synopsis.md` - read the premise, who is who, the late reveals and the chapters of your batches (ids: 5042 is
   chapter 5). Don't give a reveal away early; keep early lines consistent with what comes later.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese` - ` / ` is a line break of the Japanese box, often in the middle of a word:
translate the box as one utterance. Limit: 3 lines of 194 px, about 115 letters. Lines are in story order apart from the few
the synopsis lists; use neighbours for context. Some boxes are fragments of one sentence - make the pieces read in
sequence. Missing ids repeat an earlier line's picture and take its English: `work/read/chNN.txt` shows the whole
chapter with them (`[=id]`), and `python -X utf8 tools/batches.py pairs <batch> --out work/tl/<batch>.pairs.txt` shows your
output in context.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Straight quotes, `...`, and `—` for a break-off. The build wraps lines by
itself: write `\n` only where a break must fall (rare).

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit "text" --box dialogue`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible: use the voice table's English devices for each speaker, in most of their lines, not only the first. A
  line any speaker could have said is a mistake.
- It is spoken comedy: write what an English voice actor could say. No stock translationese ("As expected of...", "It
  can't be helped", "That person", "I'll do my best!").
- The boxes are generous. Never cut meaning to save space. If a line can't fit without losing meaning, keep the meaning
  and report it as `LONG: id`.
- Use names and terms exactly as in the glossary; no abbreviations.
- Honorifics stay as the style reference's address table says. Punctuation: 『』 -> "...", ・・・ -> `...`, ！？ -> `!?`,
  （ ） thoughts stay in ( ), a box of dots -> `.....`.
- Emphasis: capitals on one word at most in a box, apart from screams.
- Pronouns: Lulu, Catherine and the lost child are "she".

## Consistency
Never edit `glossary.md`, `tools/` or `script/`. For a recurring name or term not in the glossary, pick a form, use it
consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
