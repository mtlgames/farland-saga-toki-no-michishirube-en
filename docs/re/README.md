# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `archive.md` | FS2_FILE.DAT directory, loaders, file kinds, free space | directory verified; free space is a candidate |
| `dialogue.md` | message ids, pointer tables, picture and voice block | verified |
| `events.md` | event scripts (who speaks each line), RAM map | verified, one guess |
| `strips.md` | names, labels, descriptions, day and stage titles; the save title | layouts verified, some uses guessed |
| `text.md` | the font, reading the pictures into `script/`, dialogue pixel values | verified |
| `boxes.md` | how English is drawn, the measured limit of every box and the scene that shows it | verified |
| `graphics.md` | screen and sprite formats, list of all Japanese drawn as graphics | formats verified; survey from files, short tour |
