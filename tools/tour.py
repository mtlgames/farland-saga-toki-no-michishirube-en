"""QA tour (docs/debug.md, Tour): run every scene, message and strip on a disc, check them, make the reviewers' sheets.

    python -X utf8 tools/tour.py run [--jp] [SCENE ..]  -> work/qa/cover/en|jp/<scene>/: log and shots. A scene whose
                                                          disc did not change is skipped unless it is named.
    python -X utf8 tools/tour.py check                  -> all runs there and on this disc, every text whole, all covered
    python -X utf8 tools/tour.py sheets                 -> work/qa/tour/*.png, twins of the original in work/qa/tour_jp

A full run is about 230 cold boots; start it in the background."""
import hashlib
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

import archive
import cover
import insert
import messages
import seen
import strips
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool  # noqa: E402

ROOT = archive.ROOT
DISCS = {"en": "build/farland-saga_en.cue", "jp": "rom/Farland Saga - Toki no Michishirube (Japan).cue"}
OUT = {"en": ROOT / "work/qa/cover/en", "jp": ROOT / "work/qa/cover/jp"}
SHEETS = {"en": ROOT / "work/qa/tour", "jp": ROOT / "work/qa/tour_jp"}
VIEW = {"item": 30, "itemdesc": 30, "spell": 32, "spelldesc": 35, "unit": 25, "unitdesc": 20, "name": 30, "status": 12,
        "stage": 25, "user": 12, "name_wa": 1}  # strips a run
# scenes that move on by themselves: a shot every so many frames, kept if this share of the pixels changed
MOVING = {"credits": (200, 0.02), "ending": (120, 0.05), "poem": (60, 0.005), "attract": (30, 0.3), "boot": (30, 0.02),
          "next_turn": (20, 0.1)}
CARD, LABELS = "card_34_59", "labels_0_147"  # viewers of the messages about the memory card and of the menus' labels
FRAMES = 20000


def scenes():
    lines = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    return [n for n in (x.split("\t")[0] for x in lines if x and x[0] != "#") if not n.startswith(("msg_", "view_"))]


def views():
    out = [CARD, LABELS]
    last = {g: max(int(i.split(":")[1]) for i in insert.script() if i.startswith(g + ":")) for g in VIEW}
    for group, size in VIEW.items():
        out += [f"view_{group}_{a}_{min(a + size - 1, last[group])}" for a in range(0, last[group] + 1, size)]
    return out


class Inputs:
    """What a run depends on, as one hash: the program, the debug scripts, and every file, message and strip its log
    says it read. A text or picture changed later makes only the scenes stale that showed it. Not in it: scenes.lua;
    run a scene changed there by name, which never skips."""

    def __init__(self, disc):
        self.out = OUT[disc]
        tree = ROOT / "work/build/farland-saga_en/tree" if disc == "en" else archive.EXE.parent
        self.dat = tree / archive.DAT.name
        built = (ROOT / DISCS[disc]).with_suffix(".bin")
        if disc == "en" and built.stat().st_mtime < self.dat.stat().st_mtime:
            sys.exit(f"{built} is older than the files it is made of: run tools/build.py")
        self.files = archive.directory()[0]
        self.messages = {i: sector for i, sector, _ in messages.messages()}
        self.fixed = hashlib.sha1((tree / archive.EXE.name).read_bytes())
        for name in ("warp.lua", "drawn.lua", "speakers.lua"):
            self.fixed.update((ROOT / "tools/debug" / name).read_bytes())

    def place(self, address):
        """(offset, length) in the big file of what stands behind a logged address, or None."""
        kind, n = address >> 20, address & 0xFFFFF
        if kind == 0 and n in self.messages:
            return self.messages[n] * 2048, 2 * 2048
        if kind == 1:
            stride = next(s for lo, hi, s in strips.GROUPS.values() if lo <= n < hi)
            return self.files[strips.STRIPS][0] * 2048 + n, stride * 16
        if kind == 2 and n not in (strips.STRIPS, strips.STAGES) and n < len(self.files):  # those two: strip by strip
            return self.files[n][0] * 2048, (self.files[n][1] - self.files[n][0]) * 2048
        if kind == 3:
            return self.files[strips.STAGES][0] * 2048 + n * 0x130, 0x130

    def __call__(self, name):
        log = self.out / name / "log.txt"
        if not log.is_file():
            return "no log"
        read = {int(x[5:], 16) for x in log.read_text(encoding="utf-8", errors="replace").splitlines() if x[:5] == "TEXT "}
        h = self.fixed.copy()
        with open(self.dat, "rb") as f:
            for at, size in filter(None, map(self.place, sorted(read))):
                f.seek(at)
                h.update(f.read(size))
        return h.hexdigest()


def run(disc, names):
    key, out = Inputs(disc), OUT[disc]

    def one(name):
        folder = out / name
        if folder.is_dir():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        every = ["--shot-every", str(MOVING[name][0])] if name in MOVING else []
        cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", DISCS[disc], "--out", str(folder), "--script",
               "tools/debug/warp.lua", "--var", f"SCENE='{name}'", "--frames", str(FRAMES), "--debugger", *every]
        code = run_cmd(cmd, out / f"{name}.out", 3600)  # most of it is waiting for one of the machine's emulator slots
        log = folder / "log.txt"
        return code or 0 if log.is_file() and f"SCENE_OK {name} " in log.read_text(encoding="utf-8") else 1

    result = run_pool(names, one, workers=8, key=key, marker=lambda n: out / n / "done")
    bad = {n: r for n, r in result.items() if r.startswith("FAIL")}
    print(f"tour {disc}: {len(result)} scenes, {len(bad)} failed", *bad)
    return bool(bad)


def check():
    key, bad = Inputs("en"), []
    for name in [*scenes(), *seen.blocks(), *views()]:
        done = OUT["en"] / name / "done"
        if not done.is_file() or done.read_text() != key(name):
            bad.append(f"{name}: not run with what is on the disc now")
    count, lacking = seen.compare(OUT["en"], insert.english(insert.script()))
    good, broken = cover.seen(OUT["en"])
    bad += lacking + [f"{i}: never whole in a shot ({', '.join(sorted(set(r))[:3])})" for i, r in broken.items()]
    print(*bad[:40], f"tour: {count} messages and {len(good)} strips and descriptions whole on the screen, {len(bad)} problems",
          sep="\n")
    return bool(bad)


def page(images, columns):
    """One picture of same-sized RGB images, twice their size, with a gap between them."""
    h, w = images[0].shape[:2]
    rows = -(-len(images) // columns)
    out = np.full((rows * (h + 4), columns * (w + 4), 3), 90, np.uint8)
    for k, im in enumerate(images):
        y, x = k // columns * (h + 4), k % columns * (w + 4)
        out[y:y + h, x:x + w] = im
    return Image.fromarray(out).resize((out.shape[1] * 2, out.shape[0] * 2), 0)


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def crop(im, x, y, w, h):
    """w x h pixels at x, y, black where that is off the screen."""
    x, y = max(0, min(x, im.shape[1] - w)), max(0, min(y, im.shape[0] - h))
    return im[y:y + h, x:x + w]


def walked(folder):
    """The shots of a scene that steps through a menu."""
    return sorted(folder.glob("v*.png"))


def frames(folder):
    """The shots of a scene that differ, or its last one."""
    if walked(folder):
        return [rgb(p) for p in walked(folder)]
    if folder.name not in MOVING:
        return [rgb(folder / "final.png")]
    out = []
    for path in sorted(folder.glob("f*.png")):
        im = rgb(path)
        if im.max() > 40 and (not out or (np.abs(im.astype(int) - out[-1]).max(2) > 30).mean() > MOVING[folder.name][1]):
            out.append(im)
    return out


def sheets():
    for disc, folder in SHEETS.items():
        if folder.is_dir():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        for name in scenes():
            many = name in MOVING or walked(OUT[disc] / name)
            if (OUT[disc] / name / "final.png").is_file() and not (many and disc == "jp"):  # a pair of six would be too small
                shots, most = frames(OUT[disc] / name), 6 if name in MOVING else 4
                for k in range(0, len(shots), most):
                    page(shots[k:k + most], min(most // 2, len(shots))).save(
                        folder / f"scene_{name}{f'_{k // most}' if k else ''}.png")
    to = SHEETS["en"]
    page([crop(rgb(p), 16, 152, 288, 66) for p in sorted((OUT["en"] / CARD).glob("v*.png"))], 3).save(to / f"{CARD}.png")
    tops = [crop(rgb(p), 0, 0, 304, 88) for p in walked(OUT["en"] / LABELS)]
    for k in range(0, len(tops), 30):
        page(tops[k:k + 30], 3).save(to / f"{LABELS}_{k // 30}.png")
    texts = insert.english(insert.script())
    for block in seen.blocks():  # the box of every message, 27 on a sheet
        crops = []
        for path in sorted((OUT["en"] / block).glob("m*.png")):
            im = rgb(path)
            text = texts.get(str(int(path.stem[1:])))
            if text:
                ink = insert.picture("dialogue", text, seen.SHAPE)
                x, y = next(o for o in seen.ORIGINS if seen.shown(im.min(2), ink, [o]))
                crops.append(crop(im, 0, y - 20, 320, 74))
        for k in range(0, len(crops), 27):
            page(crops[k:k + 27], 3).save(to / f"{block}_{k // 27}.png")
    good = cover.seen(OUT["en"])[0]
    groups = {}
    for i, (shot, x, y) in good.items():
        groups.setdefault(i.split(":")[0], []).append((int(i.split(":")[1]), shot, x, y))
    for group, found in groups.items():
        rows, width = cover.SHAPE[group]
        columns, most = (3, 24) if rows > 16 else (5, 60)
        size = (320, 84) if rows > 16 else (160, 32)
        crops = [crop(rgb(s), x - 8, y - 8, *size) for _, s, x, y in sorted(found, key=lambda f: f[0])]
        for k in range(0, len(crops), most):
            page(crops[k:k + most], columns).save(to / f"strip_{group}_{k // most}.png")
    print({d: len(list(f.glob("*.png"))) for d, f in SHEETS.items()})


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["run"]:
        disc = "jp" if "--jp" in args else "en"
        names = [a for a in args[1:] if a != "--jp"]
        for name in names:
            (OUT[disc] / name / "done").unlink(missing_ok=True)
        sys.exit(run(disc, names or scenes() + (seen.blocks() + views() if disc == "en" else [])))
    elif args == ["check"]:
        sys.exit(check())
    elif args == ["sheets"]:
        sheets()
    else:
        sys.exit(__doc__)
