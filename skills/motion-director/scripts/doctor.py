#!/usr/bin/env python3
"""doctor.py: a check-up for a finished film, before anyone else sees it.

  python3 -I doctor.py <video> [--json] [--loudness -14]

Each line starts with one word:
  OK    checked, nothing wrong
  LOOK  might be on purpose; go to the time given and decide
  FIX   wrong for almost any film
  SKIP  could not be checked here, and why

It finds faults a preview hides: single wrong frames, repeated frames, flashing that can cause
seizures, stepped gradients, dead air, a blank first frame, sound that is too loud, too quiet or
that disappears on a phone. It cannot tell you whether the film is any good. Watch it, then ask
someone who has never seen it what it was about.
"""
import json
import os
import re
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filmlib import clock, frames, probe, quantile, run  # noqa: E402

W, H = 64, 36
CW, CH = 32, 18                        # cells for the flash check


class Report:
    def __init__(self):
        self.rows = []

    def add(self, level, what, text):
        self.rows.append((level, what, text))


def times_text(ts, n=8):
    return ", ".join(clock(x) for x in ts[:n]) + (f" and {len(ts) - n} more" if len(ts) > n else "")


# ---------- the file ----------

def atoms(path):
    """Order of the top-level boxes in an mp4 or mov file."""
    out, size = [], os.path.getsize(path)
    with open(path, "rb") as f:
        pos = 0
        while pos + 8 <= size and len(out) < 50:
            f.seek(pos)
            n, name = struct.unpack(">I4s", f.read(8))
            if n == 1:
                n = struct.unpack(">Q", f.read(8))[0]
            elif n == 0:
                n = size - pos
            out.append(name.decode("latin1"))
            if n < 8:
                break
            pos += n
    return out


def check_file(path, p, r):
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    ext = os.path.splitext(path)[1].lower()
    master = v["codec_name"] in ("prores", "dnxhd", "ffv1", "qtrle", "png")
    if master:
        r.add("OK", "format", f"{v['codec_name']}: a master file, not for uploading straight to the web")
    elif v.get("pix_fmt") not in ("yuv420p", "yuv420p10le", "yuvj420p"):
        r.add("FIX", "format", f"pixel format is {v.get('pix_fmt')}; many phones and browsers refuse it. Export yuv420p")
    else:
        r.add("OK", "format", f"{v['codec_name']}, {v.get('pix_fmt')}, {p['width']} x {p['height']}, {p['fps']:.3g} frames a second")
    tags = [v.get(k) for k in ("color_space", "color_primaries", "color_transfer")]
    if not master and any(t in (None, "unknown", "reserved") for t in tags):
        r.add("LOOK", "colour", "colour tags are missing, so players may guess and shift your colours. Tag the export bt709")
    if ext in (".mp4", ".mov", ".m4v") and not master:
        order = atoms(path)
        if "moov" in order and "mdat" in order and order.index("moov") > order.index("mdat"):
            r.add("LOOK", "start", "on a website this file must download fully before it plays. Export with -movflags +faststart")
    ts = p["times"]
    if len(ts) > 3:
        steps = sorted(b - a_ for a_, b in zip(ts, ts[1:]))
        if steps[-1] > steps[len(steps) // 2] * 1.6 and steps[-1] > 0.02:
            r.add("LOOK", "timing", f"frames are not evenly spaced (one gap is {steps[-1] * 1000:.0f} ms); editors may drift out of sync")
    if a and v.get("duration") and a.get("duration"):
        gap = float(a["duration"]) - float(v["duration"])
        if abs(gap) > 0.25:
            r.add("LOOK", "length", f"sound runs {abs(gap):.2f} s {'longer' if gap > 0 else 'shorter'} than picture")
    return master


# ---------- the picture ----------

def check_picture(path, p, r):
    ts, fps = p["times"], p["fps"]
    n = W * H
    d1, d2, d3, luma, spread, prev = [], [], [], [], [], []
    for f in frames(path, W, H):
        ints = f
        for store, k in ((d1, 1), (d2, 2), (d3, 3)):
            store.append(sum(map(abs, map(int.__sub__, ints, prev[-k]))) / n if len(prev) >= k else 0.0)
        luma.append(sum(f) / n)
        spread.append(max(f) - min(f))
        prev = (prev + [ints])[-3:]
    m = len(d1)
    t = ts if len(ts) == m else [i / fps for i in range(m)]
    length = t[-1] + 1 / fps

    # single wrong frames: the picture jumps, then goes back to exactly where it was
    pops, i = [], 1
    while i < m - 2:
        base = max(d1[i - 1], 0.15)
        for size, back in ((1, d2), (2, d3)):
            j = i + size
            if j < m and min(d1[i], d1[j]) > 1.0 and back[j] < 0.25 * min(d1[i], d1[j]) \
                    and d1[i] > 3 * base and (j + 1 >= m or d1[j + 1] < 0.4 * d1[j]):
                pops.append((t[i], size))
                i = j
                break
        i += 1
    if pops:
        r.add("LOOK", "single frames", f"the picture jumps for one or two frames and jumps back at {times_text([x for x, _ in pops])}. "
              "A glitch unless you planned a flash there")
    else:
        r.add("OK", "single frames", "no stray frames")

    # repeated frames inside a move
    moving = [i for i in range(2, m - 1) if d1[i - 1] > 0.4 and d1[i + 1] > 0.4]
    dup = [i for i in moving if d1[i] < 0.03]
    if len(dup) >= 3 and len(dup) / max(1, len(moving)) > 0.04:
        share = len(dup) / len(moving)
        gaps = sorted(b - a for a, b in zip(dup, dup[1:]))
        every = gaps[len(gaps) // 2] if gaps else 0
        r.add("LOOK", "stutter", f"{len(dup)} frames repeat the one before while things are moving ({share:.0%}, about every {every} frames), "
              f"first at {clock(t[dup[0]])}. Usually footage or a render at another frame rate")
    else:
        r.add("OK", "stutter", "moves have no repeated frames")

    # beginning and end
    blank = [spread[i] < 14 for i in range(m)]
    if blank[0]:
        k = next((i for i in range(m) if not blank[i]), m - 1)
        if t[k] > 0.35:
            r.add("LOOK", "first frame", f"the film opens on {t[k]:.1f} s of nothing. Feeds use the first frame as the cover")
        else:
            r.add("LOOK", "first frame", "the first frame is blank. Fine in a player; in a feed it is your cover picture")
    else:
        r.add("OK", "first frame", "has something in it")
    still = 0.10
    k = m - 1
    while k > 0 and d1[k] < still:
        k -= 1
    tail = length - t[k]
    if blank[-1] and tail > 0.7:
        r.add("LOOK", "ending", f"the last {tail:.1f} s are empty. Cut them: nobody waits, and loops show a hole")
    elif tail > 3:
        r.add("LOOK", "ending", f"nothing moves for the last {tail:.1f} s. Long enough to read twice is enough")
    else:
        r.add("OK", "ending", f"{tail:.1f} s of rest at the end")
    runs, start = [], None
    for i in range(1, k + 1):
        if d1[i] < still:
            start = i if start is None else start
        elif start is not None:
            if t[i] - t[start] > 2.5:
                runs.append((t[start], t[i] - t[start]))
            start = None
    if runs:
        r.add("LOOK", "frozen", "nothing moves for " + ", ".join(f"{d:.1f} s from {clock(s)}" for s, d in runs[:6])
              + ". Give it a slow drift, or make it shorter")
    return length


def turns(seq, need, bright, fps):
    """Moments where a value swings by at least `need`, back and forth. Two swings make one flash."""
    marks, low, high, going = [], seq[0], seq[0], 0
    for i, v in enumerate(seq):
        if going >= 0 and v > high:
            high = v
        if going <= 0 and v < low:
            low = v
        if going >= 0 and high - v >= need and v < bright:
            marks.append(i / fps)
            going, low = -1, v
        elif going <= 0 and v - low >= need and low < bright:
            marks.append(i / fps)
            going, high = 1, v
    return marks


def check_flashing(path, p, r):
    """More than three flashes a second over an area is unsafe. The area is the point: a thousand tiny
    lights twinkling at different moments are harmless, one patch blinking as a whole is not. So the
    brightness is averaged over overlapping patches of about 3% of the frame (the size the web rule
    uses) and flashes are counted on each patch."""
    data = b"".join(frames(path, CW, CH, "rgb24"))
    n = CW * CH * 3
    lin = [((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in range(256)]
    lr, lg, lb = [x * 0.2126 for x in lin], [x * 0.7152 for x in lin], [x * 0.0722 for x in lin]
    light, red = [], []
    for c in range(CW * CH):
        rs, gs, bs = (data[c * 3 + k::n] for k in range(3))
        light.append([lr[a] + lg[b] + lb[d] for a, b, d in zip(rs, gs, bs)])
        red.append([1.0 if a > 100 and a >= 4 * (b + d) else 0.0 for a, b, d in zip(rs, gs, bs)] if max(rs) > 100 else None)
    pw, ph = 5, 3
    spots = [(x, y) for y in range(0, CH - ph + 1, 3) for x in range(0, CW - pw + 1, 3)]
    found = []
    for x, y in spots:
        cells = [(y + j) * CW + x + i for j in range(ph) for i in range(pw)]
        for table, need, bright, name in ((light, 0.10, 0.80, "light"), (red, 0.5, 2.0, "red")):
            rows = [table[c] for c in cells if table[c] is not None]
            if len(rows) < len(cells) / 2:
                continue
            seq = [sum(v) / len(cells) for v in zip(*rows)]
            if max(seq) - min(seq) < need:
                continue
            marks = turns(seq, need, bright, p["fps"])
            for i in range(6, len(marks)):
                if marks[i] - marks[i - 6] < 1:                  # 7 swings inside a second: past 3 flashes
                    found.append((marks[i - 6], name, (x, y)))
                    break
    if found:
        share = max(len({f[2] for f in found}) / len(spots), 0.03)
        first = min(found)
        where = f"from {clock(first[0])}, over {'the whole frame' if share > 0.9 else f'about {share:.0%} of the frame'}" \
                f"{' (saturated red)' if first[1] == 'red' else ''}"
        if share >= 0.10:
            r.add("FIX", "flashing", f"more than 3 flashes a second {where}. This can cause seizures. "
                  "Slow it to 3 or fewer, make it much smaller, or lower the contrast")
        else:
            r.add("LOOK", "flashing", f"a small area changes from light to dark more than 3 times a second {where}. "
                  "Often just detail sliding past. If it blinks, slow it down")
    else:
        r.add("OK", "flashing", "no area flashes more than 3 times a second")


def check_banding(path, p, r):
    """Looks for visible steps in smooth gradients, using the CAMBI measure in libvmaf."""
    if b"libvmaf" not in run(["ffmpeg", "-hide_banner", "-filters"]).stdout:
        r.add("SKIP", "gradients", "this ffmpeg was built without libvmaf, so stepped gradients were not measured. Look at dark skies and glows full screen")
        return
    every = max(1.0, p["duration"] / 40)
    with tempfile.TemporaryDirectory() as tmp:
        log = os.path.join(tmp, "c.json")
        q = run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-an", "-filter_complex",
                 f"[0:v]fps=1/{every:.3f},format=yuv420p,split[a][b];[a][b]libvmaf=feature='name=cambi':n_threads=4:log_fmt=json:log_path={log}",
                 "-f", "null", "-"])
        if q.returncode or not os.path.exists(log):
            r.add("SKIP", "gradients", "libvmaf would not run on this file")
            return
        rows = json.load(open(log))["frames"]
    vals = [(f["metrics"].get("cambi", 0), f["frameNum"] * every) for f in rows]
    bad, at = max(vals) if vals else (0, 0)
    share = sum(1 for v, _ in vals if v > 5) / max(1, len(vals))
    if share > 0.05:
        r.add("LOOK", "gradients", f"steps are visible in smooth areas in {share:.0%} of the film, worst near {clock(at)} ({bad:.0f}; over 5 shows). "
              "Add fine grain before export, or export at higher quality")
    else:
        r.add("OK", "gradients", f"smooth (worst {bad:.1f}; over 5 shows)")


# ---------- the sound ----------

def loudness(path, chain=""):
    q = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", f"{chain}ebur128=peak=true", "-f", "null", "-"])
    s = q.stderr.decode(errors="replace")
    s = s[s.rfind("Summary:"):]
    get = lambda k: (float(m.group(1)) if (m := re.search(k + r":\s+(-?[\d.]+|-inf)", s)) and m.group(1) != "-inf" else None)
    return get("I"), get("Peak"), get("LRA")


def check_sound(path, p, r, target):
    if not p["audio"]:
        r.add("LOOK", "sound", "there is no sound track. Fine for a loop; a film without sound feels unfinished")
        return
    loud, peak, _ = loudness(path)
    if loud is None or loud < -60:
        r.add("FIX", "sound", "there is a sound track but it is silent")
        return
    word = f"{loud:.1f} LUFS (target {target:g}), highest peak {peak:.1f} dB"
    if peak is not None and peak > -0.9:
        r.add("FIX", "loudness", word + ". Peaks this high crackle after upload. Keep them at or under -1")
    elif abs(loud - target) > 4:
        r.add("FIX", "loudness", word + (". Too quiet: people will reach for the volume" if loud < target else ". Too loud: platforms will turn it down"))
    elif abs(loud - target) > 1.5:
        r.add("LOOK", "loudness", word)
    else:
        r.add("OK", "loudness", word)
    info = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "json", path]).stdout)
    if info["streams"][0].get("channels", 1) >= 2:
        mono = loudness(path, "pan=mono|c0=0.5*c0+0.5*c1,")[0]
        side = loudness(path, "pan=mono|c0=c0,")[0]
        if mono is None or (side is not None and side - mono > 4):
            r.add("FIX", "one speaker", "a lot of the sound cancels out when both channels play through one speaker, as on many phones")
    small = loudness(path, "highpass=f=350,highpass=f=350,")[0]
    if small is None or loud - small > 9:
        r.add("LOOK", "small speaker", "most of the sound is bass a phone cannot play. Add a middle or high layer to the hits that matter")
    q = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", "silencedetect=noise=-50dB:d=1.2", "-f", "null", "-"])
    gaps = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", q.stderr.decode(errors="replace"))]
    inside = [(e - d, d) for e, d in gaps if e - d > 0.5 and e < p["duration"] - 0.3]
    if inside:
        r.add("LOOK", "silence", "complete silence for " + ", ".join(f"{d:.1f} s from {clock(s)}" for s, d in inside[:5])
              + ". A planned pause is powerful; a hole sounds broken. Keep a room tone under it")


# ---------- main ----------

def main():
    argv = sys.argv[1:]
    if not argv or {"-h", "--help"} & set(argv):
        print(__doc__)
        return
    target = float(argv[argv.index("--loudness") + 1]) if "--loudness" in argv else -14.0
    path = argv[0]
    p, r = probe(path), Report()
    master = check_file(path, p, r)
    check_picture(path, p, r)
    check_flashing(path, p, r)
    if not master:
        check_banding(path, p, r)
    check_sound(path, p, r, target)
    order = {"FIX": 0, "LOOK": 1, "SKIP": 2, "OK": 3}
    rows = sorted(r.rows, key=lambda x: order[x[0]])
    if "--json" in argv:
        print(json.dumps([{"level": a, "what": b, "text": c} for a, b, c in rows]))
    else:
        print(f"{os.path.basename(path)}: {p['duration']:.1f} s")
        for a, b, c in rows:
            print(f"  {a:<5} {b:<14} {c}")
        fixes, looks = (sum(1 for x in rows if x[0] == k) for k in ("FIX", "LOOK"))
        print(f"  {fixes} to fix, {looks} to look at. This checks for faults, not for quality: watch it with the sound on, then off.")
    sys.exit(1 if any(x[0] == "FIX" for x in rows) else 0)


if __name__ == "__main__":
    main()
