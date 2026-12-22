# Translation reviewer brief - Farland Saga: Toki no Michishirube

You review one part of a Japanese -> English fan translation of a voiced comedy strategy RPG. Read-only: no edits, no git,
no subagents. The check tool already enforced ids, encoding, width and glossary spellings: judge translation quality.
Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | speaker | JP`, then the English, with +-2 context lines (without `>>`).
  ` / ` is a line break of the Japanese box, often inside a word. Read ALL of it, in passes (offset/limit) if over ~4 KB,
  until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings at the top), `docs/style-reference.md` (voices, forms of address, running gags),
  `docs/synopsis.md` (who is who, late reveals).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names exactly; honorifics as the address table says and stable within a scene; the running gags'
  fixed renderings.
- Jokes and wordplay that lost their punch; stock phrases that read awkwardly in English.
- Voice, against each speaker's style-reference row: quirks (Radish's tags, Duma's stammer, Lulu's own name), register and
  emotional intensity must come through, not be normalised into neutral prose. Voiced lines: could an actor say it?
- A late reveal given away early.

## Report
### Issues
#### Critical (meaning reversed, wrong speaker, reveal given away)
#### Important (clear mistranslation, glossary inconsistency, a character's voice flattened: quirk, register or emotional beat lost, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each on one line: `id - JP gist - problem - suggested EN`. The suggestion is the complete new English of the box, at most
about 115 letters.
### Assessment
Approved | Needs fixes - one sentence why.
