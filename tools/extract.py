"""Write the Japanese of every text on the disc to script/ (docs/re/text.md). English already there is kept.

    python -X utf8 tools/extract.py

script/ch01.json .. ch17.json: dialogue by chapter; script/<group>.json: the strips; script/save.json: the save title.
Entry: id, jp, en, box (text group); dialogue also has speaker, event, and dup (an earlier message with the same
picture)."""
import json

import archive
import events
import glyphs

SCRIPT = archive.ROOT / "script"
SAVE_TITLE, SAVE_BYTES = 0x801CBA8C - archive.LOAD, 64  # the card's title field; the EXE holds 56 bytes and padding
# Nameplate pictures 4278.. (docs/re/graphics.md), shown for character 14
PLATES = ("コック ウェイトレス 船乗り ゴロツキＡ ゴロツキＢ ゴロツキたち 全員 エリザベス カシム ノーラ "
          "サーラ＆アリス＆ラディッシュ 司会者 ジュリア 親方 バイパー 船員 ゴロツキ サーラ＆ラディッシュ チンピラＡ "
          "チンピラＢ 盗賊 寝不足のゴロツキ ギルドマスター サーラの父親 カリン＆アル").split()


# Portraits of character 14 by expression, named by their lines (guess: 69 is the girl Sohn remembers in 12046-12054)
FACES = {67: "ウェイトレス", 68: "エリザベス", 69: "ソーンの思い出の少女", 70: "ウェイトレス", 71: "ウェイトレス"}

# The party's classes also stand in the narrow panel beside every menu (docs/re/strips.md)
CLASSES = {f"unit:{n}" for n in (0, 1, 2, 3, 4, 5, 6, 37, 62)}


def speaker(character, expression, plate):
    if character == 14:
        return "?" if plate == "?" else PLATES[plate - 1] if plate else FACES[expression]
    return glyphs.decode(f"name:{character - 1}")[0] if character else ""


def save_title():
    raw = archive.EXE.read_bytes()[SAVE_TITLE:SAVE_TITLE + SAVE_BYTES]
    return raw[:raw.index(0)].decode("shift_jis")


def documents():
    """{file name: [entry]}"""
    out, first, shown = {}, {}, {}
    for i, chapter, event, _, *who in events.messages():
        shown.setdefault(i, {"speaker": speaker(*who), "event": f"{chapter}:{event}"})
    for key, ink in glyphs.pictures().items():
        text, _ = glyphs.decode(key)
        if not text:
            continue
        entry = {"id": key, "jp": text, "en": ""}
        if ":" in key:
            group = key.split(":")[0]
            entry["box"] = "unitclass" if key in CLASSES else group
            out.setdefault(group, []).append(entry)
            continue
        entry |= {"box": "dialogue"} | shown.get(int(key), {"speaker": "", "event": ""})
        original = first.setdefault(ink.tobytes(), key)
        if original != key:
            entry["dup"] = original
        out.setdefault(f"ch{int(key) // 1000:02d}", []).append(entry)
    days = {}
    for (key, _), text in glyphs.by_eye().items():
        if key.startswith("day:"):
            days.setdefault(key, []).append(text)
    out["day"] = [{"id": k, "jp": "\n".join(v), "en": "", "box": "day"} for k, v in days.items()]
    out["save"] = [{"id": "save:0", "jp": save_title(), "en": "", "box": "save"}]
    return out


if __name__ == "__main__":
    SCRIPT.mkdir(exist_ok=True)
    docs = documents()
    for name, entries in docs.items():
        path = SCRIPT / f"{name}.json"
        if path.exists():
            old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))}
            entries = [old.get(e["id"], {}) | e | {"en": old.get(e["id"], {}).get("en", "")} for e in entries]
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(docs), "files,", sum(map(len, docs.values())), "entries")
