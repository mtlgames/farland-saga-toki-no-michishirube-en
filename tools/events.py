"""Event scripts, files 309-326 = chapter 0-17 (docs/re/events.md).

    python -X utf8 tools/events.py dis CHAPTER        -> every event of the chapter, one op per line
    python -X utf8 tools/events.py find OP [SUB]      -> where an op is used (hex, e.g. find 31 = shops)
    python -X utf8 tools/events.py messages           -> id, chapter, event, side, character, expression, nameplate
    python -X utf8 tools/events.py speakers           -> writes tools/debug/speakers.lua for the string viewer"""
import struct
import sys

import archive
import messages as pictures

N_CHAPTERS = 18
FIRST_FILE = 309
N_EVENTS = 0xC0
# op: (name, words after the op); an int is a fixed count, "0"/"4" a list up to and including that value
OPS = {
    0x01: ("wait_ms", 1), 0x02: ("fade_in", 1), 0x03: ("fade_out", 1), 0x04: ("face_top", "face"),
    0x05: ("face_bottom", "face"), 0x06: ("message", 1), 0x07: ("unit_pose", 2), 0x08: ("unit_anim", 3),
    0x09: ("wait_fade", 0), 0x0A: ("map", 1), 0x0B: ("place_enemies", 1), 0x0C: ("camera", 2),
    0x0D: ("camera_unit", 1), 0x0E: ("music", 1), 0x0F: ("music_fade", 2), 0x10: ("sound", 1),
    0x11: ("wait_unit", 1), 0x12: ("scroll", 5), 0x13: ("spawn_pose", 4), 0x14: ("spawn", 3), 0x15: ("remove", 1),
    0x16: ("give_item", 2), 0x17: ("op17", 2), 0x18: ("op18", 1), 0x19: ("walk", "walk"), 0x1A: ("op1a", 1),
    0x1B: ("wait_music", 0), 0x1C: ("set_pos", 3), 0x1D: ("half_heal", 0), 0x1E: ("nop1e", 0), 0x1F: ("turn", 2),
    0x20: ("jump", 1), 0x21: ("unit_sprite", 1), 0x22: ("wait_scroll", 0), 0x23: ("all_done", 0),
    0x24: ("end_attack", 0), 0x25: ("face_to", 2), 0x26: ("nop26", 3), 0x27: ("if_eq", 2), 0x28: ("if_lt", 2),
    0x29: ("set", 2), 0x2A: ("add", 2), 0x2B: ("sub", 2), 0x2C: ("cmp", 2), 0x2D: ("clear_vars", 0),
    0x2E: ("call", 1), 0x2F: ("return", 0), 0x30: ("battle_mode", 0), 0x31: ("shop", "0"), 0x32: ("picture", 2),
    0x33: ("close_text", 0), 0x34: ("screen", 1), 0x35: ("heal", 0), 0x36: ("town", 0), 0x37: ("set_bit", 2),
    0x38: ("clear_bit", 2), 0x39: ("flip_bit", 2), 0x3A: ("test_bit", 2), 0x3B: ("stage", 2), 0x3C: ("event", 2),
    0x3D: ("nameplate", 1), 0x3E: ("condition_card", 1), 0x3F: ("condition_close", 0), 0x40: ("nop40", 0),
    0x41: ("op41", 1), 0x42: ("wait_ms2", 1),
}
SUB_WORDS = {
    0x00: 0, 0x01: 0, 0x02: 2, 0x03: 2, 0x04: 2, 0x05: 1, 0x06: 1, 0x07: 1, 0x08: 1, 0x09: 2, 0x0A: 1, 0x0B: 1,
    0x0C: 0, 0x0D: 2, 0x0E: 2, 0x0F: 2, 0x10: 1, 0x11: 1, 0x12: 1, 0x13: 0, 0x14: 0, 0x15: 0, 0x16: 1, 0x17: 1,
    0x18: 1, 0x19: 1, 0x1A: 2, 0x1B: 0, 0x1C: 1, 0x1D: 2, 0x1E: 1, 0x1F: 1, 0x20: 0, 0x21: 2, 0x22: 1, 0x23: 0,
    0x24: 1, 0x25: 2, 0x26: 1, 0x27: 0, 0x28: 0, 0x29: 0, 0x2A: 0, 0x2B: 1, 0x2C: 1, 0x2D: 1, 0x2E: 1, 0x2F: 1,
    0x30: 1, 0x31: 1, 0x32: 0, 0x33: 1, 0x34: 1, 0x35: 0, 0x36: 0, 0x37: 0, 0x38: 0, 0x39: 0, 0x3A: 0,
}
END, END_ATTACK, JUMP, RETURN, SUB = 0xFFFF, 0x24, 0x20, 0x2F, 0x00
LABELS = {0x20: 0, 0x27: 1, 0x28: 1, 0x2E: 0}  # op: which argument is an event number of the same chapter
FACE_TABLE = 0x80169A08  # u16 big-endian: portrait code of file 4303 + i


class Chapter:
    def __init__(self, n):
        self.n = n
        raw = (archive.ROOT / f"work/files/{FIRST_FILE + n:04d}.bin").read_bytes()
        self.words = struct.unpack(f">{len(raw) // 2}H", raw)
        self.events = {i: w // 2 for i, w in enumerate(self.words[:N_EVENTS]) if w}

    def op(self, pc):
        """(op, sub or None, args, next pc)"""
        w, at = self.words, pc + 1
        op, sub = w[pc], None
        if op == END:
            return op, None, (), at
        if op == SUB:
            sub, at = w[at], at + 1
            count = SUB_WORDS[sub]
        else:
            count = OPS[op][1]
        if count == "face":
            count = 2 if w[at] else 1
        elif count == "walk":
            count = w.index(4, at + 2) + 1 - at
        elif count == "0":
            count = w.index(0, at) + 1 - at
        return op, sub, w[at:at + count], at + count

    def event(self, number):
        """Yield (pc, op, sub, args) from an event's start to the end of its straight run."""
        pc = self.events[number]
        while pc < len(self.words):  # 0:31 points at the padding after the last event
            op, sub, args, nxt = self.op(pc)
            yield pc, op, sub, args
            if op in (END, END_ATTACK, JUMP, RETURN):
                return
            pc = nxt


def show(op, sub, args):
    name = "end" if op == END else f"sub_{sub:02x}" if op == SUB else OPS[op][0]
    signed = [a - 0x10000 if a > 0x7FFF else a for a in args]
    return " ".join([name, *map(str, signed)])


def portraits():
    """The (character, expression) pairs that have a portrait, in the order of files 4303.."""
    exe = archive.EXE.read_bytes()
    at = FACE_TABLE - archive.LOAD
    return [(exe[at + 2 * i] - 0x40, exe[at + 2 * i + 1]) for i in range(0x93)]


def messages():
    """[(id, chapter, event, side, character, expression, nameplate)] in script order.

    character 0: nobody shown. A character without a portrait for the expression gets a name box instead: for
    character 14 the nameplate picture 4277 + n ("?" when an earlier event chose it), else name strip character - 1."""
    out, faces = [], set(portraits())
    for n in range(N_CHAPTERS):
        c = Chapter(n)
        for e in c.events:
            who, plate, side = {}, "?", "bottom"
            for _, op, _, a in c.event(e):
                if op in (4, 5):
                    side = "top" if op == 4 else "bottom"
                    who[side] = tuple(a) if a[0] else (0, 0)
                elif op == 0x33:
                    who = {}
                elif op == 0x3D:
                    plate = a[0]
                elif op == 6:
                    face = who.get(side, (0, 0))
                    out.append((a[0], n, e, side, *face, plate if face[0] == 14 and face not in faces else ""))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == ["dis"]:
        c = Chapter(int(sys.argv[2]))
        for e in c.events:
            print(f"== {c.n}:{e}")
            for pc, *rest in c.event(e):
                print(f"  {pc:5d} {show(*rest)}")
    elif cmd == ["find"]:
        want = [int(x, 16) for x in sys.argv[2:]]
        for n in range(N_CHAPTERS):
            c = Chapter(n)
            for e in c.events:
                for pc, op, sub, a in c.event(e):
                    if [op, sub][:len(want)] == want:
                        print(f"{n}:{e} {pc} {show(op, sub, a)}")
    elif cmd == ["messages"]:
        for row in messages():
            print(*row, sep="\t")
    elif cmd == ["speakers"]:
        used = {row[0]: row for row in messages()}
        lines = ["-- Written by tools/events.py speakers: message id = {op, character, expression, nameplate}"]
        for i, *_ in pictures.messages():
            _, _, _, side, who, face, plate = used.get(i, (i, 0, 0, "bottom", 1, 65, ""))
            plate = f", {plate}" if plate not in ("", "?") else ""
            lines.append(f"[{i}]={{{4 if side == 'top' else 5},{who},{face}{plate}}},")
        (archive.ROOT / "tools/debug/speakers.lua").write_text(
            lines[0] + "\nreturn {\n" + "\n".join(lines[1:]) + "\n}\n", encoding="utf-8", newline="\n")
    else:
        sys.exit(__doc__)
