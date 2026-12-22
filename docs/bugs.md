# Playtest reports

Agent playtest of the release candidate, 2026-12-22/23: every chapter played from its start state or carried over from the
one before, cheat on (`tools/debug/cheat.lua`), sessions in `work/playtest/p*` (not in git). `[x]` = fixed, or ruled not a
bug with the evidence. No freeze, Japanese text or overflow was found in the build.

## Fixed
- [x] "Al!" read as "All" in every chapter: one empty column more between l and ! (`gap` in `tools/font.py`, 48 lines).
- [x] 5031, Alice about Radish, who is not there: "you" -> "she".
- [x] 6030, 6036, Thorn: questions printed as statements.
- [x] 6070 "CHEAPSKATE!!" where no money is meant -> "SPOILSPORT!!".
- [x] 2247 "I'M", 4051 "Welcome. And may I", 4119 "(Eeeeeng...)", 7117 "Yeah..." as answer to no question, 17120 "you are, too?",
  17199 "no longer ... any further".
- [x] From the review of the tables: itemdesc:19, 64, 74, spelldesc:4, unitdesc:60.

## Ruled not a bug
- [x] "2000 Gold", "500 Gold" in a wide font: the game draws number and word itself; the original looks the same
  (`work/qa/tour_jp/scene_money.png`).
- [x] Gap before the number in "reached level  7!" and "12  experience points": the game right-aligns numbers in a fixed field.
- [x] "learned Flash" has no "!" and "reached level 7!" has: the spell's name is drawn behind the label, so the label can't end it.
- [x] Effects box: columns touch, last number at the border. Same in the original (`tour_jp/scene_shop_arms_effects.png`).
- [x] With Voices off, talk over the full-screen town picture closes by itself in under a second (2, 3, 5, 9, 10, 15). The original
  does the same on the same frames: event 15:7 shows its three pages at frames 1146, 1164 and 1186 on both discs.
- [x] The same sentence on two pages (1137/1196, 6148/6155): two messages of the script, repeated in the Japanese too.
- [x] A page that ends in the middle of a sentence (10, 15, 16, 17): the Japanese splits the sentence at the same place.
- [x] Gaston's "her owner ... don't know": his dialect (`docs/style-reference.md`).
- [x] Night town without a place to choose at the end of chapters 4 and 6: only from a warped start. Events 1:0 and 3:90 open
  place 1 (the Inn) and it stays open; the warp skips them. Carried over from chapter 5, chapter 6 ends at the Inn and
  chapter 7 begins (session p05, steps 0106-0109).

## Caused by the cheat or the warp
- Unarmed parties, enemies out of reach after `select`, pictures of removed enemies, the last battles looping, a state that
  loads frozen when it was saved in the middle of a disc read.
