# Archive: FS2_FILE.DAT

Tool: `tools/archive.py` (`list`, `unpack` to `work/files/NNNN.bin`). Test: `tests/test_formats.py`.

## Layout
- **verified** (test; the sectors in the `loadlog.lua` boot log are directory entries): no header, no compression, 2048-byte sectors. The
  directory is a u16 table of start sectors in the EXE at 0x801C4F68 (file offset 0x5C768 - see `archive.TABLE`).
  File `i` runs from entry `i` to entry `i+1`; 4,450 files, sectors 0 to 0x74FC.
- **verified** (`FUN_80187c6c`): after them come 17 pairs of u16 for the chapters. Values wrap past 0xFFFF; the EXE adds
  0x10000 at each wrap and stores the results at 0x801D0B90.
- **verified**: each pair bounds a block of 882 sectors that is byte-identical in all 17 chapters. The chapter's messages
  follow it, up to the next chapter's block (`dialogue.md`). **guess**: shared voice clips, read by `FUN_80188090`.
- EXE file offset = RAM address - 0x80169000 + 0x800.

## Routines (**verified** in the decompilation)
| Address | Does |
|---|---|
| 80187a64 | read(dest, sector, count): every load goes through it; `tools/debug/loadlog.lua` hooks it |
| 80187d4c | size in bytes of file i |
| 80187d84, 80187e70 | load file i |
| 80187f54 | load a message by id |

Decompile again: `tools/ghidra/DecompAll.java` (command in its header), then `tools/ghidra/fn.py ADDR`.

## File kinds
| Files | Kind |
|---|---|
| 0-22, 241-252, 254-288, 300-304, 307-308, 626-724, 726-751, 755, 758-769, 771-807, 811-828, 1170-1217 | tile screens (`graphics.md`) |
| 23-26, 305, 306, 770, 4278-4302 | 8bpp pictures stored row by row |
| 28-68 | battle effects: sprite blocks at the sector offsets in the first sector |
| 70-133 | sound banks (26 hold a `pBAV` header) and, **guess**, sequences |
| 134-240, 756 | VAG samples |
| 253, 757, 808-810 | no text seen; 253 is a set of 8bpp animation frames (**guess**), 752 and 754 are palettes |
| 289-299, 1218-4272 | sprites |
| 309-326 | event scripts, chapter 0-17 (`events.md`) |
| 327-545 | stage data (**guess**: 327-399 start with small numbers) |
| 546-625 | scenery pieces, 8bpp, 256 wide |
| 725 | a tile screen cut 4 bytes short; `screens.py` skips it |
| 829-1147, 1151-1169 | 1bpp text (`strips.md`) |
| 1148-1150 | small portraits, cursors, digits |
| 4303-4449 | dialogue portraits, 8bpp, 120 wide |

## Free space
- **Candidate**, not proven free: sectors 0x189DC to 0x1D2B0 (18,644 sectors, 38 MB) at the end. They hold an older copy
  of chapter 17: 220 of its 222 message pictures equal tabled ones, its timing table has one extra entry, and no table
  or 32-bit constant in the EXE points there. Before use: fill with 0xFF and play a chapter 17 scene.
- A file can grow only by moving everything after it, or by pointing its directory entry elsewhere; entry `i+1` is also
  the end of file `i`, so a single file can't be moved alone. Every text picture fits its old size, so nothing needs to.
