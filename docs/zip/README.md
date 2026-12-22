# Farland Saga: Toki no Michishirube - English translation v{VERSION}

Unofficial English fan translation of **Farland Saga: Toki no Michishirube** (PlayStation, TGL, 1999). This zip holds a
patch and this file. It holds no game data: you need your own dump of the Japanese disc. Please don't share or ask for
pre-patched discs.

## The disc you need

`Farland Saga - Toki no Michishirube (Japan).bin` (serial SLPS-01903, one MODE2/2352 track):

- {BASE}
- MD5 e6ab877ae3e5cf405d73ddc22ed915c9

## How to patch

The patch is an xdelta file for the `.bin`, not the `.cue`.

1. **With a program:** open Delta Patcher (or any xdelta3 front end), choose your `.bin` as the original file and
   `FarlandSaga-TokiNoMichishirube_EN_v{VERSION}.xdelta` as the patch, then apply it.
   **On the command line:**
   `xdelta3 -d -B 281875440 -s "Farland Saga - Toki no Michishirube (Japan).bin" FarlandSaga-TokiNoMichishirube_EN_v{VERSION}.xdelta farland-saga_en.bin`
2. Name the patched disc `farland-saga_en.bin` and put a text file called `farland-saga_en.cue` beside it:

   ```
   FILE "farland-saga_en.bin" BINARY
     TRACK 01 MODE2/2352
       INDEX 01 00:00:00
   ```
3. Open the `.cue` in your emulator.

The patched `.bin` should be {PATCHED}. If the patcher reports a checksum or source error, your dump is a different one.

## Before you play

- **Start from a cold boot.** Savestates made on the Japanese disc or on another version of the patch keep showing old
  Japanese text. Use memory card saves instead.
- Circle confirms and cross cancels, as on the Japanese disc. Start opens the title menu.
- Keep Voices on in the options. With voices off, lines spoken over a full-screen picture close by themselves in under a
  second; the Japanese disc does the same.
- Tested in PCSX-Redux with a Japanese BIOS (SCPH-5500). Not tested on a real console.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story (all chapters, town talk, ending) | Translated |
| Menus, items, spells, enemies, battle and memory card messages | Translated |
| Profile cards, goals, day cards, other pictures with text | Translated |
| Credits | Translated; some staff names are guessed readings |
| Title logo | 時の道標 kept, the rest is English in the original |
| Voices and songs | Japanese (the text of the story's voiced lines is translated) |

Known issues: none known. Report what you find:
https://github.com/mtlgames/farland-saga-toki-no-michishirube-en/issues

## Credits

Translation, tools and redrawn graphics were made with extensive AI assistance (Claude by Anthropic). Font: drawn for
this project; some pictures use Liberation Sans and Serif (SIL OFL 1.1).

Farland Saga is (c) TGL; this project is not affiliated with them.
